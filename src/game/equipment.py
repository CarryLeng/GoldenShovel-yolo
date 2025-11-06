#!/usr/bin/env python3
"""
装备类
"""

from typing import Dict, Optional


class Equipment:
    """装备类"""
    
    def __init__(self, config: Dict):
        """
        初始化装备
        
        Args:
            config: 装备配置字典
        """
        self.name = config.get("name", "")
        self.hp = config.get("HP", 0)
        self.hp_per = config.get("HP_PER", 0)  # 生命值百分比加成
        self.hp_regen_per = config.get("HP_REGEN_PER", 0)  # 生命回复百分比
        self.ad = config.get("AD", 0)  # 物理攻击加成
        self.ap = config.get("AP", 0)  # 魔法攻击加成
        self.pdef = config.get("PDEF", 0)  # 物理防御加成
        self.mdef = config.get("MDEF", 0)  # 魔法防御加成
        self.atk_spd = config.get("ATK_SPD", 0)  # 攻击速度加成
        self.ls = config.get("LS", 0)  # 生命偷取加成
        self.crit = config.get("CRIT", 0)  # 暴击率加成
        self.crit_dmg = config.get("CRIT_DMG", 0)  # 暴击伤害加成
        self.db = config.get("DB", 0)  # 伤害提升加成
        self.dr = config.get("DR", 0)  # 伤害减免加成
    
    def get_stats_dict(self) -> Dict:
        """
        获取装备属性加成字典
        
        Returns:
            属性加成字典
        """
        return {
            "HP": self.hp,
            "HP_PER": self.hp_per,
            "HP_REGEN_PER": self.hp_regen_per,
            "AD": self.ad,
            "AP": self.ap,
            "PDEF": self.pdef,
            "MDEF": self.mdef,
            "ATK_SPD": self.atk_spd,
            "LS": self.ls,
            "CRIT": self.crit,
            "CRIT_DMG": self.crit_dmg,
            "DB": self.db,
            "DR": self.dr
        }
    
    def __repr__(self):
        return f"Equipment(name='{self.name}', AD={self.ad}, AP={self.ap}, PDEF={self.pdef}, MDEF={self.mdef})"

