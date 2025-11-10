import argparse
import json
import os
import shutil
import yaml
from pathlib import Path
from typing import Dict, List, Tuple


def load_labelme_json(json_path: Path) -> Dict:
    """
    加载 Labelme JSON 文件
    
    Args:
        json_path: JSON 文件路径
        
    Returns:
        JSON 数据字典
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def extract_image_info(labelme_data: Dict) -> Tuple[int, int]:
    """
    从 Labelme 数据中提取图像尺寸
    
    Args:
        labelme_data: Labelme JSON 数据
        
    Returns:
        (width, height) 元组
    """
    # Labelme 格式中图像尺寸信息
    if 'imageWidth' in labelme_data and 'imageHeight' in labelme_data:
        return labelme_data['imageWidth'], labelme_data['imageHeight']
    elif 'imageData' in labelme_data:
        # 如果有 imageData，尝试从 base64 数据推断尺寸
        import base64
        from PIL import Image
        import io
        
        try:
            image_data = base64.b64decode(labelme_data['imageData'])
            image = Image.open(io.BytesIO(image_data))
            return image.size  # (width, height)
        except:
            pass
    
    # 默认尺寸（如果无法获取）
    return 1920, 1080


def convert_polygon_to_yolo(polygon_points: List[List[float]], img_width: int, img_height: int) -> List[float]:
    """
    将多边形转换为 YOLO 格式的边界框
    
    Args:
        polygon_points: 多边形顶点坐标列表 [[x1,y1], [x2,y2], ...]
        img_width: 图像宽度
        img_height: 图像高度
        
    Returns:
        YOLO 格式的归一化坐标 [center_x, center_y, width, height]
    """
    # 计算多边形的边界框
    x_coords = [point[0] for point in polygon_points]
    y_coords = [point[1] for point in polygon_points]
    
    x_min = min(x_coords)
    x_max = max(x_coords)
    y_min = min(y_coords)
    y_max = max(y_coords)
    
    # 计算中心点和宽高
    center_x = (x_min + x_max) / 2
    center_y = (y_min + y_max) / 2
    width = x_max - x_min
    height = y_max - y_min
    
    # 归一化
    norm_center_x = center_x / img_width
    norm_center_y = center_y / img_height
    norm_width = width / img_width
    norm_height = height / img_height
    
    return [norm_center_x, norm_center_y, norm_width, norm_height]


def convert_rectangle_to_yolo(rectangle_points: List[List[float]], img_width: int, img_height: int) -> List[float]:
    """
    将矩形转换为 YOLO 格式
    
    Args:
        rectangle_points: 矩形顶点坐标 [[x1,y1], [x2,y2]]
        img_width: 图像宽度
        img_height: 图像高度
        
    Returns:
        YOLO 格式的归一化坐标 [center_x, center_y, width, height]
    """
    x1, y1 = rectangle_points[0]
    x2, y2 = rectangle_points[1]
    
    # 计算中心点和宽高
    center_x = (x1 + x2) / 2
    center_y = (y1 + y2) / 2
    width = abs(x2 - x1)
    height = abs(y2 - y1)
    
    # 归一化
    norm_center_x = center_x / img_width
    norm_center_y = center_y / img_height
    norm_width = width / img_width
    norm_height = height / img_height
    
    return [norm_center_x, norm_center_y, norm_width, norm_height]


def convert_labelme_to_yolo(json_path: Path, class_mapping: Dict[str, int]) -> List[str]:
    """
    将单个 Labelme JSON 文件转换为 YOLO 格式
    
    Args:
        json_path: JSON 文件路径
        class_mapping: 类别名称到索引的映射
        
    Returns:
        YOLO 格式的标注行列表
    """
    labelme_data = load_labelme_json(json_path)
    img_width, img_height = extract_image_info(labelme_data)
    
    yolo_lines = []
    
    # 处理每个标注对象
    for shape in labelme_data.get('shapes', []):
        label = shape['label']
        shape_type = shape['shape_type']
        points = shape['points']
        
        # 检查类别是否在映射中
        if label not in class_mapping:
            print(f"⚠️  警告: 类别 '{label}' 不在类别映射中，跳过")
            continue
        
        class_id = class_mapping[label]
        
        if shape_type == 'polygon':
            # 多边形标注
            normalized_points = convert_polygon_to_yolo(points, img_width, img_height)
            yolo_line = f"{class_id} " + " ".join([f"{coord:.6f}" for coord in normalized_points])
            yolo_lines.append(yolo_line)
            
        elif shape_type == 'rectangle':
            # 矩形标注
            normalized_coords = convert_rectangle_to_yolo(points, img_width, img_height)
            yolo_line = f"{class_id} " + " ".join([f"{coord:.6f}" for coord in normalized_coords])
            yolo_lines.append(yolo_line)
            
        elif shape_type == 'point':
            # 点标注（转换为小矩形）
            x, y = points[0]
            # 创建一个小矩形（5x5像素）
            small_size = 5
            x1 = x - small_size/2
            y1 = y - small_size/2
            x2 = x + small_size/2
            y2 = y + small_size/2
            
            normalized_coords = convert_rectangle_to_yolo([[x1, y1], [x2, y2]], img_width, img_height)
            yolo_line = f"{class_id} " + " ".join([f"{coord:.6f}" for coord in normalized_coords])
            yolo_lines.append(yolo_line)
            
        else:
            print(f"⚠️  警告: 不支持的形状类型 '{shape_type}'，跳过")
    
    return yolo_lines


def load_class_mapping_from_file(classes_file_path: str) -> Dict[str, int]:
    """
    从 classes.txt 文件加载类别映射
    
    Args:
        classes_file_path: classes.txt 文件路径
        
    Returns:
        类别名称到索引的映射字典，如果文件不存在或为空则返回 None
    """
    classes_file = Path(classes_file_path)
    
    if not classes_file.exists():
        print(f"⚠️  警告: Classes 文件不存在: {classes_file_path}")
        print("   将根据 Labelme 标签文件自动生成类别映射")
        return None
    
    print(f"Loading class mapping from: {classes_file}")
    
    with open(classes_file, 'r', encoding='utf-8') as f:
        class_names = [line.strip() for line in f if line.strip()]
    
    if not class_names:
        print(f"⚠️  警告: Classes 文件为空: {classes_file_path}")
        print("   将根据 Labelme 标签文件自动生成类别映射")
        return None
    
    # 创建映射（按文件中的顺序）
    class_mapping = {name: idx for idx, name in enumerate(class_names)}
    
    print(f"Loaded {len(class_mapping)} classes:")
    for idx, name in enumerate(class_names):
        print(f"   {idx}: {name}")
    
    return class_mapping


def scan_labels_from_labelme(labelme_dir: Path) -> set:
    """
    扫描所有 JSON 文件，提取所有标签
    
    Args:
        labelme_dir: Labelme 标注目录
        
    Returns:
        所有标签的集合
    """
    all_labels = set()
    
    # 扫描所有 JSON 文件
    for json_file in labelme_dir.glob("*.json"):
        try:
            labelme_data = load_labelme_json(json_file)
            for shape in labelme_data.get('shapes', []):
                all_labels.add(shape['label'])
        except Exception as e:
            print(f"⚠️  警告: 无法读取文件 {json_file}: {e}")
    
    return all_labels


def create_class_mapping(labelme_dir: Path) -> Dict[str, int]:
    """
    扫描所有 JSON 文件，创建类别映射
    
    Args:
        labelme_dir: Labelme 标注目录
        
    Returns:
        类别名称到索引的映射字典
    """
    all_labels = scan_labels_from_labelme(labelme_dir)
    
    # 创建映射（按字典顺序排序）
    sorted_labels = sorted(list(all_labels), key=str.lower)  # 不区分大小写的字典排序
    class_mapping = {label: idx for idx, label in enumerate(sorted_labels)}
    
    return class_mapping


def save_class_mapping_to_file(class_mapping: Dict[str, int], classes_file_path: str) -> bool:
    """
    保存类别映射到 classes.txt 文件
    
    Args:
        class_mapping: 类别映射字典
        classes_file_path: classes.txt 文件路径
        
    Returns:
        是否成功保存
    """
    try:
        classes_file = Path(classes_file_path)
        # 确保目录存在
        classes_file.parent.mkdir(parents=True, exist_ok=True)
        
        # 按索引排序获取类别列表
        sorted_classes = [label for idx, label in sorted([(idx, label) for label, idx in class_mapping.items()])]
        
        # 写入类别列表
        with open(classes_file, 'w', encoding='utf-8') as f:
            for label in sorted_classes:
                f.write(f"{label}\n")
        
        print(f"✅ 已保存 classes.txt 文件: {classes_file}")
        print(f"   总类别数: {len(sorted_classes)}")
        return True
    except Exception as e:
        print(f"⚠️  警告: 保存 classes.txt 文件失败: {e}")
        return False


def merge_and_update_class_mapping(existing_class_mapping: Dict[str, int], labelme_dir: Path, classes_file_path: str = None) -> Dict[str, int]:
    """
    合并现有类别映射和从 Labelme 文件中扫描到的类别，并更新 classes.txt 文件
    
    Args:
        existing_class_mapping: 现有的类别映射
        labelme_dir: Labelme 标注目录
        classes_file_path: classes.txt 文件路径（可选，如果提供则更新该文件）
        
    Returns:
        更新后的类别名称到索引的映射字典
    """
    # 扫描 Labelme 文件中的所有标签
    labelme_labels = scan_labels_from_labelme(labelme_dir)
    
    # 获取现有类别列表
    existing_classes = set(existing_class_mapping.keys())
    
    # 找出新类别（在 Labelme 中但不在现有类别中）
    new_labels = labelme_labels - existing_classes
    
    if new_labels:
        print(f"发现 {len(new_labels)} 个新类别，将添加到类别列表中:")
        for label in sorted(new_labels, key=str.lower):
            print(f"   + {label}")
        
        # 合并所有类别
        all_classes = existing_classes | new_labels
        
        # 对合并后的类别列表进行排序
        sorted_classes = sorted(list(all_classes), key=str.lower)
        
        # 创建新的类别映射
        updated_mapping = {label: idx for idx, label in enumerate(sorted_classes)}
        
        # 如果提供了 classes.txt 路径，更新文件
        if classes_file_path:
            save_class_mapping_to_file(updated_mapping, classes_file_path)
            print(f"   总类别数: {len(sorted_classes)} (原有: {len(existing_classes)}, 新增: {len(new_labels)})")
        
        return updated_mapping
    else:
        print("所有标签都已存在于类别列表中，无需更新")
        # 即使没有新标签，如果提供了 classes_file_path，也确保文件是最新的
        if classes_file_path:
            save_class_mapping_to_file(existing_class_mapping, classes_file_path)
        return existing_class_mapping


def find_corresponding_image(json_path: Path, image_dir: Path = None) -> Path:
    """
    查找对应的图像文件
    
    Args:
        json_path: JSON文件路径
        image_dir: 图像目录，如果为None则在JSON文件同目录查找
        
    Returns:
        图像文件路径，如果未找到则返回None
    """
    json_stem = json_path.stem
    
    # 确定图像目录
    if image_dir is None:
        image_dir = json_path.parent
    
    # 常见的图像扩展名
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
    
    for ext in image_extensions:
        image_path = image_dir / f"{json_stem}{ext}"
        if image_path.exists():
            return image_path
    
    return None


def copy_image_to_output(json_path: Path, output_dir: Path, image_dir: Path = None) -> bool:
    """
    将对应的图像文件拷贝到输出目录
    
    Args:
        json_path: JSON文件路径
        output_dir: 输出目录
        image_dir: 图像目录
        
    Returns:
        是否成功拷贝
    """
    try:
        # 查找对应的图像文件
        image_path = find_corresponding_image(json_path, image_dir)
        
        if image_path is None:
            print(f"⚠️  未找到对应图像: {json_path.name}")
            return False
        
        # 创建输出目录
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 拷贝图像文件
        output_image_path = output_dir / image_path.name
        shutil.copy2(image_path, output_image_path)
        
        print(f"✅ 图像拷贝成功: {image_path.name}")
        return True
        
    except Exception as e:
        print(f"❌ 图像拷贝失败 {json_path.name}: {e}")
        return False


def update_data_yaml(data_yaml_path: Path, class_mapping: Dict[str, int]) -> bool:
    """
    更新 data.yaml 文件中的 names 配置
    
    Args:
        data_yaml_path: data.yaml 文件路径
        class_mapping: 类别名称到索引的映射
        
    Returns:
        是否成功更新
    """
    try:
        # 读取现有的 data.yaml
        if data_yaml_path.exists():
            with open(data_yaml_path, 'r', encoding='utf-8') as f:
                data_config = yaml.safe_load(f)
        else:
            data_config = {}
        
        # 更新 names 配置
        names_dict = {}
        for label, idx in class_mapping.items():
            names_dict[idx] = label
        
        data_config['names'] = names_dict
        
        # 保存更新后的配置
        with open(data_yaml_path, 'w', encoding='utf-8') as f:
            yaml.dump(data_config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
        
        print(f"Successfully updated data.yaml: {data_yaml_path}")
        print("Updated names configuration:")
        for idx, label in names_dict.items():
            print(f"   {idx}: {label}")
        
        return True
        
    except Exception as e:
        print(f"Failed to update data.yaml: {e}")
        return False


def convert_directory(input_dir: str, output_dir: str, class_mapping: Dict[str, int] = None, data_yaml_path: str = None, image_dir: str = None, classes_file_path: str = None):
    """
    转换整个目录的 Labelme 标注为 YOLO 格式
    
    Args:
        input_dir: 输入目录（包含 JSON 文件）
        output_dir: 输出目录（保存 YOLO 格式文件）
        class_mapping: 类别映射，如果为 None 则自动创建
        data_yaml_path: data.yaml 文件路径，如果提供则自动更新 names 配置
        image_dir: 图像文件目录，如果为None则在JSON文件同目录查找
        classes_file_path: classes.txt 文件路径（可选，如果提供且存在新类别则更新该文件）
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    if not input_path.exists():
        print(f"Error: Input directory does not exist: {input_dir}")
        return
    
    # 创建输出目录
    output_path.mkdir(parents=True, exist_ok=True)
    
    label_output_dir = output_path / "labels"
    label_output_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 标签输出目录: {label_output_dir}")

    # 默认启用图片拷贝，创建images子目录
    images_output_dir = output_path / "images"
    images_output_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 图像输出目录: {images_output_dir}")
    
    # 查找所有 JSON 文件
    json_files = list(input_path.glob("*.json"))
    
    if not json_files:
        print(f"Error: No JSON files found in directory {input_dir}")
        return
    
    print(f"Found {len(json_files)} JSON files")
    
    # 如果没有提供类别映射或加载失败，自动创建
    if class_mapping is None:
        print("Creating class mapping automatically from Labelme files...")
        class_mapping = create_class_mapping(input_path)
        print(f"Auto-created {len(class_mapping)} classes from Labelme annotations")
        
        # 如果提供了 classes.txt 路径，保存到该文件
        if classes_file_path:
            save_class_mapping_to_file(class_mapping, classes_file_path)
    else:
        # 如果提供了类别映射，检查是否有新类别需要添加
        print("Checking for new labels in Labelme files...")
        class_mapping = merge_and_update_class_mapping(class_mapping, input_path, classes_file_path)
    
    print("Class mapping:")
    for label, idx in class_mapping.items():
        print(f"   {idx}: {label}")
    
    # 如果提供了 data.yaml 路径，更新其 names 配置
    if data_yaml_path:
        data_yaml_file = Path(data_yaml_path)
        if update_data_yaml(data_yaml_file, class_mapping):
            print("data.yaml has been automatically updated")
        else:
            print("Warning: data.yaml update failed, please check manually")
    
    print("=" * 60)
    
    success_count = 0
    image_copy_count = 0
    
    for i, json_file in enumerate(json_files, 1):
        print(f"[{i}/{len(json_files)}] Processing: {json_file.name}")
        
        try:
            # 转换标注
            yolo_lines = convert_labelme_to_yolo(json_file, class_mapping)
            
            # 生成输出文件名（.txt）
            label_output_file = label_output_dir / f"{json_file.stem}.txt"
            
            # 保存 YOLO 格式文件
            with open(label_output_file, 'w', encoding='utf-8') as f:
                for line in yolo_lines:
                    f.write(line + '\n')
            
            print(f"   Success: {len(yolo_lines)} annotations -> {label_output_file.name}")
            success_count += 1
            
            # 默认拷贝对应的图像文件
            if copy_image_to_output(json_file, images_output_dir, Path(image_dir) if image_dir else None):
                image_copy_count += 1
            
        except Exception as e:
            print(f"   Error: {e}")
        
        print("-" * 40)
    
    print(f"\nConversion completed!")
    print(f"Successfully converted: {success_count}/{len(json_files)} files")
    print(f"Successfully copied: {image_copy_count}/{len(json_files)} images")
    print(f"Output directory: {output_path}")
    
    # 保存类别映射文件（按字典顺序排序）
    mapping_file = output_path / "classes.txt"
    with open(mapping_file, 'w', encoding='utf-8') as f:
        # 按索引排序输出类别名称
        for idx in sorted(class_mapping.values()):
            label = next(label for label, i in class_mapping.items() if i == idx)
            f.write(f"{label}\n")
    print(f"Class mapping saved to: {mapping_file}")


def main():
    parser = argparse.ArgumentParser(description="将 Labelme JSON 标注转换为 YOLO 格式")
    parser.add_argument("--input", "-i", type=str, required=True, help="输入目录（包含 JSON 文件）")
    parser.add_argument("--output", "-o", type=str, required=True, help="输出目录（保存 YOLO 格式文件）")
    parser.add_argument("--classes", "-c", type=str, help="classes.txt 文件路径（可选，每行一个类别名，按顺序分配索引）")
    parser.add_argument("--data-yaml", "-d", type=str, help="data.yaml 文件路径（可选，自动更新 names 配置）")
    parser.add_argument("--image-dir", type=str, help="图像文件目录路径（可选，如果未指定则在JSON文件同目录查找）")
    
    args = parser.parse_args()
    
    print("Labelme to YOLO Format Converter")
    print("=" * 60)
    
    # 加载类别映射（如果提供）
    class_mapping = None
    classes_file_path = None
    if args.classes:
        classes_file_path = args.classes
        class_mapping = load_class_mapping_from_file(args.classes)
        # 如果文件不存在或为空，class_mapping 为 None，将在 convert_directory 中自动生成
    
    convert_directory(
        input_dir=args.input, 
        output_dir=args.output, 
        class_mapping=class_mapping, 
        data_yaml_path=args.data_yaml,
        image_dir=args.image_dir,
        classes_file_path=classes_file_path
    )


if __name__ == "__main__":
    main()
