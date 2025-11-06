#!/usr/bin/env python3
"""
批量替换指定目录下 JSON 文件中的指定字符串
扫描目录下的所有 JSON 文件，将文件内容中的指定字符串替换为另一个字符串
支持多个字符串的替换
"""

import argparse
import json
from pathlib import Path
from typing import List, Optional, Tuple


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


def replace_string_in_file(
    file_path: Path,
    old_strings: List[str],
    new_strings: List[str],
    dry_run: bool = False,
    validate_json: bool = True
) -> Tuple[bool, Optional[str], int]:
    """
    替换 JSON 文件中的字符串
    
    Args:
        file_path: JSON 文件路径
        old_strings: 要替换的旧字符串列表
        new_strings: 替换后的新字符串列表
        dry_run: 是否为试运行模式
        validate_json: 是否验证替换后仍然是有效的 JSON
        
    Returns:
        (是否成功, 错误信息, 替换次数)
    """
    try:
        # 读取文件内容
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        replacement_count = 0
        
        # 执行字符串替换
        for old_str, new_str in zip(old_strings, new_strings):
            if old_str in content:
                count = content.count(old_str)
                content = content.replace(old_str, new_str)
                replacement_count += count
                if dry_run:
                    print(f"  [试运行] '{old_str}' -> '{new_str}' ({count} 次)")
                else:
                    print(f"  ✅ '{old_str}' -> '{new_str}' ({count} 次)")
        
        # 如果没有替换任何内容，跳过
        if replacement_count == 0:
            return True, "值相同", 0
        
        # 验证替换后是否是有效的 JSON
        if validate_json:
            try:
                json.loads(content)
            except json.JSONDecodeError as e:
                return False, f"替换后 JSON 格式无效: {e}", 0
        
        # 如果不是试运行模式，保存文件
        if not dry_run:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        return True, None, replacement_count
        
    except Exception as e:
        return False, f"处理文件时出错: {e}", 0


def main():
    parser = argparse.ArgumentParser(
        description="批量替换指定目录下 JSON 文件中的指定字符串",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 替换单个字符串
  python replace_json_field.py -i dataset/GoldenShovel/origin -o "old_string" -n "new_string"
  
  # 替换多个字符串（旧字符串和新字符串要一一对应）
  python replace_json_field.py -i dataset/GoldenShovel/origin -o "old1" "old2" -n "new1" "new2"
  
  # 试运行模式
  python replace_json_field.py -i dataset/GoldenShovel/origin -o "old_string" -n "new_string" --dry-run
  
  # 不验证 JSON 格式（替换后可能不是有效 JSON）
  python replace_json_field.py -i dataset/GoldenShovel/origin -o "old_string" -n "new_string" --no-validate
        """
    )
    
    parser.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="输入目录路径（扫描此目录下的 JSON 文件，递归搜索）"
    )
    
    parser.add_argument(
        "--old", "-o",
        type=str,
        nargs="+",
        required=True,
        help="要替换的旧字符串列表（可以是多个）"
    )
    
    parser.add_argument(
        "--new", "-n",
        type=str,
        nargs="+",
        required=True,
        help="替换后的新字符串列表（必须与旧字符串数量相同）"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="试运行模式，只显示将要进行的替换，不实际修改文件"
    )
    
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="不验证替换后是否是有效的 JSON 格式"
    )
    
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="自动确认操作，不询问用户"
    )
    
    args = parser.parse_args()
    
    # 验证旧字符串和新字符串数量是否匹配
    if len(args.old) != len(args.new):
        print("❌ 错误: 旧字符串和新字符串的数量必须相同")
        print(f"   旧字符串数量: {len(args.old)}")
        print(f"   新字符串数量: {len(args.new)}")
        return
    
    print("JSON 字符串替换脚本")
    print("=" * 60)
    print(f"输入目录: {args.input}")
    print(f"替换规则:")
    for old_str, new_str in zip(args.old, args.new):
        print(f"  '{old_str}' -> '{new_str}'")
    print(f"模式: {'试运行' if args.dry_run else '实际替换'}")
    print(f"JSON 验证: {'关闭' if args.no_validate else '开启'}")
    print("=" * 60)
    
    # 1. 查找所有 JSON 文件
    print(f"\n📁 扫描输入目录查找 JSON 文件...")
    json_files = find_json_files(args.input)
    
    if not json_files:
        print("❌ 输入目录中没有找到 JSON 文件")
        return
    
    print(f"找到 {len(json_files)} 个 JSON 文件")
    
    # 2. 检查每个文件是否包含要替换的字符串
    print(f"\n🔍 检查 JSON 文件是否包含要替换的字符串...")
    matching_files = []
    
    for json_path in json_files:
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否包含任意一个旧字符串
            found = False
            for old_str in args.old:
                if old_str in content:
                    found = True
                    break
            
            if found:
                matching_files.append(json_path)
                print(f"✅ 匹配: {json_path.relative_to(Path(args.input))}")
        except Exception as e:
            print(f"⚠️  读取文件失败 {json_path}: {e}")
    
    if not matching_files:
        print(f"\n❌ 没有找到包含指定字符串的 JSON 文件")
        return
    
    print(f"\n找到 {len(matching_files)} 个需要处理的文件")
    
    # 3. 确认操作
    if not args.dry_run and not args.yes:
        print(f"\n⚠️  即将修改 {len(matching_files)} 个 JSON 文件")
        print("是否继续? (y/n): ", end="")
        try:
            user_input = input().lower().strip()
            if user_input not in ['y', 'yes', '是', '']:
                print("取消操作")
                return
        except KeyboardInterrupt:
            print("\n取消操作")
            return
    
    # 4. 执行替换
    print(f"\n{'试运行' if args.dry_run else '替换'}字符串...")
    success_count = 0
    failed_count = 0
    skipped_count = 0
    total_replacements = 0
    
    for json_path in matching_files:
        print(f"\n处理: {json_path.relative_to(Path(args.input))}")
        success, error, count = replace_string_in_file(
            json_path, args.old, args.new, 
            dry_run=args.dry_run, 
            validate_json=not args.no_validate
        )
        if success:
            if error == "值相同":
                skipped_count += 1
                print(f"  ⏭️  跳过（内容未改变）")
            else:
                success_count += 1
                total_replacements += count
        else:
            failed_count += 1
            print(f"  ❌ 失败: {error}")
    
    # 5. 输出结果
    print(f"\n📊 操作完成!")
    print(f"   成功处理: {success_count} 个文件")
    if skipped_count > 0:
        print(f"   跳过: {skipped_count} 个文件（内容未改变）")
    print(f"   失败: {failed_count} 个文件")
    if total_replacements > 0:
        print(f"   总替换次数: {total_replacements}")
    
    if args.dry_run:
        print(f"\n💡 移除 --dry-run 参数可以实际执行替换操作")


if __name__ == "__main__":
    main()

