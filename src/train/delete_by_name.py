#!/usr/bin/env python3
"""
根据文件名删除指定目录下的同名文件
扫描源目录，根据文件名（不检查后缀名）删除目标目录中的同名文件
"""

import argparse
import os
from pathlib import Path
from typing import Set, List

def get_file_stems(directory: str) -> Set[str]:
    """
    获取目录下所有文件的文件名（不含扩展名）
    
    Args:
        directory: 目录路径
        
    Returns:
        文件名集合（不含扩展名）
    """
    dir_path = Path(directory)
    
    if not dir_path.exists():
        print(f"目录不存在: {directory}")
        return set()
    
    if not dir_path.is_dir():
        print(f"路径不是目录: {directory}")
        return set()
    
    # 获取所有文件的文件名（不含扩展名）
    file_stems = set()
    for file_path in dir_path.iterdir():
        if file_path.is_file():
            file_stems.add(file_path.stem)
    
    return file_stems

def find_matching_files(target_dir: str, file_stems: Set[str]) -> List[Path]:
    """
    在目标目录中查找匹配的文件
    
    Args:
        target_dir: 目标目录路径
        file_stems: 要匹配的文件名集合（不含扩展名）
        
    Returns:
        匹配的文件路径列表
    """
    target_path = Path(target_dir)
    
    if not target_path.exists():
        print(f"目标目录不存在: {target_dir}")
        return []
    
    if not target_path.is_dir():
        print(f"目标路径不是目录: {target_dir}")
        return []
    
    matching_files = []
    
    # 遍历目标目录中的所有文件
    for file_path in target_path.iterdir():
        if file_path.is_file():
            # 检查文件名（不含扩展名）是否在要删除的集合中
            if file_path.stem in file_stems:
                matching_files.append(file_path)
    
    return matching_files

def delete_files(file_paths: List[Path], dry_run: bool = False) -> tuple:
    """
    删除文件列表中的文件
    
    Args:
        file_paths: 要删除的文件路径列表
        dry_run: 是否为试运行模式（不实际删除）
        
    Returns:
        (成功删除数量, 失败数量)
    """
    success_count = 0
    failed_count = 0
    
    for file_path in file_paths:
        try:
            if dry_run:
                print(f"[试运行] 将删除: {file_path}")
                success_count += 1
            else:
                file_path.unlink()
                print(f"✅ 已删除: {file_path}")
                success_count += 1
        except Exception as e:
            print(f"❌ 删除失败 {file_path}: {e}")
            failed_count += 1
    
    return success_count, failed_count

def main():
    parser = argparse.ArgumentParser(description="根据文件名删除指定目录下的同名文件")
    
    parser.add_argument(
        "--source", "-s",
        type=str,
        required=True,
        help="源目录路径（扫描此目录下的文件名）"
    )
    
    parser.add_argument(
        "--target", "-t",
        type=str,
        required=True,
        help="目标目录路径（删除此目录下的同名文件）"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="试运行模式，只显示将要删除的文件，不实际删除"
    )
    
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="自动确认删除，不询问用户"
    )
    
    args = parser.parse_args()
    
    print("文件删除脚本")
    print("=" * 60)
    print(f"源目录: {args.source}")
    print(f"目标目录: {args.target}")
    print(f"模式: {'试运行' if args.dry_run else '实际删除'}")
    print("=" * 60)
    
    # 1. 扫描源目录获取文件名
    print("📁 扫描源目录...")
    source_stems = get_file_stems(args.source)
    
    if not source_stems:
        print("源目录中没有找到文件")
        return
    
    print(f"找到 {len(source_stems)} 个文件名:")
    for i, stem in enumerate(sorted(source_stems), 1):
        print(f"  {i:3d}. {stem}")
    
    # 2. 在目标目录中查找匹配的文件
    print(f"\n🔍 在目标目录中查找匹配文件...")
    matching_files = find_matching_files(args.target, source_stems)
    
    if not matching_files:
        print("目标目录中没有找到匹配的文件")
        return
    
    print(f"找到 {len(matching_files)} 个匹配文件:")
    for i, file_path in enumerate(matching_files, 1):
        print(f"  {i:3d}. {file_path}")
    
    # 3. 确认删除
    if not args.dry_run and not args.yes:
        print(f"\n⚠️  即将删除 {len(matching_files)} 个文件")
        print("是否继续? (y/n): ", end="")
        try:
            user_input = input().lower().strip()
            if user_input not in ['y', 'yes', '是', '']:
                print("取消删除操作")
                return
        except KeyboardInterrupt:
            print("\n取消删除操作")
            return
    
    # 4. 执行删除
    print(f"\n{'试运行' if args.dry_run else '删除'}文件...")
    success_count, failed_count = delete_files(matching_files, args.dry_run)
    
    # 5. 输出结果
    print(f"\n📊 操作完成!")
    print(f"   {'试运行' if args.dry_run else '成功删除'}: {success_count} 个文件")
    print(f"   失败: {failed_count} 个文件")
    
    if args.dry_run:
        print(f"\n💡 使用 --yes 参数可以实际执行删除操作")

if __name__ == "__main__":
    main()
