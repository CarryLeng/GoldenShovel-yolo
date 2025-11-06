#!/usr/bin/env python3
"""
推理结果与标签对比脚本
使用模型对图像进行推理，将推理结果与标签文件对比，
检测相同坐标目标的类型是否一致，找出不一致的图片
"""

import argparse
import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Dict
from ultralytics import YOLO


def read_yolo_label(label_file: Path) -> List[Tuple[int, float, float, float, float]]:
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
        with open(label_file, 'r', encoding='utf-8') as f:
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


def get_image_size(image_path: Path) -> Tuple[int, int]:
    """
    获取图像尺寸
    
    Args:
        image_path: 图像文件路径
        
    Returns:
        (width, height)
    """
    try:
        img = cv2.imread(str(image_path))
        if img is not None:
            height, width = img.shape[:2]
            return width, height
    except Exception as e:
        print(f"⚠️  无法读取图像尺寸 {image_path}: {e}")
    
    return 640, 640  # 默认尺寸


def calculate_center_distance(box1: Tuple[float, float, float, float], 
                               box2: Tuple[float, float, float, float], 
                               image_size: Tuple[int, int]) -> float:
    """
    计算两个归一化边界框中心点的像素距离
    
    Args:
        box1: (x_center, y_center, width, height) 归一化坐标
        box2: (x_center, y_center, width, height) 归一化坐标
        image_size: (width, height) 图像尺寸
        
    Returns:
        中心点像素距离
    """
    x1_center, y1_center, w1, h1 = box1
    x2_center, y2_center, w2, h2 = box2
    
    img_width, img_height = image_size
    
    # 转换为像素坐标
    x1_pixel = x1_center * img_width
    y1_pixel = y1_center * img_height
    x2_pixel = x2_center * img_width
    y2_pixel = y2_center * img_height
    
    # 计算欧几里得距离
    distance = ((x1_pixel - x2_pixel) ** 2 + (y1_pixel - y2_pixel) ** 2) ** 0.5
    
    return distance


def parse_result_to_detections(result) -> List[Tuple[int, float, float, float, float, float]]:
    """
    将YOLO结果解析为检测列表
    
    Args:
        result: YOLO结果对象
        
    Returns:
        检测结果列表，每个结果包含 (class_id, x_center, y_center, width, height, confidence)
    """
    detections = []
    if result.boxes is not None:
        boxes = result.boxes
        img_height, img_width = result.orig_shape
        
        for i in range(len(boxes)):
            # 获取边界框坐标（绝对坐标）
            box_xyxy = boxes.xyxy[i].cpu().numpy()  # [x1, y1, x2, y2]
            conf = boxes.conf[i].cpu().numpy()
            cls = int(boxes.cls[i].cpu().numpy())
            
            # 转换为归一化YOLO格式 (center_x, center_y, width, height)
            x1, y1, x2, y2 = box_xyxy
            center_x = (x1 + x2) / 2 / img_width
            center_y = (y1 + y2) / 2 / img_height
            width = (x2 - x1) / img_width
            height = (y2 - y1) / img_height
            
            detections.append((cls, center_x, center_y, width, height, float(conf)))
    
    return detections


def detect_image(model: YOLO, image_path: Path, conf_threshold: float = 0.25) -> List[Tuple[int, float, float, float, float, float]]:
    """
    使用模型检测单张图像
    
    Args:
        model: YOLO模型
        image_path: 图像文件路径
        conf_threshold: 置信度阈值
        
    Returns:
        检测结果列表，每个结果包含 (class_id, x_center, y_center, width, height, confidence)
    """
    try:
        results = model(str(image_path), conf=conf_threshold, verbose=False)
        
        if results and len(results) > 0:
            return parse_result_to_detections(results[0])
        
        return []
        
    except Exception as e:
        print(f"❌ 检测图像失败 {image_path}: {e}")
        return []


def detect_images_batch(model: YOLO, image_paths: List[Path], conf_threshold: float = 0.25) -> List[List[Tuple[int, float, float, float, float, float]]]:
    """
    使用模型批量检测图像
    
    Args:
        model: YOLO模型
        image_paths: 图像文件路径列表
        conf_threshold: 置信度阈值
        
    Returns:
        检测结果列表，每个元素对应一张图像的检测结果列表
    """
    try:
        # 转换为字符串路径列表
        image_paths_str = [str(path) for path in image_paths]
        
        # 批量推理
        batch_results = model(image_paths_str, conf=conf_threshold, verbose=False)
        
        # 解析每个结果
        all_detections = []
        for result in batch_results:
            detections = parse_result_to_detections(result)
            all_detections.append(detections)
        
        return all_detections
        
    except Exception as e:
        print(f"❌ 批量检测图像失败: {e}")
        # 如果批量失败，返回空列表
        return [[] for _ in image_paths]


def compare_detections_and_labels(detections: List[Tuple[int, float, float, float, float, float]], 
                                  labels: List[Tuple[int, float, float, float, float]], 
                                  image_size: Tuple[int, int],
                                  pixel_distance_threshold: float = 50.0) -> Dict:
    """
    比较检测结果和标签，找出相同坐标但类型不一致的目标
    
    Args:
        detections: 检测结果列表
        labels: 标签列表
        image_size: (width, height) 图像尺寸
        pixel_distance_threshold: 像素距离阈值，用于判断是否为"相同坐标"（默认50像素）
        
    Returns:
        包含不一致信息和统计信息的字典
    """
    inconsistencies = []
    matched_detections = set()
    matched_labels = set()
    correct_class_count = 0  # 位置匹配且类别正确的数量
    
    # 为每个检测结果寻找匹配的标签
    for i, detection in enumerate(detections):
        if i in matched_detections:
            continue
        
        det_class, det_x, det_y, det_w, det_h, det_conf = detection
        det_box = (det_x, det_y, det_w, det_h)
        
        best_distance = float('inf')
        best_label_idx = -1
        
        # 寻找中心点距离最近的标签
        for j, label in enumerate(labels):
            if j in matched_labels:
                continue
            
            label_class, label_x, label_y, label_w, label_h = label
            label_box = (label_x, label_y, label_w, label_h)
            
            distance = calculate_center_distance(det_box, label_box, image_size)
            
            if distance < best_distance:
                best_distance = distance
                best_label_idx = j
        
        # 如果找到匹配的标签（距离在阈值内）
        if best_distance <= pixel_distance_threshold:
            matched_detections.add(i)
            matched_labels.add(best_label_idx)
            
            # 检查类别是否一致
            label_class = labels[best_label_idx][0]
            if det_class != label_class:
                inconsistencies.append({
                    'type': 'class_mismatch',
                    'detection': detection,
                    'label': labels[best_label_idx],
                    'distance': best_distance
                })
            else:
                # 类别正确
                correct_class_count += 1
    
    return {
        'inconsistencies': inconsistencies,
        'matched_count': len(matched_detections),
        'correct_class_count': correct_class_count,
        'wrong_class_count': len(inconsistencies),
        'total_detections': len(detections),
        'total_labels': len(labels)
    }


def process_images(model_path: str, images_dir: str, labels_dir: str, 
                   conf_threshold: float = 0.25, pixel_distance_threshold: float = 50.0, batch_size: int = 16):
    """
    处理图像，对比推理结果和标签
    
    Args:
        model_path: 模型文件路径
        images_dir: 图像目录
        labels_dir: 标签目录
        conf_threshold: 检测置信度阈值
        pixel_distance_threshold: 像素距离阈值（默认50像素）
        batch_size: 批量推理大小（默认16）
    """
    print("🚀 推理结果与标签对比脚本")
    print("=" * 60)
    
    # 检查路径
    model_file = Path(model_path)
    images_path = Path(images_dir)
    labels_path = Path(labels_dir)
    
    if not model_file.exists():
        print(f"❌ 模型文件不存在: {model_path}")
        return
    
    if not images_path.exists():
        print(f"❌ 图像目录不存在: {images_dir}")
        return
    
    if not labels_path.exists():
        print(f"❌ 标签目录不存在: {labels_dir}")
        return
    
    print(f"📦 模型文件: {model_file}")
    print(f"📁 图像目录: {images_path}")
    print(f"📁 标签目录: {labels_path}")
    print(f"🎯 置信度阈值: {conf_threshold}")
    print(f"📏 像素距离阈值: {pixel_distance_threshold} 像素")
    print(f"📦 批量大小: {batch_size}")
    print("=" * 60)
    
    # 加载模型
    try:
        model = YOLO(str(model_file))
        print(f"✅ 模型加载成功")
        
        if hasattr(model, 'names'):
            print(f"📋 模型类别数: {len(model.names)}")
            print(f"📋 类别名称: {list(model.names.values())}")
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        return
    
    print("=" * 60)
    
    # 查找图像文件
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
    image_files = []
    for ext in image_extensions:
        image_files.extend(images_path.glob(f"*{ext}"))
        image_files.extend(images_path.glob(f"*{ext.upper()}"))
    
    # 去重
    image_files = list(set(image_files))
    
    if not image_files:
        print(f"❌ 在 {images_dir} 中未找到图像文件")
        return
    
    print(f"📄 找到 {len(image_files)} 个图像文件")
    
    # 将图像文件分批
    total_batches = (len(image_files) + batch_size - 1) // batch_size
    print(f"📦 将处理 {total_batches} 个批次\n")
    
    # 统计信息
    inconsistent_images = []
    total_processed = 0
    total_inconsistencies = 0
    
    # 识别率统计
    total_detections_all = 0  # 总检测数
    total_labels_all = 0  # 总标签数
    total_matched_all = 0  # 总匹配数（位置匹配）
    total_correct_class_all = 0  # 总类别正确数（位置匹配且类别正确）
    total_wrong_class_all = 0  # 总类别错误数（位置匹配但类别错误）
    
    # 分批处理图像
    for batch_idx in range(total_batches):
        start_idx = batch_idx * batch_size
        end_idx = min(start_idx + batch_size, len(image_files))
        batch_image_files = image_files[start_idx:end_idx]
        batch_num = batch_idx + 1
        
        print(f"📦 批次 [{batch_num}/{total_batches}] 处理 {len(batch_image_files)} 张图像")
        print("-" * 60)
        
        try:
            # 批量推理
            batch_detections = detect_images_batch(model, batch_image_files, conf_threshold)
            
            # 处理每张图像的结果
            for idx_in_batch, (image_file, detections) in enumerate(zip(batch_image_files, batch_detections)):
                image_idx = start_idx + idx_in_batch + 1
                print(f"[{image_idx}/{len(image_files)}] 处理: {image_file.name}")
                
                # 读取标签
                label_file = labels_path / f"{image_file.stem}.txt"
                labels = read_yolo_label(label_file)
                
                if not detections:
                    if labels:
                        print(f"   ⚠️  未检测到目标，但标签中有 {len(labels)} 个目标")
                    else:
                        print(f"   ℹ️  未检测到目标，标签也为空")
                    total_processed += 1
                    print()
                    continue
                
                if not labels:
                    print(f"   ⚠️  检测到 {len(detections)} 个目标，但标签为空")
                    total_processed += 1
                    print()
                    continue
                
                # 获取图像尺寸
                image_size = get_image_size(image_file)
                
                # 对比检测结果和标签
                comparison_result = compare_detections_and_labels(detections, labels, image_size, pixel_distance_threshold)
                
                inconsistencies = comparison_result['inconsistencies']
                
                # 累计统计信息
                total_detections_all += comparison_result['total_detections']
                total_labels_all += comparison_result['total_labels']
                total_matched_all += comparison_result['matched_count']
                total_correct_class_all += comparison_result['correct_class_count']
                total_wrong_class_all += comparison_result['wrong_class_count']
                
                if inconsistencies:
                    print(f"   ❌ 发现 {len(inconsistencies)} 个不一致的目标:")
                    for inc in inconsistencies:
                        det = inc['detection']
                        label = inc['label']
                        print(f"      - 检测: 类别={det[0]}, 置信度={det[5]:.3f}, 距离={inc['distance']:.1f}像素")
                        print(f"        标签: 类别={label[0]}")
                    
                    inconsistent_images.append({
                        'image': image_file.name,
                        'inconsistencies': inconsistencies,
                        'detections': len(detections),
                        'labels': len(labels),
                        'matched': comparison_result['matched_count']
                    })
                    total_inconsistencies += len(inconsistencies)
                else:
                    print(f"   ✅ 检测结果与标签一致 (检测:{len(detections)}, 标签:{len(labels)}, 匹配:{comparison_result['matched_count']})")
                
                total_processed += 1
                print()
        
        except Exception as e:
            print(f"   ❌ 批次处理失败: {e}")
            print(f"   🔄 尝试逐个处理该批次图像...")
            # 如果批量处理失败，回退到逐个处理
            for image_file in batch_image_files:
                try:
                    image_idx = image_files.index(image_file) + 1
                    print(f"[{image_idx}/{len(image_files)}] 处理: {image_file.name}")
                    
                    # 读取标签
                    label_file = labels_path / f"{image_file.stem}.txt"
                    labels = read_yolo_label(label_file)
                    
                    # 运行推理
                    detections = detect_image(model, image_file, conf_threshold)
                    
                    if not detections:
                        if labels:
                            print(f"   ⚠️  未检测到目标，但标签中有 {len(labels)} 个目标")
                        else:
                            print(f"   ℹ️  未检测到目标，标签也为空")
                        total_processed += 1
                        print()
                        continue
                    
                    if not labels:
                        print(f"   ⚠️  检测到 {len(detections)} 个目标，但标签为空")
                        total_processed += 1
                        print()
                        continue
                    
                    # 获取图像尺寸
                    image_size = get_image_size(image_file)
                    
                    # 对比检测结果和标签
                    comparison_result = compare_detections_and_labels(detections, labels, image_size, pixel_distance_threshold)
                    
                    inconsistencies = comparison_result['inconsistencies']
                    
                    # 累计统计信息
                    total_detections_all += comparison_result['total_detections']
                    total_labels_all += comparison_result['total_labels']
                    total_matched_all += comparison_result['matched_count']
                    total_correct_class_all += comparison_result['correct_class_count']
                    total_wrong_class_all += comparison_result['wrong_class_count']
                    
                    if inconsistencies:
                        print(f"   ❌ 发现 {len(inconsistencies)} 个不一致的目标:")
                        for inc in inconsistencies:
                            det = inc['detection']
                            label = inc['label']
                            print(f"      - 检测: 类别={det[0]}, 置信度={det[5]:.3f}, 距离={inc['distance']:.1f}像素")
                            print(f"        标签: 类别={label[0]}")
                        
                        inconsistent_images.append({
                            'image': image_file.name,
                            'inconsistencies': inconsistencies,
                            'detections': len(detections),
                            'labels': len(labels),
                            'matched': comparison_result['matched_count']
                        })
                        total_inconsistencies += len(inconsistencies)
                    else:
                        print(f"   ✅ 检测结果与标签一致 (检测:{len(detections)}, 标签:{len(labels)}, 匹配:{comparison_result['matched_count']})")
                    
                    total_processed += 1
                    print()
                except Exception as e2:
                    print(f"   ❌ {image_file.name}: 处理失败: {e2}")
                    print()
        
        print("-" * 60)
        print()
    
    # 输出总结
    print("=" * 60)
    print(f"\n📊 处理完成!")
    print(f"   总处理图像: {total_processed} 张")
    print(f"   不一致图像: {len(inconsistent_images)} 张")
    print(f"   总不一致目标: {total_inconsistencies} 个")
    
    # 计算识别率
    print(f"\n📈 识别率统计:")
    print(f"   总检测数: {total_detections_all}")
    print(f"   总标签数: {total_labels_all}")
    print(f"   位置匹配数: {total_matched_all}")
    print(f"   类别正确数: {total_correct_class_all}")
    print(f"   类别错误数: {total_wrong_class_all}")
    
    if total_labels_all > 0:
        # 召回率 (Recall) = 匹配数 / 总标签数
        recall = (total_matched_all / total_labels_all) * 100 if total_labels_all > 0 else 0
        # 准确率 (Accuracy) = 类别正确数 / 总标签数
        accuracy = (total_correct_class_all / total_labels_all) * 100 if total_labels_all > 0 else 0
        # 检测率 = 匹配数 / 总标签数（与召回率相同）
        detection_rate = recall
        
        print(f"\n   📊 识别率指标:")
        print(f"      检测率/召回率 (Recall): {recall:.2f}% ({total_matched_all}/{total_labels_all})")
        print(f"      准确率 (Accuracy): {accuracy:.2f}% ({total_correct_class_all}/{total_labels_all})")
        
        if total_detections_all > 0:
            # 精确率 (Precision) = 类别正确数 / 总检测数
            precision = (total_correct_class_all / total_detections_all) * 100 if total_detections_all > 0 else 0
            print(f"      精确率 (Precision): {precision:.2f}% ({total_correct_class_all}/{total_detections_all})")
            
            # F1分数
            if precision + recall > 0:
                f1_score = 2 * (precision * recall) / (precision + recall)
                print(f"      F1分数 (F1-Score): {f1_score:.2f}%")
        
        # 类别正确率（在匹配的目标中，类别正确的比例）
        if total_matched_all > 0:
            class_accuracy = (total_correct_class_all / total_matched_all) * 100
            print(f"      类别正确率: {class_accuracy:.2f}% ({total_correct_class_all}/{total_matched_all})")
    else:
        print(f"\n   ⚠️  无标签数据，无法计算识别率")
    
    if inconsistent_images:
        print(f"\n❌ 不一致的图像列表:")
        for item in inconsistent_images:
            print(f"   📷 {item['image']}")
            print(f"      检测数: {item['detections']}, 标签数: {item['labels']}, 匹配数: {item['matched']}")
            print(f"      不一致目标数: {len(item['inconsistencies'])}")
            
            # 输出详细的不一致信息
            for inc in item['inconsistencies']:
                det = inc['detection']
                label = inc['label']
                print(f"        检测类别={det[0]} (置信度={det[5]:.3f}) vs 标签类别={label[0]} (距离={inc['distance']:.1f}像素)")
            print()
    else:
        print(f"\n✅ 所有图像的检测结果与标签一致!")


def main():
    parser = argparse.ArgumentParser(description="推理结果与标签对比脚本")
    
    parser.add_argument(
        "--model", "-m",
        type=str,
        required=True,
        help="模型文件路径 (如: best_yolo11s.pt)"
    )
    
    parser.add_argument(
        "--images", "-i",
        type=str,
        required=True,
        help="图像目录路径"
    )
    
    parser.add_argument(
        "--labels", "-l",
        type=str,
        required=True,
        help="标签目录路径"
    )
    
    parser.add_argument(
        "--conf", "-c",
        type=float,
        default=0.25,
        help="检测置信度阈值 (默认: 0.25)"
    )
    
    parser.add_argument(
        "--distance", "-d",
        type=float,
        default=50.0,
        help="像素距离阈值，用于判断是否为相同坐标 (默认: 50像素)"
    )
    
    parser.add_argument(
        "--batch-size", "-b",
        type=int,
        default=16,
        help="批量推理大小 (默认: 16，越大速度越快但占用内存越多)"
    )
    
    args = parser.parse_args()
    
    process_images(
        model_path=args.model,
        images_dir=args.images,
        labels_dir=args.labels,
        conf_threshold=args.conf,
        pixel_distance_threshold=args.distance,
        batch_size=args.batch_size
    )


if __name__ == "__main__":
    main()

