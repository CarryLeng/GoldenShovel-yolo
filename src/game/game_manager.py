#!/usr/bin/env python3
"""
游戏管理器
用于管理英雄、装备等游戏对象
"""

from typing import Dict, Optional, List
from config_loader import ConfigLoader
from hero import Hero
from equipment import Equipment
from synergy import Synergy


class GameManager:
    """游戏管理器"""
    
    def __init__(self, config_path: str = "configs/goldenshovel_qiangyinduijue.json"):
        """
        初始化游戏管理器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_loader = ConfigLoader(config_path)
        self.heroes: Dict[str, Hero] = {}
        self.equipments: Dict[str, Equipment] = {}
        self.synergies: Dict[str, Synergy] = {}
        
        # 加载配置
        if self.config_loader.load():
            self._load_heroes()
            self._load_equipments()
            self._load_synergies()
    
    def _load_heroes(self):
        """加载所有英雄"""
        heroes_config = self.config_loader.get_all_heroes()
        for hero_name, hero_config in heroes_config.items():
            self.heroes[hero_name] = Hero(hero_config)
        print(f"已加载 {len(self.heroes)} 个英雄")
    
    def _load_equipments(self):
        """加载所有装备"""
        equipments_config = self.config_loader.get_all_equipments()
        for eq_name, eq_config in equipments_config.items():
            self.equipments[eq_name] = Equipment(eq_config)
        print(f"已加载 {len(self.equipments)} 个装备")
    
    def _load_synergies(self):
        """加载所有羁绊"""
        synergies_config = self.config_loader.get_all_synergies()
        for synergy_name, synergy_config in synergies_config.items():
            self.synergies[synergy_name] = Synergy(synergy_config)
        print(f"已加载 {len(self.synergies)} 个羁绊")
    
    def get_hero(self, hero_name: str) -> Optional[Hero]:
        """
        获取英雄对象
        
        Args:
            hero_name: 英雄名称
            
        Returns:
            Hero对象，如果不存在则返回None
        """
        return self.heroes.get(hero_name)
    
    def get_equipment(self, equipment_name: str) -> Optional[Equipment]:
        """
        获取装备对象
        
        Args:
            equipment_name: 装备名称
            
        Returns:
            Equipment对象，如果不存在则返回None
        """
        return self.equipments.get(equipment_name)
    
    def equip_hero(self, hero_name: str, equipment_name: str) -> bool:
        """
        为英雄装备物品
        
        Args:
            hero_name: 英雄名称
            equipment_name: 装备名称
            
        Returns:
            是否装备成功
        """
        hero = self.get_hero(hero_name)
        equipment = self.get_equipment(equipment_name)
        
        if not hero:
            print(f"错误: 英雄 '{hero_name}' 不存在")
            return False
        
        if not equipment:
            print(f"错误: 装备 '{equipment_name}' 不存在")
            return False
        
        if hero.equip(equipment):
            print(f"成功为 {hero_name} 装备 {equipment_name}")
            return True
        else:
            print(f"失败: {hero_name} 已经装备了 {len(hero.equipments)} 个装备（最多3个）")
            return False
    
    def unequip_hero(self, hero_name: str, equipment_name: Optional[str] = None, index: Optional[int] = None) -> bool:
        """
        卸下英雄的装备
        
        Args:
            hero_name: 英雄名称
            equipment_name: 装备名称（可选）
            index: 装备索引（可选，0-2）
            
        Returns:
            是否卸下成功
        """
        hero = self.get_hero(hero_name)
        if not hero:
            print(f"错误: 英雄 '{hero_name}' 不存在")
            return False
        
        if hero.unequip(equipment_name, index):
            print(f"成功卸下 {hero_name} 的装备")
            return True
        else:
            print(f"失败: 无法卸下装备")
            return False
    
    def get_synergy(self, synergy_name: str) -> Optional[Synergy]:
        """
        获取羁绊对象
        
        Args:
            synergy_name: 羁绊名称
            
        Returns:
            Synergy对象，如果不存在则返回None
        """
        return self.synergies.get(synergy_name)
    
    def get_hero_final_stats(self, hero_name: str) -> Optional[Dict]:
        """
        获取英雄的最终属性（基础属性 + 装备加成 + 羁绊加成）
        
        Args:
            hero_name: 英雄名称
            
        Returns:
            最终属性字典，如果英雄不存在则返回None
        """
        hero = self.get_hero(hero_name)
        if not hero:
            return None
        
        return hero.get_final_stats(self.synergies)
    
    def calculate_synergy_levels(self, hero_names: List[str]) -> Dict[str, int]:
        """
        根据英雄列表计算激活的羁绊等级
        
        Args:
            hero_names: 英雄名称列表
            
        Returns:
            激活的羁绊字典 {synergy_name: activated_level}
        """
        # 统计每个羁绊的英雄数量
        synergy_counts: Dict[str, int] = {}
        
        for hero_name in hero_names:
            hero = self.get_hero(hero_name)
            if hero:
                for synergy_name in hero.synergy:
                    synergy_counts[synergy_name] = synergy_counts.get(synergy_name, 0) + 1
        
        # 计算每个羁绊的激活等级
        activated_synergies: Dict[str, int] = {}
        for synergy_name, hero_count in synergy_counts.items():
            synergy = self.get_synergy(synergy_name)
            if synergy:
                activated_level = synergy.get_activated_level(hero_count)
                if activated_level > 0:
                    activated_synergies[synergy_name] = activated_level
        
        return activated_synergies
    
    def set_hero_synergies(self, hero_name: str, activated_synergies: Dict[str, int]):
        """
        为英雄设置激活的羁绊等级
        
        Args:
            hero_name: 英雄名称
            activated_synergies: 激活的羁绊字典 {synergy_name: activated_level}
        """
        hero = self.get_hero(hero_name)
        if hero:
            hero.set_activated_synergies(activated_synergies)
    
    def list_synergies(self) -> List[str]:
        """列出所有羁绊名称"""
        return list(self.synergies.keys())
    
    def list_heroes(self) -> List[str]:
        """列出所有英雄名称"""
        return list(self.heroes.keys())
    
    def list_equipments(self) -> List[str]:
        """列出所有装备名称"""
        return list(self.equipments.keys())
    
    def list_hero_equipments(self, hero_name: str) -> List[str]:
        """
        列出英雄已装备的物品名称
        
        Args:
            hero_name: 英雄名称
            
        Returns:
            装备名称列表
        """
        hero = self.get_hero(hero_name)
        if not hero:
            return []
        
        return [eq.name for eq in hero.equipments]

