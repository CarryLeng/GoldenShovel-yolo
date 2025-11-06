#!/usr/bin/env python3
"""
清理指定目录下指定后缀的文件
根据传入的参数清理指定目录下指定后缀的文件
"""

import argparse
import os
from pathlib import Path
from typing import List, Set

def get_files_by_extension(directory: str, extensions: Set[str]) -> List[Path]:
    """
    获取目录下指定后缀的文件
    
    Args:
        directory: 目录路径
        extensions: 文件后缀集合（不包含点号）
        
    Returns:
        匹配的文件路径列表
    """
    dir_path = Path(directory)
    
    if not dir_path.exists():
        print(f"目录不存在: {directory}")
        return []
    
    if not dir_path.is_dir():
        print(f"路径不是目录: {directory}")
        return []
    
    matching_files = []
    
    # 遍历目录中的所有文件
    for file_path in dir_path.iterdir():
        if file_path.is_file():
            # 获取文件扩展名（不包含点号）
            file_ext = file_path.suffix.lower().lstrip('.')
            
            # 检查是否匹配指定的后缀
            if file_ext in extensions:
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

def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        格式化后的文件大小字符串
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"

def calculate_total_size(file_paths: List[Path]) -> int:
    """
    计算文件列表的总大小
    
    Args:
        file_paths: 文件路径列表
        
    Returns:
        总大小（字节）
    """
    total_size = 0
    for file_path in file_paths:
        try:
            total_size += file_path.stat().st_size
        except Exception:
            pass
    return total_size

def main():
    parser = argparse.ArgumentParser(description="清理指定目录下指定后缀的文件")
    
    parser.add_argument(
        "--directory", "-d",
        type=str,
        required=True,
        help="要清理的目录路径"
    )
    
    parser.add_argument(
        "--extensions", "-e",
        type=str,
        nargs="+",
        required=True,
        help="要删除的文件后缀（不包含点号），如: jpg png txt json"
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
    
    parser.add_argument(
        "--recursive", "-r",
        action="store_true",
        help="递归清理子目录"
    )
    
    args = parser.parse_args()
    
    # 处理文件后缀（转换为小写，去除点号）
    extensions = set()
    for ext in args.extensions:
        ext = ext.lower().lstrip('.')
        extensions.add(ext)
    
    print("文件清理脚本")
    print("=" * 60)
    print(f"目录: {args.directory}")
    print(f"后缀: {', '.join(sorted(extensions))}")
    print(f"递归: {'是' if args.recursive else '否'}")
    print(f"模式: {'试运行' if args.dry_run else '实际删除'}")
    print("=" * 60)
    
    # 获取匹配的文件
    print("🔍 扫描文件...")
    matching_files = []
    
    if args.recursive:
        # 递归扫描
        dir_path = Path(args.directory)
        if dir_path.exists():
            for file_path in dir_path.rglob("*"):
                if file_path.is_file():
                    file_ext = file_path.suffix.lower().lstrip('.')
                    if file_ext in extensions:
                        matching_files.append(file_path)
    else:
        # 只扫描当前目录
        matching_files = get_files_by_extension(args.directory, extensions)
    
    if not matching_files:
        print("没有找到匹配的文件")
        return
    
    # 按后缀分组显示
    files_by_ext = {}
    for file_path in matching_files:
        ext = file_path.suffix.lower().lstrip('.')
        if ext not in files_by_ext:
            files_by_ext[ext] = []
        files_by_ext[ext].append(file_path)
    
    print(f"\n📄 找到 {len(matching_files)} 个匹配文件:")
    total_size = 0
    
    for ext in sorted(files_by_ext.keys()):
        files = files_by_ext[ext]
        ext_size = calculate_total_size(files)
        total_size += ext_size
        
        print(f"\n  .{ext} 文件: {len(files)} 个 ({format_file_size(ext_size)})")
        
        # 显示前5个文件作为示例
        for i, file_path in enumerate(files[:5], 1):
            try:
                file_size = file_path.stat().st_size
                print(f"    {i:2d}. {file_path.name} ({format_file_size(file_size)})")
            except Exception:
                print(f"    {i:2d}. {file_path.name}")
        
        if len(files) > 5:
            print(f"    ... 还有 {len(files) - 5} 个文件")
    
    print(f"\n📊 总计: {len(matching_files)} 个文件，总大小: {format_file_size(total_size)}")
    
    # 确认删除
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
    
    # 执行删除
    print(f"\n{'试运行' if args.dry_run else '删除'}文件...")
    success_count, failed_count = delete_files(matching_files, args.dry_run)
    
    # 输出结果
    print(f"\n📊 操作完成!")
    print(f"   {'试运行' if args.dry_run else '成功删除'}: {success_count} 个文件")
    print(f"   失败: {failed_count} 个文件")
    
    if args.dry_run:
        print(f"\n💡 使用 --yes 参数可以实际执行删除操作")

if __name__ == "__main__":
    main()
