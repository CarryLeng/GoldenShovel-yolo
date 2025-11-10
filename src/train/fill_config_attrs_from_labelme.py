#!/usr/bin/env python3
"""
整合脚本：从 Labelme 标签文件中解析属性并按行分组，直接填充到配置文件中
不输出中间 JSON 文件，只打印处理结果
"""

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple, Set
from copy import deepcopy


def load_json_file(json_path: Path) -> Any:
    """加载 JSON 文件"""
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json_file(data: Any, json_path: Path):
    """保存 JSON 文件"""
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def extract_image_info(labelme_data: Dict) -> Tuple[int, int]:
    """
    从 Labelme 数据中提取图像尺寸
    
    Args:
        labelme_data: Labelme JSON 数据
        
    Returns:
        (width, height) 元组
    """
    if 'imageWidth' in labelme_data and 'imageHeight' in labelme_data:
        return labelme_data['imageWidth'], labelme_data['imageHeight']
    elif 'imageData' in labelme_data:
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


def get_shape_center(shape: Dict, img_width: int, img_height: int) -> Tuple[float, float]:
    """
    获取标注形状的中心点坐标
    
    Args:
        shape: Labelme 形状数据
        img_width: 图像宽度
        img_height: 图像高度
        
    Returns:
        (center_x, center_y) 归一化坐标
    """
    shape_type = shape['shape_type']
    points = shape['points']
    
    if shape_type == 'rectangle':
        # 矩形：取两个点的中心
        x1, y1 = points[0]
        x2, y2 = points[1]
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
    elif shape_type == 'polygon':
        # 多边形：计算所有点的平均值
        x_coords = [p[0] for p in points]
        y_coords = [p[1] for p in points]
        center_x = sum(x_coords) / len(x_coords)
        center_y = sum(y_coords) / len(y_coords)
    elif shape_type == 'point':
        # 点：直接使用点坐标
        center_x, center_y = points[0]
    else:
        # 其他类型：使用第一个点
        center_x, center_y = points[0] if points else (0, 0)
    
    # 归一化坐标
    norm_x = center_x / img_width
    norm_y = center_y / img_height
    
    return norm_x, norm_y


def group_by_rows(shapes: List[Dict], img_width: int, img_height: int, y_threshold: float = 0.01) -> List[List[Dict]]:
    """
    根据 y 坐标将标注分组为行
    
    Args:
        shapes: Labelme 形状列表
        img_width: 图像宽度
        img_height: 图像高度
        y_threshold: y 坐标差异阈值（归一化后的值），默认 0.01 (1%)
        
    Returns:
        分组后的行列表，每行是一个形状列表
    """
    # 计算每个形状的中心点 y 坐标
    shape_with_y = []
    for shape in shapes:
        _, center_y = get_shape_center(shape, img_width, img_height)
        shape_with_y.append((center_y, shape))
    
    # 按 y 坐标排序
    shape_with_y.sort(key=lambda x: x[0])
    
    # 分组：y 坐标相近的归为一行
    rows = []
    current_row = []
    current_row_y = None
    
    for y, shape in shape_with_y:
        if current_row_y is None:
            # 第一行
            current_row = [shape]
            current_row_y = y
        elif abs(y - current_row_y) <= y_threshold:
            # 属于当前行
            current_row.append(shape)
        else:
            # 新的一行
            rows.append(current_row)
            current_row = [shape]
            current_row_y = y
    
    # 添加最后一行
    if current_row:
        rows.append(current_row)
    
    return rows


def sort_row_by_x(row: List[Dict], img_width: int, img_height: int) -> List[Dict]:
    """
    对一行内的标注按 x 坐标排序（从左到右）
    
    Args:
        row: 一行的形状列表
        img_width: 图像宽度
        img_height: 图像高度
        
    Returns:
        按 x 坐标排序后的形状列表
    """
    shape_with_x = []
    for shape in row:
        center_x, _ = get_shape_center(shape, img_width, img_height)
        shape_with_x.append((center_x, shape))
    
    # 按 x 坐标排序
    shape_with_x.sort(key=lambda x: x[0])
    
    return [shape for _, shape in shape_with_x]


def organize_labelme_file(json_path: Path, y_threshold: float = 0.01) -> List[List[str]]:
    """
    整理单个 Labelme 文件，按行分组类别
    
    Args:
        json_path: Labelme JSON 文件路径
        y_threshold: y 坐标差异阈值（归一化后的值）
        
    Returns:
        二维数组，外层数组表示行，内层数组表示该行的类别名称
    """
    labelme_data = load_json_file(json_path)
    img_width, img_height = extract_image_info(labelme_data)
    
    # 获取所有形状
    shapes = labelme_data.get('shapes', [])
    
    if not shapes:
        return []
    
    # 按行分组
    rows = group_by_rows(shapes, img_width, img_height, y_threshold)
    
    # 整理结果：每行提取类别名称，并按 x 坐标排序
    result = []
    for row in rows:
        # 对行内标注按 x 坐标排序
        sorted_row = sort_row_by_x(row, img_width, img_height)
        # 提取类别名称
        row_classes = [shape['label'] for shape in sorted_row]
        result.append(row_classes)
    
    return result


def parse_value(value: str) -> Any:
    """
    解析值，支持数字、百分比、字符串等
    
    Args:
        value: 字符串值
        
    Returns:
        解析后的值（int, float, 或 str）
    """
    if not value or value.strip() == '':
        return 0
    
    value = value.strip()
    
    # 处理百分比
    if value.endswith('%'):
        try:
            return float(value[:-1]) / 100.0
        except:
            return value
    
    # 处理数字（整数或浮点数）
    try:
        if '.' in value:
            return float(value)
        else:
            return int(value)
    except:
        return value


def identify_attribute_row(row: List[str]) -> Optional[Dict[str, Any]]:
    """
    识别属性行，返回属性名和值列表
    
    Args:
        row: 一行数据，如 ["HP", "850", "1530", "2754", "4957"]
        
    Returns:
        包含属性名和值的字典，如果不是属性行则返回 None
    """
    if not row or len(row) < 2:
        return None
    
    first_item = row[0].strip()
    
    # 已知的属性名列表
    attribute_names = [
        'HP', 'ATK', 'AD', 'AP', 'PDEF', 'MDEF', 'ATK_SPD', 'LS',
        'CRIT', 'CRIT_DMG', 'DB', 'DR', 'AR', 'MP'
    ]
    
    # 检查第一个元素是否是属性名
    if first_item in attribute_names:
        # 提取属性值（跳过第一个元素）
        values = [parse_value(v) for v in row[1:]]
        return {
            'attribute': first_item,
            'values': values
        }
    
    # 特殊处理：AR 可能是 "1AR" 格式
    if 'AR' in first_item.upper():
        # 尝试提取 AR 值
        ar_match = re.search(r'(\d+)AR', first_item.upper())
        if ar_match:
            ar_value = int(ar_match.group(1))
            # 如果整行都是相同的 AR 值
            if all('AR' in str(v).upper() or str(v).strip() == '' for v in row[1:]):
                return {
                    'attribute': 'AR',
                    'values': [ar_value] * (len(row) - 1) if len(row) > 1 else [ar_value]
                }
    
    return None


def identify_synergy_row(row: List[str]) -> bool:
    """
    判断是否是羁绊行（所有元素都以 synergy_ 开头）
    
    Args:
        row: 一行数据
        
    Returns:
        是否是羁绊行
    """
    if not row:
        return False
    
    return all(item.strip().startswith('synergy_') for item in row if item.strip())


def identify_star_row(row: List[str]) -> bool:
    """
    判断是否是星级行（包含 *, **, ***, ****）
    
    Args:
        row: 一行数据
        
    Returns:
        是否是星级行
    """
    if not row:
        return False
    
    star_patterns = ['*', '**', '***', '****']
    return all(item.strip() in star_patterns for item in row if item.strip())


def fill_hero_config(hero_config: Dict, rows_data: List[List[str]], hero_name: str):
    """
    将按行分组的数据填充到英雄配置中
    
    Args:
        hero_config: 英雄配置字典
        rows_data: 按行分组的数据（二维数组）
        hero_name: 英雄名称
    """
    print(f"  解析 {len(rows_data)} 行数据...")
    
    # 处理每一行
    for row_idx, row in enumerate(rows_data, 1):
        if not row:
            continue
        
        # 识别羁绊行
        if identify_synergy_row(row):
            hero_config['synergy'] = [item.strip() for item in row if item.strip()]
            print(f"    行 {row_idx}: 设置 synergy = {hero_config['synergy']}")
            continue
        
        # 识别星级行（跳过，不用于配置）
        if identify_star_row(row):
            print(f"    行 {row_idx}: 跳过星级行")
            continue
        
        # 识别属性行
        attr_info = identify_attribute_row(row)
        if attr_info:
            attr_name = attr_info['attribute']
            values = attr_info['values']
            
            # 处理顶级属性（AR, MP）
            if attr_name in ['AR', 'MP']:
                if values:
                    # 使用第一个值（通常所有等级相同）
                    hero_config[attr_name] = values[0] if isinstance(values[0], (int, float)) else parse_value(str(values[0]))
                    print(f"    行 {row_idx}: 设置 {attr_name} = {hero_config[attr_name]}")
            else:
                # 处理等级属性（card_level_1, card_level_2, card_level_3）
                # 根据值的数量确定等级
                for level_idx, value in enumerate(values[:3], start=1):  # 最多3个等级
                    level_key = f'card_level_{level_idx}'
                    if level_key in hero_config:
                        # 确保值是数字类型
                        if isinstance(value, (int, float)):
                            hero_config[level_key][attr_name] = value
                        else:
                            hero_config[level_key][attr_name] = parse_value(str(value))
                        print(f"    行 {row_idx}: 设置 {level_key}.{attr_name} = {hero_config[level_key][attr_name]}")
        else:
            # 无法识别的行，打印出来
            print(f"    行 {row_idx}: ⚠️  无法识别: {row}")


def process_labelme_file(labelme_file: Path, config_file: Path, y_threshold: float, hero_name: Optional[str] = None) -> bool:
    """
    处理单个 Labelme 文件，直接填充到配置文件
    
    Args:
        labelme_file: Labelme JSON 文件路径
        config_file: 配置文件路径
        y_threshold: y 坐标差异阈值
        hero_name: 英雄名称（如果为 None，则从文件名推断）
        
    Returns:
        是否成功处理
    """
    print(f"\n处理文件: {labelme_file.name}")
    
    # 从 Labelme 文件按行分组
    rows_data = organize_labelme_file(labelme_file, y_threshold)
    
    if not rows_data:
        print(f"  ⚠️  警告: 未找到任何标签数据")
        return False
    
    # 打印解析结果（不保存到文件）
    print(f"  解析结果（按行分组）:")
    for idx, row in enumerate(rows_data, 1):
        print(f"    行 {idx}: {row}")
    
    # 确定英雄名称
    if hero_name is None:
        # 从文件名推断（如 aike_attrs.json -> yingxiong_aike）
        file_stem = labelme_file.stem
        # 移除可能的后缀（如 _attrs）
        hero_base = file_stem.replace('_attrs', '').replace('_rows', '')
        hero_name = f"yingxiong_{hero_base}"
    
    print(f"  英雄名称: {hero_name}")
    
    # 加载配置文件
    config_data = load_json_file(config_file)
    
    # 检查英雄是否存在
    if hero_name not in config_data:
        print(f"  ⚠️  警告: 配置文件中不存在英雄 '{hero_name}'")
        return False
    
    # 获取英雄配置
    hero_config = config_data[hero_name]
    
    # 填充数据
    fill_hero_config(hero_config, rows_data, hero_name)
    
    # 保存配置文件
    save_json_file(config_data, config_file)
    print(f"  ✅ 已更新配置文件")
    
    return True


def process_directory(labelme_dir: str, config_file: str, y_threshold: float, name_mapping: Optional[Dict[str, str]] = None):
    """
    处理整个目录的 Labelme 文件
    
    Args:
        labelme_dir: Labelme 标注目录
        config_file: 配置文件路径
        y_threshold: y 坐标差异阈值
        name_mapping: 文件名到英雄名称的映射（可选）
    """
    labelme_path = Path(labelme_dir)
    config_path = Path(config_file)
    
    if not labelme_path.exists():
        print(f"错误: Labelme 目录不存在: {labelme_dir}")
        return
    
    if not config_path.exists():
        print(f"错误: 配置文件不存在: {config_file}")
        return
    
    # 查找所有 JSON 文件
    json_files = list(labelme_path.glob("*.json"))
    
    if not json_files:
        print(f"错误: 在目录 {labelme_dir} 中未找到 JSON 文件")
        return
    
    print(f"找到 {len(json_files)} 个 Labelme JSON 文件")
    print(f"配置文件: {config_path}")
    print(f"Y 坐标阈值: {y_threshold} (归一化值)")
    print("=" * 60)
    
    success_count = 0
    error_count = 0
    
    for i, json_file in enumerate(json_files, 1):
        # 确定英雄名称
        hero_name = None
        if name_mapping:
            if json_file.stem in name_mapping:
                hero_name = name_mapping[json_file.stem]
            elif json_file.name in name_mapping:
                hero_name = name_mapping[json_file.name]
        
        try:
            if process_labelme_file(json_file, config_path, y_threshold, hero_name):
                success_count += 1
            else:
                error_count += 1
        except Exception as e:
            print(f"  ❌ 错误: {e}")
            error_count += 1
        
        print("-" * 40)
    
    print(f"\n处理完成!")
    print(f"成功: {success_count}/{len(json_files)} 个文件")
    if error_count > 0:
        print(f"失败: {error_count}/{len(json_files)} 个文件")
    print(f"配置文件已保存: {config_path}")


def main():
    parser = argparse.ArgumentParser(
        description="从 Labelme 标签文件解析属性并填充到配置文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用说明:
  该脚本直接从 Labelme 标注文件中解析标签，按行分组，识别属性，
  并填充到配置文件中。不输出中间 JSON 文件，只打印处理结果。

工作流程:
  1. 读取 Labelme JSON 文件
  2. 根据 Y 坐标将标签分组为行
  3. 识别每行的属性类型（羁绊、属性值等）
  4. 填充到配置文件的相应字段
  5. 打印处理结果（不保存中间文件）

数据识别规则:
  - synergy_* 开头的行 → hero.synergy 数组
  - ["HP", "850", "1530", ...] → card_level_1.HP=850, card_level_2.HP=1530, ...
  - ["AR", "1AR", ...] → hero.AR = 1
  - ["MP", "125", ...] → hero.MP = 125
  - ["*", "**", ...] → 跳过（星级信息）

使用示例:
  # 处理单个文件
  python src/train/fill_config_attrs_from_labelme.py -l dataset/GoldenShovel/qiangyinduijue/attrs/labelme/aike.json -c configs/goldenshovel_qiangyinduijue.json

  # 处理整个目录
  python src/train/fill_config_attrs_from_labelme.py -l dataset/GoldenShovel/qiangyinduijue/attrs/labelme -c configs/goldenshovel_qiangyinduijue.json

  # 自定义 Y 坐标阈值
  python src/train/fill_config_attrs_from_labelme.py -l dataset/GoldenShovel/qiangyinduijue/attrs/labelme -c configs/goldenshovel_qiangyinduijue.json --y-threshold 0.02

  # 使用名称映射文件
  python src/train/fill_config_attrs_from_labelme.py -l dataset/GoldenShovel/qiangyinduijue/attrs/labelme -c configs/goldenshovel_qiangyinduijue.json --mapping mapping.json
        """
    )
    
    parser.add_argument(
        "--labelme", "-l",
        type=str,
        required=True,
        help="Labelme JSON 文件或目录路径"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=str,
        required=True,
        help="配置文件路径（goldenshovel_qiangyinduijue.json）"
    )
    
    parser.add_argument(
        "--y-threshold",
        type=float,
        default=0.01,
        help="Y 坐标差异阈值（归一化值，默认 0.01 即 1%%），y坐标相差小于此值的标注被认为是同一行"
    )
    
    parser.add_argument(
        "--name", "-n",
        type=str,
        help="英雄名称（如 yingxiong_aike），如果未指定则从文件名推断"
    )
    
    parser.add_argument(
        "--mapping",
        type=str,
        help="名称映射文件路径（JSON 格式：{\"文件名\": \"英雄名称\"}）"
    )
    
    args = parser.parse_args()
    
    print("配置文件填充工具 - 从 Labelme 标签直接填充")
    print("=" * 60)
    
    labelme_path = Path(args.labelme)
    config_path = Path(args.config)
    
    # 加载名称映射（如果提供）
    name_mapping = None
    if args.mapping:
        mapping_file = Path(args.mapping)
        if mapping_file.exists():
            name_mapping = load_json_file(mapping_file)
            print(f"已加载名称映射: {len(name_mapping)} 个映射")
        else:
            print(f"警告: 名称映射文件不存在: {args.mapping}")
    
    # 判断是文件还是目录
    if labelme_path.is_file():
        # 处理单个文件
        process_labelme_file(labelme_path, config_path, args.y_threshold, args.name)
    elif labelme_path.is_dir():
        # 处理整个目录
        process_directory(str(labelme_path), str(config_path), args.y_threshold, name_mapping)
    else:
        print(f"错误: 路径不存在: {args.labelme}")


if __name__ == "__main__":
    main()

