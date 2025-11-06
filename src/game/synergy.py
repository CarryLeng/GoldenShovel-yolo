#!/usr/bin/env python3
"""
羁绊类
"""

from typing import Dict, Optional, List


class SynergyLevel:
    """羁绊等级类"""
    
    def __init__(self, level_config: Dict):
        """
        初始化羁绊等级
        
        Args:
            level_config: 羁绊等级配置字典
        """
        self.level = level_config.get("level", 0)  # 激活等级
        self.scope = level_config.get("scope", 0)  # 作用范围
        
        # 数值属性加成
        self.hp = level_config.get("HP", 0)
        self.ad = level_config.get("AD", 0)
        self.ap = level_config.get("AP", 0)
        self.pdef = level_config.get("PDEF", 0)
        self.mdef = level_config.get("MDEF", 0)
        self.atk_spd = level_config.get("ATK_SPD", 0)
        self.ls = level_config.get("LS", 0)
        self.crit = level_config.get("CRIT", 0)
        self.crit_dmg = level_config.get("CRIT_DMG", 0)
        self.td = level_config.get("TD", 0)  # 真实伤害?
        self.db = level_config.get("DB", 0)
        self.dr = level_config.get("DR", 0)
        
        # 百分比属性加成
        self.hp_per = level_config.get("HP_PER", 0)
        self.ad_per = level_config.get("AD_PER", 0)
        self.ap_per = level_config.get("AP_PER", 0)
        self.pdef_per = level_config.get("PDEF_PER", 0)
        self.mdef_per = level_config.get("MDEF_PER", 0)
        self.td_per = level_config.get("TD_PER", 0)
        self.cp_per = level_config.get("CP_PER", 0)  # 冷却缩减百分比?
    
    def get_stats_dict(self) -> Dict:
        """
        获取属性加成字典
        
        Returns:
            属性加成字典
        """
        return {
            "HP": self.hp,
            "HP_PER": self.hp_per,
            "AD": self.ad,
            "AD_PER": self.ad_per,
            "AP": self.ap,
            "AP_PER": self.ap_per,
            "PDEF": self.pdef,
            "PDEF_PER": self.pdef_per,
            "MDEF": self.mdef,
            "MDEF_PER": self.mdef_per,
            "ATK_SPD": self.atk_spd,
            "LS": self.ls,
            "CRIT": self.crit,
            "CRIT_DMG": self.crit_dmg,
            "TD": self.td,
            "TD_PER": self.td_per,
            "DB": self.db,
            "DR": self.dr,
            "CP_PER": self.cp_per
        }
    
    def __repr__(self):
        return f"SynergyLevel(level={self.level}, HP={self.hp}, AD={self.ad}, AP={self.ap})"


class Synergy:
    """羁绊类"""
    
    def __init__(self, config: Dict):
        """
        初始化羁绊
        
        Args:
            config: 羁绊配置字典
        """
        self.name = config.get("name", "")
        synergy_list = config.get("synergy_list", [])
        
        # 加载所有等级配置
        self.levels: Dict[int, SynergyLevel] = {}
        for level_config in synergy_list:
            level = level_config.get("level", 0)
            if level > 0:
                self.levels[level] = SynergyLevel(level_config)
    
    def get_level(self, level: int) -> Optional[SynergyLevel]:
        """
        获取指定等级的羁绊加成
        
        Args:
            level: 羁绊等级
            
        Returns:
            SynergyLevel对象，如果不存在则返回None
        """
        return self.levels.get(level)
    
    def get_max_level(self) -> int:
        """
        获取最大等级
        
        Returns:
            最大等级，如果没有等级则返回0
        """
        return max(self.levels.keys()) if self.levels else 0
    
    def get_activated_level(self, hero_count: int) -> int:
        """
        根据英雄数量获取激活的羁绊等级
        
        Args:
            hero_count: 拥有该羁绊的英雄数量
            
        Returns:
            激活的羁绊等级，如果没有激活则返回0
        """
        activated_level = 0
        for level in sorted(self.levels.keys()):
            if hero_count >= level:
                activated_level = level
        return activated_level
    
    def get_bonus_for_count(self, hero_count: int) -> Optional[SynergyLevel]:
        """
        根据英雄数量获取羁绊加成
        
        Args:
            hero_count: 拥有该羁绊的英雄数量
            
        Returns:
            SynergyLevel对象，如果没有激活则返回None
        """
        activated_level = self.get_activated_level(hero_count)
        if activated_level > 0:
            return self.get_level(activated_level)
        return None
    
    def __repr__(self):
        return f"Synergy(name='{self.name}', levels={list(self.levels.keys())})"

