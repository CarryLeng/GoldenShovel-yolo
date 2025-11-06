#!/usr/bin/env python3
"""
英雄类
"""

from typing import Dict, Optional, List
from equipment import Equipment
from synergy import Synergy, SynergyLevel


class Skill:
    """技能类"""
    
    def __init__(self, skill_config: Dict):
        """
        初始化技能
        
        Args:
            skill_config: 技能配置字典
        """
        self.damage = skill_config.get("damage", 0)
        self.duration = skill_config.get("duration", 0)
        self.cooldown = skill_config.get("cooldown", 0)
        self.cast_time = skill_config.get("cast_time", 0)
        self.range = skill_config.get("range", 0)
        self.target = skill_config.get("target", 0)
        self.type = skill_config.get("type", 0)
        self.effect = skill_config.get("effect", 0)
        self.description = skill_config.get("description", "")
    
    def __repr__(self):
        return f"Skill(damage={self.damage}, cooldown={self.cooldown}, description='{self.description}')"


class LevelStats:
    """等级属性类"""
    
    def __init__(self, level_config: Dict):
        """
        初始化等级属性
        
        Args:
            level_config: 等级配置字典（card_level_1/2/3）
        """
        self.hp = level_config.get("HP", 0)
        self.atk = level_config.get("ATK", 0)  # 基础攻击力
        self.ad = level_config.get("AD", 0)  # 物理攻击加成
        self.ap = level_config.get("AP", 0)  # 魔法攻击加成
        self.pdef = level_config.get("PDEF", 0)  # 物理防御
        self.mdef = level_config.get("MDEF", 0)  # 魔法防御
        self.atk_spd = level_config.get("ATK_SPD", 0)  # 攻击速度
        self.ls = level_config.get("LS", 0)  # 生命偷取
        self.crit = level_config.get("CRIT", 0)  # 暴击率
        self.crit_dmg = level_config.get("CRIT_DMG", 0)  # 暴击伤害
        self.db = level_config.get("DB", 0)  # 伤害提升
        self.dr = level_config.get("DR", 0)  # 伤害减免
        
        # 加载技能列表
        skills_config = level_config.get("skill", [])
        self.skills = [Skill(skill_cfg) for skill_cfg in skills_config]
    
    def get_stats_dict(self) -> Dict:
        """
        获取属性字典
        
        Returns:
            属性字典
        """
        return {
            "HP": self.hp,
            "ATK": self.atk,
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


class Hero:
    """英雄类"""
    
    MAX_EQUIPMENTS = 3  # 每个英雄最多装备3个装备
    
    def __init__(self, config: Dict):
        """
        初始化英雄
        
        Args:
            config: 英雄配置字典
        """
        self.name = config.get("name", "")
        self.ar = config.get("AR", 0)  # 攻击范围
        self.mp = config.get("MP", 0)  # 魔法值
        self.type = config.get("type", 0)  # 英雄类型：数字(1-6)或字符串(法术/物理/混合/magic/physical/mixed)
        self.synergy = config.get("synergy", [])  # 羁绊列表
        self.build = config.get("build", [])  # 推荐装备列表
        
        # 加载等级属性
        card_level_1 = config.get("card_level_1", {})
        card_level_2 = config.get("card_level_2", {})
        card_level_3 = config.get("card_level_3", {})
        
        self.level_1 = LevelStats(card_level_1)
        self.level_2 = LevelStats(card_level_2)
        self.level_3 = LevelStats(card_level_3)
        
        # 装备列表（最多3个）
        self.equipments: List[Equipment] = []
        
        # 当前等级（1-3）
        self.current_level = 1
        
        # 激活的羁绊等级字典 {synergy_name: activated_level}
        # 例如: {"synergy_KDA": 3, "synergy_dawansheshou": 2}
        self.activated_synergies: Dict[str, int] = {}
    
    def equip(self, equipment: Equipment) -> bool:
        """
        装备物品
        
        Args:
            equipment: 要装备的Equipment对象
            
        Returns:
            是否装备成功（如果已有3个装备则失败）
        """
        if len(self.equipments) >= Hero.MAX_EQUIPMENTS:
            return False
        
        self.equipments.append(equipment)
        return True
    
    def unequip(self, equipment_name: Optional[str] = None, index: Optional[int] = None) -> bool:
        """
        卸下装备
        
        Args:
            equipment_name: 装备名称（可选）
            index: 装备索引（可选，0-2）
            
        Returns:
            是否卸下成功
        """
        if equipment_name:
            for i, eq in enumerate(self.equipments):
                if eq.name == equipment_name:
                    self.equipments.pop(i)
                    return True
            return False
        elif index is not None and 0 <= index < len(self.equipments):
            self.equipments.pop(index)
            return True
        
        return False
    
    def get_current_level_stats(self) -> LevelStats:
        """
        获取当前等级的属性
        
        Returns:
            当前等级的LevelStats对象
        """
        if self.current_level == 1:
            return self.level_1
        elif self.current_level == 2:
            return self.level_2
        else:
            return self.level_3
    
    def set_activated_synergies(self, activated_synergies: Dict[str, int]):
        """
        设置激活的羁绊等级
        
        Args:
            activated_synergies: 激活的羁绊字典 {synergy_name: activated_level}
        """
        self.activated_synergies = activated_synergies.copy()
    
    def set_synergy_level(self, synergy_name: str, level: int):
        """
        设置单个羁绊的激活等级
        
        Args:
            synergy_name: 羁绊名称
            level: 激活等级（0表示未激活）
        """
        if level > 0:
            self.activated_synergies[synergy_name] = level
        elif synergy_name in self.activated_synergies:
            del self.activated_synergies[synergy_name]
    
    def get_final_stats(self, synergies: Optional[Dict[str, Synergy]] = None) -> Dict:
        """
        获取最终属性（基础属性 + 装备加成 + 羁绊加成）
        
        Args:
            synergies: 羁绊字典 {synergy_name: Synergy对象}，如果为None则不计算羁绊加成
        
        Returns:
            最终属性字典
        """
        base_stats = self.get_current_level_stats()
        stats = base_stats.get_stats_dict().copy()  # 复制基础属性
        
        # 累加所有装备的数值属性加成
        hp_per_total = 0  # 累计百分比HP加成
        hp_regen_per_total = 0  # 累计生命回复百分比加成
        
        for equipment in self.equipments:
            eq_stats = equipment.get_stats_dict()
            
            # 累加数值属性
            stats["HP"] += eq_stats.get("HP", 0)
            stats["PDEF"] += eq_stats.get("PDEF", 0)
            stats["MDEF"] += eq_stats.get("MDEF", 0)
            
            # 累加属性加成（AD, AP等可能是百分比或数值）
            stats["AD"] += eq_stats.get("AD", 0)
            stats["AP"] += eq_stats.get("AP", 0)
            stats["ATK_SPD"] += eq_stats.get("ATK_SPD", 0)
            stats["LS"] += eq_stats.get("LS", 0)
            stats["CRIT"] += eq_stats.get("CRIT", 0)
            stats["CRIT_DMG"] += eq_stats.get("CRIT_DMG", 0)
            stats["DB"] += eq_stats.get("DB", 0)
            stats["DR"] += eq_stats.get("DR", 0)
            
            # 累加百分比HP加成（最后统一计算）
            hp_per_total += eq_stats.get("HP_PER", 0)
            # 累加生命回复百分比加成
            hp_regen_per_total += eq_stats.get("HP_REGEN_PER", 0)
        
        # 累加羁绊加成
        if synergies:
            # 累计百分比加成（需要在数值加成之后计算）
            synergy_hp_per_total = 0
            synergy_ad_per_total = 0
            synergy_ap_per_total = 0
            synergy_pdef_per_total = 0
            synergy_mdef_per_total = 0
            synergy_td_per_total = 0
            
            for synergy_name, activated_level in self.activated_synergies.items():
                synergy = synergies.get(synergy_name)
                if synergy:
                    synergy_level = synergy.get_level(activated_level)
                    if synergy_level:
                        synergy_stats = synergy_level.get_stats_dict()
                        
                        # 累加数值属性
                        stats["HP"] += synergy_stats.get("HP", 0)
                        stats["AD"] += synergy_stats.get("AD", 0)
                        stats["AP"] += synergy_stats.get("AP", 0)
                        stats["PDEF"] += synergy_stats.get("PDEF", 0)
                        stats["MDEF"] += synergy_stats.get("MDEF", 0)
                        stats["ATK_SPD"] += synergy_stats.get("ATK_SPD", 0)
                        stats["LS"] += synergy_stats.get("LS", 0)
                        stats["CRIT"] += synergy_stats.get("CRIT", 0)
                        stats["CRIT_DMG"] += synergy_stats.get("CRIT_DMG", 0)
                        stats["TD"] = stats.get("TD", 0) + synergy_stats.get("TD", 0)
                        stats["DB"] += synergy_stats.get("DB", 0)
                        stats["DR"] += synergy_stats.get("DR", 0)
                        stats["CP_PER"] = stats.get("CP_PER", 0) + synergy_stats.get("CP_PER", 0)
                        
                        # 累加百分比加成
                        synergy_hp_per_total += synergy_stats.get("HP_PER", 0)
                        synergy_ad_per_total += synergy_stats.get("AD_PER", 0)
                        synergy_ap_per_total += synergy_stats.get("AP_PER", 0)
                        synergy_pdef_per_total += synergy_stats.get("PDEF_PER", 0)
                        synergy_mdef_per_total += synergy_stats.get("MDEF_PER", 0)
                        synergy_td_per_total += synergy_stats.get("TD_PER", 0)
            
            # 应用百分比加成（在装备加成之后）
            if synergy_hp_per_total > 0:
                hp_per_total += synergy_hp_per_total
            if synergy_ad_per_total > 0:
                stats["AD"] = stats["AD"] * (1 + synergy_ad_per_total)
            if synergy_ap_per_total > 0:
                stats["AP"] = stats["AP"] * (1 + synergy_ap_per_total)
            if synergy_pdef_per_total > 0:
                stats["PDEF"] = stats["PDEF"] * (1 + synergy_pdef_per_total)
            if synergy_mdef_per_total > 0:
                stats["MDEF"] = stats["MDEF"] * (1 + synergy_mdef_per_total)
            if synergy_td_per_total > 0:
                stats["TD"] = stats.get("TD", 0) * (1 + synergy_td_per_total)
        
        # 最后处理百分比生命值加成（基于累加后的HP值）
        if hp_per_total > 0:
            stats["HP"] = stats["HP"] * (1 + hp_per_total)
        
        # 添加生命回复百分比到最终属性
        stats["HP_REGEN_PER"] = hp_regen_per_total
        
        return stats
    
    def set_level(self, level: int):
        """
        设置英雄等级
        
        Args:
            level: 等级（1-3）
        """
        if 1 <= level <= 3:
            self.current_level = level
    
    def get_skills(self) -> List[Skill]:
        """
        获取当前等级的所有技能
        
        Returns:
            技能列表
        """
        return self.get_current_level_stats().skills
    
    def _get_stat_coefficients(self) -> tuple:
        """
        根据英雄类型获取属性系数
        
        支持数字类型（1-6）和字符串类型（magic/physical/mixed/法术/物理/混合）
        数字类型映射：
        - 1: 物理输出 (AD高、防御中、CRIT高)
        - 2: 魔法输出 (AP高、防御中、CRIT高)
        - 3: 混合输出 (AD/AP中、防御中、CRIT中)
        - 4: 物理坦克 (AD中、防御高、CRIT低)
        - 5: 魔法坦克 (AP中、防御高、CRIT低)
        - 6: 混合坦克 (AD/AP中、防御高、CRIT低)
        - 0/其他: 默认混合输出
        
        Returns:
            (AD系数, AP系数, PDEF系数, MDEF系数, LS系数, CRIT系数) 元组
        """
        # 处理数字类型
        if isinstance(self.type, (int, float)):
            type_num = int(self.type)
            if type_num == 1:  # 物理输出
                # AD高、AP低、防御中等、CRIT高、LS中等
                return (1.2, 1.0, 1.0, 1.0, 1.0, 1.3)
            elif type_num == 2:  # 魔法输出
                # AD低、AP高、防御中等、CRIT高、LS中等
                return (1.0, 1.2, 1.0, 1.0, 1.0, 1.3)
            elif type_num == 3:  # 混合输出
                # AD和AP中等、防御中等、CRIT中等、LS中等
                return (1.1, 1.1, 1.0, 1.0, 1.0, 1.1)
            elif type_num == 4:  # 物理坦克
                # AD中等、AP低、防御高、CRIT低、LS高
                return (1.0, 0.8, 1.3, 1.2, 1.2, 0.9)
            elif type_num == 5:  # 魔法坦克
                # AD低、AP中等、防御高、CRIT低、LS高
                return (0.8, 1.0, 1.2, 1.3, 1.2, 0.9)
            elif type_num == 6:  # 混合坦克
                # AD和AP中等、防御高、CRIT低、LS高
                return (0.9, 0.9, 1.25, 1.25, 1.2, 0.9)
            else:  # 默认混合输出
                return (1.1, 1.1, 1.0, 1.0, 1.0, 1.1)
        
        # 处理字符串类型（简化为输出类）
        if isinstance(self.type, str):
            hero_type = self.type.lower()
            if hero_type in ["magic", "法术", "魔法"]:
                # 法术类英雄（默认输出）：AD低、AP高、防御中等、CRIT高
                return (1.0, 1.2, 1.0, 1.0, 1.0, 1.3)
            elif hero_type in ["physical", "物理"]:
                # 物理类英雄（默认输出）：AD高、AP低、防御中等、CRIT高
                return (1.2, 1.0, 1.0, 1.0, 1.0, 1.3)
            elif hero_type in ["mixed", "混合"]:
                # 混合类英雄（默认输出）：AD和AP中等、防御中等、CRIT中等
                return (1.1, 1.1, 1.0, 1.0, 1.0, 1.1)
            elif hero_type in ["tank", "坦克"]:
                # 坦克类英雄（默认混合坦克）：防御高、攻击中等
                return (0.9, 0.9, 1.25, 1.25, 1.2, 0.9)
        
        # 默认使用混合输出的系数
        return (1.1, 1.1, 1.0, 1.0, 1.0, 1.1)
    
    def calculate_power(self, synergies: Optional[Dict[str, Synergy]] = None) -> float:
        """
        计算英雄战力
        
        战力计算公式：
        - 基础战力 = HP * 0.1 + ATK * 2 + AD * AD系数 + AP * AP系数 + 
                     PDEF * PDEF系数 + MDEF * MDEF系数 + ATK_SPD * 10 + 
                     LS * LS系数 + CRIT * CRIT系数 + CRIT_DMG * CRIT系数 + 
                     (DB + DR) * 3
        - 推荐装备加成：如果装备了推荐装备（build列表中的装备），每个推荐装备额外增加15%的战力
        - 各属性系数根据英雄类型调整（输出类重视攻击/暴击，坦克类重视防御/生命偷取）
        
        Args:
            synergies: 羁绊字典 {synergy_name: Synergy对象}，如果为None则不计算羁绊加成
        
        Returns:
            英雄战力值（浮点数）
        """
        # 获取最终属性
        final_stats = self.get_final_stats(synergies)
        
        # 根据英雄类型获取属性系数
        ad_coef, ap_coef, pdef_coef, mdef_coef, ls_coef, crit_coef = self._get_stat_coefficients()
        
        # 基础战力计算
        hp_score = final_stats.get("HP", 0) * 0.1
        atk_score = final_stats.get("ATK", 0) * 2.0
        ad_score = final_stats.get("AD", 0) * ad_coef
        ap_score = final_stats.get("AP", 0) * ap_coef
        pdef_score = final_stats.get("PDEF", 0) * pdef_coef
        mdef_score = final_stats.get("MDEF", 0) * mdef_coef
        atk_spd_score = final_stats.get("ATK_SPD", 0) * 10.0
        ls_score = final_stats.get("LS", 0) * ls_coef * 10.0  # LS也需要适当放大
        crit_score = final_stats.get("CRIT", 0) * crit_coef * 5.0
        crit_dmg_score = final_stats.get("CRIT_DMG", 0) * crit_coef * 5.0
        damage_score = (final_stats.get("DB", 0) + final_stats.get("DR", 0)) * 3.0
        
        base_power = hp_score + atk_score + ad_score + ap_score + pdef_score + mdef_score + atk_spd_score + ls_score + crit_score + crit_dmg_score + damage_score
        
        # 计算推荐装备加成
        # 获取已装备的装备名称列表
        equipped_names = [eq.name for eq in self.equipments]
        
        # 计算装备了推荐装备的数量
        recommended_equipped_count = 0
        for recommended_eq in self.build:
            if recommended_eq in equipped_names:
                recommended_equipped_count += 1
        
        # 每个推荐装备增加15%战力
        if recommended_equipped_count > 0:
            bonus_multiplier = 1.0 + (recommended_equipped_count * 0.15)
            final_power = base_power * bonus_multiplier
        else:
            final_power = base_power
        
        return final_power
    
    def get_power_breakdown(self, synergies: Optional[Dict[str, Synergy]] = None) -> Dict:
        """
        获取战力详细分解信息
        
        Args:
            synergies: 羁绊字典 {synergy_name: Synergy对象}，如果为None则不计算羁绊加成
        
        Returns:
            包含基础战力和加成信息的字典
        """
        final_stats = self.get_final_stats(synergies)
        
        # 根据英雄类型获取属性系数
        ad_coef, ap_coef, pdef_coef, mdef_coef, ls_coef, crit_coef = self._get_stat_coefficients()
        
        # 基础战力计算
        hp_score = final_stats.get("HP", 0) * 0.1
        atk_score = final_stats.get("ATK", 0) * 2.0
        ad_score = final_stats.get("AD", 0) * ad_coef
        ap_score = final_stats.get("AP", 0) * ap_coef
        pdef_score = final_stats.get("PDEF", 0) * pdef_coef
        mdef_score = final_stats.get("MDEF", 0) * mdef_coef
        atk_spd_score = final_stats.get("ATK_SPD", 0) * 10.0
        ls_score = final_stats.get("LS", 0) * ls_coef * 10.0
        crit_score = final_stats.get("CRIT", 0) * crit_coef * 5.0
        crit_dmg_score = final_stats.get("CRIT_DMG", 0) * crit_coef * 5.0
        damage_score = (final_stats.get("DB", 0) + final_stats.get("DR", 0)) * 3.0
        
        base_power = hp_score + atk_score + ad_score + ap_score + pdef_score + mdef_score + atk_spd_score + ls_score + crit_score + crit_dmg_score + damage_score
        
        # 推荐装备信息
        equipped_names = [eq.name for eq in self.equipments]
        recommended_equipped = [eq for eq in self.build if eq in equipped_names]
        recommended_equipped_count = len(recommended_equipped)
        
        # 计算加成
        bonus_multiplier = 1.0
        bonus_percent = 0.0
        if recommended_equipped_count > 0:
            bonus_percent = recommended_equipped_count * 15.0
            bonus_multiplier = 1.0 + (bonus_percent / 100.0)
        
        final_power = base_power * bonus_multiplier
        
        return {
            "base_power": base_power,
            "hero_type": self.type,
            "coefficients": {
                "AD": ad_coef,
                "AP": ap_coef,
                "PDEF": pdef_coef,
                "MDEF": mdef_coef,
                "LS": ls_coef,
                "CRIT": crit_coef
            },
            "recommended_build": self.build,
            "recommended_equipped": recommended_equipped,
            "recommended_equipped_count": recommended_equipped_count,
            "bonus_percent": bonus_percent,
            "bonus_multiplier": bonus_multiplier,
            "final_power": final_power,
            "breakdown": {
                "HP": hp_score,
                "ATK": atk_score,
                "AD": ad_score,
                "AP": ap_score,
                "PDEF": pdef_score,
                "MDEF": mdef_score,
                "ATK_SPD": atk_spd_score,
                "LS": ls_score,
                "CRIT": crit_score,
                "CRIT_DMG": crit_dmg_score,
                "DAMAGE": damage_score
            }
        }
    
    def __repr__(self):
        equipment_names = [eq.name for eq in self.equipments]
        return f"Hero(name='{self.name}', level={self.current_level}, AR={self.ar}, MP={self.mp}, equipments={equipment_names})"

