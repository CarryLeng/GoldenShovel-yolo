#!/usr/bin/env python3
"""
YOLO模型推理测试脚本
加载训练好的模型进行推理，并保存结果
"""

import argparse
import os
import shutil
from pathlib import Path
from typing import List, Tuple
import cv2
import numpy as np
import torch
from ultralytics import YOLO


def create_output_directories(output_dir: str) -> Tuple[Path, Path, Path]:
    """
    创建输出目录结构
    
    Args:
        output_dir: 输出根目录
        
    Returns:
        (images_dir, labels_dir, draws_dir) 图像、标签和绘制图像目录
    """
    output_path = Path(output_dir)
    images_dir = output_path / "images"
    labels_dir = output_path / "labels"
    draws_dir = output_path / "draws"
    
    # 创建目录
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)
    draws_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"📁 输出目录结构:")
    print(f"   {output_path}")
    print(f"   ├── images/     # 原图")
    print(f"   ├── labels/     # YOLO格式标签")
    print(f"   └── draws/      # 带标注的图像")
    
    return images_dir, labels_dir, draws_dir


def save_yolo_labels(predictions, labels_dir: Path, image_name: str, class_names: List[str], keep_indices: List[int] = None) -> None:
    """
    保存YOLO格式的标签文件
    
    Args:
        predictions: YOLO预测结果
        labels_dir: 标签输出目录
        image_name: 图像文件名（不含扩展名）
        class_names: 类别名称列表
        keep_indices: 需要保留的框索引列表，如果为None则保留所有
    """
    label_file = labels_dir / f"{image_name}.txt"
    
    with open(label_file, 'w', encoding='utf-8') as f:
        for result in predictions:
            if result.boxes is not None:
                boxes = result.boxes
                # 确定要处理的索引
                indices = keep_indices if keep_indices is not None else list(range(len(boxes)))
                
                for i in indices:
                    # 获取边界框坐标和类别
                    box = boxes.xyxy[i].cpu().numpy()  # [x1, y1, x2, y2]
                    conf = boxes.conf[i].cpu().numpy()  # 置信度
                    cls = int(boxes.cls[i].cpu().numpy())  # 类别ID
                    
                    # 获取图像尺寸
                    img_height, img_width = result.orig_shape
                    
                    # 转换为YOLO格式 (center_x, center_y, width, height) 归一化
                    x1, y1, x2, y2 = box
                    center_x = (x1 + x2) / 2 / img_width
                    center_y = (y1 + y2) / 2 / img_height
                    width = (x2 - x1) / img_width
                    height = (y2 - y1) / img_height
                    
                    # 写入标签文件
                    f.write(f"{cls} {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}\n")


def filter_duplicate_detections(boxes_xyxy, confidences, classes, iou_threshold: float = 0.45):
    """
    过滤重复检测的边界框
    使用标准NMS算法：按置信度排序，对于每个框，如果与已保留的框IoU超过阈值则不保留（不考虑类别）
    
    Args:
        boxes_xyxy: 边界框 [N, 4]
        confidences: 置信度 [N]
        classes: 类别 [N]（不用于判断，仅用于兼容）
        iou_threshold: IoU阈值，用于判断是否重复
        
    Returns:
        keep_indices: 保留的框索引（原始顺序）
    """
    if len(boxes_xyxy) == 0:
        return []
    
    # 按置信度降序排序索引
    sorted_indices = np.argsort(confidences)[::-1]
    
    # 创建一个数组来标记是否保留
    keep_mask = np.zeros(len(boxes_xyxy), dtype=bool)
    
    # 遍历排序后的索引
    for i, idx in enumerate(sorted_indices):
        if i == 0:
            # 第一个框（置信度最高）总是保留
            keep_mask[idx] = True
            continue
        
        should_keep = True
        
        # 检查与已保留框的IoU
        kept_indices = np.where(keep_mask)[0]
        for kept_idx in kept_indices:
            # 计算IoU
            iou = calculate_iou(boxes_xyxy[idx], boxes_xyxy[kept_idx])
            
            # 只要IoU超过阈值就去除（不考虑类别）
            if iou > iou_threshold:
                should_keep = False
                break
        
        if should_keep:
            keep_mask[idx] = True
    
    # 返回保留的索引（原始顺序）
    return np.where(keep_mask)[0].tolist()


def calculate_iou(box1: np.ndarray, box2: np.ndarray) -> float:
    """
    计算两个边界框的IoU
    
    Args:
        box1: 第一个边界框 [x1, y1, x2, y2]
        box2: 第二个边界框 [x1, y1, x2, y2]
        
    Returns:
        IoU值 (0-1)
    """
    x1_min, y1_min, x1_max, y1_max = box1
    x2_min, y2_min, x2_max, y2_max = box2
    
    # 计算交集
    inter_x_min = max(x1_min, x2_min)
    inter_y_min = max(y1_min, y2_min)
    inter_x_max = min(x1_max, x2_max)
    inter_y_max = min(y1_max, y2_max)
    
    if inter_x_max <= inter_x_min or inter_y_max <= inter_y_min:
        return 0.0
    
    inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)
    
    # 计算并集
    box1_area = (x1_max - x1_min) * (y1_max - y1_min)
    box2_area = (x2_max - x2_min) * (y2_max - y2_min)
    union_area = box1_area + box2_area - inter_area
    
    if union_area <= 0:
        return 0.0
    
    return inter_area / union_area


def copy_image_with_annotations(image_path: Path, images_dir: Path, draws_dir: Path, predictions, class_names: List[str], draw_boxes: bool = False, keep_indices: List[int] = None) -> None:
    """
    复制图像并绘制标注框
    
    Args:
        image_path: 原图像路径
        images_dir: 图像输出目录
        draws_dir: 绘制图像输出目录
        predictions: YOLO预测结果
        class_names: 类别名称列表
        draw_boxes: 是否绘制检测框，默认为False
        keep_indices: 需要保留的框索引列表，如果为None则保留所有
    """
    # 复制原图
    output_image_path = images_dir / image_path.name
    shutil.copy2(image_path, output_image_path)
    
    # 如果不需要绘制检测框，直接返回
    if not draw_boxes:
        return
    
    # 读取图像用于绘制标注
    img = cv2.imread(str(image_path))
    if img is None:
        print(f"⚠️  无法读取图像: {image_path}")
        return
    
    # 绘制预测框
    for result in predictions:
        if result.boxes is not None:
            boxes = result.boxes
            # 确定要处理的索引
            indices = keep_indices if keep_indices is not None else list(range(len(boxes)))
            
            for i in indices:
                # 获取边界框坐标
                box = boxes.xyxy[i].cpu().numpy()  # [x1, y1, x2, y2]
                conf = boxes.conf[i].cpu().numpy()  # 置信度
                cls = int(boxes.cls[i].cpu().numpy())  # 类别ID
                
                # 绘制边界框
                x1, y1, x2, y2 = map(int, box)
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # 绘制标签
                label = f"{class_names[cls]}: {conf:.2f}"
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
                cv2.rectangle(img, (x1, y1 - label_size[1] - 10), (x1 + label_size[0], y1), (0, 255, 0), -1)
                cv2.putText(img, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
    
    # 保存带标注的图像到draws目录
    annotated_image_path = draws_dir / f"annotated_{image_path.name}"
    cv2.imwrite(str(annotated_image_path), img)


def process_batch_results(batch_results, batch_image_files, class_names, iou_threshold: float = 0.3):
    """
    处理批量推理结果，应用去重等后处理
    
    Args:
        batch_results: YOLO批量推理结果列表（每个元素是一个Results对象，对应一张图像）
        batch_image_files: 对应的图像文件列表
        class_names: 类别名称字典
        iou_threshold: IoU阈值用于去重
        
    Returns:
        processed_results: 处理后的结果列表，每个元素包含 (image_file, result, keep_indices)
    """
    processed_results = []
    
    for image_file, result in zip(batch_image_files, batch_results):
        # 对每个结果应用NMS去除重复检测
        keep_indices = None
        if result.boxes is not None and len(result.boxes) > 0:
            boxes_xyxy = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()
            classes = result.boxes.cls.cpu().numpy()
            
            # 过滤重复检测
            original_count = len(boxes_xyxy)
            keep_indices = filter_duplicate_detections(boxes_xyxy, confidences, classes, iou_threshold=iou_threshold)
            
            if len(keep_indices) < original_count:
                removed_count = original_count - len(keep_indices)
                print(f"   🔍 去重: {original_count} -> {len(keep_indices)} (去除 {removed_count} 个重复检测)")
        
        processed_results.append({
            'image_file': image_file,
            'result': result,
            'keep_indices': keep_indices
        })
    
    return processed_results


def run_inference(model_path: str, input_dir: str, output_dir: str, conf_threshold: float = 0.25, draw_boxes: bool = False, batch_size: int = 16) -> None:
    """
    运行推理测试
    
    Args:
        model_path: 模型文件路径
        input_dir: 输入图像目录
        output_dir: 输出目录
        conf_threshold: 置信度阈值
        draw_boxes: 是否绘制检测框，默认为False
        batch_size: 批量推理大小，默认为16
    """
    print("🚀 YOLO模型推理测试")
    print("=" * 60)
    
    # 检查模型文件
    model_file = Path(model_path)
    if not model_file.exists():
        print(f"❌ 模型文件不存在: {model_path}")
        return
    
    print(f"✅ 模型文件: {model_file}")
    
    # 检查输入目录
    input_path = Path(input_dir)
    if not input_path.exists():
        print(f"❌ 输入目录不存在: {input_dir}")
        return
    
    # 查找图像文件
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
    image_files = []
    for ext in image_extensions:
        image_files.extend(input_path.glob(f"*{ext}"))
        image_files.extend(input_path.glob(f"*{ext.upper()}"))
    
    # 去重处理（Windows文件系统不区分大小写，可能重复）
    image_files = list(set(image_files))
    
    if not image_files:
        print(f"❌ 在 {input_dir} 中未找到图像文件")
        return
    
    print(f"📄 找到 {len(image_files)} 个图像文件")
    print(f"📦 批量大小: {batch_size}")
    
    # 创建输出目录
    images_dir, labels_dir, draws_dir = create_output_directories(output_dir)
    
    # 加载模型
    try:
        model = YOLO(str(model_file))
        print(f"✅ 成功加载模型")
        
        # 获取类别名称
        class_names = model.names
        print(f"📋 模型类别数: {len(class_names)}")
        print(f"📋 类别名称: {list(class_names.values())}")
        
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        return
    
    print("=" * 60)
    
    # 将图像文件分批
    total_batches = (len(image_files) + batch_size - 1) // batch_size
    print(f"📦 将处理 {total_batches} 个批次")
    print("=" * 60)
    
    # 运行批量推理
    success_count = 0
    total_detections = 0
    
    for batch_idx in range(total_batches):
        start_idx = batch_idx * batch_size
        end_idx = min(start_idx + batch_size, len(image_files))
        batch_image_files = image_files[start_idx:end_idx]
        batch_num = batch_idx + 1
        
        print(f"\n📦 批次 [{batch_num}/{total_batches}] 处理 {len(batch_image_files)} 张图像")
        print("-" * 60)
        
        try:
            # 准备图像路径列表（字符串）
            image_paths = [str(img_file) for img_file in batch_image_files]
            
            # 批量推理
            batch_results = model(image_paths, conf=conf_threshold, verbose=False)
            
            # 处理批量结果（去重等）
            processed_results = process_batch_results(batch_results, batch_image_files, class_names, iou_threshold=0.3)
            
            # 处理每张图像的结果
            for proc_result in processed_results:
                image_file = proc_result['image_file']
                result = proc_result['result']
                keep_indices = proc_result['keep_indices']
                
                image_name = image_file.stem
                print(f"  [{batch_image_files.index(image_file) + 1}/{len(batch_image_files)}] {image_file.name}")
                
                # 统计检测数量
                detections = 0
                if result.boxes is not None:
                    if keep_indices is not None:
                        detections = len(keep_indices)
                    else:
                        detections = len(result.boxes)
                
                # 如果第一次检测没有目标，尝试单独重新检测
                if detections == 0:
                    print(f"   ⚠️  批量检测未发现目标，尝试单独重新检测...")
                    try:
                        retry_results = model(str(image_file), conf=conf_threshold, verbose=False)
                        retry_processed = process_batch_results(retry_results, [image_file], class_names, iou_threshold=0.3)
                        
                        if retry_processed:
                            proc_result = retry_processed[0]
                            result = proc_result['result']
                            keep_indices = proc_result['keep_indices']
                            
                            # 重新统计
                            detections = 0
                            if result.boxes is not None:
                                if keep_indices is not None:
                                    detections = len(keep_indices)
                                else:
                                    detections = len(result.boxes)
                            
                            if detections == 0:
                                print(f"   ⚠️  警告: 重新检测后仍未发现目标！图像可能无目标或置信度阈值过高")
                            else:
                                print(f"   ✅ 重新检测成功，检测到 {detections} 个目标")
                    except Exception as e:
                        print(f"   ❌ 重新检测失败: {e}")
                
                # 保存YOLO格式标签（将单个result包装成列表以兼容原函数）
                save_yolo_labels([result], labels_dir, image_name, list(class_names.values()), keep_indices=keep_indices)
                
                # 复制图像并绘制标注（将单个result包装成列表以兼容原函数）
                copy_image_with_annotations(image_file, images_dir, draws_dir, [result], list(class_names.values()), draw_boxes=draw_boxes, keep_indices=keep_indices)
                
                total_detections += detections
                if detections > 0:
                    print(f"   ✅ 检测到 {detections} 个目标")
                success_count += 1
        
        except Exception as e:
            print(f"   ❌ 批次处理失败: {e}")
            # 如果批量处理失败，尝试逐个处理
            print(f"   🔄 尝试逐个处理该批次图像...")
            for image_file in batch_image_files:
                try:
                    results = model(str(image_file), conf=conf_threshold, verbose=False)
                    processed_results = process_batch_results(results, [image_file], class_names, iou_threshold=0.3)
                    
                    if processed_results:
                        proc_result = processed_results[0]
                        result = proc_result['result']
                        keep_indices = proc_result['keep_indices']
                        
                        image_name = image_file.stem
                        save_yolo_labels([result], labels_dir, image_name, list(class_names.values()), keep_indices=keep_indices)
                        
                        copy_image_with_annotations(image_file, images_dir, draws_dir, [result], list(class_names.values()), draw_boxes=draw_boxes, keep_indices=keep_indices)
                        
                        detections = 0
                        if result.boxes is not None:
                            if keep_indices is not None:
                                detections = len(keep_indices)
                            else:
                                detections = len(result.boxes)
                        
                        total_detections += detections
                        success_count += 1
                        print(f"   ✅ {image_file.name}: 检测到 {detections} 个目标")
                except Exception as e2:
                    print(f"   ❌ {image_file.name}: 处理失败: {e2}")
        
        print("-" * 60)
    
    # 输出统计结果
    print(f"\n📊 推理完成!")
    print(f"   成功处理: {success_count}/{len(image_files)} 个文件")
    print(f"   总检测数: {total_detections} 个目标")
    print(f"   平均每图: {total_detections/len(image_files):.1f} 个目标")
    print(f"   输出目录: {output_dir}")
    
    # 保存类别映射文件
    classes_file = Path(output_dir) / "classes.txt"
    with open(classes_file, 'w', encoding='utf-8') as f:
        for idx, name in class_names.items():
            f.write(f"{name}\n")
    print(f"   类别文件: {classes_file}")


def main():
    parser = argparse.ArgumentParser(description="YOLO模型推理测试")
    
    parser.add_argument(
        "--model", "-m",
        type=str,
        required=True,
        help="模型文件路径 (如: best_goldenshovel_v1.pt)"
    )
    
    parser.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="输入图像目录"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        required=True,
        help="输出目录"
    )
    
    parser.add_argument(
        "--conf", "-c",
        type=float,
        default=0.25,
        help="置信度阈值 (默认: 0.25)"
    )
    
    parser.add_argument(
        "--draw",
        action="store_true",
        dest="draw",
        default=False,
        help="绘制检测框 (默认: 不绘制检测框)"
    )
    
    parser.add_argument(
        "--batch-size", "-b",
        type=int,
        default=16,
        help="批量推理大小 (默认: 16，越大速度越快但占用内存越多)"
    )
    
    args = parser.parse_args()
    
    run_inference(
        model_path=args.model,
        input_dir=args.input,
        output_dir=args.output,
        conf_threshold=args.conf,
        draw_boxes=args.draw,
        batch_size=args.batch_size
    )


if __name__ == "__main__":
    main()
