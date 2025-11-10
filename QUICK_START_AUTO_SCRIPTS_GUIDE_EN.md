# Auto Training and Inference Scripts User Guide

This document provides detailed instructions on how to use the `auto_*` series scripts to help users get started quickly.

## 📋 Script List

### Training Scripts
- `auto_train_yolo_battle.sh` / `auto_train_yolo_battle.bat` - Train battle scene detection model
- `auto_train_yolo_build.sh` / `auto_train_yolo_build.bat` - Train equipment detection model
- `auto_train_yolo_attrs.sh` / `auto_train_yolo_attrs.bat` - Train attribute detection model

### Inference Scripts
- `auto_infer_yolo_battle.sh` / `auto_infer_yolo_battle.bat` - Battle scene inference
- `auto_infer_yolo_build.sh` / `auto_infer_yolo_build.bat` - Equipment detection inference
- `auto_infer_yolo_attrs.sh` / `auto_infer_yolo_attrs.bat` - Attribute detection inference

## 📁 Directory Structure

### Required Files and Directories

```
dataset/GoldenShovel/qiangyinduijue/
├── classes_battle_build.txt    # Battle/equipment class file (required)
├── classes_attrs.txt            # Attribute class file (required)
├── data_battle.yaml             # Battle scene data configuration (required)
├── data_build.yaml              # Equipment data configuration (required)
├── data_attrs.yaml              # Attribute data configuration (required)
└── [subdirectories]/            # See below for details
```

### Subdirectory Structure

Each task type (`battle`, `build`, `attrs`) has its own independent subdirectory with the following structure:

```
dataset/GoldenShovel/qiangyinduijue/
├── battle/                      # Battle scene data directory
│   ├── labelme/                 # ⭐ Required: Labelme annotation files (.json + images)
│   ├── origin/                  # ⭐ Required: Original images (for inference)
│   ├── yolo/                    # 🔄 Auto-generated: YOLO format data
│   ├── train/                   # 🔄 Auto-generated: Training set
│   ├── val/                     # 🔄 Auto-generated: Validation set
│   └── inference_results/       # 🔄 Auto-generated: Inference results
│
├── build/                       # Equipment data directory
│   ├── labelme/                 # ⭐ Required: Labelme annotation files (.json + images)
│   ├── origin/                  # ⭐ Required: Original images (for inference)
│   ├── yolo/                    # 🔄 Auto-generated
│   ├── train/                   # 🔄 Auto-generated
│   ├── val/                     # 🔄 Auto-generated
│   └── inference_results/       # 🔄 Auto-generated
│
└── attrs/                       # Attribute data directory
    ├── labelme/                 # ⭐ Required: Labelme annotation files (.json + images)
    ├── origin/                  # ⭐ Required: Original images (for inference)
    ├── yolo/                    # 🔄 Auto-generated
    ├── train/                   # 🔄 Auto-generated
    ├── val/                     # 🔄 Auto-generated
    └── inference_results/       # 🔄 Auto-generated
```

**Legend**:
- ⭐ **Required Directory**: Data directories that users need to prepare
- 🔄 **Auto-generated**: Automatically created when scripts run, no manual creation needed

## 🚀 Quick Start

### Step 1: Prepare Data

Before using the scripts, you need to prepare the following data:

#### 1. Labelme Annotation Files (for Training)

For each task type, you need to place annotated data in the corresponding `labelme/` directory:

```bash
# Example: Battle scene data
dataset/GoldenShovel/qiangyinduijue/battle/labelme/
├── image001.jpg
├── image001.json    # Labelme annotation file
├── image002.jpg
├── image002.json
└── ...
```

**Annotation Requirements**:
- Image files (`.jpg`, `.png`, etc.)
- Corresponding Labelme JSON annotation files (same name as images)
- Class names in annotations must match those in `classes_*.txt` exactly

#### 2. Original Images (for Inference)

Place images for inference in the `origin/` directory:

```bash
# Example: Battle scene inference
dataset/GoldenShovel/qiangyinduijue/battle/origin/
├── test_image1.jpg
├── test_image2.jpg
└── ...
```

### Step 2: Run Scripts

#### Windows Users

```bash
# Train models
auto_train_yolo_battle.bat
auto_train_yolo_build.bat
auto_train_yolo_attrs.bat

# Run inference
auto_infer_yolo_battle.bat
auto_infer_yolo_build.bat
auto_infer_yolo_attrs.bat
```

#### Linux/Mac Users

First, add execute permissions:

```bash
chmod +x auto_*.sh
```

Then run:

```bash
# Train models
./auto_train_yolo_battle.sh
./auto_train_yolo_build.sh
./auto_train_yolo_attrs.sh

# Run inference
./auto_infer_yolo_battle.sh
./auto_infer_yolo_build.sh
./auto_infer_yolo_attrs.sh
```

## 📖 Detailed Usage Instructions

### Training Script Workflow

Each training script (`auto_train_yolo_*.sh`) executes the following steps:

#### Step 1: Clean Dataset Directories
- Clean `train/` directory (if exists)
- Clean `val/` directory (if exists)
- Clean `yolo/` directory (if exists)

**Note**: These directories will be emptied. Please ensure important data is backed up.

#### Step 2: Sort Class Files
- Sort `classes_*.txt` files
- Ensure consistent class order

#### Step 3: Convert Annotation Format
- Read annotation files from `labelme/` directory
- Convert to YOLO format
- Output to `yolo/` directory (auto-created)

**Input**: `labelme/*.json` + image files  
**Output**: `yolo/images/` + `yolo/labels/`

#### Step 4: Split Dataset
- Move 75% of data to `train/` directory
- Move remaining 25% of data to `val/` directory

**Note**: Data will be moved from `yolo/` directory to train/validation sets, and `yolo/` directory will be emptied.

#### Step 5: Start Training
- Train using YOLO model
- Training epochs: 500
- Models saved to: `runs/train/incremental_v4/weights/`

**Training Time**: Depending on data volume and hardware configuration, this may take hours to days.

#### Step 6: Copy Best Model
- Copy the best model from training to `models/` directory
- Model filenames vary by task type

#### Step 7: Compare Inference Labels (Optional)
- Run inference on training set
- Compare inference results with ground truth labels

### Inference Script Workflow

Each inference script (`auto_infer_yolo_*.sh`) executes the following steps:

#### Step 1: Check Model File
- Check if model file exists
- If not found, display error and exit

**Model File Locations**:
- Battle: `models/best_yolo11s_goldenshovel_qiangyinduijue.pt`
- Build: `models/best_yolo11s_goldenshovel_qiangyinduijue.pt`
- Attrs: `models/best_yolo11m_goldenshovel_qiangyinduijue_attrs.pt`

#### Step 2: Clean Inference Results Directory
- Clean `inference_results/` directory (if exists)

#### Step 3: Run Batch Inference
- Perform inference on all images in `origin/` directory
- Confidence threshold: 0.25
- Results saved to `inference_results/`

**Output**:
- `inference_results/images/` - Inference result images
- `inference_results/labels/` - YOLO format label files

#### Step 4: Clean JSON Labels from Original Images
- Delete `.json` files in `origin/` directory
- Prepare for subsequent conversion

#### Step 5: Convert Label Format
- Convert YOLO format labels to Labelme format
- Output to `origin/` directory (same directory as original images)

**Output**: `origin/*.json` - Labelme format annotation files

## ⚙️ Configuration

### Class Files (classes_*.txt)

Class files define all object classes to be detected, one class name per line:

```
yingxiong_aike
yingxiong_akali
zhuangbei_anzhua
...
```

**Important**:
- Class names must exactly match label names in Labelme annotations
- Class order affects model output, so it's recommended to keep it stable

### Data Configuration Files (data_*.yaml)

YAML configuration files define dataset paths and class information:

```yaml
path: dataset/GoldenShovel/qiangyinduijue/battle
train: train/images
val: val/images
test: test/images

nc: 67  # Number of classes
names:
  0: yingxiong_aike
  1: yingxiong_akali
  # ...
```

**Note**: Scripts will automatically update `nc` and `names` fields, but ensure `path`, `train`, and `val` paths are correct.

## 🔧 Frequently Asked Questions

### Q1: Script reports "Model file does not exist"

**Cause**: Model file has not been trained yet or path is incorrect.

**Solution**:
1. Run the corresponding training script first to generate the model
2. Check if the model file path is correct
3. Confirm the model file has been copied to `models/` directory

### Q2: Training reports "Annotation files not found"

**Cause**: No annotation files in `labelme/` directory or path is incorrect.

**Solution**:
1. Check if `labelme/` directory exists
2. Confirm the directory contains `.json` files and corresponding image files
3. Check if file paths are correct (case-sensitive)

### Q3: Inference results are inaccurate

**Possible Causes**:
1. Model training is insufficient (increase training epochs)
2. Confidence threshold is inappropriate (adjust `--conf` parameter)
3. Insufficient training data or inaccurate annotations

**Solution**:
1. Increase training data volume
2. Check annotation quality
3. Adjust confidence threshold (modify `--conf` parameter in script)

### Q4: yolo directory is empty after dataset splitting

**This is normal behavior**. The script moves data from `yolo/` to `train/` and `val/` directories, and the `yolo/` directory will be emptied.

If you need to re-split the dataset, you can:
1. Re-run the annotation conversion step (Step 3)
2. Or manually copy from `train/` and `val/` directories back to `yolo/`

### Q5: How to modify training parameters

Edit the corresponding script file and find the training command:

```bash
python "$script/train_yolo.py" --data "$datayaml" --epochs 500
```

You can add other parameters, for example:
- `--batch 16` - Batch size
- `--imgsz 1024` - Image size
- `--weights yolo11s.pt` - Pre-trained model

## 📝 Directory Creation Checklist

Before running scripts, ensure the following directory structure is ready:

### Pre-Training Checklist
- [ ] `dataset/GoldenShovel/qiangyinduijue/classes_*.txt` exists
- [ ] `dataset/GoldenShovel/qiangyinduijue/data_*.yaml` exists
- [ ] `dataset/GoldenShovel/qiangyinduijue/[task]/labelme/` directory exists and contains annotation files
- [ ] `src/train/` directory exists and contains all Python scripts

### Pre-Inference Checklist
- [ ] Corresponding model file exists in `models/` directory
- [ ] `dataset/GoldenShovel/qiangyinduijue/[task]/origin/` directory exists and contains image files
- [ ] Class files and data configuration files exist

## 🎯 Usage Examples

### Complete Training Workflow Example (Battle Scene)

```bash
# 1. Prepare data
# Place annotated images and JSON files in:
# dataset/GoldenShovel/qiangyinduijue/battle/labelme/

# 2. Run training script
./auto_train_yolo_battle.sh

# 3. Wait for training to complete (may take several hours)

# 4. After training, model will be saved to:
# models/best_yolo11s_goldenshovel_qiangyinduijue.pt
```

### Complete Inference Workflow Example (Battle Scene)

```bash
# 1. Prepare inference images
# Place images for inference in:
# dataset/GoldenShovel/qiangyinduijue/battle/origin/

# 2. Run inference script
./auto_infer_yolo_battle.sh

# 3. After inference, results are in:
# dataset/GoldenShovel/qiangyinduijue/battle/inference_results/
# - images/  # Inference result images
# - labels/  # YOLO format labels

# 4. Labelme format annotations will be saved to:
# dataset/GoldenShovel/qiangyinduijue/battle/origin/*.json
```

## 📚 Related Documentation

- [Main README](README_EN.md) - Project overview
- [Configuration Guide](configs/README.md) - Game configuration file instructions

## ⚠️ Important Notes

1. **Data Backup**: Back up important data before running scripts, as scripts will clean and move files
2. **Case-Sensitive Paths**: Linux/Mac systems have case-sensitive paths, ensure paths are correct
3. **Permission Issues**: Linux/Mac systems require execute permissions for scripts
4. **Python Environment**: Ensure required Python packages are installed (ultralytics, labelme, etc.)
5. **GPU Support**: Training requires GPU, CPU training will be very slow

---

**Last Updated**: 2025-01-XX

