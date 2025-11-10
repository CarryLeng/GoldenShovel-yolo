#!/usr/bin/env python3
"""
根据 classes.txt 生成完整的配置文件模板
"""

import argparse
import json
from pathlib import Path
from copy import deepcopy

def merge_skill_with_template(existing_skill, template_skill):
    """
    合并技能配置，只保留模板中定义的字段，删除模板中没有的字段
    当现有配置中的属性值为0时，使用模板中的值
    
    Args:
        existing_skill: 现有技能配置（字典）
        template_skill: 模板技能配置（字典）
        
    Returns:
        合并后的技能配置，只包含模板中定义的字段
    """
    merged_skill = {}
    
    # 只遍历模板中的字段
    for key, template_value in template_skill.items():
        if key in existing_skill:
            # 如果现有配置中有这个字段
            if isinstance(template_value, dict) and isinstance(existing_skill[key], dict):
                # 递归处理嵌套字典
                merged_skill[key] = merge_skill_with_template(existing_skill[key], template_value)
            else:
                # 检查现有值是否为0（数字类型）
                existing_value = existing_skill[key]
                if isinstance(existing_value, (int, float)) and existing_value == 0:
                    # 如果现有值为0，使用模板值
                    merged_skill[key] = deepcopy(template_value)
                else:
                    # 如果现有值不为0，保留现有值
                    merged_skill[key] = deepcopy(existing_value)
        else:
            # 如果现有配置中没有这个字段，使用模板的默认值
            merged_skill[key] = deepcopy(template_value)
    
    # 注意：不包含 existing_skill 中存在但 template_skill 中不存在的字段
    # 这样就实现了删除模板中没有的属性
    
    return merged_skill

def parse_args():
    parser = argparse.ArgumentParser(
        description="根据 classes.txt 生成完整的配置文件模板",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python generate_config_template.py
  python generate_config_template.py -c dataset/GoldenShovel/classes.txt -s dataset/GoldenShovel/synergy_qiangyinduijue.txt -o configs/my_config.json
  python generate_config_template.py --classes custom/classes.txt --output custom/config.json
        """
    )
    
    parser.add_argument(
        "--classes", "-c",
        type=str,
        default="dataset/GoldenShovel/classes.txt",
        help="输入类别文件路径 (默认: dataset/GoldenShovel/classes.txt)"
    )
    
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="configs/goldenshovel_qiangyinduijue.json",
        help="输出JSON配置文件路径 (默认: configs/goldenshovel_qiangyinduijue.json)"
    )
    
    parser.add_argument(
        "--synergy", "-s",
        type=str,
        default=None,
        help="羁绊配置文件路径 (可选，如: dataset/GoldenShovel/synergy_qiangyinduijue.txt)"
    )
    
    return parser.parse_args()

def merge_template_with_existing(existing_data, template, key_path=""):
    """
    将模板中的新字段合并到现有配置中，保留现有配置的值
    
    Args:
        existing_data: 现有配置数据（字典）
        template: 模板数据（字典）
        key_path: 当前处理的键路径（用于调试）
        
    Returns:
        合并后的配置数据
    """
    result = deepcopy(existing_data)
    
    # 遍历模板中的所有键
    for key, template_value in template.items():
        if key not in result:
            # 如果现有配置中没有这个键，添加模板值
            result[key] = deepcopy(template_value)
        elif isinstance(template_value, dict) and isinstance(result[key], dict):
            # 如果都是字典，递归合并
            result[key] = merge_template_with_existing(result[key], template_value, f"{key_path}.{key}" if key_path else key)
        elif isinstance(template_value, (int, float)) and isinstance(result[key], (int, float)):
            # 如果都是数字类型，检查现有值是否为0
            if result[key] == 0:
                # 如果现有值为0，使用模板值
                result[key] = deepcopy(template_value)
            # 如果现有值不为0，保留现有值（不做任何操作）
        elif isinstance(template_value, list):
            # 如果是列表，需要特殊处理
            if not isinstance(result[key], list):
                # 现有配置中不是列表，使用模板的列表
                result[key] = deepcopy(template_value)
            else:
                # 两者都是列表
                if len(result[key]) == 0 and len(template_value) > 0:
                    # 如果现有列表为空，使用模板的默认值
                    result[key] = deepcopy(template_value)
                elif key == "synergy_list" and len(template_value) > 0:
                    # 特殊处理 synergy_list：需要对列表中每个对象的字段进行合并
                    # 保留现有的所有对象，但为每个对象添加新字段
                    template_item = template_value[0] if template_value else {}
                    merged_list = []
                    for existing_item in result[key]:
                        # 对每个现有对象，合并模板中的字段
                        if isinstance(existing_item, dict) and isinstance(template_item, dict):
                            merged_item = merge_template_with_existing(
                                existing_item, 
                                template_item, 
                                f"{key_path}.{key}[{len(merged_list)}]" if key_path else f"{key}[{len(merged_list)}]"
                            )
                            merged_list.append(merged_item)
                        else:
                            merged_list.append(deepcopy(existing_item))
                    result[key] = merged_list
                elif key == "skill" and len(template_value) > 0:
                    # 特殊处理 skill：需要对列表中每个对象的字段进行合并
                    # 只保留模板中定义的字段，删除模板中没有的字段
                    template_item = template_value[0] if template_value else {}
                    merged_list = []
                    for existing_item in result[key]:
                        # 对每个现有技能对象，合并模板中的字段，并删除模板中没有的字段
                        if isinstance(existing_item, dict) and isinstance(template_item, dict):
                            merged_item = merge_skill_with_template(existing_item, template_item)
                            merged_list.append(merged_item)
                        else:
                            # 如果不是字典，使用模板的默认值
                            merged_list.append(deepcopy(template_item))
                    result[key] = merged_list
                # 对于其他列表字段（build, synergy），保留现有的所有内容
                # 这些列表是用户自定义的，应该完全保留，不进行合并
                # 注意：这里直接保留 result[key]，不做任何处理，确保多个build/synergy都被保留
        # 其他情况：现有配置已有该字段，保留现有值
    
    return result

def reorder_dict_by_template(data, template):
    """
    按照模板的键顺序重新排列字典
    
    Args:
        data: 要重新排序的字典
        template: 模板字典（定义键的顺序）
        
    Returns:
        按照模板顺序排列的新字典
    """
    result = {}
    
    # 首先按照模板的顺序添加键
    for key in template.keys():
        if key in data:
            template_value = template[key]
            data_value = data[key]
            
            if isinstance(template_value, dict) and isinstance(data_value, dict):
                # 递归处理嵌套字典
                result[key] = reorder_dict_by_template(data_value, template_value)
            elif isinstance(template_value, list) and isinstance(data_value, list):
                # 处理列表
                if key == "synergy_list" and len(template_value) > 0:
                    # 特殊处理 synergy_list：需要对列表中每个对象的字段进行重新排序
                    template_item = template_value[0] if template_value else {}
                    reordered_list = []
                    for item in data_value:
                        if isinstance(item, dict) and isinstance(template_item, dict):
                            # 对每个对象重新排序字段
                            reordered_item = reorder_dict_by_template(item, template_item)
                            reordered_list.append(reordered_item)
                        else:
                            reordered_list.append(deepcopy(item))
                    result[key] = reordered_list
                elif key == "skill" and len(template_value) > 0:
                    # 特殊处理 skill：需要对列表中每个对象的字段进行重新排序
                    template_item = template_value[0] if template_value else {}
                    reordered_list = []
                    for item in data_value:
                        if isinstance(item, dict) and isinstance(template_item, dict):
                            # 对每个技能对象重新排序字段
                            reordered_item = reorder_dict_by_template(item, template_item)
                            reordered_list.append(reordered_item)
                        else:
                            reordered_list.append(deepcopy(item))
                    result[key] = reordered_list
                else:
                    # 其他列表直接保留
                    result[key] = deepcopy(data_value)
            else:
                # 其他类型直接保留
                result[key] = deepcopy(data_value)
    
    # 添加模板中没有但存在于data中的键（这些是额外的字段）
    for key, value in data.items():
        if key not in result:
            result[key] = deepcopy(value)
    
    return result

def main():
    args = parse_args()
    
    # 读取类别文件
    classes_file = Path(args.classes)
    if not classes_file.exists():
        print(f"错误: 找不到文件 {classes_file}")
        print(f"请检查文件路径是否正确")
        exit(1)

    print(f"读取类别文件: {classes_file}")
    with open(classes_file, 'r', encoding='utf-8') as f:
        classes = [line.strip() for line in f if line.strip()]
    
    print(f"找到 {len(classes)} 个类别")

    # 英雄模板（以 yingxiong_ 开头或 daocaoren）
    hero_template = {
        # 英雄名称标识符，通常与配置块键名相同
        "name": "",
        # type: 英雄类型; 1: 物理输出; 2: 魔法输出; 3: 混合输出; 4: 物理坦克 5: 魔法坦克 6: 混合坦克
        "type": 0,
        # AR: 攻击范围 (Attack Range)，角色的攻击距离
        "AR": 0,
        # MP: 魔法值 (Mana Points)，角色的魔法值
        "MP": 0,
        # synergy: 羁绊配置
        "synergy" : [],
        # build: 推荐装备列表 (Build)，该英雄推荐的装备列表，值为字符串数组
        "build": [],
        # card_level_1: 1级时的属性配置
        "card_level_1": {
            # HP: 生命值 (Health Points)，角色的基础生命值
            "HP": 0,
            # ATK: 攻击力 (Attack)，角色的基础攻击力
            "ATK" : 0,
            # AD: 物理攻击 (Attack Damage)，角色的物理攻击加成
            "AD": 0,
            # AP: 魔法攻击 (Ability Power)，角色的魔法攻击加成
            "AP": 0,
            # PDEF: 物理防御 (Physical Defense)，角色的物理防御能力
            "PDEF": 0,
            # MDEF: 魔法防御 (Magic Defense)，角色的魔法防御能力
            "MDEF": 0,
            # ATK_SPD: 攻击速度 (Attack Speed)，角色的攻击频率或速度
            "ATK_SPD": 0,
            # LS: 生命偷取 (Life Steal)，攻击时恢复生命值的百分比
            "LS": 0,
            # CRIT: 暴击率 (Critical Rate)，触发暴击的几率百分比 (通常为 0-100)
            "CRIT": 0.25,
            # CRIT_DMG: 暴击伤害 (Critical Damage)，暴击时的伤害倍率或百分比
            "CRIT_DMG": 1.4,
            # DB: 伤害提升 (Damage Boost)
            "DB": 0,
            # DR: 伤害减免 (Damage Reduction)，通常为百分比
            "DR": 0,
            # skill: 技能配置
            "skill": [
                {
                    # damage: 伤害值
                    "damage": 0, 
                    # heal: 治疗值
                    "heal": 0, 
                    # HP_PER: 生命值百分比加成
                    "HP_PER": 0, 
                    # AD: 物理攻击加成
                    "AD": 0, 
                    "AD_PER":0, 
                    # AP: 魔法攻击加成
                    "AP": 0, 
                    # AP_PER: 魔法攻击百分比加成
                    "AP_PER":0, 
                    # PDEF: 物理防御加成
                    "PDEF": 0, 
                    # PDEF_PER: 物理防御百分比加成
                    "PDEF_PER":0, 
                    # MDEF: 魔法防御加成
                    "MDEF": 0, 
                    # MDEF_PER: 魔法防御百分比加成
                    "MDEF_PER":0, 
                    # ATK_SPD: 攻击速度加成
                    "ATK_SPD": 0, 
                    # LS: 生命偷取加成
                    "LS": 0, 
                    # CRIT: 暴击率加成
                    "CRIT": 0, 
                    # CRIT_DMG: 暴击伤害加成
                    "CRIT_DMG": 0, 
                    # DB: 伤害提升加成
                    "DB": 0, 
                    # DR: 伤害减免加成
                    "DR": 0, 
                    "description": ""
                }
            ]
        },
        
        # card_level_2: 2级时的属性配置
        "card_level_2": {
            # HP: 生命值 (Health Points)，角色的基础生命值
            "HP": 0,
            # ATK: 攻击力 (Attack)，角色的基础攻击力
            "ATK" : 0,
            # AD: 物理攻击 (Attack Damage)，角色的物理攻击加成
            "AD": 0,
            # AP: 魔法攻击 (Ability Power)，角色的魔法攻击加成
            "AP": 0,
            # PDEF: 物理防御 (Physical Defense)，角色的物理防御能力
            "PDEF": 0,
            # MDEF: 魔法防御 (Magic Defense)，角色的魔法防御能力
            "MDEF": 0,
            # ATK_SPD: 攻击速度 (Attack Speed)，角色的攻击频率或速度
            "ATK_SPD": 0,
            # LS: 生命偷取 (Life Steal)，攻击时恢复生命值的百分比
            "LS": 0,
            # CRIT: 暴击率 (Critical Rate)，触发暴击的几率百分比 (通常为 0-100)
            "CRIT": 0.25,
            # CRIT_DMG: 暴击伤害 (Critical Damage)，暴击时的伤害倍率或百分比
            "CRIT_DMG": 1.4,
            # DB: 伤害提升 (Damage Boost)
            "DB": 0,
            # DR: 伤害减免 (Damage Reduction)，通常为百分比
            "DR": 0,
            # skill: 技能配置
            "skill": [
                {
                    # damage: 伤害值
                    "damage": 0, 
                    # heal: 治疗值
                    "heal": 0, 
                    # HP_PER: 生命值百分比加成
                    "HP_PER": 0, 
                    # AD: 物理攻击加成
                    "AD": 0, 
                    "AD_PER":0, 
                    # AP: 魔法攻击加成
                    "AP": 0, 
                    # AP_PER: 魔法攻击百分比加成
                    "AP_PER":0, 
                    # PDEF: 物理防御加成
                    "PDEF": 0, 
                    # PDEF_PER: 物理防御百分比加成
                    "PDEF_PER":0, 
                    # MDEF: 魔法防御加成
                    "MDEF": 0, 
                    # MDEF_PER: 魔法防御百分比加成
                    "MDEF_PER":0, 
                    # ATK_SPD: 攻击速度加成
                    "ATK_SPD": 0, 
                    # LS: 生命偷取加成
                    "LS": 0, 
                    # CRIT: 暴击率加成
                    "CRIT": 0, 
                    # CRIT_DMG: 暴击伤害加成
                    "CRIT_DMG": 0, 
                    # DB: 伤害提升加成
                    "DB": 0, 
                    # DR: 伤害减免加成
                    "DR": 0, 
                    "description": ""
                }
            ]
        },
        
        # card_level_3: 3级时的属性配置
        "card_level_3": {
            # HP: 生命值 (Health Points)，角色的基础生命值
            "HP": 0,
            # ATK: 攻击力 (Attack)，角色的基础攻击力
            "ATK" : 0,
            # AD: 物理攻击 (Attack Damage)，角色的物理攻击加成
            "AD": 0,
            # AP: 魔法攻击 (Ability Power)，角色的魔法攻击加成
            "AP": 0,
            # PDEF: 物理防御 (Physical Defense)，角色的物理防御能力
            "PDEF": 0,
            # MDEF: 魔法防御 (Magic Defense)，角色的魔法防御能力
            "MDEF": 0,
            # ATK_SPD: 攻击速度 (Attack Speed)，角色的攻击频率或速度
            "ATK_SPD": 0,
            # LS: 生命偷取 (Life Steal)，攻击时恢复生命值的百分比
            "LS": 0,
            # CRIT: 暴击率 (Critical Rate)，触发暴击的几率百分比 (通常为 0-100)
            "CRIT": 0.25,
            # CRIT_DMG: 暴击伤害 (Critical Damage)，暴击时的伤害倍率或百分比
            "CRIT_DMG": 1.4,
            # DB: 伤害提升 (Damage Boost)
            "DB": 0,
            # DR: 伤害减免 (Damage Reduction)，通常为百分比
            "DR": 0,
            # skill: 技能配置
            "skill": [
                {
                    # damage: 伤害值
                    "damage": 0, 
                    # heal: 治疗值
                    "heal": 0, 
                    # HP_PER: 生命值百分比加成
                    "HP_PER": 0, 
                    # AD: 物理攻击加成
                    "AD": 0, 
                    "AD_PER":0, 
                    # AP: 魔法攻击加成
                    "AP": 0, 
                    # AP_PER: 魔法攻击百分比加成
                    "AP_PER":0, 
                    # PDEF: 物理防御加成
                    "PDEF": 0, 
                    # PDEF_PER: 物理防御百分比加成
                    "PDEF_PER":0, 
                    # MDEF: 魔法防御加成
                    "MDEF": 0, 
                    # MDEF_PER: 魔法防御百分比加成
                    "MDEF_PER":0, 
                    # ATK_SPD: 攻击速度加成
                    "ATK_SPD": 0, 
                    # LS: 生命偷取加成
                    "LS": 0, 
                    # CRIT: 暴击率加成
                    "CRIT": 0, 
                    # CRIT_DMG: 暴击伤害加成
                    "CRIT_DMG": 0, 
                    # DB: 伤害提升加成
                    "DB": 0, 
                    # DR: 伤害减免加成
                    "DR": 0, 
                    "description": ""
                }
            ]
        }
        
    }

    # 装备模板（以 zhuangbei_ 开头）
    equipment_template = {
        # name: 装备名称标识符，通常与配置块键名相同
        "name": "",
        # HP: 生命值 (Health Points)，装备提供的生命值加成
        "HP": 0,
        # HP_PER: 生命值百分比加成，装备提供的生命值百分比加成
        "HP_PER": 0,
        # HP_REGEN_PER: 生命值恢复百分比加成，装备提供的生命值恢复百分比加成
        "HP_REGEN_PER": 0,
        # AD: 物理攻击加成 (Attack Damage)，装备提供的物理攻击力加成
        "AD": 0,
        # AP: 魔法攻击加成 (Ability Power)，装备提供的魔法攻击力加成
        "AP": 0,
        # PDEF: 物理防御加成 (Physical Defense)，装备提供的物理防御能力加成
        "PDEF": 0,
        # MDEF: 魔法防御加成 (Magic Defense)，装备提供的魔法防御能力加成
        "MDEF": 0,
        # ATK_SPD: 攻击速度加成 (Attack Speed)，装备提供的攻击速度加成
        "ATK_SPD": 0,
        # LS: 生命偷取加成 (Life Steal)，装备提供的生命偷取百分比加成
        "LS": 0,
        # CRIT: 暴击率加成 (Critical Rate)，装备提供的暴击率百分比加成 (通常为 0-100)
        "CRIT": 0,
        # CRIT_DMG: 暴击伤害加成 (Critical Damage)，装备提供的暴击伤害倍率或百分比加成
        "CRIT_DMG": 0,
        # DB: 伤害提升加成 (Damage Boost)，装备提供的伤害提升
        "DB": 0,
        # DR: 伤害减免加成 (Damage Reduction)，装备提供的伤害减免百分比
        "DR": 0
    }

    # synergy模板（羁绊配置）
    synergy_template = {
        # name: 羁绊名称标识符，通常与配置块键名相同
        "name": "",
        # synergy_list: 羁绊等级列表，每个等级包含对应的属性加成
        "synergy_list": [
            {
                # level: 羁绊等级
                "level": 0,
                # scope: 羁绊范围; 0: 有该羁绊的英雄；1: 所有英雄
                "scope": 0,
                # HP: 生命值加成
                "HP" : 0,
                # HP_PER: 生命值百分比加成
                "HP_PER" : 0,
                # AD: 物理攻击加成 (Attack Damage)
                "AD" : 0,
                # AD_PER: 物理攻击百分比加成
                "AD_PER" : 0,
                # AP: 魔法攻击加成 (Ability Power)
                "AP" : 0,
                # AP_PER: 魔法攻击百分比加成
                "AP_PER" : 0,
                # PD: 物理伤害
                "PD": 0,
                # PD_PER: 物理伤害百分比加成
                "PD_PER": 0,
                # MD: 魔法伤害
                "MD": 0,
                # MD_PER: 魔法伤害百分比加成
                "MD_PER": 0,
                # PDEF: 物理防御加成 (Physical Defense)
                "PDEF" : 0,
                # PDEF_PER: 物理防御百分比加成
                "PDEF_PER" : 0,
                # MDEF: 魔法防御加成 (Magic Defense)
                "MDEF" : 0,
                # MDEF_PER: 魔法防御百分比加成
                "MDEF_PER" : 0,
                # ATK_SPD: 攻击速度加成 (Attack Speed)
                "ATK_SPD" : 0,
                # LS: 生命偷取加成 (Life Steal)
                "LS" : 0,
                # CRIT: 暴击率加成 (Critical Rate)，通常为 0-100
                "CRIT" : 0,
                # CRIT_DMG: 暴击伤害加成 (Critical Damage)
                "CRIT_DMG" : 0,
                # TD: 真实伤害 (True Damage)
                "TD": 0,
                # TD_PER: 真实伤害百分比加成
                "TD_PER": 0,
                # DB: 伤害提升加成 (Damage Boost)
                "DB" : 0,
                # DR: 伤害减免加成 (Damage Reduction)，通常为百分比
                "DR" : 0,
                # CP_PER: 战力百分比加成(Combat Power Percentage Bonus)
                "CP_PER": 0
            }
        ]
    }

    # 输出配置到文件
    output_file = Path(args.output)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # 检查文件是否存在，如果存在则读取原有配置
    existing_config = {}
    if output_file.exists():
        try:
            print(f"检测到已存在的配置文件: {output_file}")
            with open(output_file, 'r', encoding='utf-8') as f:
                existing_config = json.load(f)
            print(f"已读取 {len(existing_config)} 个现有配置项")
        except json.JSONDecodeError as e:
            print(f"警告: 现有配置文件格式错误，将创建新文件。错误: {e}")
            existing_config = {}
        except Exception as e:
            print(f"警告: 读取现有配置文件时出错，将创建新文件。错误: {e}")
            existing_config = {}

    # 读取synergy文件（如果提供）
    synergy_list = []
    if args.synergy:
        synergy_file = Path(args.synergy)
        if synergy_file.exists():
            print(f"读取羁绊文件: {synergy_file}")
            with open(synergy_file, 'r', encoding='utf-8') as f:
                synergy_list = [line.strip() for line in f if line.strip()]
            print(f"找到 {len(synergy_list)} 个羁绊")
        else:
            print(f"警告: 羁绊文件不存在: {synergy_file}，跳过羁绊配置")

    # 其他类型（card_level_*）不需要配置
    config = {}

    for class_name in classes:
        # 跳过 card_level_* 这些是等级标识，不需要配置
        if class_name.startswith("card_level_"):
            continue
        
        # 判断是英雄还是装备
        if class_name.startswith("yingxiong_") or class_name == "daocaoren":
            # 英雄
            if class_name in existing_config:
                # 合并现有配置和模板，保留原有值，添加新字段
                print(f"  合并现有配置: {class_name}")
                hero = deepcopy(hero_template)
                hero["name"] = class_name
                # 深度合并现有配置和模板
                merged_config = merge_template_with_existing(existing_config[class_name], hero)
                # 确保name字段正确
                merged_config["name"] = class_name
                # 按照模板顺序重新排列字段
                config[class_name] = reorder_dict_by_template(merged_config, hero_template)
            else:
                # 创建新配置
                hero = deepcopy(hero_template)
                hero["name"] = class_name
                config[class_name] = hero
        elif class_name.startswith("zhuangbei_"):
            # 装备
            if class_name in existing_config:
                # 合并现有配置和模板，保留原有值，添加新字段
                print(f"  合并现有配置: {class_name}")
                equipment = deepcopy(equipment_template)
                equipment["name"] = class_name
                # 深度合并现有配置和模板
                merged_config = merge_template_with_existing(existing_config[class_name], equipment)
                # 确保name字段正确
                merged_config["name"] = class_name
                # 按照模板顺序重新排列字段
                config[class_name] = reorder_dict_by_template(merged_config, equipment_template)
            else:
                # 创建新配置
                equipment = deepcopy(equipment_template)
                equipment["name"] = class_name
                config[class_name] = equipment

    # 处理synergy配置
    for synergy_name in synergy_list:
        if synergy_name in existing_config:
            # 合并现有配置和模板，保留原有值，添加新字段
            print(f"  合并现有羁绊配置: {synergy_name}")
            synergy = deepcopy(synergy_template)
            synergy["name"] = synergy_name
            # 深度合并现有配置和模板
            merged_config = merge_template_with_existing(existing_config[synergy_name], synergy)
            # 确保name字段正确
            merged_config["name"] = synergy_name
            # 按照模板顺序重新排列字段
            config[synergy_name] = reorder_dict_by_template(merged_config, synergy_template)
        else:
            # 创建新配置
            print(f"  创建新羁绊配置: {synergy_name}")
            synergy = deepcopy(synergy_template)
            synergy["name"] = synergy_name
            # synergy_list 需要深拷贝，确保每个synergy的列表都是独立的
            synergy["synergy_list"] = [deepcopy(synergy_template["synergy_list"][0])]
            config[synergy_name] = synergy

    # 统计新增和保留的配置项
    preserved_count = len([k for k in config.keys() if k in existing_config])
    new_count = len(config) - preserved_count

    print(f"生成配置文件: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=4)

    hero_count = sum(1 for k in config.keys() if k.startswith('yingxiong_') or k == 'daocaoren')
    equipment_count = sum(1 for k in config.keys() if k.startswith('zhuangbei_'))
    synergy_count = sum(1 for k in config.keys() if k.startswith('synergy_'))

    print(f"成功生成配置文件: {output_file}")
    print(f"   英雄数量: {hero_count}")
    print(f"   装备数量: {equipment_count}")
    if synergy_count > 0:
        print(f"   羁绊数量: {synergy_count}")
    print(f"   总计: {len(config)} 个配置项")
    if existing_config:
        print(f"   保留现有配置: {preserved_count} 个")
        print(f"   新增配置: {new_count} 个")

if __name__ == "__main__":
    main()
