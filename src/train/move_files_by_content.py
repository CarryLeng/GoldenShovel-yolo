#!/usr/bin/env python3
"""
根据 JSON 文件内容中的字符串匹配，移动 JSON 文件和同名的 JPG 文件到指定目录
扫描输入目录下的 JSON 文件，检查文件内容是否包含指定字符串（可以是多个），
如果包含则将该 JSON 文件和同名的 JPG 文件移动到目标目录
"""

import argparse
import json
import os
import shutil
from pathlib import Path
from typing import List, Set


def find_json_files(directory: str) -> List[Path]:
    """
    查找目录下所有 JSON 文件（递归搜索）
    
    Args:
        directory: 目录路径
        
    Returns:
        JSON 文件路径列表
    """
    dir_path = Path(directory)
    
    if not dir_path.exists():
        print(f"❌ 目录不存在: {directory}")
        return []
    
    if not dir_path.is_dir():
        print(f"❌ 路径不是目录: {directory}")
        return []
    
    json_files = list(dir_path.rglob("*.json"))
    return json_files


def check_file_contains_strings(file_path: Path, search_strings: List[str]) -> bool:
    """
    检查 JSON 文件内容是否包含指定的字符串（任意一个匹配即可）
    
    Args:
        file_path: JSON 文件路径
        search_strings: 要搜索的字符串列表
        
    Returns:
        如果文件内容包含任意一个字符串，返回 True；否则返回 False
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否包含任意一个字符串
        for search_str in search_strings:
            if search_str in content:
                return True
        
        return False
    except Exception as e:
        print(f"⚠️  读取文件失败 {file_path}: {e}")
        return False


def find_matching_jpg(json_path: Path, input_dir: Path) -> Path:
    """
    查找与 JSON 文件同名的 JPG 文件
    
    Args:
        json_path: JSON 文件路径
        input_dir: 输入目录（用于搜索同名 JPG 文件）
        
    Returns:
        JPG 文件路径，如果不存在则返回 None
    """
    stem = json_path.stem  # 文件名（不含扩展名）
    
    # 尝试查找同名的 jpg 或 jpeg 文件（不区分大小写）
    jpg_extensions = ['.jpg', '.jpeg', '.JPG', '.JPEG']
    
    # 先在 JSON 文件所在目录查找
    json_dir = json_path.parent
    for ext in jpg_extensions:
        jpg_path = json_dir / f"{stem}{ext}"
        if jpg_path.exists() and jpg_path.is_file():
            return jpg_path
    
    # 如果同一目录没找到，在整个输入目录中递归搜索
    for ext in jpg_extensions:
        jpg_paths = list(input_dir.rglob(f"{stem}{ext}"))
        if jpg_paths:
            return jpg_paths[0]
    
    return None


def move_files(json_path: Path, jpg_path: Path, output_dir: Path, dry_run: bool = False) -> tuple:
    """
    移动 JSON 文件和 JPG 文件到目标目录
    
    Args:
        json_path: JSON 文件路径
        jpg_path: JPG 文件路径（可能为 None）
        output_dir: 目标目录
        dry_run: 是否为试运行模式
        
    Returns:
        (成功移动数量, 失败数量)
    """
    success_count = 0
    failed_count = 0
    
    # 确保目标目录存在
    if not dry_run:
        output_dir.mkdir(parents=True, exist_ok=True)
    
    # 移动 JSON 文件
    try:
        if dry_run:
            print(f"[试运行] 将移动 JSON: {json_path} -> {output_dir / json_path.name}")
            success_count += 1
        else:
            dest_json = output_dir / json_path.name
            # 如果目标文件已存在，添加序号
            if dest_json.exists():
                base_name = json_path.stem
                counter = 1
                while dest_json.exists():
                    dest_json = output_dir / f"{base_name}_{counter}{json_path.suffix}"
                    counter += 1
            shutil.move(str(json_path), str(dest_json))
            print(f"✅ 已移动 JSON: {json_path.name}")
            success_count += 1
    except Exception as e:
        print(f"❌ 移动 JSON 文件失败 {json_path}: {e}")
        failed_count += 1
    
    # 移动 JPG 文件（如果存在）
    if jpg_path:
        try:
            if dry_run:
                print(f"[试运行] 将移动 JPG: {jpg_path} -> {output_dir / jpg_path.name}")
                success_count += 1
            else:
                dest_jpg = output_dir / jpg_path.name
                # 如果目标文件已存在，添加序号
                if dest_jpg.exists():
                    base_name = jpg_path.stem
                    counter = 1
                    while dest_jpg.exists():
                        dest_jpg = output_dir / f"{base_name}_{counter}{jpg_path.suffix}"
                        counter += 1
                shutil.move(str(jpg_path), str(dest_jpg))
                print(f"✅ 已移动 JPG: {jpg_path.name}")
                success_count += 1
        except Exception as e:
            print(f"❌ 移动 JPG 文件失败 {jpg_path}: {e}")
            failed_count += 1
    
    return success_count, failed_count


def main():
    parser = argparse.ArgumentParser(
        description="根据 JSON 文件内容中的字符串匹配，移动 JSON 文件和同名的 JPG 文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 移动包含 "person" 的 JSON 文件和同名 JPG 文件
  python move_files_by_content.py -i dataset/GoldenShovel/origin -o output -s "person"
  
  # 移动包含多个字符串的文件（只要包含任意一个即可）
  python move_files_by_content.py -i dataset/GoldenShovel/origin -o output -s "person" "car" "dog"
  
  # 试运行模式，查看将要移动的文件
  python move_files_by_content.py -i dataset/GoldenShovel/origin -o output -s "person" --dry-run
        """
    )
    
    parser.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="输入目录路径（扫描此目录下的 JSON 文件）"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        required=True,
        help="输出目录路径（移动匹配的文件到此目录）"
    )
    
    parser.add_argument(
        "--strings", "-s",
        type=str,
        nargs="+",
        required=True,
        help="要搜索的字符串列表（只要 JSON 文件内容包含任意一个字符串即匹配）"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="试运行模式，只显示将要移动的文件，不实际移动"
    )
    
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="自动确认移动，不询问用户"
    )
    
    args = parser.parse_args()
    
    print("文件移动脚本 - 根据 JSON 内容匹配")
    print("=" * 60)
    print(f"输入目录: {args.input}")
    print(f"输出目录: {args.output}")
    print(f"搜索字符串: {', '.join(args.strings)}")
    print(f"模式: {'试运行' if args.dry_run else '实际移动'}")
    print("=" * 60)
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    # 1. 查找所有 JSON 文件
    print(f"\n📁 扫描输入目录查找 JSON 文件...")
    json_files = find_json_files(args.input)
    
    if not json_files:
        print("❌ 输入目录中没有找到 JSON 文件")
        return
    
    print(f"找到 {len(json_files)} 个 JSON 文件")
    
    # 2. 检查每个 JSON 文件是否包含指定字符串
    print(f"\n🔍 检查 JSON 文件内容...")
    matching_files = []
    for json_path in json_files:
        if check_file_contains_strings(json_path, args.strings):
            jpg_path = find_matching_jpg(json_path, input_dir)
            matching_files.append((json_path, jpg_path))
            status = f"JSON: {json_path.name}"
            if jpg_path:
                status += f", JPG: {jpg_path.name}"
            else:
                status += " (未找到同名 JPG)"
            print(f"  ✅ 匹配: {status}")
    
    if not matching_files:
        print("没有找到包含指定字符串的 JSON 文件")
        return
    
    print(f"\n找到 {len(matching_files)} 个匹配的文件对")
    
    # 3. 确认移动
    if not args.dry_run and not args.yes:
        print(f"\n⚠️  即将移动 {len(matching_files)} 个文件对到 {args.output}")
        print("是否继续? (y/n): ", end="")
        try:
            user_input = input().lower().strip()
            if user_input not in ['y', 'yes', '是', '']:
                print("取消移动操作")
                return
        except KeyboardInterrupt:
            print("\n取消移动操作")
            return
    
    # 4. 执行移动
    print(f"\n{'试运行' if args.dry_run else '移动'}文件...")
    total_success = 0
    total_failed = 0
    
    for json_path, jpg_path in matching_files:
        success, failed = move_files(json_path, jpg_path, output_dir, args.dry_run)
        total_success += success
        total_failed += failed
    
    # 5. 输出结果
    print(f"\n📊 操作完成!")
    print(f"   {'试运行' if args.dry_run else '成功移动'}: {total_success} 个文件")
    print(f"   失败: {total_failed} 个文件")
    
    if args.dry_run:
        print(f"\n💡 移除 --dry-run 参数可以实际执行移动操作")
    else:
        print(f"\n✅ 文件已移动到: {output_dir}")


if __name__ == "__main__":
    main()

