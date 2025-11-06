#!/usr/bin/env python3
"""
YOLO标签转Labelme格式转换脚本
将YOLO格式的txt标签文件转换为Labelme格式的JSON文件
"""

import argparse
import json
import os
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import cv2
import numpy as np


def load_class_names(class_file: str) -> Dict[int, str]:
    """
    加载类别名称文件
    
    Args:
        class_file: 类别文件路径
        
    Returns:
        类别ID到名称的映射字典
    """
    class_names = {}
    try:
        with open(class_file, 'r', encoding='utf-8') as f:
            for idx, line in enumerate(f):
                class_name = line.strip()
                if class_name:
                    class_names[idx] = class_name
        print(f"✅ 加载了 {len(class_names)} 个类别")
        return class_names
    except FileNotFoundError:
        print(f"⚠️  类别文件不存在: {class_file}")
        return {}
    except Exception as e:
        print(f"❌ 加载类别文件失败: {e}")
        return {}


def parse_yolo_line(line: str) -> Optional[Tuple[int, float, float, float, float]]:
    """
    解析YOLO格式的一行数据
    
    Args:
        line: YOLO格式的行数据
        
    Returns:
        (class_id, x_center, y_center, width, height) 或 None
    """
    try:
        parts = line.strip().split()
        if len(parts) != 5:
            return None
        
        class_id = int(parts[0])
        x_center = float(parts[1])
        y_center = float(parts[2])
        width = float(parts[3])
        height = float(parts[4])
        
        return (class_id, x_center, y_center, width, height)
    except (ValueError, IndexError):
        return None


def yolo_to_labelme_bbox(yolo_coords: Tuple[float, float, float, float], 
                        img_width: int, img_height: int) -> List[List[float]]:
    """
    将YOLO格式的边界框转换为Labelme格式的多边形点
    
    Args:
        yolo_coords: YOLO格式坐标 (x_center, y_center, width, height)
        img_width: 图像宽度
        img_height: 图像高度
        
    Returns:
        Labelme格式的多边形点列表 [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    """
    x_center, y_center, width, height = yolo_coords
    
    # 转换为绝对坐标
    x_center_abs = x_center * img_width
    y_center_abs = y_center * img_height
    width_abs = width * img_width
    height_abs = height * img_height
    
    # 计算边界框的四个角点
    x1 = x_center_abs - width_abs / 2
    y1 = y_center_abs - height_abs / 2
    x2 = x_center_abs + width_abs / 2
    y2 = y_center_abs + height_abs / 2
    
    # 确保坐标在图像范围内
    x1 = max(0, min(x1, img_width))
    y1 = max(0, min(y1, img_height))
    x2 = max(0, min(x2, img_width))
    y2 = max(0, min(y2, img_height))
    
    # 返回矩形的四个角点（顺时针）
    return [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]


def get_image_size(image_path: str) -> Tuple[int, int]:
    """
    获取图像尺寸
    
    Args:
        image_path: 图像文件路径
        
    Returns:
        (width, height)
    """
    try:
        img = cv2.imread(image_path)
        if img is not None:
            height, width = img.shape[:2]
            return width, height
        else:
            print(f"⚠️  无法读取图像: {image_path}")
            return 640, 640  # 默认尺寸
    except Exception as e:
        print(f"❌ 读取图像失败 {image_path}: {e}")
        return 640, 640  # 默认尺寸


def convert_yolo_to_labelme(txt_file: str, 
                           image_path: str,
                           class_names: Dict[int, str],
                           output_dir: str) -> bool:
    """
    将单个YOLO标签文件转换为Labelme格式
    
    Args:
        txt_file: YOLO标签文件路径
        image_path: 对应的图像文件路径
        class_names: 类别名称映射
        output_dir: 输出目录
        
    Returns:
        是否转换成功
    """
    try:
        # 获取图像尺寸
        img_width, img_height = get_image_size(image_path)
        
        # 读取YOLO标签
        shapes = []
        with open(txt_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                parsed = parse_yolo_line(line)
                if parsed is None:
                    print(f"⚠️  跳过无效行 {txt_file}:{line_num}: {line}")
                    continue
                
                class_id, x_center, y_center, width, height = parsed
                
                # 获取类别名称
                class_name = class_names.get(class_id, f"class_{class_id}")
                
                # 转换为Labelme格式的多边形
                points = yolo_to_labelme_bbox(
                    (x_center, y_center, width, height), 
                    img_width, img_height
                )
                
                # 创建Labelme形状对象
                shape = {
                    "label": class_name,
                    "points": points,
                    "group_id": None,
                    "shape_type": "polygon",
                    "flags": {}
                }
                shapes.append(shape)
        
        # 创建Labelme JSON结构
        labelme_data = {
            "version": "5.0.1",
            "flags": {},
            "shapes": shapes,
            "imagePath": os.path.basename(image_path),
            "imageData": None,
            "imageHeight": img_height,
            "imageWidth": img_width
        }
        
        # 保存JSON文件
        txt_path = Path(txt_file)
        json_filename = txt_path.stem + ".json"
        output_path = Path(output_dir) / json_filename
        
        # 确保输出目录存在
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(labelme_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 转换完成: {txt_file} -> {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ 转换失败 {txt_file}: {e}")
        return False


def find_corresponding_image(txt_file: str, image_dir: str) -> Optional[str]:
    """
    查找对应的图像文件
    
    Args:
        txt_file: 标签文件路径
        image_dir: 图像目录
        
    Returns:
        图像文件路径或None
    """
    txt_path = Path(txt_file)
    txt_stem = txt_path.stem
    
    # 常见的图像扩展名
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
    
    for ext in image_extensions:
        image_path = Path(image_dir) / f"{txt_stem}{ext}"
        if image_path.exists():
            return str(image_path)
    
    return None


def convert_directory(input_dir: str, 
                     output_dir: str,
                     class_file: str,
                     image_dir: Optional[str] = None) -> None:
    """
    批量转换目录下的YOLO标签文件
    
    Args:
        input_dir: 输入目录（包含txt文件）
        output_dir: 输出目录
        class_file: 类别文件路径
        image_dir: 图像目录（如果为None，则使用input_dir的父目录）
    """
    input_path = Path(input_dir)
    if not input_path.exists():
        print(f"❌ 输入目录不存在: {input_dir}")
        return
    
    # 加载类别名称
    class_names = load_class_names(class_file)
    if not class_names:
        print("❌ 无法加载类别名称，转换终止")
        return
    
    # 确定图像目录
    if image_dir is None:
        # 尝试在输入目录的父目录中查找images子目录
        parent_dir = input_path.parent
        possible_image_dirs = [
            parent_dir / "images",
            parent_dir / "train" / "images",
            parent_dir / "val" / "images",
            parent_dir
        ]
        
        for img_dir in possible_image_dirs:
            if img_dir.exists():
                image_dir = str(img_dir)
                break
        
        if image_dir is None:
            print(f"❌ 无法找到图像目录")
            return
    
    print(f"📁 输入目录: {input_dir}")
    print(f"📁 输出目录: {output_dir}")
    print(f"📁 图像目录: {image_dir}")
    
    # 查找所有txt文件
    txt_files = list(input_path.glob("*.txt"))
    if not txt_files:
        print(f"❌ 在 {input_dir} 中未找到txt文件")
        return
    
    print(f"📄 找到 {len(txt_files)} 个txt文件")
    
    # 转换每个文件
    success_count = 0
    for txt_file in txt_files:
        # 查找对应的图像文件
        image_path = find_corresponding_image(str(txt_file), image_dir)
        if image_path is None:
            print(f"⚠️  未找到对应图像: {txt_file.name}")
            continue
        
        if convert_yolo_to_labelme(str(txt_file), image_path, class_names, output_dir):
            success_count += 1
    
    print(f"\n📊 转换完成: {success_count}/{len(txt_files)} 个文件成功")


def main():
    parser = argparse.ArgumentParser(
        description="将YOLO格式标签转换为Labelme格式JSON文件"
    )
    
    parser.add_argument(
        "input_dir",
        help="输入目录路径（包含YOLO格式的txt文件）"
    )
    
    parser.add_argument(
        "output_dir", 
        help="输出目录路径（保存Labelme格式的JSON文件）"
    )
    
    parser.add_argument(
        "--class-file",
        required=True,
        help="类别文件路径（每行一个类别名称）"
    )
    
    parser.add_argument(
        "--image-dir",
        help="图像文件目录路径（如果未指定，将自动查找）"
    )
    
    args = parser.parse_args()
    
    print("🔄 YOLO到Labelme转换工具")
    print("=" * 50)
    
    convert_directory(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        class_file=args.class_file,
        image_dir=args.image_dir
    )


if __name__ == "__main__":
    main()
