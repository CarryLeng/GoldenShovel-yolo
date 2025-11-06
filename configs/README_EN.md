# Configuration File Documentation

This document explains the meaning and usage of attribute fields in JSON configuration files under the `configs` directory.

## Table of Contents

- [Configuration File Overview](#configuration-file-overview)
- [Configuration Structure](#configuration-structure)
- [Field Descriptions](#field-descriptions)
  - [Hero/Character Configuration](#herocharacter-configuration)
  - [Equipment Configuration](#equipment-configuration)
  - [Synergy Configuration](#synergy-configuration)
- [Configuration Examples](#configuration-examples)
- [Usage Instructions](#usage-instructions)

---

## Configuration File Overview

The configuration file `goldenshovel_qiangyinduijue.json` is used to store attribute information for game objects (heroes, equipment, synergies, etc.). The configuration file uses JSON format and supports nested structures.

## Configuration Structure

The configuration file uses the following basic structure:

```json
{
    "object_name_1": {
        "attribute_field": "value"
    },
    "object_name_2": {
        "attribute_field": "value"
    }
}
```

The configuration file supports three types of objects:
- **Heroes**: Objects starting with `yingxiong_` or `daocaoren`
- **Equipment**: Objects starting with `zhuangbei_`
- **Synergies**: Objects starting with `synergy_`

---

## Field Descriptions

### Hero/Character Configuration

Used to configure attribute information for hero or character objects in the game.

#### Configuration Block Example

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
                "description": "Skill description"
            }
        ]
    },
    "card_level_2": { /* ... */ },
    "card_level_3": { /* ... */ }
}
```

#### Field Descriptions

##### Basic Fields

| Field Name | Type | Description | Example Value |
|------------|------|-------------|---------------|
| `name` | `string` | Object name identifier, usually the same as the configuration block key | `"yingxiong_aike"` |
| `type` | `number` | **Hero Type**: 1=Physical DPS, 2=Magic DPS, 3=Hybrid DPS, 4=Physical Tank, 5=Magic Tank, 6=Hybrid Tank, 0=Default Hybrid DPS | `1` |
| `AR` | `number` | **Attack Range**, the attack distance of the character | `1` |
| `MP` | `number` | **Mana Points**, the magic value of the character | `30` |
| `synergy` | `array[string]` | **Synergy List**, list of synergy names this hero belongs to | `["synergy_8bit", "synergy_dawansheshou"]` |
| `build` | `array[string]` | **Recommended Equipment List** (Build), list of recommended equipment names for this hero | `["zhuangbei_anzhua", "zhuangbei_banjia"]` |

##### Level Attribute Fields

Each level configuration object (`card_level_1`, `card_level_2`, `card_level_3`) contains the following attributes:

| Field Name | Type | Description | Example Value |
|------------|------|-------------|---------------|
| `HP` | `number` | **Health Points**, the base health value of the character | `650` |
| `ATK` | `number` | **Base Attack**, the base attack power of the character | `0` |
| `AD` | `number` | **Attack Damage**, the physical attack power bonus of the character | `58` |
| `AP` | `number` | **Ability Power**, the magic attack power bonus of the character | `20` |
| `PDEF` | `number` | **Physical Defense**, the physical defense capability of the character | `35` |
| `MDEF` | `number` | **Magic Defense**, the magic defense capability of the character | `30` |
| `ATK_SPD` | `number` | **Attack Speed**, the attack frequency or speed of the character | `0.65` |
| `LS` | `number` | **Life Steal**, percentage of health restored when attacking | `0` (usually a percentage) |
| `CRIT` | `number` | **Critical Rate**, the chance percentage of triggering a critical hit | `0` (usually 0-100) |
| `CRIT_DMG` | `number` | **Critical Damage**, the damage multiplier or percentage when critical hit occurs | `175` (usually a percentage or multiplier) |
| `DB` | `number` | **Damage Boost** | `0` |
| `DR` | `number` | **Damage Reduction**, usually a percentage | `0` (usually a percentage) |
| `skill` | `array[object]` | **Skill List**, array of skill configurations owned by this level | See skill configuration below |

##### Skill Configuration Fields

Each skill object in the `skill` array contains the following fields:

| Field Name | Type | Description | Example Value |
|------------|------|-------------|---------------|
| `damage` | `number` | **Damage Value**, damage dealt by the skill | `100` |
| `duration` | `number` | **Duration**, the duration of the skill effect (seconds) | `0` |
| `cooldown` | `number` | **Cooldown Time**, the skill cooldown time (seconds) | `5` |
| `cast_time` | `number` | **Cast Time**, the time required to cast the skill (seconds) | `0.5` |
| `range` | `number` | **Range**, the effective range of the skill | `500` |
| `target` | `number` | **Target Type**, identifier for the target type of the skill | `1` |
| `type` | `number` | **Skill Type**, identifier for the skill type | `1` |
| `effect` | `number` | **Effect**, identifier for the skill effect | `0` |
| `description` | `string` | **Description**, text description of the skill | `"Skill description"` |

##### Hero Type Description

The `type` field is used to distinguish hero types, affecting attribute coefficients during power calculation:

- **DPS Classes**:
  - `1`: Physical DPS (high AD coefficient)
  - `2`: Magic DPS (high AP coefficient)
  - `3`: Hybrid DPS (balanced AD/AP)
- **Tank Classes**:
  - `4`: Physical Tank (high defense coefficient)
  - `5`: Magic Tank (high defense coefficient)
  - `6`: Hybrid Tank (high defense coefficient)
- `0`: Default Hybrid DPS (used when type is not specified)

#### Level Configuration Description

- `card_level_1` represents the hero's attributes at level 1
- `card_level_2` represents the hero's attributes at level 2
- `card_level_3` represents the hero's attributes at level 3
- Each level configuration contains the same attribute fields
- Each level can configure multiple skills (the `skill` array can contain multiple skill objects)
- Attributes and skills can differ between levels, reflecting character growth
- The `synergy` and `build` fields are used to specify the hero's synergy and recommended equipment configurations

---

### Equipment Configuration

Used to configure equipment objects in the game, containing attribute bonus information for equipment.

#### Configuration Block Example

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

#### Field Descriptions

| Field Name | Type | Description | Example Value |
|------------|------|-------------|---------------|
| `name` | `string` | Object name identifier, usually the same as the configuration block key | `"zhuangbei_anzhua"` |
| `HP` | `number` | **Health Points Bonus**, health value bonus provided by the equipment (numerical value) | `300` |
| `HP_PER` | `number` | **Health Points Percentage Bonus**, health value percentage bonus provided by the equipment | `0.025` (represents 2.5%) |
| `HP_REGEN_PER` | `number` | **Health Regeneration Percentage Bonus**, health regeneration percentage bonus provided by the equipment | `0` (usually a percentage) |
| `AD` | `number` | **Attack Damage Bonus**, physical attack power bonus provided by the equipment | `15` or `0.2` (numerical value or percentage) |
| `AP` | `number` | **Ability Power Bonus**, magic attack power bonus provided by the equipment | `0` or `0.1` (numerical value or percentage) |
| `PDEF` | `number` | **Physical Defense Bonus**, physical defense capability bonus provided by the equipment | `10` |
| `MDEF` | `number` | **Magic Defense Bonus**, magic defense capability bonus provided by the equipment | `0` |
| `ATK_SPD` | `number` | **Attack Speed Bonus**, attack speed bonus provided by the equipment | `0.15` (usually a percentage) |
| `LS` | `number` | **Life Steal Bonus**, life steal percentage bonus provided by the equipment | `0` (usually a percentage) |
| `CRIT` | `number` | **Critical Rate Bonus**, critical rate percentage bonus provided by the equipment | `0` (usually 0-100) |
| `CRIT_DMG` | `number` | **Critical Damage Bonus**, critical damage multiplier or percentage bonus provided by the equipment | `0` (usually a percentage or multiplier) |
| `DB` | `number` | **Damage Boost Bonus**, damage boost provided by the equipment | `0` |
| `DR` | `number` | **Damage Reduction Bonus**, damage reduction percentage provided by the equipment | `0` (usually a percentage) |

#### Equipment Configuration Description

- Equipment configuration contains attribute bonus fields, with values representing the equipment's attribute bonuses to heroes
- When a hero equips this item, these values are added to the hero's base attributes
- Difference between `HP` and `HP_PER`:
  - `HP`: Directly increases fixed numerical health value
  - `HP_PER`: Increases health value by percentage (based on the accumulated total HP value)
- `AD` and `AP` can be numerical values or percentages, depending on the actual configuration
- Each hero can equip up to 3 pieces of equipment

---

### Synergy Configuration

Used to configure synergy objects in the game, containing synergy levels and corresponding attribute bonuses.

#### Configuration Block Example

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

#### Field Descriptions

| Field Name | Type | Description | Example Value |
|------------|------|-------------|---------------|
| `name` | `string` | Synergy name identifier, usually the same as the configuration block key | `"synergy_KDA"` |
| `synergy_list` | `array[object]` | **Synergy Level List**, each level contains corresponding attribute bonuses | See level configuration below |

##### Synergy Level Configuration Fields

Each level object in the `synergy_list` array contains the following fields:

| Field Name | Type | Description | Example Value |
|------------|------|-------------|---------------|
| `level` | `number` | **Synergy Level**, the level at which the synergy is activated | `1`, `2`, `3`, etc. |
| `HP` | `number` | **Health Points Bonus** | `100` |
| `AD` | `number` | **Attack Damage Bonus** | `10` |
| `AP` | `number` | **Ability Power Bonus** | `10` |
| `PDEF` | `number` | **Physical Defense Bonus** | `5` |
| `MDEF` | `number` | **Magic Defense Bonus** | `5` |
| `ATK_SPD` | `number` | **Attack Speed Bonus** | `0.1` |
| `LS` | `number` | **Life Steal Bonus** | `0` |
| `CRIT` | `number` | **Critical Rate Bonus** | `5` (usually 0-100) |
| `CRIT_DMG` | `number` | **Critical Damage Bonus** | `0` |
| `DB` | `number` | **Damage Boost Bonus** | `0` |
| `DR` | `number` | **Damage Reduction Bonus** | `0` (usually a percentage) |

#### Synergy Configuration Description

- Synergy configuration contains multiple levels, each level corresponding to different attribute bonuses
- The `level` field represents the synergy activation level (usually 1, 2, 3, etc.)
- When hero combinations meet synergy conditions, the corresponding level's attribute bonuses are activated
- Each synergy can have multiple level configurations, representing effects activated when different numbers of heroes are combined

---

## Configuration Examples

### Complete Configuration File Example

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
                    "description": "Basic Attack"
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
                    "description": "Enhanced Attack"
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
                    "description": "Ultimate Attack"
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

> **Note**: 
> - The `synergy` and `build` fields in hero configuration are optional fields
> - The `HP_PER` and `HP_REGEN_PER` fields in equipment configuration are percentage fields
> - Multiple skills can be configured, and each level can have different skills
> - Synergies can have multiple level configurations

---

## Usage Instructions

### 1. Adding New Object Configuration

Add a new configuration block in the configuration file:

```json
"new_object_name": {
    "name": "new_object_name",
    // Add corresponding fields based on object type
}
```

### 2. Modifying Hero Attributes

Find the corresponding hero configuration block and modify the base attributes or values in `card_level_X`:

```json
"yingxiong_aike": {
    "name": "yingxiong_aike",
    "type": 1,           // Modify hero type
    "AR": 1,             // Modify attack range
    "MP": 30,            // Modify mana points
    "synergy": ["synergy_8bit"],  // Modify synergy list
    "build": ["zhuangbei_anzhua"],  // Modify recommended equipment
    "card_level_1": {
        "HP": 650,       // Modify health points
        "ATK": 0,        // Modify base attack
        "AD": 58,        // Modify physical attack
        "AP": 20,        // Modify magic attack
        "PDEF": 35,      // Modify physical defense
        "MDEF": 30,      // Modify magic defense
        "ATK_SPD": 0.65, // Modify attack speed
        "LS": 0,         // Modify life steal
        "CRIT": 0,       // Modify critical rate
        "CRIT_DMG": 175, // Modify critical damage
        "DB": 0,         // Modify damage boost
        "DR": 0,         // Modify damage reduction
        "skill": [ /* Skill configuration */ ]
    },
    // ... Other level configurations
}
```

### 3. Modifying Equipment Attributes

Find the corresponding equipment configuration block and modify the attribute bonus values:

```json
"zhuangbei_anzhua": {
    "name": "zhuangbei_anzhua",
    "HP": 300,           // Modify health points bonus (numerical value)
    "HP_PER": 0.025,     // Modify health points percentage bonus (2.5%)
    "HP_REGEN_PER": 0,   // Modify health regeneration percentage bonus
    "AD": 15,            // Modify physical attack bonus
    "AP": 0,             // Modify magic attack bonus
    "PDEF": 10,          // Modify physical defense bonus
    "MDEF": 0,           // Modify magic defense bonus
    "ATK_SPD": 0.15,     // Modify attack speed bonus
    "LS": 0,             // Modify life steal bonus
    "CRIT": 0,           // Modify critical rate bonus
    "CRIT_DMG": 0,       // Modify critical damage bonus
    "DB": 0,             // Modify damage boost bonus
    "DR": 0              // Modify damage reduction bonus
}
```

### 4. Configuring Hero Recommended Equipment and Synergies

Add or modify the `build` and `synergy` fields in hero configuration:

```json
"yingxiong_aike": {
    "name": "yingxiong_aike",
    "type": 1,
    "AR": 1,
    "MP": 30,
    "synergy": ["synergy_8bit", "synergy_dawansheshou"],  // Synergy list
    "build": ["zhuangbei_anzhua", "zhuangbei_banjia"],    // Recommended equipment list
    // ... Level attribute configurations
}
```

### 5. Configuring Skills

Add or modify the `skill` field in hero level configuration:

```json
"card_level_1": {
    // ... Other attributes
    "skill": [
        {
            "damage": 100,        // Skill damage
            "duration": 0,        // Duration
            "cooldown": 5,        // Cooldown time
            "cast_time": 0.5,     // Cast time
            "range": 500,         // Range
            "target": 1,          // Target type
            "type": 1,            // Skill type
            "effect": 0,          // Effect
            "description": "Basic Attack Skill"  // Description
        },
        {
            // Multiple skills can be configured
            "damage": 200,
            "duration": 3,
            "cooldown": 10,
            "cast_time": 1.0,
            "range": 800,
            "target": 2,
            "type": 2,
            "effect": 1,
            "description": "Area Attack Skill"
        }
    ]
}
```

### 6. Configuring Synergies

Add multiple levels in synergy configuration:

```json
"synergy_KDA": {
    "name": "synergy_KDA",
    "synergy_list": [
        {
            "level": 1,    // Level 1 bonus
            "HP": 100,
            "AD": 10,
            // ... Other attributes
        },
        {
            "level": 2,    // Level 2 bonus
            "HP": 200,
            "AD": 20,
            // ... Other attributes
        }
    ]
}
```

### 7. Important Notes

- **JSON Format**: Ensure the JSON format is correct, pay attention to comma and quote usage
- **Data Types**: Use numbers for numerical fields, not strings (don't add quotes)
- **Array Format**: Fields like `build`, `synergy`, `skill`, `synergy_list` use square brackets `[]`, with elements separated by commas
- **String Format**: String elements in arrays need quotes, such as `"zhuangbei_anzhua"`
- **Attribute Consistency**: Equipment attribute fields should be consistent with hero level attribute fields for easy attribute stacking calculations
- **build Field**: Equipment names in the `build` field must match the key names of other equipment configuration blocks in the configuration file
- **synergy Field**: Synergy names in the `synergy` field must match the key names of other synergy configuration blocks in the configuration file
- **Skill Array**: Each level can configure multiple skills, and the skill array can contain multiple skill objects
- **Percentage Fields**: Percentage fields like `HP_PER`, `HP_REGEN_PER` use decimal representation (e.g., 0.025 represents 2.5%)

### 8. Validating Configuration

Before using the configuration, it is recommended to:
- Check if the JSON format is correct (use JSON validation tools)
- Confirm that equipment names referenced in the `build` field exist in the configuration file
- Confirm that synergy names referenced in the `synergy` field exist in the configuration file
- Confirm that values are within reasonable ranges
- Ensure all required fields are filled
- Verify the correctness of equipment attribute bonus values
- Check the completeness of skill configurations

---

## Frequently Asked Questions

### Q: Where do equipment names in the build field come from?

A: Equipment names in the `build` field should be the key names of corresponding equipment configuration blocks. For example, if there is a `"zhuangbei_anzhua"` configuration block in the configuration, you can use `"zhuangbei_anzhua"` in the hero's `build` field.

### Q: Where do synergy names in the synergy field come from?

A: Synergy names in the `synergy` field should be the key names of corresponding synergy configuration blocks. For example, if there is a `"synergy_KDA"` configuration block in the configuration, you can use `"synergy_KDA"` in the hero's `synergy` field.

### Q: How are equipment attributes combined with hero attributes?

A: Attribute bonus values in equipment configuration are added to the hero's base attributes when the hero equips the item. For example, if a hero's `AD` is 58 and the equipment's `AD` bonus is 15, the final `AD` is 73. `HP_PER` is calculated as a percentage after all fixed HP bonuses are accumulated.

### Q: Can I add multiple level configurations?

A: Yes. The configuration file supports multiple levels such as `card_level_1`, `card_level_2`, `card_level_3`. Each level configuration contains the same attribute fields and skill configurations.

### Q: Can I configure multiple skills?

A: Yes. The `skill` field for each level is an array that can contain multiple skill objects. Each skill object contains complete skill configuration information.

### Q: What is the purpose of the type field?

A: The `type` field is used to distinguish hero types (DPS or Tank), affecting attribute coefficients during power calculation. Different hero types have different contribution coefficients for AD, AP, defense, and other attributes to power.

### Q: What do the AR and MP fields represent?

A: `AR` represents Attack Range, the attack distance of the character. `MP` represents Mana Points, the magic value of the character.

### Q: What is the difference between HP and HP_PER?

A: `HP` is a fixed numerical health value bonus that is directly added to the total health value. `HP_PER` is a percentage bonus that is calculated as a percentage after accumulating all fixed HP bonuses to get the final health value.

### Q: How do I add configuration for new object types?

A: Add a new configuration block in the configuration file, and choose the appropriate field structure based on the object type (hero, equipment, or synergy):
- **Hero Configuration**: Contains `name`, `type`, `AR`, `MP`, `synergy`, `build`, `card_level_X` fields
- **Equipment Configuration**: Contains `name` and attribute bonus fields (HP, HP_PER, HP_REGEN_PER, AD, AP, PDEF, MDEF, ATK_SPD, LS, CRIT, CRIT_DMG, DB, DR)
- **Synergy Configuration**: Contains `name` and `synergy_list` fields

### Q: Are the build and synergy fields required?

A: No, they are not required. The `build` and `synergy` fields are both optional fields used to specify the hero's recommended equipment and belonging synergies. If not needed, they can be set to an empty array `[]` or the field can be omitted.

---

**Document Update Time**: 2025-01-XX  
**Configuration File Version**: v4.0

---

## Changelog

### v4.0 (2025-01-XX)
- **New Fields**:
  - Hero configuration adds `type` field (hero type: 1=Physical DPS, 2=Magic DPS, 3=Hybrid DPS, 4=Physical Tank, 5=Magic Tank, 6=Hybrid Tank)
  - Hero configuration adds `synergy` field (synergy list)
  - Level configuration adds `ATK` field (base attack power)
  - Level configuration adds `skill` field (skill list, supports multiple skills)
  - Equipment configuration adds `HP`, `HP_PER`, `HP_REGEN_PER` fields (health-related bonuses)
- **New Configuration Types**:
  - Added Synergy configuration documentation
  - Added Skill configuration documentation
- **Documentation Improvements**:
  - Updated all example configurations to include new fields
  - Added detailed descriptions for skill and synergy configurations
  - Updated FAQ section

### v3.0 (2025-01-XX)
- **Major Changes**: Complete restructuring of equipment configuration
  - Removed visualization-related fields (`class`, `color`, `thickness`, `font_*`, etc.)
  - Changed to use attribute bonus fields (`AD`, `AP`, `PDEF`, `MDEF`, `ATK_SPD`, `LS`, `CRIT`, `CRIT_DMG`, `DB`, `DR`)
  - Equipment is now configured as attribute bonuses rather than visualization configurations
- Hero configuration adds `build` field for specifying recommended equipment list
- Updated all examples and descriptions to reflect the new configuration structure

### v2.0 (2025-01-XX)
- Updated hero configuration structure, added `AR` and `MP` base attribute fields
- Updated level attribute fields: Changed from original `ATK`/`DEF`/`SPD`/`RESIST_*` series to `AD`/`AP`/`PDEF`/`MDEF`/`ATK_SPD`/`LS`/`DB`/`DR`
- Updated example configurations to include 3 levels (card_level_1/2/3)
- Improved field descriptions, distinguishing between physical/magic attack and defense

### v1.0 (Initial Version)
- Initial document version
- Contains basic field descriptions and usage examples

