# 配置文件说明文档

本文档说明 `configs` 目录下 JSON 配置文件中各属性字段的含义和用法。

## 目录

- [配置文件概述](#配置文件概述)
- [配置结构](#配置结构)
- [字段说明](#字段说明)
  - [英雄/角色配置](#英雄角色配置)
  - [装备配置](#装备配置)
  - [羁绊配置](#羁绊配置)
- [配置示例](#配置示例)
- [使用说明](#使用说明)

---

## 配置文件概述

配置文件 `goldenshovel_qiangyinduijue.json` 用于存储游戏对象（英雄、装备、羁绊等）的属性信息。配置文件采用 JSON 格式，支持嵌套结构。

## 配置结构

配置文件采用以下基本结构：

```json
{
    "对象名称_1": {
        "属性字段": "值"
    },
    "对象名称_2": {
        "属性字段": "值"
    }
}
```

配置文件支持三种类型的对象：
- **英雄**：以 `yingxiong_` 开头或 `daocaoren` 的对象
- **装备**：以 `zhuangbei_` 开头的对象
- **羁绊**：以 `synergy_` 开头的对象

---

## 字段说明

### 英雄/角色配置

用于配置游戏中的英雄或角色对象的属性信息。

#### 配置块示例

```json
"yingxiong_aike": {
    "name": "yingxiong_aike",
    "type": 1,
    "AR": 1,
    "MP": 30,
    "synergy": ["synergy_8bit", "synergy_dawansheshou"],
    "build": ["zhuangbei_anzhua", "zhuangbei_banjia"],
    "card_level_1": {
        "HP": 650,
        "ATK": 0,
        "AD": 58,
        "AP": 20,
        "PDEF": 35,
        "MDEF": 30,
        "ATK_SPD": 0.65,
        "LS": 0,
        "CRIT": 0,
        "CRIT_DMG": 175,
        "DB": 0,
        "DR": 0,
        "skill": [
            {
                "damage": 100,
                "duration": 0,
                "cooldown": 5,
                "cast_time": 0.5,
                "range": 500,
                "target": 1,
                "type": 1,
                "effect": 0,
                "description": "技能描述"
            }
        ]
    },
    "card_level_2": { /* ... */ },
    "card_level_3": { /* ... */ }
}
```

#### 字段说明

##### 基础字段

| 字段名 | 类型 | 说明 | 示例值 |
|--------|------|------|--------|
| `name` | `string` | 对象名称标识符，通常与配置块键名相同 | `"yingxiong_aike"` |
| `type` | `number` | **英雄类型**：1-物理输出，2-魔法输出，3-混合输出，4-物理坦克，5-魔法坦克，6-混合坦克，0-默认混合输出 | `1` |
| `AR` | `number` | **攻击范围** (Attack Range)，角色的攻击距离 | `1` |
| `MP` | `number` | **魔法值** (Mana Points)，角色的魔法值 | `30` |
| `synergy` | `array[string]` | **羁绊列表**，该英雄所属的羁绊名称列表 | `["synergy_8bit", "synergy_dawansheshou"]` |
| `build` | `array[string]` | **推荐装备列表** (Build)，该英雄推荐的装备名称列表 | `["zhuangbei_anzhua", "zhuangbei_banjia"]` |

##### 等级属性字段

每个等级配置对象（`card_level_1`, `card_level_2`, `card_level_3`）包含以下属性：

| 字段名 | 类型 | 说明 | 示例值 |
|--------|------|------|--------|
| `HP` | `number` | **生命值** (Health Points)，角色的基础生命值 | `650` |
| `ATK` | `number` | **基础攻击力** (Attack)，角色的基础攻击力 | `0` |
| `AD` | `number` | **物理攻击** (Attack Damage)，角色的物理攻击力加成 | `58` |
| `AP` | `number` | **魔法攻击** (Ability Power)，角色的魔法攻击力加成 | `20` |
| `PDEF` | `number` | **物理防御** (Physical Defense)，角色的物理防御能力 | `35` |
| `MDEF` | `number` | **魔法防御** (Magic Defense)，角色的魔法防御能力 | `30` |
| `ATK_SPD` | `number` | **攻击速度** (Attack Speed)，角色的攻击频率或速度 | `0.65` |
| `LS` | `number` | **生命偷取** (Life Steal)，攻击时恢复生命值的百分比 | `0` (通常为百分比) |
| `CRIT` | `number` | **暴击率** (Critical Rate)，触发暴击的几率百分比 | `0` (通常为 0-100) |
| `CRIT_DMG` | `number` | **暴击伤害** (Critical Damage)，暴击时的伤害倍率或百分比 | `175` (通常为百分比或倍率) |
| `DB` | `number` | **伤害提升** (Damage Boost) | `0` |
| `DR` | `number` | **伤害减免** (Damage Reduction)，通常为百分比 | `0` (通常为百分比) |
| `skill` | `array[object]` | **技能列表**，该等级拥有的技能配置数组 | 见下方技能配置 |

##### 技能配置字段

`skill` 数组中的每个技能对象包含以下字段：

| 字段名 | 类型 | 说明 | 示例值 |
|--------|------|------|--------|
| `damage` | `number` | **伤害值**，技能造成的伤害 | `100` |
| `duration` | `number` | **持续时间**，技能效果的持续时间（秒） | `0` |
| `cooldown` | `number` | **冷却时间**，技能冷却时间（秒） | `5` |
| `cast_time` | `number` | **施法时间**，技能施法所需时间（秒） | `0.5` |
| `range` | `number` | **范围**，技能的作用范围 | `500` |
| `target` | `number` | **目标类型**，技能的目标类型标识 | `1` |
| `type` | `number` | **技能类型**，技能类型标识 | `1` |
| `effect` | `number` | **效果**，技能效果标识 | `0` |
| `description` | `string` | **描述**，技能的文字描述 | `"技能描述"` |

##### 英雄类型说明

`type` 字段用于区分英雄类型，影响战力计算时的属性系数：

- **输出类**：
  - `1`：物理输出（AD系数高）
  - `2`：魔法输出（AP系数高）
  - `3`：混合输出（AD/AP平衡）
- **坦克类**：
  - `4`：物理坦克（防御系数高）
  - `5`：魔法坦克（防御系数高）
  - `6`：混合坦克（防御系数高）
- `0`：默认混合输出（未指定类型时使用）

#### 等级配置说明

- `card_level_1` 表示该英雄在1级时的属性
- `card_level_2` 表示该英雄在2级时的属性
- `card_level_3` 表示该英雄在3级时的属性
- 每个等级配置都包含相同的属性字段
- 每个等级可以配置多个技能（`skill` 数组可以包含多个技能对象）
- 不同等级的属性值和技能可以不同，反映角色成长
- `synergy` 和 `build` 字段用于指定英雄的羁绊和推荐装备配置

---

### 装备配置

用于配置游戏中的装备对象，包含装备的属性加成信息。

#### 配置块示例

```json
"zhuangbei_anzhua": {
    "name": "zhuangbei_anzhua",
    "HP": 300,
    "HP_PER": 0.025,
    "HP_REGEN_PER": 0,
    "AD": 15,
    "AP": 0,
    "PDEF": 10,
    "MDEF": 0,
    "ATK_SPD": 0.15,
    "LS": 0,
    "CRIT": 0,
    "CRIT_DMG": 0,
    "DB": 0,
    "DR": 0
}
```

#### 字段说明

| 字段名 | 类型 | 说明 | 示例值 |
|--------|------|------|--------|
| `name` | `string` | 对象名称标识符，通常与配置块键名相同 | `"zhuangbei_anzhua"` |
| `HP` | `number` | **生命值加成**，装备提供的生命值加成（数值） | `300` |
| `HP_PER` | `number` | **生命值百分比加成**，装备提供的生命值百分比加成 | `0.025` (表示2.5%) |
| `HP_REGEN_PER` | `number` | **生命值恢复百分比加成**，装备提供的生命值恢复百分比加成 | `0` (通常为百分比) |
| `AD` | `number` | **物理攻击加成** (Attack Damage)，装备提供的物理攻击力加成 | `15` 或 `0.2` (数值或百分比) |
| `AP` | `number` | **魔法攻击加成** (Ability Power)，装备提供的魔法攻击力加成 | `0` 或 `0.1` (数值或百分比) |
| `PDEF` | `number` | **物理防御加成** (Physical Defense)，装备提供的物理防御能力加成 | `10` |
| `MDEF` | `number` | **魔法防御加成** (Magic Defense)，装备提供的魔法防御能力加成 | `0` |
| `ATK_SPD` | `number` | **攻击速度加成** (Attack Speed)，装备提供的攻击速度加成 | `0.15` (通常为百分比) |
| `LS` | `number` | **生命偷取加成** (Life Steal)，装备提供的生命偷取百分比加成 | `0` (通常为百分比) |
| `CRIT` | `number` | **暴击率加成** (Critical Rate)，装备提供的暴击率百分比加成 | `0` (通常为 0-100) |
| `CRIT_DMG` | `number` | **暴击伤害加成** (Critical Damage)，装备提供的暴击伤害倍率或百分比加成 | `0` (通常为百分比或倍率) |
| `DB` | `number` | **伤害提升加成** (Damage Boost)，装备提供的伤害提升 | `0` |
| `DR` | `number` | **伤害减免加成** (Damage Reduction)，装备提供的伤害减免百分比 | `0` (通常为百分比) |

#### 装备配置说明

- 装备配置包含属性加成字段，这些数值表示装备对英雄的属性加成
- 当英雄装备该物品时，这些数值会叠加到英雄的基础属性上
- `HP` 和 `HP_PER` 的区别：
  - `HP`：直接增加固定数值的生命值
  - `HP_PER`：按百分比增加生命值（基于累加后的总HP值）
- `AD` 和 `AP` 可以是数值或百分比，根据实际配置而定
- 每个英雄最多可以装备3个装备

---

### 羁绊配置

用于配置游戏中的羁绊（Synergy）对象，包含羁绊等级和对应的属性加成。

#### 配置块示例

```json
"synergy_KDA": {
    "name": "synergy_KDA",
    "synergy_list": [
        {
            "level": 1,
            "HP": 100,
            "AD": 10,
            "AP": 10,
            "PDEF": 5,
            "MDEF": 5,
            "ATK_SPD": 0.1,
            "LS": 0,
            "CRIT": 5,
            "CRIT_DMG": 0,
            "DB": 0,
            "DR": 0
        },
        {
            "level": 2,
            "HP": 200,
            "AD": 20,
            "AP": 20,
            "PDEF": 10,
            "MDEF": 10,
            "ATK_SPD": 0.2,
            "LS": 0.05,
            "CRIT": 10,
            "CRIT_DMG": 10,
            "DB": 0,
            "DR": 0
        }
    ]
}
```

#### 字段说明

| 字段名 | 类型 | 说明 | 示例值 |
|--------|------|------|--------|
| `name` | `string` | 羁绊名称标识符，通常与配置块键名相同 | `"synergy_KDA"` |
| `synergy_list` | `array[object]` | **羁绊等级列表**，每个等级包含对应的属性加成 | 见下方等级配置 |

##### 羁绊等级配置字段

`synergy_list` 数组中的每个等级对象包含以下字段：

| 字段名 | 类型 | 说明 | 示例值 |
|--------|------|------|--------|
| `level` | `number` | **羁绊等级**，羁绊激活的等级 | `1`, `2`, `3` 等 |
| `HP` | `number` | **生命值加成** | `100` |
| `AD` | `number` | **物理攻击加成** (Attack Damage) | `10` |
| `AP` | `number` | **魔法攻击加成** (Ability Power) | `10` |
| `PDEF` | `number` | **物理防御加成** (Physical Defense) | `5` |
| `MDEF` | `number` | **魔法防御加成** (Magic Defense) | `5` |
| `ATK_SPD` | `number` | **攻击速度加成** (Attack Speed) | `0.1` |
| `LS` | `number` | **生命偷取加成** (Life Steal) | `0` |
| `CRIT` | `number` | **暴击率加成** (Critical Rate) | `5` (通常为 0-100) |
| `CRIT_DMG` | `number` | **暴击伤害加成** (Critical Damage) | `0` |
| `DB` | `number` | **伤害提升加成** (Damage Boost) | `0` |
| `DR` | `number` | **伤害减免加成** (Damage Reduction) | `0` (通常为百分比) |

#### 羁绊配置说明

- 羁绊配置包含多个等级，每个等级对应不同的属性加成
- `level` 字段表示羁绊激活的等级（通常为1、2、3等）
- 当英雄组合满足羁绊条件时，会激活对应等级的属性加成
- 每个羁绊可以有多个等级配置，表示不同数量的英雄组合时激活的效果

---

## 配置示例

### 完整配置文件示例

```json
{
    "yingxiong_aike": {
        "name": "yingxiong_aike",
        "type": 1,
        "AR": 1,
        "MP": 30,
        "synergy": ["synergy_8bit"],
        "build": ["zhuangbei_anzhua", "zhuangbei_banjia"],
        "card_level_1": {
            "HP": 650,
            "ATK": 0,
            "AD": 58,
            "AP": 20,
            "PDEF": 35,
            "MDEF": 30,
            "ATK_SPD": 0.65,
            "LS": 0,
            "CRIT": 0,
            "CRIT_DMG": 175,
            "DB": 0,
            "DR": 0,
            "skill": [
                {
                    "damage": 100,
                    "duration": 0,
                    "cooldown": 5,
                    "cast_time": 0.5,
                    "range": 500,
                    "target": 1,
                    "type": 1,
                    "effect": 0,
                    "description": "基础攻击"
                }
            ]
        },
        "card_level_2": {
            "HP": 750,
            "ATK": 0,
            "AD": 68,
            "AP": 25,
            "PDEF": 40,
            "MDEF": 35,
            "ATK_SPD": 0.70,
            "LS": 0,
            "CRIT": 0,
            "CRIT_DMG": 175,
            "DB": 0,
            "DR": 0,
            "skill": [
                {
                    "damage": 150,
                    "duration": 0,
                    "cooldown": 4,
                    "cast_time": 0.5,
                    "range": 500,
                    "target": 1,
                    "type": 1,
                    "effect": 0,
                    "description": "强化攻击"
                }
            ]
        },
        "card_level_3": {
            "HP": 850,
            "ATK": 0,
            "AD": 78,
            "AP": 30,
            "PDEF": 45,
            "MDEF": 40,
            "ATK_SPD": 0.75,
            "LS": 0,
            "CRIT": 0,
            "CRIT_DMG": 175,
            "DB": 0,
            "DR": 0,
            "skill": [
                {
                    "damage": 200,
                    "duration": 0,
                    "cooldown": 3,
                    "cast_time": 0.5,
                    "range": 500,
                    "target": 1,
                    "type": 1,
                    "effect": 0,
                    "description": "终极攻击"
                }
            ]
        }
    },
    "zhuangbei_anzhua": {
        "name": "zhuangbei_anzhua",
        "HP": 300,
        "HP_PER": 0.025,
        "HP_REGEN_PER": 0,
        "AD": 15,
        "AP": 0,
        "PDEF": 10,
        "MDEF": 0,
        "ATK_SPD": 0.15,
        "LS": 0,
        "CRIT": 0,
        "CRIT_DMG": 0,
        "DB": 0,
        "DR": 0
    },
    "synergy_KDA": {
        "name": "synergy_KDA",
        "synergy_list": [
            {
                "level": 1,
                "HP": 100,
                "AD": 10,
                "AP": 10,
                "PDEF": 5,
                "MDEF": 5,
                "ATK_SPD": 0.1,
                "LS": 0,
                "CRIT": 5,
                "CRIT_DMG": 0,
                "DB": 0,
                "DR": 0
            }
        ]
    }
}
```

> **注意**: 
> - 英雄配置中的 `synergy` 和 `build` 字段是可选字段
> - 装备配置中的 `HP_PER` 和 `HP_REGEN_PER` 是百分比字段
> - 技能可以配置多个，每个等级可以有不同的技能
> - 羁绊可以有多个等级配置

---

## 使用说明

### 1. 添加新对象配置

在配置文件中添加新的配置块：

```json
"新对象名称": {
    "name": "新对象名称",
    // 根据对象类型添加相应字段
}
```

### 2. 修改英雄属性

找到对应的英雄配置块，修改基础属性或 `card_level_X` 中的数值：

```json
"yingxiong_aike": {
    "name": "yingxiong_aike",
    "type": 1,           // 修改英雄类型
    "AR": 1,             // 修改攻击范围
    "MP": 30,            // 修改魔法值
    "synergy": ["synergy_8bit"],  // 修改羁绊列表
    "build": ["zhuangbei_anzhua"],  // 修改推荐装备
    "card_level_1": {
        "HP": 650,       // 修改生命值
        "ATK": 0,        // 修改基础攻击力
        "AD": 58,        // 修改物理攻击
        "AP": 20,        // 修改魔法攻击
        "PDEF": 35,      // 修改物理防御
        "MDEF": 30,      // 修改魔法防御
        "ATK_SPD": 0.65, // 修改攻击速度
        "LS": 0,         // 修改生命偷取
        "CRIT": 0,       // 修改暴击率
        "CRIT_DMG": 175, // 修改暴击伤害
        "DB": 0,         // 修改伤害提升
        "DR": 0,         // 修改伤害减免
        "skill": [ /* 技能配置 */ ]
    },
    // ... 其他等级配置
}
```

### 3. 修改装备属性

找到对应的装备配置块，修改属性加成数值：

```json
"zhuangbei_anzhua": {
    "name": "zhuangbei_anzhua",
    "HP": 300,           // 修改生命值加成（数值）
    "HP_PER": 0.025,     // 修改生命值百分比加成（2.5%）
    "HP_REGEN_PER": 0,   // 修改生命值恢复百分比加成
    "AD": 15,            // 修改物理攻击加成
    "AP": 0,             // 修改魔法攻击加成
    "PDEF": 10,          // 修改物理防御加成
    "MDEF": 0,           // 修改魔法防御加成
    "ATK_SPD": 0.15,     // 修改攻击速度加成
    "LS": 0,             // 修改生命偷取加成
    "CRIT": 0,           // 修改暴击率加成
    "CRIT_DMG": 0,       // 修改暴击伤害加成
    "DB": 0,             // 修改伤害提升加成
    "DR": 0              // 修改伤害减免加成
}
```

### 4. 配置英雄推荐装备和羁绊

在英雄配置中添加或修改 `build` 和 `synergy` 字段：

```json
"yingxiong_aike": {
    "name": "yingxiong_aike",
    "type": 1,
    "AR": 1,
    "MP": 30,
    "synergy": ["synergy_8bit", "synergy_dawansheshou"],  // 羁绊列表
    "build": ["zhuangbei_anzhua", "zhuangbei_banjia"],    // 推荐装备列表
    // ... 等级属性配置
}
```

### 5. 配置技能

在英雄等级配置中添加或修改 `skill` 字段：

```json
"card_level_1": {
    // ... 其他属性
    "skill": [
        {
            "damage": 100,        // 技能伤害
            "duration": 0,        // 持续时间
            "cooldown": 5,        // 冷却时间
            "cast_time": 0.5,     // 施法时间
            "range": 500,         // 范围
            "target": 1,          // 目标类型
            "type": 1,            // 技能类型
            "effect": 0,          // 效果
            "description": "基础攻击技能"  // 描述
        },
        {
            // 可以配置多个技能
            "damage": 200,
            "duration": 3,
            "cooldown": 10,
            "cast_time": 1.0,
            "range": 800,
            "target": 2,
            "type": 2,
            "effect": 1,
            "description": "范围攻击技能"
        }
    ]
}
```

### 6. 配置羁绊

在羁绊配置中添加多个等级：

```json
"synergy_KDA": {
    "name": "synergy_KDA",
    "synergy_list": [
        {
            "level": 1,    // 等级1的加成
            "HP": 100,
            "AD": 10,
            // ... 其他属性
        },
        {
            "level": 2,    // 等级2的加成
            "HP": 200,
            "AD": 20,
            // ... 其他属性
        }
    ]
}
```

### 7. 注意事项

- **JSON 格式**：确保 JSON 格式正确，注意逗号和引号的使用
- **数据类型**：数值字段使用数字而非字符串（不要加引号）
- **数组格式**：`build`、`synergy`、`skill`、`synergy_list` 字段使用方括号 `[]`，元素用逗号分隔
- **字符串格式**：数组中的字符串元素需加引号，如 `"zhuangbei_anzhua"`
- **属性一致性**：装备属性字段与英雄等级属性字段保持一致，便于计算属性叠加
- **build 字段**：`build` 字段中的装备名称必须与配置文件中其他装备配置块的键名一致
- **synergy 字段**：`synergy` 字段中的羁绊名称必须与配置文件中其他羁绊配置块的键名一致
- **技能数组**：每个等级可以配置多个技能，技能数组可以包含多个技能对象
- **百分比字段**：`HP_PER`、`HP_REGEN_PER` 等百分比字段使用小数表示（如 0.025 表示 2.5%）

### 8. 验证配置

在使用配置前，建议：
- 检查 JSON 格式是否正确（可使用 JSON 验证工具）
- 确认 `build` 字段中引用的装备名称在配置文件中存在
- 确认 `synergy` 字段中引用的羁绊名称在配置文件中存在
- 确认数值在合理范围内
- 确保所有必需的字段都已填写
- 验证装备属性加成数值的正确性
- 检查技能配置的完整性

---

## 常见问题

### Q: build 字段中的装备名称从哪里来？

A: `build` 字段中的装备名称应该是对应装备配置块的键名。例如，如果配置中有 `"zhuangbei_anzhua"` 配置块，则可以在英雄的 `build` 字段中使用 `"zhuangbei_anzhua"`。

### Q: synergy 字段中的羁绊名称从哪里来？

A: `synergy` 字段中的羁绊名称应该是对应羁绊配置块的键名。例如，如果配置中有 `"synergy_KDA"` 配置块，则可以在英雄的 `synergy` 字段中使用 `"synergy_KDA"`。

### Q: 装备属性是如何与英雄属性结合的？

A: 装备配置中的属性加成值会在英雄装备该物品时叠加到英雄的基础属性上。例如，如果英雄的 `AD` 为 58，装备的 `AD` 加成为 15，则最终 `AD` 为 73。`HP_PER` 会在所有固定 HP 加成累加后，按百分比计算。

### Q: 可以添加多个等级配置吗？

A: 可以。配置文件中支持 `card_level_1`、`card_level_2`、`card_level_3` 等多个等级。每个等级配置包含相同的属性字段和技能配置。

### Q: 可以配置多个技能吗？

A: 可以。每个等级的 `skill` 字段是一个数组，可以包含多个技能对象。每个技能对象包含完整的技能配置信息。

### Q: type 字段的作用是什么？

A: `type` 字段用于区分英雄类型（输出类或坦克类），影响战力计算时的属性系数。不同类型的英雄，AD、AP、防御等属性对战力的贡献系数不同。

### Q: AR 和 MP 字段代表什么？

A: `AR` 表示攻击范围 (Attack Range)，角色的攻击距离。`MP` 表示魔法值 (Mana Points)，角色的魔法值。

### Q: HP 和 HP_PER 的区别是什么？

A: `HP` 是固定数值的生命值加成，直接累加到总生命值上。`HP_PER` 是百分比加成，在累加所有固定 HP 加成后，按百分比计算最终生命值。

### Q: 如何为新的对象类型添加配置？

A: 在配置文件中添加新的配置块，根据对象类型（英雄、装备或羁绊）选择合适的字段结构：
- **英雄配置**：包含 `name`, `type`, `AR`, `MP`, `synergy`, `build`, `card_level_X` 字段
- **装备配置**：包含 `name` 和属性加成字段（HP, HP_PER, HP_REGEN_PER, AD, AP, PDEF, MDEF, ATK_SPD, LS, CRIT, CRIT_DMG, DB, DR）
- **羁绊配置**：包含 `name` 和 `synergy_list` 字段

### Q: build 和 synergy 字段是必需的吗？

A: 不是必需的。`build` 和 `synergy` 字段都是可选字段，用于指定英雄的推荐装备和所属羁绊。如果不需要，可以设置为空数组 `[]` 或省略该字段。

---

**文档更新时间**: 2025-01-XX  
**配置文件版本**: v4.0

---

## 更新日志

### v4.0 (2025-01-XX)
- **新增字段**：
  - 英雄配置新增 `type` 字段（英雄类型：1-物理输出，2-魔法输出，3-混合输出，4-物理坦克，5-魔法坦克，6-混合坦克）
  - 英雄配置新增 `synergy` 字段（羁绊列表）
  - 等级配置新增 `ATK` 字段（基础攻击力）
  - 等级配置新增 `skill` 字段（技能列表，支持多个技能）
  - 装备配置新增 `HP`、`HP_PER`、`HP_REGEN_PER` 字段（生命值相关加成）
- **新增配置类型**：
  - 新增羁绊（Synergy）配置说明
  - 新增技能（Skill）配置说明
- **完善文档**：
  - 更新所有示例配置，包含新字段
  - 添加技能配置和羁绊配置的详细说明
  - 更新常见问题部分

### v3.0 (2025-01-XX)
- **重大变更**：装备配置结构完全重构
  - 移除了可视化相关字段（`class`, `color`, `thickness`, `font_*` 等）
  - 改为使用属性加成字段（`AD`, `AP`, `PDEF`, `MDEF`, `ATK_SPD`, `LS`, `CRIT`, `CRIT_DMG`, `DB`, `DR`）
  - 装备现在作为属性加成配置而非可视化配置
- 英雄配置新增 `build` 字段，用于指定推荐装备列表
- 更新所有示例和说明，反映新的配置结构

### v2.0 (2025-01-XX)
- 更新英雄配置结构，添加 `AR` 和 `MP` 基础属性字段
- 更新等级属性字段：由原来的 `ATK`/`DEF`/`SPD`/`RESIST_*` 系列改为 `AD`/`AP`/`PDEF`/`MDEF`/`ATK_SPD`/`LS`/`DB`/`DR`
- 更新示例配置，包含3个等级（card_level_1/2/3）
- 完善字段说明，区分物理/魔法攻击和防御

### v1.0 (初始版本)
- 初始文档版本
- 包含基础字段说明和使用示例
