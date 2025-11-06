# 游戏配置系统

该模块提供了加载配置文件、创建英雄和装备类的功能。

## 文件结构

- `config_loader.py`: 配置文件加载器
- `hero.py`: 英雄类及相关类（Skill, LevelStats）
- `equipment.py`: 装备类
- `game_manager.py`: 游戏管理器
- `example_usage.py`: 使用示例

## 主要功能

### 1. ConfigLoader - 配置加载器

加载 `goldenshovel_qiangyinduijue.json` 配置文件，分类管理英雄、装备和羁绊配置。

```python
from src.config_loader import ConfigLoader

loader = ConfigLoader("configs/goldenshovel_qiangyinduijue.json")
if loader.load():
    hero_config = loader.get_hero_config("yingxiong_aike")
    equipment_config = loader.get_equipment_config("zhuangbei_anzhua")
```

### 2. Equipment - 装备类

表示游戏中的装备，包含属性加成信息。

```python
from src.equipment import Equipment
from src.config_loader import ConfigLoader

loader = ConfigLoader()
loader.load()
eq_config = loader.get_equipment_config("zhuangbei_anzhua")
equipment = Equipment(eq_config)
```

### 3. Hero - 英雄类

表示游戏中的英雄，支持3个装备槽位。

**主要特性：**
- 3个等级（card_level_1/2/3），每个等级有独立的属性和技能
- 最多装备3个装备
- 自动计算最终属性（基础属性 + 装备加成）

```python
from src.hero import Hero
from src.config_loader import ConfigLoader

loader = ConfigLoader()
loader.load()
hero_config = loader.get_hero_config("yingxiong_aike")
hero = Hero(hero_config)

# 设置等级
hero.set_level(2)

# 装备物品
from src.equipment import Equipment
eq = Equipment(loader.get_equipment_config("zhuangbei_anzhua"))
hero.equip(eq)

# 获取最终属性
final_stats = hero.get_final_stats()
```

### 4. GameManager - 游戏管理器

统一管理英雄和装备，提供便捷的接口。

```python
from src.game_manager import GameManager

# 创建管理器（自动加载配置）
game = GameManager("configs/goldenshovel_qiangyinduijue.json")

# 为英雄装备物品
game.equip_hero("yingxiong_aike", "zhuangbei_anzhua")
game.equip_hero("yingxiong_aike", "zhuangbei_banjia")
game.equip_hero("yingxiong_aike", "zhuangbei_bomu")

# 获取英雄最终属性
stats = game.get_hero_final_stats("yingxiong_aike")

# 查看已装备物品
equipments = game.list_hero_equipments("yingxiong_aike")
```

## 英雄属性

每个英雄包含以下属性：

- **基础属性**:
  - `name`: 英雄名称
  - `AR`: 攻击范围
  - `MP`: 魔法值
  - `synergy`: 羁绊列表
  - `build`: 推荐装备列表

- **等级属性** (card_level_1/2/3):
  - `HP`: 生命值
  - `ATK`: 基础攻击力
  - `AD`: 物理攻击加成
  - `AP`: 魔法攻击加成
  - `PDEF`: 物理防御
  - `MDEF`: 魔法防御
  - `ATK_SPD`: 攻击速度
  - `LS`: 生命偷取
  - `CRIT`: 暴击率
  - `CRIT_DMG`: 暴击伤害
  - `DB`: 伤害提升
  - `DR`: 伤害减免
  - `skill`: 技能列表

## 装备属性

每个装备包含以下属性加成：

- `HP`: 生命值加成（数值）
- `HP_PER`: 生命值百分比加成
- `HP_REGEN_PER`: 生命回复百分比
- `AD`: 物理攻击加成
- `AP`: 魔法攻击加成
- `PDEF`: 物理防御加成
- `MDEF`: 魔法防御加成
- `ATK_SPD`: 攻击速度加成
- `LS`: 生命偷取加成
- `CRIT`: 暴击率加成
- `CRIT_DMG`: 暴击伤害加成
- `DB`: 伤害提升加成
- `DR`: 伤害减免加成

## 属性计算规则

1. **数值属性**: 基础值 + 所有装备的数值加成
2. **百分比属性**: 累加所有装备的百分比加成
3. **HP百分比加成**: 基于累加后的总HP值计算

## 限制

- 每个英雄最多装备 **3个装备**
- 英雄等级范围为 **1-3**

## 使用示例

运行 `example_usage.py` 查看完整示例：

```bash
cd src
python example_usage.py
```

