#!/usr/bin/env python3
"""
使用示例
演示如何使用配置加载器、英雄类和装备类
"""

import sys
from pathlib import Path

# 添加当前目录（src/game）到Python路径，确保能找到同目录的模块
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 添加项目根目录到Python路径
project_root = current_dir.parent.parent
sys.path.insert(0, str(project_root))

# 导入游戏管理器（同目录下的模块）
from game_manager import GameManager


def main():
    # 创建游戏管理器（自动加载配置）
    # 配置文件路径相对于项目根目录
    config_path = project_root / "configs" / "goldenshovel_qiangyinduijue.json"
    game = GameManager(str(config_path))
    
    # 获取英雄
    hero_name = "yingxiong_feiji"
    hero = game.get_hero(hero_name)
    
    if hero:
        print(f"\n英雄: {hero}")
        print(f"英雄类型: {hero.type}")
        print(f"攻击范围: {hero.ar}")
        print(f"魔法值: {hero.mp}")
        print(f"羁绊: {hero.synergy}")
        print(f"推荐装备: {hero.build}")
        
        # 设置等级
        hero.set_level(1)
        print(f"\n当前等级: {hero.current_level}")
        
        # 查看基础属性
        base_stats = hero.get_current_level_stats()
        print(f"\n基础属性:")
        stats = base_stats.get_stats_dict()
        for key, value in stats.items():
            if value != 0:  # 只显示非零属性
                print(f"  {key}: {value}")
        
        # 查看技能
        skills = hero.get_skills()
        print(f"\n技能数量: {len(skills)}")
        for i, skill in enumerate(skills, 1):
            print(f"  技能{i}: {skill}")
        
        # 装备物品
        print(f"\n装备物品...")
        game.equip_hero(hero_name, "zhuangbei_anzhua")
        game.equip_hero(hero_name, "zhuangbei_banjia")
        game.equip_hero(hero_name, "zhuangbei_sanxiangzhili")
        
        # 尝试装备第4个（应该失败）
        game.equip_hero(hero_name, "zhuangbei_dabang")
        
        # 查看已装备的物品
        print(f"\n已装备物品: {game.list_hero_equipments(hero_name)}")
        
        # 查看最终属性（基础属性 + 装备加成）
        print(f"\n最终属性（基础 + 装备加成）:")
        final_stats = hero.get_final_stats()
        for key, value in final_stats.items():
            if value != 0:  # 只显示非零属性
                print(f"  {key}: {value}")
        
        # 卸下装备
        print(f"\n卸下装备...")
        game.unequip_hero(hero_name, index=0)
        print(f"已装备物品: {game.list_hero_equipments(hero_name)}")
        
        # 更换等级
        print(f"\n升级到等级2...")
        hero.set_level(2)
        print(f"当前等级: {hero.current_level}")
        final_stats = hero.get_final_stats()
        print(f"最终属性:")
        for key, value in final_stats.items():
            if value != 0:
                print(f"  {key}: {value}")
        
        # 计算战力
        print(f"\n战力计算:")
        power = hero.calculate_power()
        print(f"  总战力: {power:.2f}")
        
        # 查看战力详细分解
        power_breakdown = hero.get_power_breakdown()
        print(f"  基础战力: {power_breakdown['base_power']:.2f}")
        print(f"  英雄类型: {power_breakdown['hero_type']}")
        print(f"  属性系数: AD={power_breakdown['coefficients']['AD']:.2f}, AP={power_breakdown['coefficients']['AP']:.2f}, "
              f"PDEF={power_breakdown['coefficients']['PDEF']:.2f}, MDEF={power_breakdown['coefficients']['MDEF']:.2f}, "
              f"LS={power_breakdown['coefficients']['LS']:.2f}, CRIT={power_breakdown['coefficients']['CRIT']:.2f}")
        print(f"  推荐装备: {power_breakdown['recommended_build']}")
        print(f"  已装备推荐装备: {power_breakdown['recommended_equipped']} ({power_breakdown['recommended_equipped_count']}个)")
        if power_breakdown['bonus_percent'] > 0:
            print(f"  推荐装备加成: +{power_breakdown['bonus_percent']:.1f}%")
            print(f"  加成后战力: {power_breakdown['final_power']:.2f}")
        print(f"  战力分解:")
        for key, value in power_breakdown['breakdown'].items():
            if abs(value) > 0.01:  # 只显示有意义的数值
                print(f"    {key}: {value:.2f}")


if __name__ == "__main__":
    main()

