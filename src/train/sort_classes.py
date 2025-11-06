#!/usr/bin/env python3
"""
对classes.txt文件进行字典排序
支持对类别文件进行字典排序，便于管理和维护
"""

import argparse
from pathlib import Path

def sort_classes_file(file_path: str) -> None:
    """
    对classes.txt文件按字典顺序排序
    
    Args:
        file_path: classes.txt文件路径
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"文件不存在: {file_path}")
        return
    
    # 读取文件内容
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 去除空行和空白字符
    classes = [line.strip() for line in lines if line.strip()]
    
    print(f"原始文件包含 {len(classes)} 个类别")
    
    # 按字典顺序排序（不区分大小写）
    sorted_classes = sorted(classes, key=str.lower)
    
    # 检查是否有变化
    if classes == sorted_classes:
        print("文件已经是排序状态")
        return
    
    # 备份原文件
    backup_path = file_path.with_suffix('.txt.backup')
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f"已备份原文件到: {backup_path}")
    
    # 写入排序后的内容
    with open(file_path, 'w', encoding='utf-8') as f:
        for class_name in sorted_classes:
            f.write(f"{class_name}\n")
    
    print(f"已按字典顺序排序，共 {len(sorted_classes)} 个类别")
    
    # 显示排序后的前10个类别
    print(f"\n排序后的前10个类别:")
    for i, class_name in enumerate(sorted_classes[:10], 1):
        print(f"   {i:2d}. {class_name}")
    
    if len(sorted_classes) > 10:
        print(f"   ... 还有 {len(sorted_classes) - 10} 个类别")
    
    # 显示排序后的最后10个类别
    print(f"\n排序后的最后10个类别:")
    for i, class_name in enumerate(sorted_classes[-10:], len(sorted_classes) - 9):
        print(f"   {i:2d}. {class_name}")

def main():
    parser = argparse.ArgumentParser(
        description="对classes.txt文件进行字典排序",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python sort_classes.py --file dataset/GoldenShovel/classes.txt
  python sort_classes.py -f dataset/GoldenShovel/classes.txt
  python sort_classes.py --file classes.txt
        """
    )
    
    parser.add_argument(
        "--file", "-f",
        type=str,
        default="dataset/GoldenShovel/classes.txt",
        help="classes.txt文件路径 (默认: dataset/GoldenShovel/classes.txt)"
    )
    
    args = parser.parse_args()
    
    sort_classes_file(args.file)

if __name__ == "__main__":
    main()
