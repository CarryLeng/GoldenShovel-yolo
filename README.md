# YOLO 游戏目标检测与游戏管理系统

这是一个基于 YOLO 的目标检测项目，用于检测游戏中的英雄、装备等对象，并提供完整的游戏数据管理系统。

## 📋 项目概述

本项目包含两个主要部分：

1. **训练模块** (`src/train/`)：YOLO 模型训练相关工具
   - 视频帧提取
   - 图像标注（Labelme）
   - 标注格式转换
   - 模型训练与推理

2. **游戏模块** (`src/game/`)：游戏数据管理与推理
   - 英雄和装备配置管理
   - 属性计算与战力系统
   - 图像推理与信息查询

## 🚀 快速开始

### 环境配置

#### 1. 创建 Conda 环境

```bash
# 创建 Python 3.8 环境
conda create -n yolo_py38 python=3.8.16
conda activate yolo_py38
```

#### 2. 安装 PyTorch（Windows + CUDA）

```bash
pip3 install torch torchvision --index-url https://download.pytorch.org/whl/cu128
```

#### 3. 安装其他依赖

```bash
# 安装 YOLO
pip install ultralytics

# 安装图像标注工具
pip install labelme

# 安装其他依赖
pip install opencv-python numpy pillow pathlib
```

---

## 📊 训练数据准备

### 1. 视频录制

如果需要录制游戏窗口作为训练数据来源，可以使用窗口录制工具：

```bash
# 录制指定窗口的视频（持续录制，按 Ctrl+C 停止）
python src/train/record_window.py --title "游戏窗口标题" --output datadepot/GoldenShovel

# 录制指定时长的视频（10秒）
python src/train/record_window.py --title "游戏窗口标题" --duration 10 --output datadepot/GoldenShovel

# 指定分辨率和帧率
python src/train/record_window.py --title "游戏窗口标题" --duration 30 --output datadepot/GoldenShovel --resolution 4k --fps 60

# 参数说明：
# --title: 要录制的窗口标题（部分匹配即可，不区分大小写）
# --duration: 录制时长（秒），0或不指定表示持续录制直到按 Ctrl+C
# --output: 输出视频保存目录（默认：recordings）
# --fps: 录制帧率（默认：30）
# --resolution: 输出分辨率，可选：720p, 1080p, 4k, 8k（默认：4k）
```

**录制流程**：
1. 运行脚本后，脚本会自动查找包含指定标题的窗口
2. 找到窗口后会自动开始录制
3. 如果指定了 `--duration`，录制会在指定时间后自动停止
4. 如果未指定 `--duration`，可以按 `Ctrl+C` 手动停止录制
5. 录制完成后，视频会保存到指定目录
6. 文件名格式：`recording_YYYYMMDD_HHMMSS_4k.mp4`

**注意事项**：
- 窗口标题只需包含部分匹配文本即可（如 "游戏" 可以匹配 "我的游戏窗口"）
- 如果找不到匹配的窗口，脚本会报错并退出
- 录制的视频会保持窗口的宽高比，并以指定分辨率输出（带黑边填充）
- 建议在录制前确保目标窗口可见且未被遮挡

**输出**：录制的视频会保存到 `datadepot/GoldenShovel/` 目录（或指定的输出目录）

### 2. 视频帧提取

从视频文件中提取图像帧作为训练数据：

```bash
# 从视频目录提取帧
python src/train/extract_frames.py -i datadepot/GoldenShovel -o dataset/GoldenShovel/qiangyinduijue/origin/images -n 30

# 参数说明：
# -i: 输入视频目录
# -o: 输出图像目录
# -n: 提取间隔（每n帧提取一帧）
```

**输出**：提取的图像会保存到 `dataset/GoldenShovel/qiangyinduijue/origin/images/` 目录

### 3. 图像标注

#### 使用 Labelme 标注工具

1. **启动 Labelme**：
   ```bash
   labelme
   ```

2. **标注流程**：
   - 打开 Labelme 界面
   - 点击 "Open Dir" 选择图像目录（如 `dataset/GoldenShovel/qiangyinduijue/origin/images`）
   - 使用矩形框（Rectangle）标注目标对象
   - 为每个对象输入类别名称（如 `yingxiong_aike`、`zhuangbei_anzhua`）
   - 保存标注（会自动生成同名的 `.json` 文件）

3. **标注建议**：
   - 确保每个目标都被完整框选
   - 类别名称要与 `dataset/GoldenShovel/qiangyinduijue/classes.txt` 中的名称一致
   - 尽量标注清晰、完整的对象

**输出**：标注文件会保存为 JSON 格式，与图像文件同名（如 `image001.jpg` → `image001.json`）

### 4. 标注格式转换

将 Labelme 格式的标注转换为 YOLO 训练格式：

```bash
# 转换 Labelme 标注为 YOLO 格式
python src/train/labelme_to_yolo.py \
    -i dataset/GoldenShovel/qiangyinduijue/labelme \
    -o dataset/GoldenShovel/qiangyinduijue/yolo \
    -d dataset/GoldenShovel/qiangyinduijue/data.yaml \
    -c dataset/GoldenShovel/qiangyinduijue/classes.txt

# 参数说明：
# -i: Labelme 标注目录（包含 JSON 文件）
# -o: YOLO 格式输出目录
# -d: data.yaml 配置文件路径（可选，会自动更新类别信息）
# -c: classes.txt 类别文件路径（可选，用于指定类别顺序）
```

**输出**：
- `dataset/GoldenShovel/qiangyinduijue/yolo/images/`：图像文件
- `dataset/GoldenShovel/qiangyinduijue/yolo/labels/`：YOLO 格式标签文件（`.txt`）

### 5. 数据集划分

将标注好的数据划分为训练集和验证集：

```bash
# 清理现有数据集
python src/train/clean_dataset_files.py -d dataset/GoldenShovel/qiangyinduijue/train -y
python src/train/clean_dataset_files.py -d dataset/GoldenShovel/qiangyinduijue/val -y

# 随机移动 75% 的数据到训练集
python src/train/random_move_files.py \
    -i dataset/GoldenShovel/qiangyinduijue/yolo \
    -o dataset/GoldenShovel/qiangyinduijue/train \
    -r 0.75 \
    -y

# 将剩余数据移动到验证集
python src/train/random_move_files.py \
    -i dataset/GoldenShovel/qiangyinduijue/yolo \
    -o dataset/GoldenShovel/qiangyinduijue/val \
    -r 1.0 \
    -y
```

**参数说明**：
- `-i`: 输入目录（包含 images 和 labels 子目录）
- `-o`: 输出目录
- `-r`: 移动比例（0.0-1.0）
- `-y`: 自动确认，不询问

### 5. 类别文件管理

确保类别文件正确排序：

```bash
# 对类别文件进行排序
python src/train/sort_classes.py -f dataset/GoldenShovel/qiangyinduijue/classes.txt
```

---

## 🎯 模型训练

### 1. 准备训练配置

确保 `dataset/GoldenShovel/qiangyinduijue/data.yaml` 配置正确：

```yaml
path: dataset/GoldenShovel/qiangyinduijue
train: train/images
val: val/images
test: test/images

nc: 67  # 类别数量
names:
  0: card_level_1
  1: yingxiong_aike
  2: zhuangbei_anzhua
  # ... 其他类别
```

### 2. 开始训练

#### 方式一：使用 Python 脚本

```bash
# 训练模型
python src/train/train_yolo.py \
    --data dataset/GoldenShovel/qiangyinduijue/data.yaml \
    --epochs 500 \
    --imgsz 1024 \
    --batch 16 \
    --model yolo11s.pt

# 参数说明：
# --data: 数据配置文件路径
# --epochs: 训练轮数
# --imgsz: 图像尺寸
# --batch: 批次大小
# --model: 预训练模型（可选：yolo11n.pt, yolo11s.pt, yolo11m.pt, yolo11l.pt, yolo11x.pt）
```

#### 方式二：使用批处理脚本（Windows）

```bash
# 运行自动训练脚本
auto_train_yolo.bat
```

该脚本会自动：
1. 清理数据集
2. 排序类别文件
3. 转换标注格式
4. 划分训练/验证集
5. 开始训练

### 3. 训练结果

训练完成后，模型会保存在：
- **最佳模型**：`runs/train/incremental_v4/weights/best.pt`
- **最后模型**：`runs/train/incremental_v4/weights/last.pt`

建议将最佳模型复制到 `models/` 目录：
```bash
copy runs\train\incremental_v4\weights\best.pt models\best_yolo11s_goldenshovel_qiangyinduijue.pt
```

---

## 🔍 模型推理测试

### 1. 批量推理

对目录中的图像进行批量推理：

```bash
# 运行推理测试
python src/train/inference_test.py \
    -m models/best_yolo11s_goldenshovel_qiangyinduijue.pt \
    -i dataset/GoldenShovel/qiangyinduijue/origin \
    -o dataset/GoldenShovel/qiangyinduijue/inference_results \
    --conf 0.25

# 参数说明：
# -m: 模型文件路径
# -i: 输入图像目录
# -o: 输出目录
# --conf: 置信度阈值（0.0-1.0）
# --draw: 可选，绘制检测框
```

**输出**：
- `inference_results/images/`：推理结果图像
- `inference_results/labels/`：YOLO 格式标签
- `inference_results/draws/`：带检测框的可视化图像（如果使用 `--draw`）

### 2. 单张图像推理（带游戏信息）

使用游戏模块对单张图像进行推理，并获取对应的英雄/装备信息：

```bash
# 推理单张图像并获取游戏信息
python src/game/image_inference.py \
    --image test.jpg \
    --model models/best_yolo11s_goldenshovel_qiangyinduijue.pt \
    --conf 0.25 \
    --verbose

# 参数说明：
# --image: 输入图像路径
# --model: YOLO 模型路径
# --conf: 置信度阈值
# --config: 游戏配置文件路径（可选，默认：configs/goldenshovel_qiangyinduijue.json）
# --verbose: 显示详细信息（包括各等级属性、技能等）
```

### 3. 批处理推理（Windows）

```bash
# 运行自动推理脚本
auto_infer_yolo.bat
```

该脚本会自动：
1. 清理推理结果目录
2. 运行批量推理
3. 清理原始图像的 JSON 标签
4. 将 YOLO 标签转换为 Labelme 格式

---

## 📝 游戏配置文件管理

### 1. 配置文件结构

游戏配置文件位于 `configs/goldenshovel_qiangyinduijue.json`，包含：
- **英雄配置**：英雄属性、技能、推荐装备等
- **装备配置**：装备属性加成
- **羁绊配置**：羁绊等级和属性加成

详细配置说明请参考：[configs/README.md](configs/README.md)

### 2. 生成配置模板

根据类别文件自动生成配置模板：

```bash
# 生成配置文件模板
python src/game/generate_config_template.py \
    --classes dataset/GoldenShovel/qiangyinduijue/classes.txt \
    --output configs/goldenshovel_qiangyinduijue.json \
    --synergy dataset/GoldenShovel/qiangyinduijue/synergy_qiangyinduijue.txt

# 参数说明：
# --classes: 类别文件路径（包含所有英雄和装备名称）
# --output: 输出 JSON 配置文件路径
# --synergy: 羁绊列表文件路径（可选）
```

**功能**：
- 自动识别英雄（`yingxiong_*` 或 `daocaoren`）
- 自动识别装备（`zhuangbei_*`）
- 自动识别羁绊（`synergy_*`）
- 保留现有配置，只添加新字段
- 按模板顺序排列字段

### 3. 配置英雄属性

编辑 `configs/goldenshovel_qiangyinduijue.json`，为每个英雄配置：

```json
{
    "yingxiong_aike": {
        "name": "yingxiong_aike",
        "type": 1,  // 1=物理输出, 2=魔法输出, 3=混合输出, 4=物理坦克, 5=魔法坦克, 6=混合坦克
        "AR": 1,    // 攻击范围
        "MP": 30,   // 魔法值
        "synergy": ["synergy_8bit"],  // 羁绊列表
        "build": ["zhuangbei_anzhua", "zhuangbei_banjia"],  // 推荐装备
        "card_level_1": {
            "HP": 650,
            "ATK": 0,
            "AD": 58,
            "AP": 20,
            // ... 其他属性
            "skill": [
                {
                    "damage": 100,
                    "cooldown": 5,
                    "description": "技能描述"
                }
            ]
        },
        // card_level_2, card_level_3 类似
    }
}
```

### 4. 配置装备属性

```json
{
    "zhuangbei_anzhua": {
        "name": "zhuangbei_anzhua",
        "HP": 300,
        "HP_PER": 0.025,  // 2.5% 生命值加成
        "AD": 15,
        "PDEF": 10,
        // ... 其他属性加成
    }
}
```

### 5. 从 Labelme 标签自动填充配置

#### 5.1 填充英雄属性（从 Labelme 标签按行解析）

根据 Labelme 标注文件，自动解析标签并按行分组，填充英雄的属性值（HP、ATK、AD、AP 等）：

```bash
# 从 Labelme 标签文件填充英雄属性
python src/train/fill_config_attrs_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/attrs/labelme \
    --config configs/goldenshovel_qiangyinduijue.json

# 参数说明：
# --labelme, -l: Labelme 标注目录（包含 JSON 文件）
# --config, -c: 配置文件路径
# --name, -n: 英雄名称（如 yingxiong_aike），如果未指定则从文件名推断
# --y-threshold: Y 坐标阈值，用于判断标签是否在同一行（默认：0.01）
# --mapping: 名称映射文件路径（JSON 格式：{"文件名": "英雄名称"}）
```

**功能说明**：
- 自动读取 Labelme JSON 文件中的标签
- 根据标签的 Y 坐标将标签分组为行（Y 坐标相近的标签视为同一行）
- 按行解析属性值（如 HP、ATK、AD、AP 等）
- 自动填充到对应英雄的 `card_level_*` 配置中
- 支持处理单个文件或整个目录

**使用场景**：
- 从游戏截图标注中提取英雄属性值
- 批量更新多个英雄的属性配置

#### 5.2 填充装备配置（从 Labelme 标签提取装备列表）

根据 Labelme 标注文件，自动提取装备标签并填充到英雄的推荐装备列表：

```bash
# 从 Labelme 标签文件填充装备配置
python src/train/fill_config_build_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/build/labelme \
    --config configs/goldenshovel_qiangyinduijue.json

# 参数说明：
# --labelme, -l: Labelme 标注目录（包含 JSON 文件）
# --config, -c: 配置文件路径
# --mapping: 名称映射文件路径（JSON 格式：{"文件名": "英雄名称"}）
# --generate-mapping: 生成名称映射文件（不填充配置，只生成映射文件）
```

**功能说明**：
- 扫描 Labelme 标注目录中的所有 JSON 文件
- 提取所有装备标签（`zhuangbei_*`）
- 根据文件名匹配英雄（支持 `英雄名_build.json` 格式）
- 自动填充到对应英雄的 `build` 字段中
- 只处理装备配置，不处理其他属性

**文件名匹配规则**：
- 文件名格式：`英雄名_build.json`（如 `yuelike_build.json`）
- 脚本会自动移除 `_build` 后缀，然后匹配英雄名称
- 例如：`yuelike_build.json` → `yuelike` → `yingxiong_yuelike`

**使用场景**：
- 从游戏截图标注中提取英雄的推荐装备
- 批量更新多个英雄的装备配置

---

## 🎮 游戏代码测试

### 1. 游戏管理器使用

测试游戏管理器的基本功能：

```bash
# 运行示例代码
python src/game/example_usage.py
```

该示例会演示：
- 加载游戏配置
- 创建英雄和装备对象
- 装备物品
- 查看属性
- 计算战力

### 2. 游戏模块功能

#### Hero（英雄类）

```python
from src.game.game_manager import GameManager

# 创建游戏管理器
game = GameManager("configs/goldenshovel_qiangyinduijue.json")

# 获取英雄
hero = game.get_hero("yingxiong_aike")

# 设置等级
hero.set_level(1)

# 装备物品
game.equip_hero("yingxiong_aike", "zhuangbei_anzhua")

# 查看属性
stats = hero.get_final_stats()
power = hero.calculate_power()
```

#### Equipment（装备类）

```python
# 获取装备
equipment = game.get_equipment("zhuangbei_anzhua")

# 查看装备属性
stats = equipment.get_stats_dict()
```

#### 战力计算

战力计算会根据英雄类型（输出/坦克）使用不同的系数：
- **物理输出**：AD 系数 1.2，AP 系数 1.0
- **魔法输出**：AD 系数 1.0，AP 系数 1.2
- **混合输出**：AD/AP 系数 1.1
- **坦克类**：防御系数更高，攻击系数较低

如果装备了推荐装备，每个推荐装备额外增加 15% 战力。

### 3. 图像推理与游戏信息查询

```python
# 使用图像推理脚本
python src/game/image_inference.py \
    --image test.jpg \
    --model models/best_yolo11s_goldenshovel_qiangyinduijue.pt \
    --verbose
```

该脚本会：
1. 对图像进行 YOLO 推理
2. 识别检测到的英雄和装备
3. 自动查询对应的游戏信息
4. 显示属性、战力、技能等详细信息

---

## 📁 项目结构

```
yolo/
├── configs/                    # 游戏配置文件
│   ├── goldenshovel_qiangyinduijue.json  # 主配置文件
│   └── README.md              # 配置说明文档
├── dataset/                    # 数据集目录
│   └── GoldenShovel/
│       ├── classes.txt        # 类别列表
│       ├── data.yaml          # YOLO 训练配置
│       ├── origin/            # 原始图像
│       ├── labelme/           # Labelme 标注
│       ├── yolo/              # YOLO 格式数据
│       ├── train/             # 训练集
│       ├── val/               # 验证集
│       └── inference_results/ # 推理结果
├── models/                    # 模型文件
│   ├── best_yolo11s_goldenshovel_qiangyinduijue.pt
│   └── yolo11*.pt            # 预训练模型
├── runs/                      # 训练结果
│   └── train/
├── src/
│   ├── game/                  # 游戏模块
│   │   ├── config_loader.py  # 配置加载器
│   │   ├── hero.py           # 英雄类
│   │   ├── equipment.py      # 装备类
│   │   ├── game_manager.py   # 游戏管理器
│   │   ├── image_inference.py # 图像推理
│   │   └── generate_config_template.py # 配置生成
│   └── train/                # 训练模块
│       ├── extract_frames.py # 视频帧提取
│       ├── labelme_to_yolo.py # 标注转换
│       ├── train_yolo.py     # 模型训练
│       ├── inference_test.py # 推理测试
│       ├── fill_config_attrs_from_labelme.py # 从 Labelme 填充属性配置
│       └── fill_config_build_from_labelme.py # 从 Labelme 填充装备配置
├── auto_train_yolo.bat       # 自动训练脚本
├── auto_infer_yolo.bat       # 自动推理脚本
└── README.md                 # 本文档
```

---

## 🔧 常用工具脚本

### 数据管理

```bash
# 清理指定目录的文件
python src/train/clean_files.py -d dataset/GoldenShovel/qiangyinduijue/origin -e json -y

# 清理数据集（删除无标签的图像或无图像的标签）
python src/train/clean_dataset_files.py -d dataset/GoldenShovel/qiangyinduijue/train -y

# 随机移动文件（用于数据集划分）
python src/train/random_move_files.py -i dataset/GoldenShovel/qiangyinduijue/yolo -o dataset/GoldenShovel/qiangyinduijue/train -r 0.75 -y
```

### 标注转换

```bash
# Labelme 转 YOLO
python src/train/labelme_to_yolo.py -i dataset/GoldenShovel/qiangyinduijue/labelme -o dataset/GoldenShovel/qiangyinduijue/yolo -d dataset/GoldenShovel/qiangyinduijue/data.yaml

# YOLO 转 Labelme
python src/train/yolo_to_labelme.py \
    --class-file dataset/GoldenShovel/qiangyinduijue/classes.txt \
    --image-dir dataset/GoldenShovel/qiangyinduijue/origin \
    dataset/GoldenShovel/qiangyinduijue/inference_results/labels \
    dataset/GoldenShovel/qiangyinduijue/origin
```

### 可视化

```bash
# 在图像上绘制标签框
python src/train/draw_labels.py -i dataset/GoldenShovel/qiangyinduijue/train/images -l dataset/GoldenShovel/qiangyinduijue/train/labels -o output
```

### 配置填充

```bash
# 从 Labelme 标签填充英雄属性（按行解析）
python src/train/fill_config_attrs_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/attrs/labelme \
    --config configs/goldenshovel_qiangyinduijue.json

# 从 Labelme 标签填充装备配置
python src/train/fill_config_build_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/build/labelme \
    --config configs/goldenshovel_qiangyinduijue.json
```

---

## 📚 参考文档

- [游戏配置说明](configs/README.md) - 详细的 JSON 配置文件说明
- [游戏模块文档](src/game/README.md) - 游戏代码使用说明

---

## ⚠️ 注意事项

1. **类别名称一致性**：
   - Labelme 标注时的类别名称必须与 `classes.txt` 中的名称完全一致
   - 配置文件中的英雄/装备名称必须与类别名称一致

2. **数据集划分**：
   - 建议训练集占 70-80%，验证集占 20-30%
   - 确保训练集和验证集没有重叠

3. **模型训练**：
   - 根据 GPU 内存调整 `batch` 大小
   - 训练轮数建议 300-1000 轮
   - 定期检查训练曲线，避免过拟合

4. **配置文件**：
   - 修改配置文件后，建议运行 `generate_config_template.py` 确保格式正确
   - 备份重要配置文件

---

## 🐛 常见问题

### Q: 训练时出现 "CUDA out of memory" 错误

A: 减小 `batch` 大小或 `imgsz`（图像尺寸）：
```bash
python src/train/train_yolo.py --data dataset/GoldenShovel/qiangyinduijue/data.yaml --batch 8 --imgsz 416
```

### Q: 推理结果不准确

A: 检查：
1. 模型是否训练充分
2. 置信度阈值是否合适（可尝试调整 `--conf` 参数）
3. 训练数据是否充分且标注准确

### Q: 配置文件格式错误

A: 使用 JSON 验证工具检查格式，或运行：
```bash
python src/game/generate_config_template.py --classes dataset/GoldenShovel/qiangyinduijue/classes.txt --output configs/goldenshovel_qiangyinduijue.json
```

### Q: 类别索引不匹配

A: 确保 `classes.txt` 中的类别顺序与标注时使用的顺序一致，运行：
```bash
python src/train/sort_classes.py -f dataset/GoldenShovel/qiangyinduijue/classes.txt
```

---

## 📝 更新日志

- **v4.0**: 添加英雄类型、技能、羁绊配置支持
- **v3.0**: 重构装备配置，移除可视化字段
- **v2.0**: 添加游戏管理模块和战力计算系统
- **v1.0**: 初始版本，基础训练和推理功能

---

## 📄 许可证

本项目仅供学习和研究使用。

---

**最后更新**: 2025-01-XX

