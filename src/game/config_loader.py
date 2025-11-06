#!/usr/bin/env python3
"""
配置文件加载器
用于加载 goldenshovel_qiangyinduijue.json 配置文件
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigLoader:
    """配置文件加载器"""
    
    def __init__(self, config_path: str = "configs/goldenshovel_qiangyinduijue.json"):
        """
        初始化配置加载器
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = Path(config_path)
        self.config_data: Dict[str, Any] = {}
        self.heroes: Dict[str, Dict] = {}
        self.equipments: Dict[str, Dict] = {}
        self.synergies: Dict[str, Dict] = {}
        
    def load(self) -> bool:
        """
        加载配置文件
        
        Returns:
            是否加载成功
        """
        if not self.config_path.exists():
            print(f"错误: 配置文件不存在: {self.config_path}")
            return False
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config_data = json.load(f)
            
            # 分类加载配置
            for key, value in self.config_data.items():
                if key.startswith("yingxiong_") or key == "daocaoren":
                    self.heroes[key] = value
                elif key.startswith("zhuangbei_"):
                    self.equipments[key] = value
                elif key.startswith("synergy_"):
                    self.synergies[key] = value
            
            print(f"配置加载成功:")
            print(f"  英雄数量: {len(self.heroes)}")
            print(f"  装备数量: {len(self.equipments)}")
            print(f"  羁绊数量: {len(self.synergies)}")
            return True
            
        except json.JSONDecodeError as e:
            print(f"错误: JSON解析失败: {e}")
            return False
        except Exception as e:
            print(f"错误: 加载配置文件时出错: {e}")
            return False
    
    def get_hero_config(self, hero_name: str) -> Optional[Dict]:
        """
        获取英雄配置
        
        Args:
            hero_name: 英雄名称
            
        Returns:
            英雄配置字典，如果不存在则返回None
        """
        return self.heroes.get(hero_name)
    
    def get_equipment_config(self, equipment_name: str) -> Optional[Dict]:
        """
        获取装备配置
        
        Args:
            equipment_name: 装备名称
            
        Returns:
            装备配置字典，如果不存在则返回None
        """
        return self.equipments.get(equipment_name)
    
    def get_synergy_config(self, synergy_name: str) -> Optional[Dict]:
        """
        获取羁绊配置
        
        Args:
            synergy_name: 羁绊名称
            
        Returns:
            羁绊配置字典，如果不存在则返回None
        """
        return self.synergies.get(synergy_name)
    
    def get_all_heroes(self) -> Dict[str, Dict]:
        """获取所有英雄配置"""
        return self.heroes.copy()
    
    def get_all_equipments(self) -> Dict[str, Dict]:
        """获取所有装备配置"""
        return self.equipments.copy()
    
    def get_all_synergies(self) -> Dict[str, Dict]:
        """获取所有羁绊配置"""
        return self.synergies.copy()

