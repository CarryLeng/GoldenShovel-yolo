#!/usr/bin/env python3
"""
图像和标签重排序重命名脚本
将输入目录下的images和labels随机排序并重命名到输出目录（复制文件，保留原文件）
"""

import os
import shutil
import argparse
from pathlib import Path
from typing import List, Tuple
import random

class ImageLabelRenamer:
    """图像和标签重排序重命名器"""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.images_dir = self.input_dir / 'images'
        self.labels_dir = self.input_dir / 'labels'
        
        # 创建输出目录
        self.output_images_dir = self.output_dir / 'images'
        self.output_labels_dir = self.output_dir / 'labels'
        self.output_images_dir.mkdir(parents=True, exist_ok=True)
        self.output_labels_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"📁 输入目录: {self.input_dir}")
        print(f"📁 输出目录: {self.output_dir}")
        print(f"📁 图像目录: {self.images_dir}")
        print(f"📁 标签目录: {self.labels_dir}")
    
    def find_image_label_pairs(self) -> List[Tuple[Path, Path]]:
        """
        查找图像和标签文件对
        
        Returns:
            图像和标签文件对的列表
        """
        pairs = []
        
        # 获取所有图像文件（去重）
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        image_files = []
        for ext in image_extensions:
            # 使用更精确的glob模式，避免重复匹配
            image_files.extend(self.images_dir.glob(f"*{ext}"))
            if ext != ext.upper():  # 避免大小写重复
                image_files.extend(self.images_dir.glob(f"*{ext.upper()}"))
        
        # 去重处理（基于文件路径）
        unique_files = []
        seen_paths = set()
        for img_file in image_files:
            if img_file not in seen_paths:
                unique_files.append(img_file)
                seen_paths.add(img_file)
        
        image_files = unique_files
        print(f"📸 找到 {len(image_files)} 个图像文件")
        
        # 为每个图像文件查找对应的标签文件
        for img_file in image_files:
            label_file = self.labels_dir / f"{img_file.stem}.txt"
            if label_file.exists():
                pairs.append((img_file, label_file))
            else:
                print(f"⚠️  图像 {img_file.name} 没有对应的标签文件")
        
        print(f"📋 找到 {len(pairs)} 个图像-标签对")
        
        # 最终检查：确保pairs列表中没有重复
        img_paths = [pair[0] for pair in pairs]
        if len(img_paths) != len(set(img_paths)):
            print("⚠️  警告：发现重复的图像文件！")
            duplicates = []
            seen = set()
            for img_path in img_paths:
                if img_path in seen:
                    duplicates.append(img_path)
                else:
                    seen.add(img_path)
            print(f"重复文件: {[p.name for p in duplicates]}")
            
            # 去重pairs列表
            unique_pairs = []
            seen_paths = set()
            for pair in pairs:
                if pair[0] not in seen_paths:
                    unique_pairs.append(pair)
                    seen_paths.add(pair[0])
            pairs = unique_pairs
            print(f"去重后文件对数: {len(pairs)}")
        
        return pairs
    
    def rename_pairs(self, pairs: List[Tuple[Path, Path]], 
                     start_index: int = 0, 
                     shuffle: bool = True,
                     prefix: str = "") -> None:
        """
        重命名图像和标签文件对
        
        Args:
            pairs: 图像和标签文件对列表
            start_index: 起始索引
            shuffle: 是否随机打乱顺序
            prefix: 文件名前缀
        """
        # 先随机排序文件列表
        if shuffle:
            print("🔀 随机打乱文件顺序")
            random.shuffle(pairs)
        else:
            print("📝 保持文件顺序")
        
        print(f"📊 开始重命名，起始索引: {start_index}")
        print(f"📝 文件名前缀: '{prefix}'")
        print("=" * 60)
        
        renamed_count = 0
        
        # 按排序后的顺序重命名
        for i, (img_file, label_file) in enumerate(pairs):
            # 生成新的文件名（按顺序编号）
            new_index = start_index + i
            new_img_name = f"{prefix}{new_index:04d}{img_file.suffix}"
            new_label_name = f"{prefix}{new_index:04d}.txt"
            
            # 新的文件路径（在输出目录中）
            new_img_path = self.output_images_dir / new_img_name
            new_label_path = self.output_labels_dir / new_label_name
            
            try:
                # 移动图像文件（不保留原文件）
                shutil.move(str(img_file), str(new_img_path))
                
                # 移动标签文件（不保留原文件）
                shutil.move(str(label_file), str(new_label_path))
                
                print(f"✅ [{i+1:3d}/{len(pairs)}] {img_file.name} → {new_img_name}")
                renamed_count += 1
                
            except Exception as e:
                print(f"❌ [{i+1:3d}/{len(pairs)}] 重命名失败 {img_file.name} → {new_img_name}: {e}")
        
        print("=" * 60)
        print(f"📊 复制重命名完成: {renamed_count}/{len(pairs)} 个文件对")
    
    def process(self, start_index: int = 0, shuffle: bool = True, prefix: str = ""):
        """
        处理图像和标签重命名
        
        Args:
            start_index: 起始索引
            shuffle: 是否随机打乱顺序
            prefix: 文件名前缀
        """
        print("🚀 开始处理图像和标签复制重命名")
        print("=" * 60)
        
        # 检查输入目录
        if not self.input_dir.exists():
            print(f"❌ 输入目录不存在: {self.input_dir}")
            return
        
        if not self.images_dir.exists():
            print(f"❌ 图像目录不存在: {self.images_dir}")
            return
        
        if not self.labels_dir.exists():
            print(f"❌ 标签目录不存在: {self.labels_dir}")
            return
        
        # 查找图像和标签文件对
        pairs = self.find_image_label_pairs()
        
        if not pairs:
            print("❌ 没有找到有效的图像-标签对")
            return
        
        # 重命名文件对
        self.rename_pairs(pairs, start_index, shuffle, prefix)
        
        print(f"\n💡 处理完成!")
        print(f"📁 输出目录: {self.output_dir}")
        print(f"📸 图像目录: {self.output_images_dir}")
        print(f"📋 标签目录: {self.output_labels_dir}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='图像和标签重排序重命名脚本')
    parser.add_argument('--input', '-i', required=True,
                       help='输入目录路径')
    parser.add_argument('--output', '-o', required=True,
                       help='输出目录路径')
    parser.add_argument('--start-index', '-s', type=int, default=0,
                       help='起始索引 (默认: 0)')
    parser.add_argument('--no-shuffle', action='store_true',
                       help='保持文件顺序 (默认: 随机打乱)')
    parser.add_argument('--prefix', '-p', default='',
                       help='文件名前缀 (默认: 无前缀)')
    
    args = parser.parse_args()
    
    print("🚀 图像和标签复制重命名脚本启动")
    print("=" * 60)
    print(f"📁 输入目录: {args.input}")
    print(f"📁 输出目录: {args.output}")
    print(f"🔢 起始索引: {args.start_index}")
    print(f"🔀 随机打乱: {'否' if args.no_shuffle else '是'}")
    print(f"📝 文件名前缀: '{args.prefix}'")
    print("=" * 60)
    
    # 创建重命名器并处理
    renamer = ImageLabelRenamer(args.input, args.output)
    renamer.process(args.start_index, not args.no_shuffle, args.prefix)
    
    print(f"\n💡 使用建议:")
    print(f"  1. 检查输出目录中的文件")
    print(f"  2. 验证图像和标签文件对应关系")
    print(f"  3. 原文件保留在输入目录，输出目录包含重命名后的文件")
    print(f"  4. 输出文件按随机排序后的顺序编号")

if __name__ == '__main__':
    main()
