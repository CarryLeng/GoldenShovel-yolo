import argparse
import json
import shutil
import platform
import os
import torch
import signal
import sys
from pathlib import Path
from datetime import datetime


from ultralytics import YOLO

# 全局变量用于信号处理
training_interrupted = False
current_model = None

# ==========================================
# 默认训练配置（内置，带中文注释，便于快速修改）
# 如提供 --config 并存在对应 JSON，将以 JSON 为准；
# 如未提供或文件不存在，则使用本字典配置。
# ==========================================
DEFAULT_CONFIG = {
    "weights": "models/best_yolo11s_goldenshovel_qiangyinduijue.pt",   # 预训练权重路径
    "data": "dataset/GoldenShovel/data.yaml",     # 数据集配置文件（YAML）
    "imgsz": 1024,                     # 训练图像尺寸
    "epochs": 300,                     # 训练轮数
    "batch": 24,                       # 批次大小
    "device": "0",                     # 训练设备："cpu" 或 "0,1" 多卡
    "project": "runs/train",           # 结果保存目录
    "name": "incremental_v4",          # 运行名称（可通过 --timestamp 追加时间戳）
    "resume": False,                   # 是否从断点恢复
    "workers": 2,                      # 数据加载线程数（减少以避免内存不足）
    "cache": False,                    # 是否缓存图片到内存（关闭以节省内存）
    "seed": 42,                        # 随机种子

    # 学习率与调度
    "lr0": 0.0015,                     # 初始学习率
    "lrf": 0.005,                      # 最终学习率比例（cos/line性末端）
    "patience": 30,                    # 早停耐心值（无提升的最大轮数）
    "warmup_epochs": 5.0,              # 预热轮数
    "momentum": 0.937,                 # 动量/一阶动量（Adam β1）
    "weight_decay": 0.0005,            # 权重衰减
    "cos_lr": True,                    # 采用余弦学习率
    "optimizer": "AdamW",              # 优化器：SGD/Adam/AdamW/RMSProp
    "amp": True,                       # AMP混合精度

    # 数据增强
    "hsv_h": 0.02,                     # 色相调整幅度
    "hsv_s": 0.8,                      # 饱和度调整幅度
    "hsv_v": 0.5,                      # 亮度调整幅度
    "degrees": 8.0,                    # 旋转角度范围
    "translate": 0.15,                 # 平移比例范围
    "scale": 0.6,                      # 缩放比例范围
    "fliplr": 0.5,                     # 水平翻转概率
    "flipud": 0.0,                     # 垂直翻转概率
    "mosaic": 1.0,                     # Mosaic 概率
    "mixup": 0.15,                     # MixUp 概率
    "close_mosaic": 10,                # 最后N轮关闭Mosaic

    # 损失与NMS
    "box": 10.0,                       # 框回归损失权重
    "cls": 4.5,                        # 分类损失权重
    "dfl": 3.0,                        # 分布式焦点损失权重
    "conf": 0.1,                       # NMS置信度阈值
    "iou": 0.45,                       # NMS IoU阈值
    "max_det": 300,                    # 每图最大检测数

    # 保存与可视化
    "save": True,                      # 保存训练检查点和结果
    "save_period": 10,                 # 每N轮保存一次（-1为不按周期保存）
    "exist_ok": True,                  # 允许覆盖同名运行目录
    "val": True,                       # 训练过程中执行验证
    "plots": True,                     # 保存训练曲线图
    "verbose": True,                   # 输出详细日志

    # 内存优化参数
    "rect": False,                     # 矩形训练（减少内存使用）
    "deterministic": True,             # 非确定性训练（节省内存）
    "single_cls": False,               # 单类别训练（如果适用）
    "overlap_mask": False,             # 重叠掩码（优化内存）
    "mask_ratio": 4,                   # 掩码比例
    "dropout": 0.0,                    # Dropout率（减少过拟合）

    # 训练完成后的权重保存（可选）
    "save_to": None,                   # 若填写，将训练得到的权重复制到该文件路径
    "save_which": "best"               # 复制哪一个权重："best" 或 "last"
}


def signal_handler(signum, frame):
    """处理Ctrl+C信号"""
    global training_interrupted, current_model
    
    print(f"\n\n🛑 检测到中断信号 (Ctrl+C)")
    print(f"💡 正在优雅地停止训练...")
    
    training_interrupted = True
    
    if current_model is not None:
        try:
            # 尝试停止训练
            if hasattr(current_model, 'trainer') and current_model.trainer is not None:
                print(f"📝 保存当前训练状态...")
                # YOLO会自动保存检查点
                pass
        except Exception as e:
            print(f"⚠️  保存训练状态时出错: {e}")
    
    print(f"✅ 训练已停止")
    print(f"💡 可以使用 --resume 参数恢复训练")
    sys.exit(0)

def get_optimal_workers():
    """根据操作系统获取最优的worker数量"""
    if platform.system() == "Windows":
        # Windows系统：减少worker数量避免多进程问题
        cpu_count = os.cpu_count()
        return min(8, max(4, cpu_count // 2))
    else:
        # Linux/Mac系统：可以使用更多worker
        cpu_count = os.cpu_count()
        return min(16, max(8, cpu_count // 2))

def print_training_summary(train_kwargs):
    """打印简洁的训练参数摘要"""
    print("\n📋 训练配置摘要:")
    print("=" * 50)
    
    # 关键参数
    key_params = {
        "模型": train_kwargs.get("model", "N/A"),
        "数据集": train_kwargs.get("data", "N/A"),
        "图像尺寸": train_kwargs.get("imgsz", "N/A"),
        "训练轮数": train_kwargs.get("epochs", "N/A"),
        "批次大小": train_kwargs.get("batch", "N/A"),
        "设备": train_kwargs.get("device", "N/A"),
        "Workers": train_kwargs.get("workers", "N/A"),
        "学习率": f"{train_kwargs.get('lr0', 'N/A')} -> {train_kwargs.get('lr0', 0) * train_kwargs.get('lrf', 0):.6f}",
        "优化器": train_kwargs.get("optimizer", "N/A"),
        "混合精度": train_kwargs.get("amp", "N/A"),
        "缓存": train_kwargs.get("cache", "N/A"),
    }
    
    for key, value in key_params.items():
        print(f"  {key:12}: {value}")
    
    print("=" * 50)

def find_latest_checkpoint(project_dir: str = "runs/train", name_pattern: str = None) -> str:
    """
    查找最新的训练检查点目录
    
    Args:
        project_dir: 训练项目目录
        name_pattern: 检查点名称模式，如果为None则查找所有
        
    Returns:
        最新检查点目录路径，如果未找到则返回None
    """
    project_path = Path(project_dir)
    if not project_path.exists():
        return None
    
    # 查找所有检查点目录
    if name_pattern:
        checkpoint_dirs = list(project_path.glob(f"{name_pattern}_*"))
    else:
        checkpoint_dirs = list(project_path.glob("*"))
    
    if not checkpoint_dirs:
        return None
    
    # 按修改时间排序，选择最新的
    latest_dir = max(checkpoint_dirs, key=lambda x: x.stat().st_mtime)
    
    # 检查是否存在 last.pt 文件
    last_pt = latest_dir / "weights" / "last.pt"
    if last_pt.exists():
        print(f"✅ 找到最新检查点: {latest_dir}")
        return str(latest_dir)
    
    return None

def auto_resume_training(project_dir: str, name_pattern: str = None) -> tuple:
    """
    自动检测并询问是否恢复训练
    
    Args:
        project_dir: 训练项目目录
        name_pattern: 检查点名称模式
        
    Returns:
        (是否恢复, 检查点路径)
    """
    latest_checkpoint = find_latest_checkpoint(project_dir, name_pattern)
    
    if not latest_checkpoint:
        return False, None
    
    print(f"\n🔄 检测到未完成的训练: {Path(latest_checkpoint).name}")
    print(f"💡 是否要恢复训练？(y/n): ", end="")
    
    try:
        user_input = input().lower().strip()
        if user_input in ['y', 'yes', '是', '']:
            return True, latest_checkpoint
        else:
            print("🆕 开始新的训练")
            return False, None
    except KeyboardInterrupt:
        print("\n🆕 开始新的训练")
        return False, None

def check_local_models(models_dir: str = "models") -> dict:
    """
    检查本地models目录中的模型文件
    
    Args:
        models_dir: 模型目录路径
        
    Returns:
        可用模型文件的字典 {model_name: file_path}
    """
    models_path = Path(models_dir)
    if not models_path.exists():
        return {}
    
    # 查找所有.pt文件
    model_files = list(models_path.glob("*.pt"))
    available_models = {}
    
    for model_file in model_files:
        model_name = model_file.stem
        available_models[model_name] = str(model_file)
    
    return available_models

def ensure_model_exists(model_path: str, models_dir: str = "models") -> str:
    """
    确保模型文件存在，如果不存在则尝试从本地models目录查找
    
    Args:
        model_path: 指定的模型路径
        models_dir: 本地模型目录
        
    Returns:
        实际可用的模型路径
    """
    model_file = Path(model_path)
    
    # 如果指定路径存在，直接返回
    if model_file.exists():
        return str(model_file)
    
    # 如果路径是相对路径且不包含目录，尝试在models目录中查找
    if not model_file.is_absolute() and model_file.parent.name == ".":
        model_name = model_file.name
        local_model = Path(models_dir) / model_name
        if local_model.exists():
            print(f"✅ 在本地models目录找到模型: {local_model}")
            return str(local_model)
    
    # 如果仍然不存在，返回原路径（让YOLO处理）
    return str(model_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train YOLO11 model using Ultralytics API"
    )

    # config entry
    parser.add_argument(
        "--config",
        type=str,
        default=str(Path("train_config.json")),
        help="Path to JSON config file with advanced options (default: train_config.json)",
    )

    # core (kept minimal; can override JSON)
    parser.add_argument(
        "--weights",
        type=str,
        default=DEFAULT_CONFIG["weights"],
        help="Path to pretrained weights (.pt). Defaults to models/yolo11l.pt",
    )
    parser.add_argument(
        "--data",
        type=str,
        default="dataset/GoldenShovel/data.yaml",
        help=(
            "Path to data YAML describing train/val/test and class names. "
            "Example: datasets/coco128.yaml (default: dataset/GoldenShovel/data.yaml)"
        ),
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=DEFAULT_CONFIG["epochs"],
        help="Number of training epochs (default: 100)",
    )
    parser.add_argument(
        "--imgsz",
        type=int,
        default=DEFAULT_CONFIG["imgsz"],
        help="Training image size (default: 1024)",
    )
    parser.add_argument(
        "--batch",
        type=int,
        default=DEFAULT_CONFIG["batch"],
        help="Batch size per step (auto if -1). Default: 16",
    )
    parser.add_argument(
        "--device",
        type=str,
        default=DEFAULT_CONFIG["device"],
        help=(
            "Device to use, e.g. 'cpu', '0' for GPU 0, or '0,1' for multi-GPU. "
            "Default: '0'"
        ),
    )
    parser.add_argument(
        "--project",
        type=str,
        default=DEFAULT_CONFIG["project"],
        help="Project directory where results are saved (default: runs/train)",
    )
    parser.add_argument(
        "--name",
        type=str,
        default=DEFAULT_CONFIG["name"],
        help="Run name (default: yolo11l)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=DEFAULT_CONFIG["workers"],
        help="Number of dataloader workers (Windows建议4-8，Linux/Mac可更多)",
    )
    parser.add_argument(
        "--lr0",
        type=float,
        default=DEFAULT_CONFIG["lr0"],
        help="Initial learning rate override (optional)",
    )
    parser.add_argument(
        "--lrf",
        type=float,
        default=DEFAULT_CONFIG["lrf"],
        help="Final learning rate fraction override (optional)",
    )
    parser.add_argument(
        "--cache",
        action="store_true",
        help="Cache images in RAM to speed up training (may increase memory use)",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable image caching to save memory",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_CONFIG["seed"],
        help="Random seed (default: 0)",
    )
    parser.add_argument(
        "--rect",
        action="store_true",
        help="Enable rectangular training to reduce memory usage",
    )
    parser.add_argument(
        "--no-rect",
        action="store_true",
        help="Disable rectangular training",
    )

    # keep only a few common CLI overrides (others come from JSON)
    parser.add_argument("--val", action="store_true", help="Run validation during training (override JSON)")
    
    # 恢复训练相关参数
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume training from last checkpoint in the run directory",
    )
    parser.add_argument(
        "--auto-resume",
        action="store_true",
        help="自动恢复最新的训练检查点（不询问）",
    )
    parser.add_argument(
        "--checkpoint",
        type=str,
        help="指定要恢复的检查点目录路径",
    )

    # after-train export options (minimal CLI override)
    parser.add_argument(
        "--save-to",
        dest="save_to",
        type=str,
        default=None,
        help="Copy trained weights to this filepath after training (e.g., models/best_retrained.pt)",
    )
    parser.add_argument(
        "--save-which",
        dest="save_which",
        type=str,
        choices=["best", "last"],
        default="best",
        help="Which weights to copy to --save-to (default: best)",
    )

    # timestamp naming (like train_v4.py)
    parser.add_argument(
        "--timestamp",
        type=str,
        default=None,
        help="Append a timestamp suffix to run name, e.g. 20250101_120000",
    )

    return parser.parse_args()

def check_prerequisites():
    """检查训练前置条件"""
    print("🔍 检查训练前置条件...")
    
    # 检查GPU
    if not torch.cuda.is_available():
        raise RuntimeError("❌ CUDA不可用")
    
    gpu_count = torch.cuda.device_count()
    print(f"✅ 检测到{gpu_count}个GPU")
    for i in range(gpu_count):
        print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
        # 显示GPU内存信息
        mem_total = torch.cuda.get_device_properties(i).total_memory / 1024**3
        mem_reserved = torch.cuda.memory_reserved(i) / 1024**3
        mem_allocated = torch.cuda.memory_allocated(i) / 1024**3
        mem_free = mem_total - mem_reserved
        print(f"      内存: 总计{mem_total:.1f}GB, 可用{mem_free:.1f}GB, 已分配{mem_allocated:.1f}GB")
    
    if gpu_count >= 2:
        print(f"💡 使用双GPU DDP训练")
        return [0, 1]
    else:
        print(f"💡 使用单GPU训练")
        return 0

def main() -> None:
    # 注册信号处理器
    signal.signal(signal.SIGINT, signal_handler)
    if hasattr(signal, 'SIGTERM'):
        signal.signal(signal.SIGTERM, signal_handler)
    
    args = parse_args()
    
    print(f"🚀 YOLO11 训练脚本启动")
    print(f"系统: {platform.system()} (自动优化多进程配置)")
    print(f"推荐worker数量: {get_optimal_workers()}")
    print(f"💡 按 Ctrl+C 可以优雅地停止训练")

    check_prerequisites()
    
    # 检查本地models目录
    local_models = check_local_models()
    if local_models:
        print(f"📁 本地可用模型: {', '.join(local_models.keys())}")
    else:
        print(f"📁 本地models目录为空或不存在")
    
    print("=" * 60)

    # 检查数据配置文件
    data_file = Path(args.data)
    if not data_file.exists():
        print(f"⚠️  数据配置文件不存在: {data_file}")
        print(f"💡 请确保数据集配置正确，或使用 --data 指定正确的配置文件")
        print(f"📁 当前工作目录: {Path.cwd()}")
        print(f"🔍 建议检查以下路径:")
        print(f"   - {data_file}")
        print(f"   - dataset/GoldenShovel/data.yaml")
        print(f"   - 或使用 --data 指定其他配置文件")
        raise FileNotFoundError(f"数据配置文件不存在: {data_file}")
    else:
        print(f"✅ 数据配置文件: {data_file}")

    # 处理恢复训练逻辑
    resume_checkpoint = None
    if args.checkpoint:
        # 使用指定的检查点
        checkpoint_path = Path(args.checkpoint)
        if checkpoint_path.exists() and (checkpoint_path / "weights" / "last.pt").exists():
            resume_checkpoint = str(checkpoint_path)
            print(f"✅ 使用指定检查点: {checkpoint_path}")
        else:
            raise FileNotFoundError(f"检查点不存在或无效: {checkpoint_path}")
    elif args.resume:
        # 使用最新的检查点
        resume_checkpoint = find_latest_checkpoint(args.project)
        if not resume_checkpoint:
            raise FileNotFoundError("未找到可恢复的检查点")
        print(f"✅ 恢复训练: {Path(resume_checkpoint).name}")
    elif args.auto_resume:
        # 自动恢复（不询问）
        resume_checkpoint = find_latest_checkpoint(args.project)
        if resume_checkpoint:
            print(f"✅ 自动恢复训练: {Path(resume_checkpoint).name}")
    else:
        # 检查是否有未完成的训练
        should_resume, resume_checkpoint = auto_resume_training(args.project)
        if should_resume:
            print(f"✅ 恢复训练: {Path(resume_checkpoint).name}")

    weights_path = Path(args.weights)
    if not weights_path.exists():
        raise FileNotFoundError(
            f"Weights not found: {weights_path}. Put yolo11l.pt under models/ or pass --weights."
        )

    # Load JSON config and merge with minimal CLI overrides
    # 优先读取外部JSON配置；若未提供或文件不存在，则使用内置字典 DEFAULT_CONFIG
    cfg = None
    config_path = Path(args.config) if args.config else None
    if config_path and config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    else:
        cfg = dict(DEFAULT_CONFIG)

    # Minimal overrides (only if provided via CLI)
    overrides = {
        "data": args.data,
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "device": args.device,
        "project": args.project,
        "name": args.name,
        "resume": args.resume,
        "val": args.val,
        "save_to": args.save_to,
        "save_which": args.save_which,
    }
    
    # 处理内存优化参数
    if args.cache:
        overrides["cache"] = True
    elif args.no_cache:
        overrides["cache"] = False
    
    if args.rect:
        overrides["rect"] = True
    elif args.no_rect:
        overrides["rect"] = False
    # Remove None values to preserve JSON defaults
    overrides = {k: v for k, v in overrides.items() if v is not None}
    cfg.update(overrides)

    # Apply timestamp to run name if provided (reference train_v4 behavior)
    if args.timestamp is not None:
        ts = args.timestamp.strip()
        # 如果传入为空字符串，则自动生成当前时间戳
        if not ts:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        cfg["name"] = f"{cfg.get('name', 'exp')}_{ts}"
    
    # 如果恢复训练，使用检查点的名称
    if resume_checkpoint:
        cfg["name"] = Path(resume_checkpoint).name
        print(f"✅ 使用检查点名称: {cfg['name']}")

    # 根据是否恢复训练选择权重文件
    if resume_checkpoint:
        # 恢复训练：使用检查点中的last.pt
        checkpoint_weights = Path(resume_checkpoint) / "weights" / "last.pt"
        if checkpoint_weights.exists():
            weights_path = checkpoint_weights
            print(f"✅ 使用检查点权重: {checkpoint_weights}")
        else:
            raise FileNotFoundError(f"检查点权重文件不存在: {checkpoint_weights}")
    else:
        # 新训练：使用默认权重
        weights_path = Path(cfg.get("weights", args.weights))
        if not weights_path.exists():
            raise FileNotFoundError(
                f"Weights not found: {weights_path}. Put yolo11l.pt under models/ or adjust in JSON/CLI."
            )
        print(f"✅ 使用预训练权重: {weights_path}")

    model = YOLO(str(weights_path))
    
    # 设置全局模型变量用于信号处理
    global current_model
    current_model = model
    
    # 检查模型是否正确加载
    if hasattr(model, 'model') and model.model is not None:
        print(f"✅ 成功加载模型: {Path(weights_path).name}")
        print(f"   模型类别数: {len(model.names) if hasattr(model, 'names') else 'N/A'}")
    else:
        print(f"⚠️  模型加载可能有问题，请检查: {weights_path}")
    
    # Remove keys that belong to CLI-only and not part of train kwargs
    excluded_keys = {"weights", "save_to", "save_which"}
    train_kwargs = {k: v for k, v in cfg.items() if k not in excluded_keys}
    
    
    # Windows系统优化提示
    if platform.system() == "Windows" and cfg.get("workers", 0) > 8:
        print(f"⚠️  Windows系统检测到worker数量较高({cfg.get('workers')})，建议使用4-8个")
        print(f"💡 如果出现多进程错误，请使用: --workers 4")
    
    # 显示简洁的训练参数摘要（更新权重信息）
    train_kwargs_with_weights = train_kwargs.copy()
    train_kwargs_with_weights["model"] = str(weights_path)
    print_training_summary(train_kwargs_with_weights)
    
    # 内存使用提示
    print("\n💾 内存优化提示:")
    print("=" * 50)
    batch_size = cfg.get("batch", 4)
    imgsz = cfg.get("imgsz", 640)
    cache = cfg.get("cache", False)
    rect = cfg.get("rect", True)
    workers = cfg.get("workers", 2)
    
    print(f"  批次大小: {batch_size} (建议4-8，8GB显存)")
    print(f"  图像尺寸: {imgsz}x{imgsz} (建议640，8GB显存)")
    print(f"  图像缓存: {'开启' if cache else '关闭'} (关闭可节省内存)")
    print(f"  矩形训练: {'开启' if rect else '关闭'} (开启可节省内存)")
    print(f"  Worker数量: {workers} (建议1-2，避免系统内存不足)")
    
    if batch_size > 8 or imgsz > 640:
        print(f"\n⚠️  检测到高内存使用配置:")
        print(f"  💡 如果出现CUDA内存不足，请尝试:")
        print(f"     --batch 2 --imgsz 512 --no-cache")
        print(f"     --batch 1 --imgsz 640 --no-cache --rect")
    
    if workers > 4 or cache:
        print(f"\n⚠️  检测到高系统内存使用配置:")
        print(f"  💡 如果出现系统内存不足，请尝试:")
        print(f"     --workers 1 --no-cache")
        print(f"     --workers 2 --no-cache --batch 4")
    
    print("=" * 50)
    
    try:
        if resume_checkpoint:
            print("📍 恢复训练模式")
            print(f"   检查点: {Path(resume_checkpoint).name}")
            print(f"   权重文件: {Path(weights_path).name}")
            results = model.train(resume=True)
        else:
            print("🆕 开始新的训练")
            print(f"   预训练权重: {Path(weights_path).name}")
            results = model.train(**train_kwargs)
    except KeyboardInterrupt:
        print(f"\n\n🛑 训练被用户中断 (Ctrl+C)")
        print(f"💡 训练状态已保存，可以使用 --resume 参数恢复训练")
        sys.exit(0)
    except Exception as e:
        error_msg = str(e).lower()
        if "multiprocessing" in error_msg or "spawn" in error_msg:
            print(f"\n❌ 多进程启动失败 (Windows常见问题)")
            print(f"🔧 解决方案:")
            print(f"   1. 减少worker数量: --workers 4")
            print(f"   2. 使用单GPU: --device 0")
            print(f"   3. 关闭缓存: --no-cache")
            print(f"   4. 设置环境变量: set CUDA_LAUNCH_BLOCKING=1")
            raise
        elif "cuda out of memory" in error_msg or "out of memory" in error_msg:
            print(f"\n❌ CUDA内存不足 (8GB显存限制)")
            print(f"🔧 解决方案:")
            print(f"   1. 减少批次大小: --batch 2 或 --batch 1")
            print(f"   2. 降低图像尺寸: --imgsz 512 或 --imgsz 416")
            print(f"   3. 关闭图像缓存: --no-cache")
            print(f"   4. 启用矩形训练: --rect")
            print(f"   5. 组合优化: --batch 1 --imgsz 512 --no-cache --rect")
            print(f"   6. 设置环境变量: set PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True")
            raise
        elif "array memory error" in error_msg or "unable to allocate" in error_msg:
            print(f"\n❌ 系统内存不足 (RAM内存限制)")
            print(f"🔧 解决方案:")
            print(f"   1. 减少worker数量: --workers 2 或 --workers 1")
            print(f"   2. 关闭图像缓存: --no-cache")
            print(f"   3. 降低图像尺寸: --imgsz 640 或 --imgsz 512")
            print(f"   4. 减少批次大小: --batch 4 或 --batch 2")
            print(f"   5. 组合优化: --workers 1 --no-cache --batch 4 --imgsz 640")
            print(f"   6. 关闭数据增强: 减少HSV、旋转等增强参数")
            raise
        else:
            raise

    # After training: optionally copy weights to a specified file
    save_to = cfg.get("save_to")
    if save_to:
        save_dir = Path(cfg.get("project", "runs/train")) / cfg.get("name", "exp")
        which = cfg.get("save_which", "best")
        src = save_dir / "weights" / ("best.pt" if which == "best" else "last.pt")
        dst = Path(save_to)
        if not src.exists():
            raise FileNotFoundError(f"Trained weights not found: {src}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


if __name__ == "__main__":
    main()


