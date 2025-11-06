#!/usr/bin/env python3
"""
图片推理脚本
对输入图片进行YOLO推理，并根据检测结果获取对应的英雄和装备信息
"""

import argparse
import sys
from pathlib import Path
from typing import List, Dict, Optional, Tuple

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 添加项目根目录到Python路径
project_root = current_dir.parent.parent
sys.path.insert(0, str(project_root))

try:
    from ultralytics import YOLO
except ImportError:
    print("错误: 未安装 ultralytics 库")
    print("请运行: pip install ultralytics")
    sys.exit(1)

from game_manager import GameManager


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="对图片进行YOLO推理并获取对应的英雄/装备信息",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python image_inference.py --image test.jpg --model models/best_yolo11s_goldenshovel_qiangyinduijue.pt
  python image_inference.py -i image.png -m models/best.pt --conf 0.3
        """
    )
    
    parser.add_argument(
        "--image", "-i",
        type=str,
        required=True,
        help="输入图片路径"
    )
    
    parser.add_argument(
        "--model", "-m",
        type=str,
        required=True,
        help="YOLO模型文件路径 (如: models/best_yolo11s_goldenshovel_qiangyinduijue.pt)"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=str,
        default=None,
        help="游戏配置文件路径 (默认: configs/goldenshovel_qiangyinduijue.json)"
    )
    
    parser.add_argument(
        "--conf",
        type=float,
        default=0.25,
        help="置信度阈值 (默认: 0.25)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细信息"
    )
    
    return parser.parse_args()


def load_yolo_model(model_path: str) -> Optional[YOLO]:
    """
    加载YOLO模型
    
    Args:
        model_path: 模型文件路径
        
    Returns:
        YOLO模型对象，如果加载失败返回None
    """
    model_file = Path(model_path)
    if not model_file.exists():
        print(f"❌ 错误: 模型文件不存在: {model_path}")
        return None
    
    try:
        print(f"📦 加载YOLO模型: {model_file}")
        model = YOLO(str(model_file))
        print(f"✅ 模型加载成功")
        print(f"📋 模型类别数: {len(model.names)}")
        return model
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        return None


def run_inference(model: YOLO, image_path: str, conf_threshold: float = 0.25) -> List[Dict]:
    """
    对图片进行YOLO推理
    
    Args:
        model: YOLO模型对象
        image_path: 图片路径
        conf_threshold: 置信度阈值
        
    Returns:
        检测结果列表，每个结果包含 {class_id, class_name, confidence, box}
    """
    image_file = Path(image_path)
    if not image_file.exists():
        print(f"❌ 错误: 图片文件不存在: {image_path}")
        return []
    
    try:
        print(f"\n🔍 开始推理: {image_file.name}")
        results = model(str(image_file), conf=conf_threshold, verbose=False)
        
        detections = []
        if results and len(results) > 0:
            result = results[0]
            if result.boxes is not None and len(result.boxes) > 0:
                boxes = result.boxes
                class_names = model.names
                
                for i in range(len(boxes)):
                    cls_id = int(boxes.cls[i].cpu().numpy())
                    conf = float(boxes.conf[i].cpu().numpy())
                    box_xyxy = boxes.xyxy[i].cpu().numpy()  # [x1, y1, x2, y2]
                    
                    class_name = class_names[cls_id]
                    
                    detections.append({
                        'class_id': cls_id,
                        'class_name': class_name,
                        'confidence': conf,
                        'box': box_xyxy.tolist()
                    })
        
        print(f"✅ 检测到 {len(detections)} 个目标")
        return detections
        
    except Exception as e:
        print(f"❌ 推理失败: {e}")
        return []


def classify_detection(class_name: str) -> str:
    """
    判断检测结果是英雄还是装备
    
    Args:
        class_name: 类别名称
        
    Returns:
        'hero', 'equipment', 'synergy', 'unknown' 之一
    """
    if class_name.startswith('yingxiong_') or class_name == 'daocaoren':
        return 'hero'
    elif class_name.startswith('zhuangbei_'):
        return 'equipment'
    elif class_name.startswith('synergy_'):
        return 'synergy'
    elif class_name.startswith('card_level_'):
        return 'card_level'
    else:
        return 'unknown'


def print_detection_info(detection: Dict, game: GameManager, verbose: bool = False):
    """
    打印检测结果的详细信息
    
    Args:
        detection: 检测结果字典
        game: GameManager对象
        verbose: 是否显示详细信息
    """
    class_name = detection['class_name']
    confidence = detection['confidence']
    class_type = classify_detection(class_name)
    
    print(f"\n{'='*60}")
    print(f"检测目标: {class_name}")
    print(f"置信度: {confidence:.2%}")
    print(f"类型: {class_type}")
    
    if class_type == 'hero':
        hero = game.get_hero(class_name)
        if hero:
            print(f"\n📊 英雄信息:")
            print(f"  名称: {hero.name}")
            print(f"  类型: {hero.type}")
            print(f"  攻击范围: {hero.ar}")
            print(f"  魔法值: {hero.mp}")
            print(f"  羁绊: {hero.synergy}")
            print(f"  推荐装备: {hero.build}")
            
            if verbose:
                # 显示各等级属性
                for level in [1, 2, 3]:
                    hero.set_level(level)
                    stats = hero.get_current_level_stats()
                    print(f"\n  等级 {level} 基础属性:")
                    for key, value in stats.get_stats_dict().items():
                        if value != 0:
                            print(f"    {key}: {value}")
                
                # 显示技能
                hero.set_level(1)
                skills = hero.get_skills()
                if skills:
                    print(f"\n  技能数量: {len(skills)}")
                    for i, skill in enumerate(skills, 1):
                        print(f"    技能{i}: {skill}")
            
            # 计算战力
            hero.set_level(1)  # 默认等级1
            power = hero.calculate_power()
            print(f"  战力: {power:.2f}")
        else:
            print(f"⚠️  未找到英雄配置: {class_name}")
    
    elif class_type == 'equipment':
        equipment = game.get_equipment(class_name)
        if equipment:
            print(f"\n📦 装备信息:")
            print(f"  名称: {equipment.name}")
            
            # 显示属性加成
            stats = equipment.get_stats_dict()
            print(f"  属性加成:")
            for key, value in stats.items():
                if value != 0:
                    print(f"    {key}: {value}")
            
            if not any(stats.values()):
                print(f"    (暂无属性加成)")
        else:
            print(f"⚠️  未找到装备配置: {class_name}")
    
    elif class_type == 'synergy':
        # 羁绊信息
        synergy_config = game.config_loader.get_synergy_config(class_name)
        if synergy_config:
            print(f"\n🔗 羁绊信息:")
            print(f"  名称: {synergy_config.get('name', class_name)}")
            synergy_list = synergy_config.get('synergy_list', [])
            if synergy_list:
                print(f"  羁绊等级数: {len(synergy_list)}")
                if verbose:
                    for synergy_level in synergy_list:
                        level = synergy_level.get('level', 0)
                        print(f"\n    等级 {level}:")
                        for key, value in synergy_level.items():
                            if key != 'level' and value != 0:
                                print(f"      {key}: {value}")
        else:
            print(f"⚠️  未找到羁绊配置: {class_name}")
    
    elif class_type == 'card_level':
        print(f"  (这是等级标识，无详细信息)")
    
    else:
        print(f"⚠️  未知类型: {class_name}")


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 60)
    print("🖼️  图片推理工具")
    print("=" * 60)
    
    # 加载YOLO模型
    model = load_yolo_model(args.model)
    if not model:
        sys.exit(1)
    
    # 加载游戏配置
    if args.config:
        config_path = args.config
    else:
        config_path = project_root / "configs" / "goldenshovel_qiangyinduijue.json"
    
    print(f"\n📂 加载游戏配置: {config_path}")
    game = GameManager(str(config_path))
    
    # 运行推理
    detections = run_inference(model, args.image, args.conf)
    
    if not detections:
        print("\n⚠️  未检测到任何目标")
        return
    
    # 统计检测结果
    heroes = [d for d in detections if classify_detection(d['class_name']) == 'hero']
    equipments = [d for d in detections if classify_detection(d['class_name']) == 'equipment']
    synergies = [d for d in detections if classify_detection(d['class_name']) == 'synergy']
    others = [d for d in detections if classify_detection(d['class_name']) not in ['hero', 'equipment', 'synergy']]
    
    print(f"\n📊 检测统计:")
    print(f"  英雄: {len(heroes)}")
    print(f"  装备: {len(equipments)}")
    print(f"  羁绊: {len(synergies)}")
    if others:
        print(f"  其他: {len(others)}")
    
    # 显示详细信息
    print(f"\n{'='*60}")
    print("详细信息:")
    print(f"{'='*60}")
    
    # 按类别分组显示
    if heroes:
        print(f"\n🏆 英雄 ({len(heroes)}):")
        for detection in heroes:
            print_detection_info(detection, game, args.verbose)
    
    if equipments:
        print(f"\n📦 装备 ({len(equipments)}):")
        for detection in equipments:
            print_detection_info(detection, game, args.verbose)
    
    if synergies:
        print(f"\n🔗 羁绊 ({len(synergies)}):")
        for detection in synergies:
            print_detection_info(detection, game, args.verbose)
    
    if others:
        print(f"\n❓ 其他 ({len(others)}):")
        for detection in others:
            print_detection_info(detection, game, args.verbose)
    
    print(f"\n{'='*60}")
    print("✅ 推理完成")


if __name__ == "__main__":
    main()

