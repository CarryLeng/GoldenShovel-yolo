# 自动训练和推理脚本使用指南

本文档详细说明 `auto_*` 系列脚本的使用方法，帮助用户快速上手。

## 📋 脚本列表

### 训练脚本
- `auto_train_yolo_battle.sh` / `auto_train_yolo_battle.bat` - 训练战斗场景检测模型
- `auto_train_yolo_build.sh` / `auto_train_yolo_build.bat` - 训练装备检测模型
- `auto_train_yolo_attrs.sh` / `auto_train_yolo_attrs.bat` - 训练属性检测模型

### 推理脚本
- `auto_infer_yolo_battle.sh` / `auto_infer_yolo_battle.bat` - 战斗场景推理
- `auto_infer_yolo_build.sh` / `auto_infer_yolo_build.bat` - 装备检测推理
- `auto_infer_yolo_attrs.sh` / `auto_infer_yolo_attrs.bat` - 属性检测推理

## 📁 目录结构说明

### 必需的文件和目录

```
dataset/GoldenShovel/qiangyinduijue/
├── classes_battle_build.txt    # 战斗/装备类别文件（必需）
├── classes_attrs.txt            # 属性类别文件（必需）
├── data_battle.yaml             # 战斗场景数据配置（必需）
├── data_build.yaml              # 装备数据配置（必需）
├── data_attrs.yaml              # 属性数据配置（必需）
└── [子目录]/                    # 见下方说明
```

### 子目录结构说明

每个任务类型（`battle`、`build`、`attrs`）都有独立的子目录，结构如下：

```
dataset/GoldenShovel/qiangyinduijue/
├── battle/                      # 战斗场景数据目录
│   ├── labelme/                 # ⭐ 必需：Labelme 标注文件（.json + 图像）
│   ├── origin/                  # ⭐ 必需：原始图像（用于推理）
│   ├── yolo/                    # 🔄 自动生成：YOLO 格式数据
│   ├── train/                   # 🔄 自动生成：训练集
│   ├── val/                     # 🔄 自动生成：验证集
│   └── inference_results/       # 🔄 自动生成：推理结果
│
├── build/                       # 装备数据目录
│   ├── labelme/                 # ⭐ 必需：Labelme 标注文件（.json + 图像）
│   ├── origin/                  # ⭐ 必需：原始图像（用于推理）
│   ├── yolo/                    # 🔄 自动生成
│   ├── train/                   # 🔄 自动生成
│   ├── val/                     # 🔄 自动生成
│   └── inference_results/       # 🔄 自动生成
│
└── attrs/                       # 属性数据目录
    ├── labelme/                 # ⭐ 必需：Labelme 标注文件（.json + 图像）
    ├── origin/                  # ⭐ 必需：原始图像（用于推理）
    ├── yolo/                    # 🔄 自动生成
    ├── train/                   # 🔄 自动生成
    ├── val/                     # 🔄 自动生成
    └── inference_results/       # 🔄 自动生成
```

**图例说明**：
- ⭐ **必需目录**：用户需要准备的数据目录
- 🔄 **自动生成**：脚本运行时会自动创建，无需手动创建

## 🚀 快速开始

### 第一步：准备数据

在开始使用脚本之前，您需要准备以下数据：

#### 1. Labelme 标注文件（用于训练）

对于每个任务类型，您需要在对应的 `labelme/` 目录中放置标注好的数据：

```bash
# 示例：战斗场景数据
dataset/GoldenShovel/qiangyinduijue/battle/labelme/
├── image001.jpg
├── image001.json    # Labelme 标注文件
├── image002.jpg
├── image002.json
└── ...
```

**标注要求**：
- 图像文件（`.jpg`、`.png` 等）
- 对应的 Labelme JSON 标注文件（与图像同名）
- 标注中的类别名称必须与 `classes_*.txt` 中的类别一致

#### 2. 原始图像（用于推理）

在 `origin/` 目录中放置需要推理的图像：

```bash
# 示例：战斗场景推理
dataset/GoldenShovel/qiangyinduijue/battle/origin/
├── test_image1.jpg
├── test_image2.jpg
└── ...
```

### 第二步：运行脚本

#### Windows 用户

```bash
# 训练模型
auto_train_yolo_battle.bat
auto_train_yolo_build.bat
auto_train_yolo_attrs.bat

# 运行推理
auto_infer_yolo_battle.bat
auto_infer_yolo_build.bat
auto_infer_yolo_attrs.bat
```

#### Linux/Mac 用户

首先添加执行权限：

```bash
chmod +x auto_*.sh
```

然后运行：

```bash
# 训练模型
./auto_train_yolo_battle.sh
./auto_train_yolo_build.sh
./auto_train_yolo_attrs.sh

# 运行推理
./auto_infer_yolo_battle.sh
./auto_infer_yolo_build.sh
./auto_infer_yolo_attrs.sh
```

## 📖 详细使用说明

### 训练脚本工作流程

每个训练脚本（`auto_train_yolo_*.sh`）会执行以下步骤：

#### 步骤 1：清理数据集目录
- 清理 `train/` 目录（如果存在）
- 清理 `val/` 目录（如果存在）
- 清理 `yolo/` 目录（如果存在）

**注意**：这些目录会被清空，请确保重要数据已备份。

#### 步骤 2：排序类别文件
- 对 `classes_*.txt` 文件进行排序
- 确保类别顺序一致

#### 步骤 3：转换标注格式
- 读取 `labelme/` 目录中的标注文件
- 转换为 YOLO 格式
- 输出到 `yolo/` 目录（自动创建）

**输入**：`labelme/*.json` + 图像文件  
**输出**：`yolo/images/` + `yolo/labels/`

#### 步骤 4：划分数据集
- 将 75% 的数据移动到 `train/` 目录
- 将剩余 25% 的数据移动到 `val/` 目录

**注意**：数据会从 `yolo/` 目录移动到训练/验证集，`yolo/` 目录会被清空。

#### 步骤 5：开始训练
- 使用 YOLO 模型进行训练
- 训练轮数：500 epochs
- 模型保存到：`runs/train/incremental_v4/weights/`

**训练时间**：根据数据量和硬件配置，可能需要数小时到数天。

#### 步骤 6：复制最佳模型
- 将训练得到的最佳模型复制到 `models/` 目录
- 模型文件名根据任务类型不同而不同

#### 步骤 7：比较推理标签（可选）
- 在训练集上运行推理
- 比较推理结果与真实标签

### 推理脚本工作流程

每个推理脚本（`auto_infer_yolo_*.sh`）会执行以下步骤：

#### 步骤 1：检查模型文件
- 检查模型文件是否存在
- 如果不存在，提示错误并退出

**模型文件位置**：
- Battle: `models/best_yolo11s_goldenshovel_qiangyinduijue.pt`
- Build: `models/best_yolo11s_goldenshovel_qiangyinduijue.pt`
- Attrs: `models/best_yolo11m_goldenshovel_qiangyinduijue_attrs.pt`

#### 步骤 2：清理推理结果目录
- 清理 `inference_results/` 目录（如果存在）

#### 步骤 3：运行批量推理
- 对 `origin/` 目录中的所有图像进行推理
- 置信度阈值：0.25
- 结果保存到 `inference_results/`

**输出**：
- `inference_results/images/` - 推理结果图像
- `inference_results/labels/` - YOLO 格式标签文件

#### 步骤 4：清理原始图像的 JSON 标签
- 删除 `origin/` 目录中的 `.json` 文件
- 为后续转换做准备

#### 步骤 5：转换标签格式
- 将 YOLO 格式标签转换为 Labelme 格式
- 输出到 `origin/` 目录（与原始图像同目录）

**输出**：`origin/*.json` - Labelme 格式标注文件

## ⚙️ 配置说明

### 类别文件（classes_*.txt）

类别文件定义了所有需要检测的对象类别，每行一个类别名称：

```
yingxiong_aike
yingxiong_akali
zhuangbei_anzhua
...
```

**重要**：
- 类别名称必须与 Labelme 标注中的标签名称完全一致
- 类别顺序会影响模型输出，建议保持稳定

### 数据配置文件（data_*.yaml）

YAML 配置文件定义了数据集路径和类别信息：

```yaml
path: dataset/GoldenShovel/qiangyinduijue/battle
train: train/images
val: val/images
test: test/images

nc: 67  # 类别数量
names:
  0: yingxiong_aike
  1: yingxiong_akali
  # ...
```

**注意**：脚本会自动更新 `nc` 和 `names` 字段，但需要确保 `path`、`train`、`val` 路径正确。

## 🔧 常见问题

### Q1: 脚本提示"模型文件不存在"

**原因**：模型文件尚未训练或路径不正确。

**解决方案**：
1. 先运行对应的训练脚本生成模型
2. 检查模型文件路径是否正确
3. 确认模型文件已复制到 `models/` 目录

### Q2: 训练时提示"找不到标注文件"

**原因**：`labelme/` 目录中没有标注文件或路径不正确。

**解决方案**：
1. 检查 `labelme/` 目录是否存在
2. 确认目录中有 `.json` 和对应的图像文件
3. 检查文件路径是否正确（区分大小写）

### Q3: 推理结果不准确

**可能原因**：
1. 模型训练不充分（增加训练轮数）
2. 置信度阈值不合适（调整 `--conf` 参数）
3. 训练数据不足或标注不准确

**解决方案**：
1. 增加训练数据量
2. 检查标注质量
3. 调整置信度阈值（在脚本中修改 `--conf` 参数）

### Q4: 数据集划分后 yolo 目录为空

**这是正常现象**。脚本会将数据从 `yolo/` 移动到 `train/` 和 `val/` 目录，`yolo/` 目录会被清空。

如果需要重新划分数据集，可以：
1. 重新运行标注转换步骤（步骤 3）
2. 或者从 `train/` 和 `val/` 目录手动复制回 `yolo/`

### Q5: 如何修改训练参数

编辑对应的脚本文件，找到训练命令：

```bash
python "$script/train_yolo.py" --data "$datayaml" --epochs 500
```

可以添加其他参数，例如：
- `--batch 16` - 批次大小
- `--imgsz 1024` - 图像尺寸
- `--weights yolo11s.pt` - 预训练模型

## 📝 目录创建检查清单

在运行脚本之前，请确保以下目录结构已准备好：

### 训练前检查
- [ ] `dataset/GoldenShovel/qiangyinduijue/classes_*.txt` 存在
- [ ] `dataset/GoldenShovel/qiangyinduijue/data_*.yaml` 存在
- [ ] `dataset/GoldenShovel/qiangyinduijue/[task]/labelme/` 目录存在且包含标注文件
- [ ] `src/train/` 目录存在且包含所有 Python 脚本

### 推理前检查
- [ ] 对应的模型文件存在于 `models/` 目录
- [ ] `dataset/GoldenShovel/qiangyinduijue/[task]/origin/` 目录存在且包含图像文件
- [ ] 类别文件和数据配置文件存在

## 🎯 使用示例

### 完整训练流程示例（Battle 场景）

```bash
# 1. 准备数据
# 将标注好的图像和 JSON 文件放到：
# dataset/GoldenShovel/qiangyinduijue/battle/labelme/

# 2. 运行训练脚本
./auto_train_yolo_battle.sh

# 3. 等待训练完成（可能需要数小时）

# 4. 训练完成后，模型会保存到：
# models/best_yolo11s_goldenshovel_qiangyinduijue.pt
```

### 完整推理流程示例（Battle 场景）

```bash
# 1. 准备推理图像
# 将需要推理的图像放到：
# dataset/GoldenShovel/qiangyinduijue/battle/origin/

# 2. 运行推理脚本
./auto_infer_yolo_battle.sh

# 3. 推理完成后，结果在：
# dataset/GoldenShovel/qiangyinduijue/battle/inference_results/
# - images/  # 推理结果图像
# - labels/  # YOLO 格式标签

# 4. Labelme 格式标注会保存到：
# dataset/GoldenShovel/qiangyinduijue/battle/origin/*.json
```

## 📚 相关文档

- [主 README](README.md) - 项目总体说明
- [配置说明](configs/README.md) - 游戏配置文件说明

## ⚠️ 注意事项

1. **数据备份**：运行脚本前请备份重要数据，脚本会清理和移动文件
2. **路径区分大小写**：Linux/Mac 系统路径区分大小写，请确保路径正确
3. **权限问题**：Linux/Mac 系统需要为脚本添加执行权限
4. **Python 环境**：确保已安装所需的 Python 包（ultralytics、labelme 等）
5. **GPU 支持**：训练需要 GPU，CPU 训练会非常慢

---

**最后更新**：2025-01-XX

