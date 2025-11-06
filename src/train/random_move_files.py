#!/usr/bin/env python3
"""
随机移动指定比例数量的 images 和 labels 文件到输出目录
扫描输入目录下的 images 和 labels 目录，随机挑选指定比例的文件对（图像和对应的标签）
然后移动到输出目录的 images 和 labels 目录
"""

import argparse
import random
import shutil
from pathlib import Path
from typing import List, Tuple


def find_image_label_pairs(images_dir: Path, labels_dir: Path) -> List[Tuple[Path, Path]]:
    """
    查找图像和标签文件对
    
    Args:
        images_dir: 图像目录
        labels_dir: 标签目录
        
    Returns:
        图像和标签文件对的列表 [(image_path, label_path), ...]
    """
    pairs = []
    
    # 支持的图像扩展名
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.JPG', '.JPEG', '.PNG']
    
    # 获取所有图像文件
    image_files = []
    for ext in image_extensions:
        image_files.extend(images_dir.glob(f"*{ext}"))
        # 避免大小写重复
        if ext.lower() != ext:
            image_files.extend(images_dir.glob(f"*{ext.lower()}"))
    
    # 去重
    image_files = list(set(image_files))
    
    print(f"📸 找到 {len(image_files)} 个图像文件")
    
    # 为每个图像文件查找对应的标签文件
    for img_file in image_files:
        label_file = labels_dir / f"{img_file.stem}.txt"
        if label_file.exists():
            pairs.append((img_file, label_file))
        else:
            print(f"⚠️  图像 {img_file.name} 没有对应的标签文件，将跳过")
    
    print(f"📋 找到 {len(pairs)} 个图像-标签对")
    
    return pairs


def ensure_unique_selection(
    pairs: List[Tuple[Path, Path]],
    target_count: int,
    seen_names: set = None,
    result_list: List[Tuple[Path, Path]] = None
) -> Tuple[List[Tuple[Path, Path]], int]:
    """
    确保选择的文件对唯一且数量符合预期（递归补充选择）
    
    Args:
        pairs: 可用的文件对列表
        target_count: 目标选择数量
        seen_names: 已选择的文件名集合（用于递归调用）
        result_list: 已选择的文件对列表（用于递归调用）
        
    Returns:
        (选中的文件对列表, 实际选择数量)
    """
    if seen_names is None:
        seen_names = set()
    if result_list is None:
        result_list = []
    
    # 如果已经达到目标数量，直接返回
    if len(seen_names) >= target_count:
        return result_list, len(result_list)
    
    # 如果没有可用的文件对，返回当前结果
    if not pairs:
        return result_list, len(result_list)
    
    # 过滤掉已选择的文件
    available_pairs = [p for p in pairs if p[0].name.lower() not in seen_names]
    
    if not available_pairs:
        # 没有更多可用的文件对，返回当前结果
        return result_list, len(result_list)
    
    # 计算还需要选择的数量
    need_count = target_count - len(seen_names)
    
    if need_count <= 0:
        # 已经达到目标数量，返回当前结果
        return result_list, len(result_list)
    
    # 选择数量不能超过可用数量
    select_count = min(need_count, len(available_pairs))
    
    # 随机选择
    if select_count == len(available_pairs):
        selected = available_pairs.copy()
        random.shuffle(selected)
    else:
        selected = random.sample(available_pairs, select_count)
    
    # 去重并添加到结果中
    unique_selected = []
    for img_path, label_path in selected:
        img_name = img_path.name.lower()
        if img_name not in seen_names:
            seen_names.add(img_name)
            unique_selected.append((img_path, label_path))
        else:
            print(f"⚠️  检测到重复文件，已跳过: {img_path.name}")
    
    # 将新选择的文件添加到结果列表
    result_list.extend(unique_selected)
    
    # 如果去重后数量仍然不足，递归补充选择
    current_count = len(seen_names)
    if current_count < target_count:
        # 递归调用，从剩余文件中补充选择
        # 注意：seen_names 和 result_list 会被修改，所以直接传递引用
        return ensure_unique_selection(
            pairs, 
            target_count, 
            seen_names,
            result_list
        )
    
    # 达到目标数量，返回结果
    return result_list, len(result_list)


def move_files_pairs(
    pairs: List[Tuple[Path, Path]],
    output_images_dir: Path,
    output_labels_dir: Path,
    dry_run: bool = False
) -> Tuple[int, int]:
    """
    移动文件对到输出目录
    
    Args:
        pairs: 文件对列表
        output_images_dir: 输出图像目录
        output_labels_dir: 输出标签目录
        dry_run: 是否为试运行模式
        
    Returns:
        (成功移动数量, 失败数量)
    """
    success_count = 0
    failed_count = 0
    
    # 确保输出目录存在
    if not dry_run:
        output_images_dir.mkdir(parents=True, exist_ok=True)
        output_labels_dir.mkdir(parents=True, exist_ok=True)
    
    for img_path, label_path in pairs:
        try:
            # 移动图像文件
            dest_img = output_images_dir / img_path.name
            if dry_run:
                print(f"  [试运行] 将移动图像: {img_path.name} -> {dest_img}")
            else:
                # 如果目标文件已存在，跳过或添加序号
                if dest_img.exists():
                    print(f"  ⚠️  目标文件已存在，跳过: {img_path.name}")
                    failed_count += 1
                    continue
                shutil.move(str(img_path), str(dest_img))
                print(f"  ✅ 已移动图像: {img_path.name}")
            
            # 移动标签文件
            dest_label = output_labels_dir / label_path.name
            if dry_run:
                print(f"  [试运行] 将移动标签: {label_path.name} -> {dest_label}")
            else:
                # 如果目标文件已存在，跳过或添加序号
                if dest_label.exists():
                    print(f"  ⚠️  目标文件已存在，跳过: {label_path.name}")
                    # 如果图像已移动但标签失败，尝试回滚
                    if not dry_run and dest_img.exists():
                        shutil.move(str(dest_img), str(img_path))
                    failed_count += 1
                    continue
                shutil.move(str(label_path), str(dest_label))
                print(f"  ✅ 已移动标签: {label_path.name}")
            
            success_count += 1
            
        except Exception as e:
            print(f"  ❌ 移动文件失败 {img_path.name}/{label_path.name}: {e}")
            failed_count += 1
    
    return success_count, failed_count


def main():
    parser = argparse.ArgumentParser(
        description="随机移动指定比例数量的 images 和 labels 文件到输出目录",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 移动 30% 的文件到输出目录
  python random_move_files.py -i dataset/GoldenShovel/train -o output -r 0.3
  
  # 移动 20% 的文件（试运行模式）
  python random_move_files.py -i dataset/GoldenShovel/train -o output -r 0.2 --dry-run
  
  # 移动 50% 的文件，固定随机种子（可重复）
  python random_move_files.py -i dataset/GoldenShovel/train -o output -r 0.5 --seed 42
  
  # 移动指定数量（而不是比例）
  python random_move_files.py -i dataset/GoldenShovel/train -o output -n 100
        """
    )
    
    parser.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="输入目录路径（应包含 images 和 labels 子目录）"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        required=True,
        help="输出目录路径（将创建 images 和 labels 子目录）"
    )
    
    ratio_group = parser.add_mutually_exclusive_group(required=True)
    ratio_group.add_argument(
        "--ratio", "-r",
        type=float,
        help="移动文件的比率（0.0 - 1.0），例如 0.3 表示 30%%"
    )
    ratio_group.add_argument(
        "--number", "-n",
        type=int,
        help="移动文件的绝对数量（而不是比例）"
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="随机种子（用于可重复的结果）"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="试运行模式，只显示将要移动的文件，不实际移动"
    )
    
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="自动确认操作，不询问用户"
    )
    
    args = parser.parse_args()
    
    # 验证比例或数量参数
    if args.ratio is not None:
        if args.ratio < 0 or args.ratio > 1:
            print("❌ 错误: 比例必须在 0.0 到 1.0 之间")
            return
    if args.number is not None:
        if args.number < 0:
            print("❌ 错误: 数量必须大于 0")
            return
    
    # 设置随机种子
    if args.seed is not None:
        random.seed(args.seed)
        print(f"🎲 使用随机种子: {args.seed}")
    
    print("随机移动文件脚本")
    print("=" * 60)
    print(f"输入目录: {args.input}")
    print(f"输出目录: {args.output}")
    if args.ratio is not None:
        print(f"移动比例: {args.ratio * 100:.1f}%")
    else:
        print(f"移动数量: {args.number} 个文件对")
    print(f"模式: {'试运行' if args.dry_run else '实际移动'}")
    print("=" * 60)
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    # 检查输入目录
    if not input_dir.exists():
        print(f"❌ 输入目录不存在: {args.input}")
        return
    
    if not input_dir.is_dir():
        print(f"❌ 输入路径不是目录: {args.input}")
        return
    
    # 查找 images 和 labels 目录
    images_dir = input_dir / "images"
    labels_dir = input_dir / "labels"
    
    if not images_dir.exists():
        print(f"❌ 图像目录不存在: {images_dir}")
        return
    
    if not labels_dir.exists():
        print(f"❌ 标签目录不存在: {labels_dir}")
        return
    
    print(f"\n📁 图像目录: {images_dir}")
    print(f"📁 标签目录: {labels_dir}")
    
    # 1. 查找所有图像-标签对
    print(f"\n🔍 查找图像-标签对...")
    pairs = find_image_label_pairs(images_dir, labels_dir)
    
    if not pairs:
        print("❌ 没有找到有效的图像-标签对")
        return
    
    # 2. 随机选择文件对
    print(f"\n🎲 随机选择文件对...")
    
    if args.ratio is not None:
        select_count = max(1, int(len(pairs) * args.ratio))
    else:
        select_count = min(args.number, len(pairs))
    
    if select_count > len(pairs):
        print(f"⚠️  请求的数量 ({select_count}) 超过可用文件对数量 ({len(pairs)})，将移动所有文件")
        select_count = len(pairs)
    
    # 使用递归函数确保选择的文件对唯一且数量符合预期
    selected_pairs, actual_select_count = ensure_unique_selection(pairs, select_count)
    
    print(f"从 {len(pairs)} 个文件对中随机选择了 {actual_select_count} 个文件对（预期: {select_count}）")
    if actual_select_count != select_count:
        print(f"⚠️  实际选择数量 ({actual_select_count}) 与预期数量 ({select_count}) 不一致，可能是由于去重导致")
    print(f"\n选中的文件（前10个）:")
    for i, (img_path, label_path) in enumerate(selected_pairs[:10], 1):
        print(f"  {i:3d}. {img_path.name} / {label_path.name}")
    if len(selected_pairs) > 10:
        print(f"  ... 还有 {len(selected_pairs) - 10} 个文件")
    
    # 3. 确认操作
    if not args.dry_run and not args.yes:
        print(f"\n⚠️  即将移动 {actual_select_count} 个文件对到 {args.output}")
        print("是否继续? (y/n): ", end="")
        try:
            user_input = input().lower().strip()
            if user_input not in ['y', 'yes', '是', '']:
                print("取消操作")
                return
        except KeyboardInterrupt:
            print("\n取消操作")
            return
    
    # 4. 执行移动
    output_images_dir = output_dir / "images"
    output_labels_dir = output_dir / "labels"
    
    print(f"\n{'试运行' if args.dry_run else '移动'}文件...")
    print(f"输出图像目录: {output_images_dir}")
    print(f"输出标签目录: {output_labels_dir}")
    
    success_count, failed_count = move_files_pairs(
        selected_pairs, output_images_dir, output_labels_dir, args.dry_run
    )
    
    # 5. 输出结果
    print(f"\n📊 操作完成!")
    print(f"   预期选择: {select_count} 个文件对")
    print(f"   实际选择: {actual_select_count} 个文件对")
    print(f"   成功移动: {success_count} 个文件对")
    print(f"   失败: {failed_count} 个文件对")
    print(f"   剩余文件: {len(pairs) - actual_select_count} 个文件对")
    
    if args.dry_run:
        print(f"\n💡 移除 --dry-run 参数可以实际执行移动操作")
    else:
        print(f"\n✅ 文件已移动到: {output_dir}")


if __name__ == "__main__":
    main()

