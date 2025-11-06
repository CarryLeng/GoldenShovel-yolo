#!/usr/bin/env python3
"""
模型检测与标签对比脚本
加载训练好的模型检测图像，与标签对比，保存不一致的结果
"""

import os
import cv2
import numpy as np
import argparse
from pathlib import Path
import shutil
from typing import List, Tuple, Dict
import yaml
from ultralytics import YOLO
import torch

class ModelLabelComparator:
    """模型检测与标签对比器"""
    
    def __init__(self, model_path: str, images_dir: str, labels_dir: str, output_dir: str):
        self.model_path = Path(model_path)
        self.images_dir = Path(images_dir)
        self.labels_dir = Path(labels_dir)
        self.output_dir = Path(output_dir)
        
        # 创建输出目录
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / 'images').mkdir(exist_ok=True)
        (self.output_dir / 'labels').mkdir(exist_ok=True)
        (self.output_dir / 'detection').mkdir(exist_ok=True)
        
        # 加载模型
        self.model = None
        self.load_model()
        
        # 统计信息
        self.stats = {
            'total_images': 0,
            'processed_images': 0,
            'inconsistent_images': 0,
            'detection_errors': 0,
            'label_errors': 0
        }
    
    def load_model(self):
        """加载YOLO模型"""
        try:
            print(f"📦 加载模型: {self.model_path}")
            self.model = YOLO(str(self.model_path))
            print(f"✅ 模型加载成功")
            
            # 显示模型信息
            if hasattr(self.model, 'names'):
                print(f"📋 模型类别: {self.model.names}")
            
        except Exception as e:
            print(f"❌ 模型加载失败: {e}")
            raise
    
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
            self.stats['label_errors'] += 1
        
        return labels
    
    def detect_image(self, image_path: Path, conf_threshold: float = 0.25) -> List[Tuple[int, float, float, float, float, float]]:
        """
        使用模型检测图像
        
        Args:
            image_path: 图像文件路径
            conf_threshold: 置信度阈值
        
        Returns:
            检测结果列表，每个结果包含 (class_id, x_center, y_center, width, height, confidence)
        """
        try:
            # 运行检测
            results = self.model(str(image_path), conf=conf_threshold, verbose=False)
            
            detections = []
            if results and len(results) > 0:
                result = results[0]
                if result.boxes is not None:
                    boxes = result.boxes
                    for i in range(len(boxes)):
                        # 获取边界框信息
                        box = boxes.xywhn[i].cpu().numpy()  # 归一化坐标
                        conf = boxes.conf[i].cpu().numpy()
                        cls = int(boxes.cls[i].cpu().numpy())
                        
                        x_center, y_center, width, height = box
                        detections.append((cls, x_center, y_center, width, height, float(conf)))
            
            return detections
            
        except Exception as e:
            print(f"❌ 检测图像失败 {image_path}: {e}")
            self.stats['detection_errors'] += 1
            return []
    
    def calculate_iou(self, box1: Tuple[float, float, float, float], 
                     box2: Tuple[float, float, float, float]) -> float:
        """
        计算两个边界框的IoU
        
        Args:
            box1: (x_center, y_center, width, height)
            box2: (x_center, y_center, width, height)
        
        Returns:
            IoU值
        """
        x1_center, y1_center, w1, h1 = box1
        x2_center, y2_center, w2, h2 = box2
        
        # 转换为左上角和右下角坐标
        x1_min = x1_center - w1 / 2
        y1_min = y1_center - h1 / 2
        x1_max = x1_center + w1 / 2
        y1_max = y1_center + h1 / 2
        
        x2_min = x2_center - w2 / 2
        y2_min = y2_center - h2 / 2
        x2_max = x2_center + w2 / 2
        y2_max = y2_center + h2 / 2
        
        # 计算交集
        inter_x_min = max(x1_min, x2_min)
        inter_y_min = max(y1_min, y2_min)
        inter_x_max = min(x1_max, x2_max)
        inter_y_max = min(y1_max, y2_max)
        
        if inter_x_max <= inter_x_min or inter_y_max <= inter_y_min:
            return 0.0
        
        inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)
        
        # 计算并集
        area1 = w1 * h1
        area2 = w2 * h2
        union_area = area1 + area2 - inter_area
        
        if union_area <= 0:
            return 0.0
        
        return inter_area / union_area
    
    def calculate_center_distance(self, box1: Tuple[float, float, float, float], 
                                 box2: Tuple[float, float, float, float], 
                                 image_size: Tuple[int, int] = (640, 640)) -> float:
        """
        计算两个边界框中心点的像素距离
        
        Args:
            box1: (x_center, y_center, width, height) - 归一化坐标
            box2: (x_center, y_center, width, height) - 归一化坐标
            image_size: (width, height) - 图像尺寸
        
        Returns:
            像素距离
        """
        x1_center, y1_center, w1, h1 = box1
        x2_center, y2_center, w2, h2 = box2
        
        img_w, img_h = image_size
        
        # 转换为像素坐标
        x1_pixel = x1_center * img_w
        y1_pixel = y1_center * img_h
        x2_pixel = x2_center * img_w
        y2_pixel = y2_center * img_h
        
        # 计算欧几里得距离
        distance = ((x1_pixel - x2_pixel) ** 2 + (y1_pixel - y2_pixel) ** 2) ** 0.5
        
        return distance
    
    def compare_detections_labels(self, detections: List[Tuple[int, float, float, float, float, float]], 
                                 labels: List[Tuple[int, float, float, float, float]], 
                                 iou_threshold: float = 0.3, 
                                 pixel_distance_threshold: float = 50.0,
                                 image_size: Tuple[int, int] = (640, 640),
                                 max_unmatched: int = 2) -> Dict:
        """
        比较检测结果和标签（基于像素距离的宽松标准）
        
        Args:
            detections: 检测结果
            labels: 标签
            iou_threshold: IoU阈值
            pixel_distance_threshold: 像素距离阈值（默认50像素）
            image_size: 图像尺寸 (width, height)
            max_unmatched: 允许的最大未匹配检测数量（默认2个）
        
        Returns:
            比较结果字典
        """
        result = {
            'is_consistent': True,
            'count_match': False,
            'position_match': False,
            'missing_detections': [],
            'extra_detections': [],
            'matched_pairs': []
        }
        
        # 检查数量是否匹配（允许误差不超过2个）
        count_diff = abs(len(detections) - len(labels))
        if count_diff <= max_unmatched:
            result['count_match'] = True
        else:
            result['count_match'] = False
            result['is_consistent'] = False
        
        # 匹配检测结果和标签（基于像素距离，检测优先匹配，标签可重复使用）
        used_detections = set()
        
        # 为每个检测结果寻找最近的同类别标签
        for i, detection in enumerate(detections):
            if i in used_detections:
                continue
                
            det_class, det_x, det_y, det_w, det_h, det_conf = detection
            best_distance = float('inf')
            best_label_idx = -1
            
            for j, label in enumerate(labels):
                label_class, label_x, label_y, label_w, label_h = label
                
                # 检查类别是否匹配
                if det_class != label_class:
                    continue
                
                # 计算中心点像素距离
                distance = self.calculate_center_distance(
                    (det_x, det_y, det_w, det_h), 
                    (label_x, label_y, label_w, label_h),
                    image_size
                )
                
                # 如果距离在阈值内，选择距离最近的
                if distance <= pixel_distance_threshold and distance < best_distance:
                    best_distance = distance
                    best_label_idx = j
            
            if best_label_idx >= 0:
                result['matched_pairs'].append((i, best_label_idx, best_distance))
                used_detections.add(i)
        
        # 找出未匹配的检测结果
        for i, detection in enumerate(detections):
            if i not in used_detections:
                result['extra_detections'].append(detection)
        
        # 不统计未匹配的标签，只检查检测结果是否匹配
        # 标签可以重复使用，不需要统计缺失检测
        
        # 判断位置是否匹配（只检查未匹配的检测结果）
        unmatched_detections = len(result['extra_detections'])
        if unmatched_detections <= max_unmatched:  # 允许的最大未匹配检测数量
            result['position_match'] = True
        else:
            result['position_match'] = False
            result['is_consistent'] = False
        
        return result
    
    def save_detection_as_labels(self, image_path: Path, detections: List[Tuple[int, float, float, float, float, float]]):
        """
        将检测结果保存为YOLO格式的标签文件
        
        Args:
            image_path: 图像文件路径
            detections: 检测结果列表
        """
        try:
            # 创建detection目录下的标签文件
            detection_label_file = self.output_dir / 'detection' / f"{image_path.stem}.txt"
            
            with open(detection_label_file, 'w') as f:
                for detection in detections:
                    class_id, x_center, y_center, width, height, confidence = detection
                    # 保存为YOLO格式: class_id x_center y_center width height
                    f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
            
            print(f"  💾 保存检测结果标签: {detection_label_file.name}")
            
        except Exception as e:
            print(f"❌ 保存检测结果标签失败 {image_path}: {e}")
    
    def save_inconsistent_result(self, image_path: Path, label_path: Path, 
                                detections: List, labels: List, comparison_result: Dict):
        """
        保存不一致的结果
        
        Args:
            image_path: 图像文件路径
            label_path: 标签文件路径
            detections: 检测结果
            labels: 标签
            comparison_result: 比较结果
        """
        try:
            # 复制图像
            output_image = self.output_dir / 'images' / image_path.name
            shutil.copy2(image_path, output_image)
            
            # 复制标签
            if label_path.exists():
                output_label = self.output_dir / 'labels' / label_path.name
                shutil.copy2(label_path, output_label)
            
            # 保存检测结果信息
            info_file = self.output_dir / 'labels' / f"{image_path.stem}_detection_info.txt"
            with open(info_file, 'w') as f:
                f.write(f"Image: {image_path.name}\n")
                f.write(f"Detections: {len(detections)}\n")
                f.write(f"Labels: {len(labels)}\n")
                f.write(f"Count Match: {comparison_result['count_match']}\n")
                f.write(f"Position Match: {comparison_result['position_match']}\n")
                f.write(f"Extra Detections: {len(comparison_result['extra_detections'])}\n")
                f.write(f"Missing Detections: {len(comparison_result['missing_detections'])}\n")
                f.write("\nDetections:\n")
                for det in detections:
                    f.write(f"  Class: {det[0]}, Center: ({det[1]:.3f}, {det[2]:.3f}), Size: ({det[3]:.3f}, {det[4]:.3f}), Conf: {det[5]:.3f}\n")
                f.write("\nLabels:\n")
                for label in labels:
                    f.write(f"  Class: {label[0]}, Center: ({label[1]:.3f}, {label[2]:.3f}), Size: ({label[3]:.3f}, {label[4]:.3f})\n")
            
            print(f"  💾 保存不一致结果: {image_path.name}")
            
            # 保存检测结果为新的标签文件
            self.save_detection_as_labels(image_path, detections)
            
        except Exception as e:
            print(f"❌ 保存结果失败 {image_path}: {e}")
    
    def process_images(self, limit: int = None, conf_threshold: float = 0.25, 
                      iou_threshold: float = 0.5, pixel_distance_threshold: float = 50.0,
                      verbose: bool = False, image_size: tuple = (640, 640), 
                      max_unmatched: int = 2):
        """
        批量处理图像
        
        Args:
            limit: 限制处理的图像数量
            conf_threshold: 检测置信度阈值
            iou_threshold: IoU匹配阈值
            pixel_distance_threshold: 像素距离阈值
            verbose: 是否输出详细调试信息
            image_size: 图像尺寸 (width, height)
            max_unmatched: 允许的最大未匹配检测数量
        """
        print(f"🔍 开始处理图像...")
        print(f"📁 图像目录: {self.images_dir}")
        print(f"📁 标签目录: {self.labels_dir}")
        print(f"📁 输出目录: {self.output_dir}")
        print(f"🎯 置信度阈值: {conf_threshold}")
        print(f"📏 IoU阈值: {iou_threshold}")
        print(f"📐 像素距离阈值: {pixel_distance_threshold}px")
        print("=" * 60)
        
        # 获取所有图像文件
        image_files = list(self.images_dir.glob("*.jpg")) + list(self.images_dir.glob("*.png"))
        print(f"📸 找到 {len(image_files)} 张图像")
        
        # 应用数量限制
        if limit is not None and limit > 0:
            if len(image_files) > limit:
                print(f"⚠️  图像数量 ({len(image_files)}) 超过限制 ({limit})")
                print(f"📝 将处理前 {limit} 张图像")
                image_files = image_files[:limit]
        
        self.stats['total_images'] = len(image_files)
        
        for img_file in image_files:
            print(f"\n🖼️  处理图像: {img_file.name}")
            
            # 读取标签
            label_file = self.labels_dir / f"{img_file.stem}.txt"
            labels = self.read_yolo_label(label_file)
            
            # 检测图像
            detections = self.detect_image(img_file, conf_threshold)
            
            if not detections and not labels:
                print(f"  ⚠️  无检测结果和标签")
                continue
            
            print(f"  📋 检测结果: {len(detections)} 个")
            print(f"  🏷️  标签数量: {len(labels)} 个")
            
            # 输出检测结果详细信息（仅在verbose模式下）
            if verbose and detections:
                print(f"  🔍 检测结果详情:")
                for i, (class_id, x_center, y_center, width, height, confidence) in enumerate(detections):
                    print(f"    [{i}] 类别:{class_id} 中心:({x_center:.3f},{y_center:.3f}) 尺寸:({width:.3f},{height:.3f}) 置信度:{confidence:.3f}")
            
            # 输出标签详细信息（仅在verbose模式下）
            if verbose and labels:
                print(f"  🏷️  标签详情:")
                for i, (class_id, x_center, y_center, width, height) in enumerate(labels):
                    print(f"    [{i}] 类别:{class_id} 中心:({x_center:.3f},{y_center:.3f}) 尺寸:({width:.3f},{height:.3f})")
            
            # 比较检测结果和标签
            comparison_result = self.compare_detections_labels(detections, labels, iou_threshold, pixel_distance_threshold, image_size, max_unmatched)
            
            # 输出匹配结果详细信息（仅在verbose模式下）
            if verbose:
                if comparison_result['matched_pairs']:
                    print(f"  🔗 匹配对详情:")
                    for det_idx, label_idx, distance in comparison_result['matched_pairs']:
                        det = detections[det_idx]
                        label = labels[label_idx]
                        print(f"    检测[{det_idx}] ↔ 标签[{label_idx}] 距离:{distance:.1f}px")
                        print(f"      检测: 类别:{det[0]} 中心:({det[1]:.3f},{det[2]:.3f}) 置信度:{det[5]:.3f}")
                        print(f"      标签: 类别:{label[0]} 中心:({label[1]:.3f},{label[2]:.3f})")
                
                # 不显示未匹配标签，只检查检测结果是否匹配
                
                # 输出未匹配检测的最小误差
                if comparison_result['extra_detections']:
                    print(f"  ➕ 未匹配检测详情:")
                    for i, extra_detection in enumerate(comparison_result['extra_detections']):
                        det_class, det_x, det_y, det_w, det_h, det_conf = extra_detection
                        min_distance = float('inf')
                        closest_label = None
                        
                        # 寻找同类别中距离最近的标签
                        for j, label in enumerate(labels):
                            label_class, label_x, label_y, label_w, label_h = label
                            if label_class == det_class:
                                distance = self.calculate_center_distance(
                                    (det_x, det_y, det_w, det_h), 
                                    (label_x, label_y, label_w, label_h),
                                    image_size
                                )
                                if distance < min_distance:
                                    min_distance = distance
                                    closest_label = label
                        
                        print(f"    [{i}] 检测: 类别:{det_class} 中心:({det_x:.3f},{det_y:.3f}) 置信度:{det_conf:.3f}")
                        if closest_label:
                            print(f"        最近标签: 类别:{closest_label[0]} 中心:({closest_label[1]:.3f},{closest_label[2]:.3f}) 距离:{min_distance:.1f}px")
                        else:
                            print(f"        无同类别标签")
            
            if comparison_result['is_consistent']:
                print(f"  ✅ 检测结果与标签一致（宽松标准）")
            else:
                print(f"  ❌ 检测结果与标签不一致（宽松标准）")
                print(f"     数量匹配: {comparison_result['count_match']}")
                print(f"     位置匹配: {comparison_result['position_match']}")
                print(f"     未匹配检测: {len(comparison_result['extra_detections'])}")
                print(f"     匹配对: {len(comparison_result['matched_pairs'])}")
                
                # 输出未匹配检测详情（仅在verbose模式下）
                if verbose and comparison_result['extra_detections']:
                    print(f"  ➕ 未匹配检测详情:")
                    for i, (class_id, x_center, y_center, width, height, confidence) in enumerate(comparison_result['extra_detections']):
                        print(f"    [{i}] 类别:{class_id} 中心:({x_center:.3f},{y_center:.3f}) 尺寸:({width:.3f},{height:.3f}) 置信度:{confidence:.3f}")
                
                # 保存不一致的结果
                self.save_inconsistent_result(img_file, label_file, detections, labels, comparison_result)
                self.stats['inconsistent_images'] += 1
            
            self.stats['processed_images'] += 1
        
        # 显示统计结果
        self.print_statistics()
    
    def print_statistics(self):
        """打印统计结果"""
        print(f"\n📊 处理统计:")
        print(f"  总图像数: {self.stats['total_images']}")
        print(f"  已处理: {self.stats['processed_images']}")
        print(f"  不一致图像: {self.stats['inconsistent_images']}")
        print(f"  检测错误: {self.stats['detection_errors']}")
        print(f"  标签错误: {self.stats['label_errors']}")
        
        if self.stats['processed_images'] > 0:
            consistency_rate = (self.stats['processed_images'] - self.stats['inconsistent_images']) / self.stats['processed_images'] * 100
            print(f"  一致性: {consistency_rate:.1f}%")
        
        print(f"\n📁 不一致结果保存在: {self.output_dir}")
        
        # 统计detection目录
        detection_labels = len(list((self.output_dir / 'detection').glob("*.txt")))
        print(f"📋 检测结果标签: {detection_labels} 个")

#   python3 model_label_comparator.py -m ../../models/best_preprocessed_v4_L1.pt -i train/images/ -l train/labels/ -o inconsistent_results -c 0.1 --iou 0.45 --verbose

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='模型检测与标签对比脚本')
    parser.add_argument('--model', '-m', required=True,
                       help='模型文件路径 (.pt文件)')
    parser.add_argument('--images', '-i', default='train/images',
                       help='图像目录 (默认: train/images)')
    parser.add_argument('--labels', '-l', default='train/labels',
                       help='标签目录 (默认: train/labels)')
    parser.add_argument('--output', '-o', default='inconsistent_results',
                       help='输出目录 (默认: inconsistent_results)')
    parser.add_argument('--limit', '-n', type=int, default=None,
                       help='限制处理的图像数量 (默认: 无限制)')
    parser.add_argument('--conf', '-c', type=float, default=0.1,
                       help='检测置信度阈值 (默认: 0.1)')
    parser.add_argument('--iou', type=float, default=0.45,
                       help='IoU匹配阈值 (默认: 0.45，宽松标准)')
    parser.add_argument('--pixel-distance', '-p', type=float, default=80.0,
                       help='像素距离阈值 (默认: 80像素)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='输出详细的调试信息 (默认: 关闭)')
    parser.add_argument('--max-unmatched', '-u', type=int, default=3,
                       help='允许的最大未匹配检测数量 (默认: 3)')
    
    args = parser.parse_args()
    
    print("🚀 模型检测与标签对比脚本启动")
    print("=" * 60)
    print(f"📦 模型文件: {args.model}")
    print(f"📁 图像目录: {args.images}")
    print(f"📁 标签目录: {args.labels}")
    print(f"📁 输出目录: {args.output}")
    print(f"🔢 数量限制: {args.limit if args.limit else '无限制'}")
    print(f"🎯 置信度阈值: {args.conf}")
    print(f"📏 IoU阈值: {args.iou}")
    print(f"📐 像素距离阈值: {args.pixel_distance}px")
    print(f"🔍 详细调试: {'开启' if args.verbose else '关闭'}")
    print(f"📊 最大未匹配: {args.max_unmatched} 个")
    print("=" * 60)
    
    # 检查输入文件
    if not os.path.exists(args.model):
        print(f"❌ 模型文件不存在: {args.model}")
        return
    
    if not os.path.exists(args.images):
        print(f"❌ 图像目录不存在: {args.images}")
        return
    
    if not os.path.exists(args.labels):
        print(f"❌ 标签目录不存在: {args.labels}")
        return
    
    # 创建对比器并处理图像
    comparator = ModelLabelComparator(args.model, args.images, args.labels, args.output)
    comparator.process_images(args.limit, args.conf, args.iou, args.pixel_distance, args.verbose, (640, 640), args.max_unmatched)
    
    print(f"\n💡 使用建议:")
    print(f"  1. 检查不一致结果的原因")
    print(f"  2. 调整置信度阈值和IoU阈值")
    print(f"  3. 重新训练模型或修正标签")
    print(f"  4. 查看检测信息文件了解详细差异")
    print(f"  5. 当前使用宽松标准：像素距离≤{args.pixel_distance}px，最大未匹配≤{args.max_unmatched}个")

if __name__ == '__main__':
    main()
