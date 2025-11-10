#!/usr/bin/env python3
"""
根据 Labelme 标签文件，将标签名填充到配置文件的合适属性字段中
"""

import argparse
import json
from pathlib import Path
from typing import Dict, List, Set, Any
from collections import defaultdict


def load_json_file(json_path: Path) -> Any:
    """加载 JSON 文件"""
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json_file(data: Any, json_path: Path):
    """保存 JSON 文件"""
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def extract_labels_from_labelme(labelme_dir: Path) -> Dict[str, Set[str]]:
    """
    从 Labelme 目录中提取所有标签，按文件分组
    
    Args:
        labelme_dir: Labelme 标注目录
        
    Returns:
        字典，键为文件名（不含扩展名），值为该文件中所有标签的集合
    """
    label_dict = {}
    
    # 查找所有 JSON 文件
    json_files = list(labelme_dir.glob("*.json"))
    
    print(f"找到 {len(json_files)} 个 Labelme JSON 文件")
    
    for json_file in json_files:
        try:
            labelme_data = load_json_file(json_file)
            labels = set()
            
            # 提取所有标签
            for shape in labelme_data.get('shapes', []):
                label = shape.get('label', '').strip()
                if label:
                    labels.add(label)
            
            if labels:
                file_stem = json_file.stem
                label_dict[file_stem] = labels
                print(f"  {file_stem}: {len(labels)} 个标签")
        
        except Exception as e:
            print(f"  ⚠️  警告: 无法读取文件 {json_file.name}: {e}")
    
    return label_dict


def classify_label(label: str) -> str:
    """
    分类标签，返回类型
    
    Args:
        label: 标签名称
        
    Returns:
        标签类型: 'hero', 'equipment', 'synergy', 'other'
    """
    if label.startswith('yingxiong_') or label == 'daocaoren':
        return 'hero'
    elif label.startswith('zhuangbei_'):
        return 'equipment'
    elif label.startswith('synergy_'):
        return 'synergy'
    else:
        return 'other'


def fill_hero_build(hero_config: Dict, labels: Set[str], hero_name: str):
    """
    填充英雄的推荐装备（只处理装备，不处理羁绊）
    
    Args:
        hero_config: 英雄配置字典
        labels: 标签集合
        hero_name: 英雄名称
    """
    build_list = []
    
    for label in labels:
        label_type = classify_label(label)
        
        # 只处理装备标签
        if label_type == 'equipment':
            build_list.append(label)
    
    # 更新配置（只更新 build）
    if build_list:
        hero_config['build'] = sorted(build_list)
        print(f"    设置 build: {hero_config['build']} ({len(build_list)} 个装备)")
    else:
        print(f"    ⚠️  未找到装备标签")


def fill_config_from_labels(label_dict: Dict[str, Set[str]], config_file: Path):
    """
    根据标签字典填充配置文件
    
    Args:
        label_dict: 标签字典，键为文件名，值为标签集合
        config_file: 配置文件路径
    """
    # 加载配置文件
    config_data = load_json_file(config_file)
    
    print(f"\n开始填充配置文件...")
    print("=" * 60)
    
    updated_count = 0
    not_found_count = 0
    
    # 处理每个文件的标签
    for file_stem, labels in label_dict.items():
        print(f"\n处理文件: {file_stem}")
        
        # 尝试从文件名推断英雄名称
        # 可能的格式: yingxiong_aike, aike, aike_build, aike_attrs 等
        # 移除常见后缀：_build, _attrs, _rows
        base_name = file_stem.replace('_build', '').replace('_attrs', '').replace('_rows', '')
        
        possible_names = [
            base_name,  # 移除后缀后的文件名
            f"yingxiong_{base_name}",  # 添加 yingxiong_ 前缀
            file_stem,  # 直接使用文件名（作为备选）
            f"yingxiong_{file_stem}",  # 添加 yingxiong_ 前缀（作为备选）
        ]
        
        hero_name = None
        for name in possible_names:
            if name in config_data:
                # 检查是否是英雄配置
                config_item = config_data[name]
                if isinstance(config_item, dict) and 'name' in config_item:
                    hero_name = name
                    break
        
        if hero_name is None:
            print(f"  ⚠️  警告: 未找到对应的英雄配置，跳过")
            print(f"    尝试的名称: {possible_names}")
            not_found_count += 1
            continue
        
        print(f"  匹配到英雄: {hero_name}")
        
        # 获取英雄配置
        hero_config = config_data[hero_name]
        
        # 只填充推荐装备（不处理羁绊）
        fill_hero_build(hero_config, labels, hero_name)
        
        updated_count += 1
    
    # 保存配置文件
    save_json_file(config_data, config_file)
    
    print("\n" + "=" * 60)
    print(f"填充完成!")
    print(f"成功更新: {updated_count} 个英雄配置")
    if not_found_count > 0:
        print(f"未找到配置: {not_found_count} 个文件")
    print(f"配置文件已保存: {config_file}")


def create_name_mapping(label_dict: Dict[str, Set[str]], config_data: Dict) -> Dict[str, str]:
    """
    创建文件名到英雄名称的映射
    
    Args:
        label_dict: 标签字典
        config_data: 配置数据
        
    Returns:
        映射字典
    """
    mapping = {}
    
    for file_stem, labels in label_dict.items():
        # 从标签中查找英雄名称
        hero_labels = [l for l in labels if classify_label(l) == 'hero']
        
        if hero_labels:
            # 使用第一个英雄标签作为映射
            hero_name = hero_labels[0]
            if hero_name in config_data:
                mapping[file_stem] = hero_name
                print(f"  映射: {file_stem} -> {hero_name}")
    
    return mapping


def fill_config_with_mapping(label_dict: Dict[str, Set[str]], config_file: Path, name_mapping: Dict[str, str]):
    """
    使用名称映射填充配置文件
    
    Args:
        label_dict: 标签字典
        config_file: 配置文件路径
        name_mapping: 文件名到英雄名称的映射
    """
    # 加载配置文件
    config_data = load_json_file(config_file)
    
    print(f"\n使用名称映射填充配置文件...")
    print("=" * 60)
    
    updated_count = 0
    not_found_count = 0
    
    # 处理每个文件的标签
    for file_stem, labels in label_dict.items():
        print(f"\n处理文件: {file_stem}")
        
        # 从映射中获取英雄名称
        hero_name = name_mapping.get(file_stem)
        
        if hero_name is None:
            print(f"  ⚠️  警告: 未找到名称映射，跳过")
            not_found_count += 1
            continue
        
        if hero_name not in config_data:
            print(f"  ⚠️  警告: 配置文件中不存在英雄 '{hero_name}'，跳过")
            not_found_count += 1
            continue
        
        print(f"  匹配到英雄: {hero_name}")
        
        # 获取英雄配置
        hero_config = config_data[hero_name]
        
        # 只填充推荐装备（不处理羁绊）
        fill_hero_build(hero_config, labels, hero_name)
        
        updated_count += 1
    
    # 保存配置文件
    save_json_file(config_data, config_file)
    
    print("\n" + "=" * 60)
    print(f"填充完成!")
    print(f"成功更新: {updated_count} 个英雄配置")
    if not_found_count > 0:
        print(f"未找到配置: {not_found_count} 个文件")
    print(f"配置文件已保存: {config_file}")


def main():
    parser = argparse.ArgumentParser(
        description="根据 Labelme 标签文件填充配置文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用说明:
  该脚本扫描 Labelme 标注目录，提取所有标签名，并将标签名填充到配置文件的合适字段中。

标签分类规则:
  - zhuangbei_* 开头的标签 → 填充到 hero.build 数组（推荐装备）
  - 其他标签（synergy_*, yingxiong_* 等）→ 忽略（不处理）

文件名匹配规则:
  脚本会尝试以下方式匹配文件名到英雄名称：
  1. 移除 _build, _attrs, _rows 等后缀后匹配
  2. 移除后缀后添加 yingxiong_ 前缀
  例如: yuelike_build.json → yingxiong_yuelike

使用示例:
  # 基本用法
  python src/train/fill_config_build_from_labelme.py -l dataset/GoldenShovel/qiangyinduijue/build/labelme -c configs/goldenshovel_qiangyinduijue.json

  # 生成名称映射文件（用于手动调整）
  python src/train/fill_config_build_from_labelme.py -l dataset/GoldenShovel/qiangyinduijue/build/labelme -c configs/goldenshovel_qiangyinduijue.json --generate-mapping mapping.json

  # 使用名称映射文件
  python src/train/fill_config_build_from_labelme.py -l dataset/GoldenShovel/qiangyinduijue/build/labelme -c configs/goldenshovel_qiangyinduijue.json --mapping mapping.json
        """
    )
    
    parser.add_argument(
        "--labelme", "-l",
        type=str,
        required=True,
        help="Labelme 标注目录路径"
    )
    
    parser.add_argument(
        "--config", "-c",
        type=str,
        required=True,
        help="配置文件路径（goldenshovel_qiangyinduijue.json）"
    )
    
    parser.add_argument(
        "--mapping",
        type=str,
        help="名称映射文件路径（JSON 格式：{\"文件名\": \"英雄名称\"}）"
    )
    
    parser.add_argument(
        "--generate-mapping",
        type=str,
        help="生成名称映射文件（不填充配置，只生成映射文件）"
    )
    
    args = parser.parse_args()
    
    print("配置文件填充工具 - 从 Labelme 标签填充")
    print("=" * 60)
    
    labelme_path = Path(args.labelme)
    config_path = Path(args.config)
    
    if not labelme_path.exists():
        print(f"错误: Labelme 目录不存在: {args.labelme}")
        return
    
    if not config_path.exists():
        print(f"错误: 配置文件不存在: {args.config}")
        return
    
    # 提取标签
    print(f"\n扫描 Labelme 目录: {labelme_path}")
    label_dict = extract_labels_from_labelme(labelme_path)
    
    if not label_dict:
        print("错误: 未找到任何标签")
        return
    
    # 如果只是生成映射文件
    if args.generate_mapping:
        config_data = load_json_file(config_path)
        name_mapping = create_name_mapping(label_dict, config_data)
        
        mapping_file = Path(args.generate_mapping)
        save_json_file(name_mapping, mapping_file)
        print(f"\n名称映射文件已保存: {mapping_file}")
        return
    
    # 如果提供了映射文件，使用映射
    if args.mapping:
        mapping_file = Path(args.mapping)
        if mapping_file.exists():
            name_mapping = load_json_file(mapping_file)
            print(f"\n已加载名称映射: {len(name_mapping)} 个映射")
            fill_config_with_mapping(label_dict, config_path, name_mapping)
        else:
            print(f"错误: 名称映射文件不存在: {args.mapping}")
    else:
        # 自动匹配并填充
        fill_config_from_labels(label_dict, config_path)


if __name__ == "__main__":
    main()

