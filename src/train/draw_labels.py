#!/usr/bin/env python3
"""
标签框绘制脚本
读取train目录下的images和labels，在图片上绘制标签框
"""

import os
import cv2
import numpy as np
import argparse
from pathlib import Path
import random
from typing import List, Tuple, Optional

class LabelDrawer:
    """标签框绘制器类"""
    
    def __init__(self, images_dir: str, labels_dir: str, output_dir: str = None):
        self.images_dir = Path(images_dir)
        self.labels_dir = Path(labels_dir)
        self.output_dir = Path(output_dir) if output_dir else Path("labeled_images")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 定义颜色列表
        self.colors = [
            (255, 0, 0),      # 红色
            (0, 255, 0),      # 绿色
            (0, 0, 255),      # 蓝色
            (255, 255, 0),    # 黄色
            (255, 0, 255),    # 紫色
            (0, 255, 255),    # 青色
            (255, 128, 0),    # 橙色
            (128, 0, 255),    # 紫罗兰
            (0, 128, 255),    # 天蓝色
            (255, 0, 128),    # 粉红色
        ]
        
        # 类别名称（可以根据实际数据集调整）
        self.class_names = [
            "Class_0", "Class_1", "Class_2", "Class_3", "Class_4",
            "Class_5", "Class_6", "Class_7", "Class_8", "Class_9"
        ]
    
    def read_yolo_label(self, label_file: Path) -> List[Tuple[int, float, float, float, float]]:
        """
        读取YOLO格式标签文件
        
        Args:
            label_file: 标签文件路径
        
        Returns:
            标签列表，每个标签包含 (class_id, x_center, y_center, width, height)
        """
        labels = []
        if not label_file.exists():
            return labels
        
        try:
            with open(label_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        parts = line.split()
                        if len(parts) >= 5:
                            class_id = int(parts[0])
                            x_center = float(parts[1])
                            y_center = float(parts[2])
                            width = float(parts[3])
                            height = float(parts[4])
                            labels.append((class_id, x_center, y_center, width, height))
        except Exception as e:
            print(f"❌ 读取标签文件失败 {label_file}: {e}")
        
        return labels
    
    def resize_image_and_labels(self, image: np.ndarray, labels: List[Tuple[int, float, float, float, float]], 
                               target_size: tuple = (640, 640)):
        """
        缩放图像并调整标签坐标
        
        Args:
            image: 输入图像
            labels: 标签列表
            target_size: 目标尺寸 (width, height)
        
        Returns:
            (resized_image, adjusted_labels, scale_factors)
        """
        h, w = image.shape[:2]
        target_w, target_h = target_size
        
        # 计算缩放比例
        scale_x = target_w / w
        scale_y = target_h / h
        
        # 缩放图像
        resized_image = cv2.resize(image, (target_w, target_h))
        
        # YOLO格式使用相对坐标，不需要调整标签坐标
        # 但我们需要记录缩放信息用于显示
        adjusted_labels = labels.copy()
        
        return resized_image, adjusted_labels, (scale_x, scale_y)
    
    def draw_bounding_boxes(self, image: np.ndarray, labels: List[Tuple[int, float, float, float, float]], 
                          box_thickness: int = 2) -> np.ndarray:
        """
        在图像上绘制边界框
        
        Args:
            image: 输入图像
            labels: 标签列表
            box_thickness: 边界框线条粗细
        
        Returns:
            绘制了边界框的图像
        """
        img_with_boxes = image.copy()
        h, w = img_with_boxes.shape[:2]
        
        for class_id, x_center, y_center, width, height in labels:
            # 转换为绝对坐标
            x_center_abs = int(x_center * w)
            y_center_abs = int(y_center * h)
            width_abs = int(width * w)
            height_abs = int(height * h)
            
            # 计算边界框坐标
            x1 = int(x_center_abs - width_abs / 2)
            y1 = int(y_center_abs - height_abs / 2)
            x2 = int(x_center_abs + width_abs / 2)
            y2 = int(y_center_abs + height_abs / 2)
            
            # 确保坐标在图像范围内
            x1 = max(0, min(x1, w-1))
            y1 = max(0, min(y1, h-1))
            x2 = max(0, min(x2, w-1))
            y2 = max(0, min(y2, h-1))
            
            # 选择颜色
            color = self.colors[class_id % len(self.colors)]
            
            # 绘制边界框
            cv2.rectangle(img_with_boxes, (x1, y1), (x2, y2), color, box_thickness)
        
        return img_with_boxes
    
    def process_images(self, limit: int = None, box_thickness: int = 2, save_images: bool = True, resize: bool = False):
        """
        批量处理图像
        
        Args:
            limit: 限制处理的图像数量
            box_thickness: 边界框线条粗细
            save_images: 是否保存处理后的图像
            resize: 是否缩放图像到640x640
        """
        print(f"🔍 开始处理图像...")
        print(f"📁 图像目录: {self.images_dir}")
        print(f"📁 标签目录: {self.labels_dir}")
        print(f"📁 输出目录: {self.output_dir}")
        print(f"🏷️  显示模式: 仅绘制边界框")
        print(f"📏 线条粗细: {box_thickness}")
        print(f"💾 保存图像: {'是' if save_images else '否'}")
        print(f"🔧 图像缩放: {'开启 (640x640)' if resize else '关闭'}")
        print("=" * 60)
        
        # 获取所有图像文件
        image_files = list(self.images_dir.glob("*.jpg")) + list(self.images_dir.glob("*.png"))
        print(f"📸 找到 {len(image_files)} 张图像")
        
        # 应用数量限制
        if limit is not None and limit > 0:
            if len(image_files) > limit:
                print(f"⚠️  图像数量 ({len(image_files)}) 超过限制 ({limit})")
                print(f"📝 将随机选择 {limit} 张图像进行处理")
                random.shuffle(image_files)
                image_files = image_files[:limit]
            else:
                print(f"📝 图像数量 ({len(image_files)}) 未超过限制 ({limit})")
        
        print(f"📸 实际处理 {len(image_files)} 张图像")
        
        processed_count = 0
        total_boxes = 0
        
        for img_file in image_files:
            print(f"\n🖼️  处理图像: {img_file.name}")
            
            # 读取图像
            image = cv2.imread(str(img_file))
            if image is None:
                print(f"❌ 无法读取图像: {img_file}")
                continue
            
            # 读取对应的标签文件
            label_file = self.labels_dir / f"{img_file.stem}.txt"
            labels = self.read_yolo_label(label_file)
            
            if not labels:
                print(f"⚠️  未找到标签文件或标签为空: {label_file}")
                continue
            
            print(f"📋 找到 {len(labels)} 个标签")
            
            # 处理图像缩放
            if resize:
                original_size = image.shape[:2]
                processed_image, processed_labels, scale_factors = self.resize_image_and_labels(
                    image, labels, (640, 640)
                )
                print(f"📏 图像缩放: {original_size} -> {processed_image.shape[:2]}")
            else:
                processed_image = image
                processed_labels = labels
                scale_factors = (1.0, 1.0)
            
            # 绘制边界框
            labeled_image = self.draw_bounding_boxes(processed_image, processed_labels, box_thickness)
            
            # 保存图像
            if save_images:
                output_file = self.output_dir / f"{img_file.stem}_labeled{img_file.suffix}"
                cv2.imwrite(str(output_file), labeled_image)
                print(f"✅ 保存图像: {output_file.name}")
            
            processed_count += 1
            total_boxes += len(labels)
        
        print(f"\n🎉 处理完成!")
        print(f"📊 处理图像: {processed_count} 张")
        print(f"📦 绘制标签框: {total_boxes} 个")
        print(f"📁 输出目录: {self.output_dir}")
        
        if save_images:
            output_images = len(list(self.output_dir.glob("*_labeled*")))
            print(f"💾 保存图像: {output_images} 张")
    
    def show_image(self, image_path: str, labels_path: str = None, resize: bool = False):
        """
        显示单张图像及其标签框
        
        Args:
            image_path: 图像文件路径
            labels_path: 标签文件路径（可选）
            resize: 是否缩放图像到640x640
        """
        image_file = Path(image_path)
        if not image_file.exists():
            print(f"❌ 图像文件不存在: {image_path}")
            return
        
        # 读取图像
        image = cv2.imread(str(image_file))
        if image is None:
            print(f"❌ 无法读取图像: {image_path}")
            return
        
        # 读取标签
        if labels_path:
            label_file = Path(labels_path)
        else:
            label_file = self.labels_dir / f"{image_file.stem}.txt"
        
        labels = self.read_yolo_label(label_file)
        
        # 处理图像缩放
        if resize:
            original_size = image.shape[:2]
            processed_image, processed_labels, scale_factors = self.resize_image_and_labels(
                image, labels, (640, 640)
            )
            print(f"📏 图像缩放: {original_size} -> {processed_image.shape[:2]}")
        else:
            processed_image = image
            processed_labels = labels
        
        if not processed_labels:
            print(f"⚠️  未找到标签文件: {label_file}")
            cv2.imshow("Image (No Labels)", processed_image)
        else:
            print(f"📋 找到 {len(processed_labels)} 个标签")
            labeled_image = self.draw_bounding_boxes(processed_image, processed_labels, 2)
            cv2.imshow("Image with Labels", labeled_image)
        
        print("💡 按任意键关闭窗口")
        cv2.waitKey(0)
        cv2.destroyAllWindows()

#   python3 draw_labels.py -i inconsistent_results/images/ -l inconsistent_results/detection/ -o detection_images --resize
#   python3 draw_labels.py -i inconsistent_results/images/ -l inconsistent_results/labels/ -o labeled_images --resize

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='标签框绘制脚本 - 在图像上绘制YOLO标签框')
    parser.add_argument('--images', '-i', default='train/images', 
                       help='图像目录 (默认: train/images)')
    parser.add_argument('--labels', '-l', default='train/labels', 
                       help='标签目录 (默认: train/labels)')
    parser.add_argument('--output', '-o', default='labeled_images', 
                       help='输出目录 (默认: labeled_images)')
    parser.add_argument('--limit', '-n', type=int, default=None,
                       help='限制处理的图像数量 (默认: 无限制)')
    parser.add_argument('--thickness', '-t', type=int, default=2,
                       help='边界框线条粗细 (默认: 2)')
    parser.add_argument('--no-save', action='store_true',
                       help='不保存图像，只显示')
    parser.add_argument('--show', '-s', type=str,
                       help='显示单张图像 (指定图像文件路径)')
    parser.add_argument('--class-names', type=str, nargs='+',
                       help='自定义类别名称')
    parser.add_argument('--resize', '-r', action='store_true',
                       help='将图像缩放到640x640 (默认: 关闭)')
    
    args = parser.parse_args()
    
    print("Label Drawing Script Started")
    print("=" * 60)
    print(f"Images directory: {args.images}")
    print(f"Labels directory: {args.labels}")
    print(f"Output directory: {args.output}")
    print(f"Limit: {args.limit if args.limit else 'No limit'}")
    print(f"Display mode: Draw bounding boxes only")
    print(f"Line thickness: {args.thickness}")
    print(f"Save images: {'No' if args.no_save else 'Yes'}")
    print(f"Resize images: {'Yes (640x640)' if args.resize else 'No'}")
    print("=" * 60)
    
    # 检查输入目录
    if not os.path.exists(args.images):
        print(f"❌ 图像目录不存在: {args.images}")
        return
    
    if not os.path.exists(args.labels):
        print(f"❌ 标签目录不存在: {args.labels}")
        return
    
    # 创建绘制器
    drawer = LabelDrawer(args.images, args.labels, args.output)
    
    # 设置自定义类别名称
    if args.class_names:
        drawer.class_names = args.class_names
        print(f"🏷️  自定义类别: {drawer.class_names}")
    
    # 处理模式
    if args.show:
        # 显示单张图像
        drawer.show_image(args.show, resize=args.resize)
    else:
        # 批量处理
        drawer.process_images(
            limit=args.limit,
            box_thickness=args.thickness,
            save_images=not args.no_save,
            resize=args.resize
        )
    
    print(f"\n💡 使用建议:")
    print(f"  1. 检查绘制的标签框是否正确")
    print(f"  2. 根据需要调整线条粗细和标签显示")
    print(f"  3. 使用 --show 参数查看单张图像")
    print(f"  4. 使用 --class-names 自定义类别名称")

if __name__ == '__main__':
    main()
