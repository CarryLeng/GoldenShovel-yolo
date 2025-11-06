#!/usr/bin/env python3
"""
清理数据集中的图像和标签文件
批量删除指定目录下的 images 和 labels 目录中的文件
"""

import argparse
import glob
from pathlib import Path
from typing import List


def delete_files_in_dir(directory: Path, pattern: str, dry_run: bool = False) -> int:
    """
    删除目录中匹配模式的所有文件
    
    Args:
        directory: 目录路径
        pattern: 文件模式（如 "*.jpg", "*.txt"）
        dry_run: 是否为试运行模式
        
    Returns:
        删除的文件数量
    """
    if not directory.exists():
        print(f"⚠️  目录不存在，跳过: {directory}")
        return 0
    
    if not directory.is_dir():
        print(f"⚠️  路径不是目录，跳过: {directory}")
        return 0
    
    # 查找匹配的文件
    files = list(directory.glob(pattern))
    
    if not files:
        print(f"  📂 {directory}: 没有找到匹配 {pattern} 的文件")
        return 0
    
    deleted_count = 0
    for file_path in files:
        try:
            if dry_run:
                print(f"  [试运行] 将删除: {file_path.name}")
            else:
                file_path.unlink()
                deleted_count += 1
        except Exception as e:
            print(f"  ❌ 删除失败 {file_path.name}: {e}")
    
    if not dry_run:
        print(f"  ✅ {directory}: 删除了 {deleted_count} 个文件")
    
    return deleted_count


def clean_datasets(base_dir: str, datasets: List[str], dry_run: bool = False) -> None:
    """
    清理指定数据集目录中的文件
    
    Args:
        base_dir: 基础目录路径
        datasets: 数据集名称列表（如 ["train", "val", "yolo"]）
        dry_run: 是否为试运行模式
    """
    base_path = Path(base_dir)
    
    if not base_path.exists():
        print(f"❌ 基础目录不存在: {base_dir}")
        return
    
    print(f"📁 基础目录: {base_path}")
    print(f"📋 数据集列表: {', '.join(datasets)}")
    print(f"模式: {'试运行' if dry_run else '实际删除'}")
    print("=" * 60)
    
    total_deleted = 0
    
    for dataset_name in datasets:
        dataset_path = base_path / dataset_name
        print(f"\n处理数据集: {dataset_name}")
        print("-" * 60)
        
        # 删除 images 目录中的 jpg 文件
        images_dir = dataset_path / "images"
        count = delete_files_in_dir(images_dir, "*.jpg", dry_run)
        total_deleted += count
        
        # 删除 labels 目录中的 txt 文件
        labels_dir = dataset_path / "labels"
        count = delete_files_in_dir(labels_dir, "*.txt", dry_run)
        total_deleted += count
        
        # 删除 labels.cache 文件（如果存在）
        labelcache_file = dataset_path / "labels.cache"
        if labelcache_file.exists():
            try:
                if dry_run:
                    print(f"  [试运行] 将删除: {labelcache_file.name}")
                else:
                    labelcache_file.unlink()
                    print(f"  ✅ 已删除: {labelcache_file.name}")
                total_deleted += 1
            except Exception as e:
                print(f"  ❌ 删除失败 {labelcache_file.name}: {e}")
    
    print(f"\n📊 操作完成!")
    if dry_run:
        print(f"   试运行: 将删除 {total_deleted} 个文件")
        print(f"\n💡 移除 --dry-run 参数可以实际执行删除操作")
    else:
        print(f"   成功删除: {total_deleted} 个文件")


def main():
    parser = argparse.ArgumentParser(
        description="清理数据集中的图像和标签文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 清理指定数据集目录
  python clean_dataset_files.py -d dataset/GoldenShovel -s train val yolo
  
  # 清理单个目录的 images 和 labels
  python clean_dataset_files.py -d dataset/GoldenShovel/train
  
  # 试运行模式
  python clean_dataset_files.py -d dataset/GoldenShovel -s train val yolo --dry-run
  
  # 自动确认（不询问）
  python clean_dataset_files.py -d dataset/GoldenShovel -s train val yolo --yes
        """
    )
    
    parser.add_argument(
        "--dir", "-d",
        type=str,
        required=True,
        help="数据集目录路径（可以是基础目录或具体的数据集目录）"
    )
    
    parser.add_argument(
        "--subdirs", "-s",
        type=str,
        nargs="+",
        default=None,
        help="子数据集目录列表（如 train val yolo），如果不指定则只清理指定目录本身"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="试运行模式，只显示将要删除的文件，不实际删除"
    )
    
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="自动确认操作，不询问用户"
    )
    
    args = parser.parse_args()
    
    if args.subdirs:
        # 清理多个子数据集
        clean_datasets(args.dir, args.subdirs, args.dry_run)
    else:
        # 清理单个目录
        dir_path = Path(args.dir)
        
        if not dir_path.exists():
            print(f"❌ 目录不存在: {args.dir}")
            return
        
        print(f"📁 目录: {dir_path}")
        print(f"模式: {'试运行' if args.dry_run else '实际删除'}")
        print("=" * 60)
        
        # 确认操作
        if not args.dry_run and not args.yes:
            print(f"\n⚠️  即将删除 {dir_path} 目录下 images/*.jpg 和 labels/*.txt 文件")
            print("是否继续? (y/n): ", end="")
            try:
                user_input = input().lower().strip()
                if user_input not in ['y', 'yes', '是', '']:
                    print("取消操作")
                    return
            except KeyboardInterrupt:
                print("\n取消操作")
                return
        
        total_deleted = 0
        
        # 删除 images 目录中的 jpg 文件
        images_dir = dir_path / "images"
        count = delete_files_in_dir(images_dir, "*.jpg", args.dry_run)
        total_deleted += count
        
        # 删除 labels 目录中的 txt 文件
        labels_dir = dir_path / "labels"
        count = delete_files_in_dir(labels_dir, "*.txt", args.dry_run)
        total_deleted += count
        
        # 删除 labels.cache 文件（如果存在）
        labelcache_file = dir_path / "labels.cache"
        if labelcache_file.exists():
            try:
                if args.dry_run:
                    print(f"  [试运行] 将删除: {labelcache_file.name}")
                else:
                    labelcache_file.unlink()
                    print(f"  ✅ 已删除: {labelcache_file.name}")
                total_deleted += 1
            except Exception as e:
                print(f"  ❌ 删除失败 {labelcache_file.name}: {e}")
        else:
            if args.dry_run:
                print(f"  [试运行] labels.cache 文件不存在")
            else:
                print(f"  📂 labels.cache 文件不存在，跳过")
        
        print(f"\n📊 操作完成!")
        if args.dry_run:
            print(f"   试运行: 将删除 {total_deleted} 个文件")
            print(f"\n💡 移除 --dry-run 参数可以实际执行删除操作")
        else:
            print(f"   成功删除: {total_deleted} 个文件")


if __name__ == "__main__":
    main()

