#!/usr/bin/env python3
"""
图像增强脚本 - 用于丰富YOLO训练数据集
通过增加曝光调整和噪声点来生成更多样化的训练图像
"""

import os
import cv2
import numpy as np
import argparse
from pathlib import Path
import random
from typing import Tuple, List
import shutil

class ImageAugmenter:
    """图像增强器类"""
    
    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 自动检测images和labels目录
        self.images_dir = self._find_images_dir()
        self.labels_dir = self._find_labels_dir()
        
        # 创建输出子目录
        (self.output_dir / 'images').mkdir(exist_ok=True)
        (self.output_dir / 'labels').mkdir(exist_ok=True)
        
        print(f"📁 检测到图像目录: {self.images_dir}")
        print(f"📁 检测到标签目录: {self.labels_dir}")
    
    def _find_images_dir(self) -> Path:
        """自动查找图像目录"""
        # 检查输入目录本身是否包含图像
        if self._has_images(self.input_dir):
            return self.input_dir
        
        # 检查常见的子目录
        common_dirs = ['images', 'Images', 'img', 'Img', 'data', 'Data']
        for dir_name in common_dirs:
            images_path = self.input_dir / dir_name
            if images_path.exists() and self._has_images(images_path):
                return images_path
        
        # 如果都没找到，返回输入目录
        return self.input_dir
    
    def _find_labels_dir(self) -> Path:
        """自动查找标签目录"""
        # 检查输入目录本身是否包含标签
        if self._has_labels(self.input_dir):
            return self.input_dir
        
        # 检查常见的子目录
        common_dirs = ['labels', 'Labels', 'label', 'Label', 'annotations', 'Annotations']
        for dir_name in common_dirs:
            labels_path = self.input_dir / dir_name
            if labels_path.exists() and self._has_labels(labels_path):
                return labels_path
        
        # 如果都没找到，返回输入目录
        return self.input_dir
    
    def _has_images(self, path: Path) -> bool:
        """检查目录是否包含图像文件"""
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        for ext in image_extensions:
            if list(path.glob(f"*{ext}")):
                return True
        return False
    
    def _has_labels(self, path: Path) -> bool:
        """检查目录是否包含标签文件"""
        return len(list(path.glob("*.txt"))) > 0
    
    def resize_image_and_labels(self, image: np.ndarray, label_file: Path, target_size: tuple = (1920, 1080)):
        """
        压缩图像并缩放标签坐标
        
        Args:
            image: 输入图像
            label_file: 标签文件路径
            target_size: 目标尺寸 (width, height)
        
        Returns:
            (resized_image, scaled_labels, scale_factors)
        """
        h, w = image.shape[:2]
        target_w, target_h = target_size
        
        # 计算缩放比例
        scale_x = target_w / w
        scale_y = target_h / h
        
        # 压缩图像
        resized_image = cv2.resize(image, (target_w, target_h))
        
        # 读取并缩放标签
        scaled_labels = []
        if label_file.exists():
            with open(label_file, 'r') as f:
                lines = f.readlines()
            
            for line in lines:
                line = line.strip()
                if line:
                    parts = line.split()
                    if len(parts) >= 5:
                        class_id = parts[0]
                        # YOLO格式: class_id x_center y_center width height (都是相对坐标0-1)
                        # 由于是相对坐标，不需要缩放
                        scaled_labels.append(line)
        
        return resized_image, scaled_labels, (scale_x, scale_y)
    
    def draw_bounding_boxes(self, image: np.ndarray, labels: list, class_names: list = None):
        """
        在图像上绘制边界框
        
        Args:
            image: 输入图像
            labels: 标签列表
            class_names: 类别名称列表
        
        Returns:
            带边界框的图像
        """
        img_with_boxes = image.copy()
        h, w = img_with_boxes.shape[:2]
        
        # 定义颜色
        colors = [
            (255, 0, 0),    # 红色
            (0, 255, 0),    # 绿色
            (0, 0, 255),    # 蓝色
            (255, 255, 0),  # 黄色
            (255, 0, 255),  # 紫色
            (0, 255, 255),  # 青色
        ]
        
        for label in labels:
            parts = label.strip().split()
            if len(parts) >= 5:
                class_id = int(parts[0])
                x_center = float(parts[1])
                y_center = float(parts[2])
                width = float(parts[3])
                height = float(parts[4])
                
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
                color = colors[class_id % len(colors)]
                
                # 绘制边界框
                cv2.rectangle(img_with_boxes, (x1, y1), (x2, y2), color, 2)
                
                # 绘制类别标签
                if class_names and class_id < len(class_names):
                    label_text = f"{class_names[class_id]}"
                else:
                    label_text = f"Class {class_id}"
                
                # 计算文本位置
                text_size = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                text_x = x1
                text_y = y1 - 10 if y1 - 10 > 0 else y1 + 20
                
                # 绘制文本背景
                cv2.rectangle(img_with_boxes, (text_x, text_y - text_size[1] - 5), 
                             (text_x + text_size[0], text_y + 5), color, -1)
                
                # 绘制文本
                cv2.putText(img_with_boxes, label_text, (text_x, text_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return img_with_boxes
        
    def adjust_exposure(self, image: np.ndarray, exposure_factor: float) -> np.ndarray:
        """
        调整图像曝光
        
        Args:
            image: 输入图像
            exposure_factor: 曝光系数
                - > 1.0: 过曝（更亮）
                - < 1.0: 欠曝（更暗）
                - = 1.0: 正常曝光
        
        Returns:
            调整后的图像
        """
        # 使用gamma校正调整曝光
        gamma = 1.0 / exposure_factor
        lookup_table = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)]).astype("uint8")
        return cv2.LUT(image, lookup_table)
    
    def add_gaussian_noise(self, image: np.ndarray, noise_level: float = 0.1) -> np.ndarray:
        """
        添加高斯噪声
        
        Args:
            image: 输入图像
            noise_level: 噪声强度 (0.0-1.0)
        
        Returns:
            添加噪声后的图像
        """
        noise = np.random.normal(0, noise_level * 255, image.shape).astype(np.uint8)
        noisy_image = cv2.add(image, noise)
        return np.clip(noisy_image, 0, 255)
    
    def add_salt_pepper_noise(self, image: np.ndarray, noise_ratio: float = 0.05) -> np.ndarray:
        """
        添加椒盐噪声
        
        Args:
            image: 输入图像
            noise_ratio: 噪声比例 (0.0-1.0)
        
        Returns:
            添加椒盐噪声后的图像
        """
        noisy_image = image.copy()
        h, w, c = image.shape
        
        # 计算噪声点数量
        num_noise = int(noise_ratio * h * w)
        
        # 随机选择像素位置
        for _ in range(num_noise):
            y = random.randint(0, h - 1)
            x = random.randint(0, w - 1)
            
            # 随机选择椒噪声(0)或盐噪声(255)
            if random.random() < 0.5:
                noisy_image[y, x] = 0  # 椒噪声
            else:
                noisy_image[y, x] = 255  # 盐噪声
        
        return noisy_image
    
    def add_uniform_noise(self, image: np.ndarray, noise_level: float = 0.1) -> np.ndarray:
        """
        添加均匀噪声
        
        Args:
            image: 输入图像
            noise_level: 噪声强度 (0.0-1.0)
        
        Returns:
            添加均匀噪声后的图像
        """
        noise = np.random.uniform(-noise_level * 255, noise_level * 255, image.shape).astype(np.int16)
        noisy_image = image.astype(np.int16) + noise
        return np.clip(noisy_image, 0, 255).astype(np.uint8)
    
    def add_poisson_noise(self, image: np.ndarray, noise_level: float = 0.1) -> np.ndarray:
        """
        添加泊松噪声
        
        Args:
            image: 输入图像
            noise_level: 噪声强度 (0.0-1.0)
        
        Returns:
            添加泊松噪声后的图像
        """
        # 将图像归一化到0-1范围
        image_normalized = image.astype(np.float32) / 255.0
        
        # 生成泊松噪声
        noise = np.random.poisson(image_normalized * noise_level * 10) / (noise_level * 10)
        
        # 重新组合
        noisy_image = image_normalized + noise
        return np.clip(noisy_image * 255, 0, 255).astype(np.uint8)
    
    def augment_image(self, image: np.ndarray, augmentation_type: str) -> np.ndarray:
        """
        对图像进行增强处理
        
        Args:
            image: 输入图像
            augmentation_type: 增强类型
        
        Returns:
            增强后的图像
        """
        if augmentation_type == "overexposed":
            # 过曝：增加曝光
            exposure_factor = random.uniform(1.5, 2.5)
            return self.adjust_exposure(image, exposure_factor)
        
        elif augmentation_type == "underexposed":
            # 欠曝：减少曝光
            exposure_factor = random.uniform(0.3, 0.7)
            return self.adjust_exposure(image, exposure_factor)
        
        elif augmentation_type == "gaussian_noise":
            # 高斯噪声
            noise_level = random.uniform(0.05, 0.2)
            return self.add_gaussian_noise(image, noise_level)
        
        elif augmentation_type == "salt_pepper_noise":
            # 椒盐噪声
            noise_ratio = random.uniform(0.02, 0.08)
            return self.add_salt_pepper_noise(image, noise_ratio)
        
        elif augmentation_type == "uniform_noise":
            # 均匀噪声
            noise_level = random.uniform(0.05, 0.15)
            return self.add_uniform_noise(image, noise_level)
        
        elif augmentation_type == "poisson_noise":
            # 泊松噪声
            noise_level = random.uniform(0.05, 0.15)
            return self.add_poisson_noise(image, noise_level)
        
        elif augmentation_type == "mixed":
            # 混合增强：随机选择多种增强方式
            augmentations = ["overexposed", "underexposed", "gaussian_noise", "salt_pepper_noise"]
            selected_aug = random.choice(augmentations)
            return self.augment_image(image, selected_aug)
        
        else:
            return image
    
    def process_images(self, augmentation_types: List[str], copies_per_type: int = 2, limit: int = None, 
                      resize: bool = False, preview: bool = False):
        """
        批量处理图像
        
        Args:
            augmentation_types: 增强类型列表
            copies_per_type: 每种类型生成的副本数量
            limit: 限制处理的图像数量
            resize: 是否压缩图像到1920x1080
            preview: 是否生成带画框的预览图像
        """
        print(f"🔍 开始处理图像...")
        print(f"📁 输入根目录: {self.input_dir}")
        print(f"📁 图像目录: {self.images_dir}")
        print(f"📁 标签目录: {self.labels_dir}")
        print(f"📁 输出目录: {self.output_dir}")
        print(f"🎯 增强类型: {augmentation_types}")
        print(f"📊 每种类型生成: {copies_per_type} 个副本")
        print(f"🔧 图像压缩: {'开启 (1920x1080)' if resize else '关闭'}")
        print(f"👁️  预览功能: {'开启' if preview else '关闭'}")
        print("=" * 60)
        
        # 获取所有图像文件
        all_image_files = list(self.images_dir.glob("*.jpg")) + list(self.images_dir.glob("*.png"))
        print(f"📸 找到 {len(all_image_files)} 张图像")
        
        # 应用数量限制
        if limit is not None and limit > 0:
            if len(all_image_files) > limit:
                print(f"⚠️  图像数量 ({len(all_image_files)}) 超过限制 ({limit})")
                print(f"📝 将随机选择 {limit} 张图像进行处理")
                # 随机选择指定数量的图像
                random.shuffle(all_image_files)
                image_files = all_image_files[:limit]
            else:
                image_files = all_image_files
        else:
            image_files = all_image_files
        
        print(f"📸 实际处理 {len(image_files)} 张图像")
        
        # 计算预期生成的图像总数
        expected_total = len(image_files) * (1 + len(augmentation_types) * copies_per_type)
        print(f"📊 预期生成图像总数: {expected_total}")
        
        if expected_total > 1000:
            print(f"⚠️  警告: 将生成大量图像 ({expected_total})，可能需要较长时间")
            print(f"💡 建议: 使用 --limit 参数限制处理数量")
        
        total_generated = 0
        image_counter = 0
        
        for img_file in image_files:
            print(f"\n🖼️  处理图像: {img_file.name}")
            
            # 读取图像
            image = cv2.imread(str(img_file))
            if image is None:
                print(f"❌ 无法读取图像: {img_file}")
                continue
            
            # 获取对应的标签文件
            label_file = self.labels_dir / f"{img_file.stem}.txt"
            
            # 处理原始图像
            if resize:
                # 压缩图像并处理标签
                processed_image, scaled_labels, scale_factors = self.resize_image_and_labels(
                    image, label_file, (1920, 1080)
                )
                print(f"  📏 图像压缩: {image.shape[:2]} -> {processed_image.shape[:2]}")
            else:
                # 不压缩，直接使用原图
                processed_image = image
                scaled_labels = []
                if label_file.exists():
                    with open(label_file, 'r') as f:
                        scaled_labels = [line.strip() for line in f.readlines() if line.strip()]
                scale_factors = (1.0, 1.0)
            
            # 保存处理后的原始图像
            original_name = f"{image_counter:04d}{img_file.suffix}"
            original_output = self.output_dir / 'images' / original_name
            cv2.imwrite(str(original_output), processed_image)
            
            # 保存对应的标签文件
            if scaled_labels:
                label_output = self.output_dir / 'labels' / f"{image_counter:04d}.txt"
                with open(label_output, 'w') as f:
                    f.write('\n'.join(scaled_labels))
                print(f"  ✅ 原始图像: {original_name}")
            else:
                print(f"  ⚠️  未找到标签文件: {label_file}")
            
            # 生成预览图像（如果启用）
            if preview and scaled_labels:
                preview_name = f"{image_counter:04d}_preview{img_file.suffix}"
                preview_output = self.output_dir / 'images' / preview_name
                preview_image = self.draw_bounding_boxes(processed_image, scaled_labels)
                cv2.imwrite(str(preview_output), preview_image)
                print(f"  👁️  预览图像: {preview_name}")
            
            image_counter += 1
            
            # 生成增强版本
            for aug_type in augmentation_types:
                for copy_idx in range(copies_per_type):
                    # 生成增强图像
                    augmented_image = self.augment_image(processed_image, aug_type)
                    
                    # 生成新的文件名（使用连续编号）
                    new_name = f"{image_counter:04d}{img_file.suffix}"
                    output_path = self.output_dir / 'images' / new_name
                    
                    # 保存增强图像
                    cv2.imwrite(str(output_path), augmented_image)
                    
                    # 保存对应的标签文件
                    if scaled_labels:
                        label_output = self.output_dir / 'labels' / f"{image_counter:04d}.txt"
                        with open(label_output, 'w') as f:
                            f.write('\n'.join(scaled_labels))
                        print(f"  ✅ 增强图像: {new_name} ({aug_type})")
                    else:
                        print(f"  ⚠️  增强图像: {new_name} ({aug_type}) - 无标签文件")
                    
                    image_counter += 1
                    total_generated += 1
        
        print(f"\n🎉 处理完成!")
        print(f"📊 总共生成: {total_generated} 张增强图像")
        print(f"📁 输出目录: {self.output_dir}")
        
        # 统计输出
        output_images = len(list((self.output_dir / 'images').glob("*")))
        output_labels = len(list((self.output_dir / 'labels').glob("*.txt")))
        print(f"📸 输出图像: {output_images} 张")
        print(f"🏷️  输出标签: {output_labels} 个")
        
        # 显示重命名规则
        print(f"\n📝 重命名规则:")
        print(f"  原始图像: 0000.jpg, 0001.jpg, ...")
        print(f"  增强图像: 按顺序编号，保持与标签文件一一对应")
        print(f"  标签文件: 0000.txt, 0001.txt, ...")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='图像增强脚本 - 丰富YOLO训练数据集')
    parser.add_argument('--input', '-i', default='train', 
                       help='输入数据集根目录 (默认: train)')
    parser.add_argument('--output', '-o', default='train_augmented', 
                       help='输出目录 (默认: train_augmented)')
    parser.add_argument('--types', '-t', nargs='+', 
                       default=['overexposed', 'underexposed', 'gaussian_noise', 'salt_pepper_noise',
                               'uniform_noise', 'poisson_noise', 'mixed'],
                       choices=['overexposed', 'underexposed', 'gaussian_noise', 'salt_pepper_noise', 
                               'uniform_noise', 'poisson_noise', 'mixed'],
                       help='增强类型')
    parser.add_argument('--copies', '-c', type=int, default=2,
                       help='每种类型生成的副本数量 (默认: 2)')
    parser.add_argument('--seed', '-s', type=int, default=42,
                       help='随机种子 (默认: 42)')
    parser.add_argument('--limit', '-l', type=int, default=None,
                       help='限制处理的图像数量 (默认: 无限制)')
    parser.add_argument('--resize', '-r', action='store_true',
                       help='将图像压缩到1920x1080 (默认: 关闭)')
    parser.add_argument('--preview', '-p', action='store_true',
                       help='生成带画框的预览图像 (默认: 关闭)')
    
    args = parser.parse_args()
    
    # 设置随机种子
    random.seed(args.seed)
    np.random.seed(args.seed)
    
    print("🚀 图像增强脚本启动")
    print("=" * 60)
    print(f"📁 输入目录: {args.input}")
    print(f"📁 输出目录: {args.output}")
    print(f"🎯 增强类型: {args.types}")
    print(f"📊 副本数量: {args.copies}")
    print(f"🎲 随机种子: {args.seed}")
    print(f"🔢 数量限制: {args.limit if args.limit else '无限制'}")
    print(f"🔧 图像压缩: {'开启 (1920x1080)' if args.resize else '关闭'}")
    print(f"👁️  预览功能: {'开启' if args.preview else '关闭'}")
    print("=" * 60)
    
    # 检查输入目录
    if not os.path.exists(args.input):
        print(f"❌ 输入目录不存在: {args.input}")
        return
    
    # 创建增强器并处理图像
    augmenter = ImageAugmenter(args.input, args.output)
    augmenter.process_images(args.types, args.copies, args.limit, args.resize, args.preview)
    
    print(f"\n💡 使用建议:")
    print(f"  1. 检查输出图像质量")
    print(f"  2. 根据需要调整增强参数")
    print(f"  3. 将增强后的数据用于训练")
    print(f"  4. 可以多次运行生成更多变体")

if __name__ == '__main__':
    main()
