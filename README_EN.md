# YOLO Game Object Detection and Game Management System

This is a YOLO-based object detection project for detecting heroes, equipment, and other objects in games, with a complete game data management system.

## 📋 Project Overview

This project consists of two main parts:

1. **Training Module** (`src/train/`): YOLO model training tools
   - Video frame extraction
   - Image annotation (Labelme)
   - Annotation format conversion
   - Model training and inference

2. **Game Module** (`src/game/`): Game data management and inference
   - Hero and equipment configuration management
   - Attribute calculation and power system
   - Image inference and information query

## 🚀 Quick Start

### Environment Setup

#### 1. Create Conda Environment

```bash
# Create Python 3.8 environment
conda create -n yolo_py38 python=3.8.16
conda activate yolo_py38
```

#### 2. Install PyTorch (Windows + CUDA)

```bash
pip3 install torch torchvision --index-url https://download.pytorch.org/whl/cu128
```

#### 3. Install Other Dependencies

```bash
# Install YOLO
pip install ultralytics

# Install image annotation tool
pip install labelme

# Install other dependencies
pip install opencv-python numpy pillow pathlib mss pywin32
```

---

## 📊 Training Data Preparation

### 1. Video Recording

If you need to record game windows as training data sources, you can use the window recording tool:

```bash
# Record a specific window (continuous recording, press Ctrl+C to stop)
python src/train/record_window.py --title "Game Window Title" --output datadepot/GoldenShovel

# Record for a specified duration (10 seconds)
python src/train/record_window.py --title "Game Window Title" --duration 10 --output datadepot/GoldenShovel

# Specify resolution and frame rate
python src/train/record_window.py --title "Game Window Title" --duration 30 --output datadepot/GoldenShovel --resolution 4k --fps 60

# Parameters:
# --title: Window title to record (partial match, case-insensitive)
# --duration: Recording duration in seconds, 0 or not specified means continuous recording until Ctrl+C
# --output: Output video directory (default: recordings)
# --fps: Recording frame rate (default: 30)
# --resolution: Output resolution, options: 720p, 1080p, 4k, 8k (default: 4k)
```

**Recording Process**:
1. After running the script, it will automatically find the window containing the specified title
2. Recording will start automatically once the window is found
3. If `--duration` is specified, recording will stop automatically after the specified time
4. If `--duration` is not specified, you can press `Ctrl+C` to stop manually
5. After recording completes, the video will be saved to the specified directory
6. File name format: `recording_YYYYMMDD_HHMMSS_4k.mp4`

**Notes**:
- Window title only needs partial match (e.g., "Game" can match "My Game Window")
- If no matching window is found, the script will report an error and exit
- Recorded videos maintain the window's aspect ratio and output at the specified resolution (with black borders)
- Ensure the target window is visible and not obscured before recording

**Output**: Recorded videos will be saved to `datadepot/GoldenShovel/` directory (or the specified output directory)

### 2. Video Frame Extraction

Extract image frames from video files as training data:

```bash
# Extract frames from video directory
python src/train/extract_frames.py -i datadepot/GoldenShovel -o dataset/GoldenShovel/qiangyinduijue/origin/images -n 30

# Parameters:
# -i: Input video directory
# -o: Output image directory
# -n: Extraction interval (extract every nth frame)
```

**Output**: Extracted images will be saved to `dataset/GoldenShovel/qiangyinduijue/origin/images/` directory

### 3. Image Annotation

#### Using Labelme Annotation Tool

1. **Launch Labelme**:
   ```bash
   labelme
   ```

2. **Annotation Process**:
   - Open the Labelme interface
   - Click "Open Dir" to select the image directory (e.g., `dataset/GoldenShovel/qiangyinduijue/origin/images`)
   - Use rectangle (Rectangle) to annotate target objects
   - Enter class name for each object (e.g., `yingxiong_aike`, `zhuangbei_anzhua`)
   - Save annotation (automatically generates a JSON file with the same name)

3. **Annotation Tips**:
   - Ensure each target is completely boxed
   - Class names must match the names in `dataset/GoldenShovel/qiangyinduijue/classes.txt` exactly
   - Try to annotate clear and complete objects

**Output**: Annotation files will be saved as JSON format, with the same name as the image file (e.g., `image001.jpg` → `image001.json`)

### 4. Annotation Format Conversion

Convert Labelme format annotations to YOLO training format:

```bash
# Convert Labelme annotations to YOLO format
python src/train/labelme_to_yolo.py \
    -i dataset/GoldenShovel/qiangyinduijue/labelme \
    -o dataset/GoldenShovel/qiangyinduijue/yolo \
    -d dataset/GoldenShovel/qiangyinduijue/data.yaml \
    -c dataset/GoldenShovel/qiangyinduijue/classes.txt

# Parameters:
# -i: Labelme annotation directory (containing JSON files)
# -o: YOLO format output directory
# -d: data.yaml configuration file path (optional, automatically updates class information)
# -c: classes.txt class file path (optional, for specifying class order)
```

**Output**:
- `dataset/GoldenShovel/qiangyinduijue/yolo/images/`: Image files
- `dataset/GoldenShovel/qiangyinduijue/yolo/labels/`: YOLO format label files (`.txt`)

### 5. Dataset Splitting

Split annotated data into training and validation sets:

```bash
# Clean existing dataset
python src/train/clean_dataset_files.py -d dataset/GoldenShovel/qiangyinduijue/train -y
python src/train/clean_dataset_files.py -d dataset/GoldenShovel/qiangyinduijue/val -y

# Randomly move 75% of data to training set
python src/train/random_move_files.py \
    -i dataset/GoldenShovel/qiangyinduijue/yolo \
    -o dataset/GoldenShovel/qiangyinduijue/train \
    -r 0.75 \
    -y

# Move remaining data to validation set
python src/train/random_move_files.py \
    -i dataset/GoldenShovel/qiangyinduijue/yolo \
    -o dataset/GoldenShovel/qiangyinduijue/val \
    -r 1.0 \
    -y
```

**Parameters**:
- `-i`: Input directory (containing images and labels subdirectories)
- `-o`: Output directory
- `-r`: Move ratio (0.0-1.0)
- `-y`: Auto-confirm, no prompt

### 6. Class File Management

Ensure class files are properly sorted:

```bash
# Sort class file
python src/train/sort_classes.py -f dataset/GoldenShovel/qiangyinduijue/classes.txt
```

---

## 🎯 Model Training

### 1. Prepare Training Configuration

Ensure `dataset/GoldenShovel/qiangyinduijue/data.yaml` is correctly configured:

```yaml
path: dataset/GoldenShovel/qiangyinduijue
train: train/images
val: val/images
test: test/images

nc: 67  # Number of classes
names:
  0: card_level_1
  1: yingxiong_aike
  2: zhuangbei_anzhua
  # ... other classes
```

### 2. Start Training

#### Method 1: Using Python Script

```bash
# Train model
python src/train/train_yolo.py \
    --data dataset/GoldenShovel/qiangyinduijue/data.yaml \
    --epochs 500 \
    --imgsz 1024 \
    --batch 16 \
    --model yolo11s.pt

# Parameters:
# --data: Data configuration file path
# --epochs: Number of training epochs
# --imgsz: Image size
# --batch: Batch size
# --model: Pre-trained model (options: yolo11n.pt, yolo11s.pt, yolo11m.pt, yolo11l.pt, yolo11x.pt)
```

#### Method 2: Using Batch Script (Windows)

```bash
# Run automatic training script
auto_train_yolo.bat
```

This script will automatically:
1. Clean dataset
2. Sort class files
3. Convert annotation format
4. Split training/validation sets
5. Start training

### 3. Training Results

After training completes, models will be saved in:
- **Best Model**: `runs/train/incremental_v4/weights/best.pt`
- **Last Model**: `runs/train/incremental_v4/weights/last.pt`

It's recommended to copy the best model to the `models/` directory:
```bash
copy runs\train\incremental_v4\weights\best.pt models\best_yolo11s_goldenshovel_qiangyinduijue.pt
```

---

## 🔍 Model Inference Testing

### 1. Batch Inference

Perform batch inference on images in a directory:

```bash
# Run inference test
python src/train/inference_test.py \
    -m models/best_yolo11s_goldenshovel_qiangyinduijue.pt \
    -i dataset/GoldenShovel/qiangyinduijue/origin \
    -o dataset/GoldenShovel/qiangyinduijue/inference_results \
    --conf 0.25

# Parameters:
# -m: Model file path
# -i: Input image directory
# -o: Output directory
# --conf: Confidence threshold (0.0-1.0)
# --draw: Optional, draw detection boxes
```

**Output**:
- `inference_results/images/`: Inference result images
- `inference_results/labels/`: YOLO format labels
- `inference_results/draws/`: Visualized images with detection boxes (if using `--draw`)

### 2. Single Image Inference (with Game Information)

Use the game module to perform inference on a single image and get corresponding hero/equipment information:

```bash
# Infer single image and get game information
python src/game/image_inference.py \
    --image test.jpg \
    --model models/best_yolo11s_goldenshovel_qiangyinduijue.pt \
    --conf 0.25 \
    --verbose

# Parameters:
# --image: Input image path
# --model: YOLO model path
# --conf: Confidence threshold
# --config: Game configuration file path (optional, default: configs/goldenshovel_qiangyinduijue.json)
# --verbose: Show detailed information (including level attributes, skills, etc.)
```

### 3. Batch Inference Script (Windows)

```bash
# Run automatic inference script
auto_infer_yolo.bat
```

This script will automatically:
1. Clean inference results directory
2. Run batch inference
3. Clean JSON labels from original images
4. Convert YOLO labels to Labelme format

---

## 📝 Game Configuration File Management

### 1. Configuration File Structure

Game configuration file is located at `configs/goldenshovel_qiangyinduijue.json`, containing:
- **Hero Configuration**: Hero attributes, skills, recommended equipment, etc.
- **Equipment Configuration**: Equipment attribute bonuses
- **Synergy Configuration**: Synergy levels and attribute bonuses

For detailed configuration instructions, see: [configs/README.md](configs/README.md)

### 2. Generate Configuration Template

Automatically generate configuration template from class files:

```bash
# Generate configuration file template
python src/game/generate_config_template.py \
    --classes dataset/GoldenShovel/qiangyinduijue/classes.txt \
    --output configs/goldenshovel_qiangyinduijue.json \
    --synergy dataset/GoldenShovel/qiangyinduijue/synergy_qiangyinduijue.txt

# Parameters:
# --classes: Class file path (containing all hero and equipment names)
# --output: Output JSON configuration file path
# --synergy: Synergy list file path (optional)
```

**Features**:
- Automatically identifies heroes (`yingxiong_*` or `daocaoren`)
- Automatically identifies equipment (`zhuangbei_*`)
- Automatically identifies synergies (`synergy_*`)
- Preserves existing configurations, only adds new fields
- Arranges fields in template order

### 3. Configure Hero Attributes

Edit `configs/goldenshovel_qiangyinduijue.json` to configure each hero:

```json
{
    "yingxiong_aike": {
        "name": "yingxiong_aike",
        "type": 1,  // 1=Physical DPS, 2=Magic DPS, 3=Hybrid DPS, 4=Physical Tank, 5=Magic Tank, 6=Hybrid Tank
        "AR": 1,    // Attack Range
        "MP": 30,   // Mana Points
        "synergy": ["synergy_8bit"],  // Synergy list
        "build": ["zhuangbei_anzhua", "zhuangbei_banjia"],  // Recommended equipment
        "card_level_1": {
            "HP": 650,
            "ATK": 0,
            "AD": 58,
            "AP": 20,
            // ... other attributes
            "skill": [
                {
                    "damage": 100,
                    "cooldown": 5,
                    "description": "Skill description"
                }
            ]
        },
        // card_level_2, card_level_3 similar
    }
}
```

### 4. Configure Equipment Attributes

```json
{
    "zhuangbei_anzhua": {
        "name": "zhuangbei_anzhua",
        "HP": 300,
        "HP_PER": 0.025,  // 2.5% HP bonus
        "AD": 15,
        "PDEF": 10,
        // ... other attribute bonuses
    }
}
```

### 5. Auto-fill Configuration from Labelme Tags

#### 5.1 Fill Hero Attributes (Parse from Labelme Tags by Rows)

Automatically parse labels from Labelme annotation files, group them by rows, and fill hero attribute values (HP, ATK, AD, AP, etc.):

```bash
# Fill hero attributes from Labelme tag files
python src/train/fill_config_attrs_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/attrs/labelme \
    --config configs/goldenshovel_qiangyinduijue.json

# Parameters:
# --labelme, -l: Labelme annotation directory (containing JSON files)
# --config, -c: Configuration file path
# --name, -n: Hero name (e.g., yingxiong_aike), if not specified, inferred from filename
# --y-threshold: Y-coordinate threshold for determining if labels are on the same row (default: 0.01)
# --mapping: Name mapping file path (JSON format: {"filename": "hero_name"})
```

**Features**:
- Automatically reads labels from Labelme JSON files
- Groups labels into rows based on Y-coordinates (labels with similar Y-coordinates are considered on the same row)
- Parses attribute values by row (e.g., HP, ATK, AD, AP, etc.)
- Automatically fills into corresponding hero's `card_level_*` configuration
- Supports processing single files or entire directories

**Use Cases**:
- Extract hero attribute values from game screenshot annotations
- Batch update attribute configurations for multiple heroes

#### 5.2 Fill Equipment Configuration (Extract Equipment List from Labelme Tags)

Automatically extract equipment labels from Labelme annotation files and fill them into hero's recommended equipment list:

```bash
# Fill equipment configuration from Labelme tag files
python src/train/fill_config_build_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/build/labelme \
    --config configs/goldenshovel_qiangyinduijue.json

# Parameters:
# --labelme, -l: Labelme annotation directory (containing JSON files)
# --config, -c: Configuration file path
# --mapping: Name mapping file path (JSON format: {"filename": "hero_name"})
# --generate-mapping: Generate name mapping file (only generates mapping, doesn't fill configuration)
```

**Features**:
- Scans all JSON files in the Labelme annotation directory
- Extracts all equipment labels (`zhuangbei_*`)
- Matches heroes based on filenames (supports `hero_name_build.json` format)
- Automatically fills into corresponding hero's `build` field
- Only processes equipment configuration, not other attributes

**Filename Matching Rules**:
- Filename format: `hero_name_build.json` (e.g., `yuelike_build.json`)
- Script automatically removes `_build` suffix, then matches hero name
- Example: `yuelike_build.json` → `yuelike` → `yingxiong_yuelike`

**Use Cases**:
- Extract hero's recommended equipment from game screenshot annotations
- Batch update equipment configurations for multiple heroes

---

## 🎮 Game Code Testing

### 1. Game Manager Usage

Test basic functionality of the game manager:

```bash
# Run example code
python src/game/example_usage.py
```

This example demonstrates:
- Loading game configuration
- Creating hero and equipment objects
- Equipping items
- Viewing attributes
- Calculating power

### 2. Game Module Features

#### Hero Class

```python
from src.game.game_manager import GameManager

# Create game manager
game = GameManager("configs/goldenshovel_qiangyinduijue.json")

# Get hero
hero = game.get_hero("yingxiong_aike")

# Set level
hero.set_level(1)

# Equip item
game.equip_hero("yingxiong_aike", "zhuangbei_anzhua")

# View attributes
stats = hero.get_final_stats()
power = hero.calculate_power()
```

#### Equipment Class

```python
# Get equipment
equipment = game.get_equipment("zhuangbei_anzhua")

# View equipment attributes
stats = equipment.get_stats_dict()
```

#### Power Calculation

Power calculation uses different coefficients based on hero type (DPS/Tank):
- **Physical DPS**: AD coefficient 1.2, AP coefficient 1.0
- **Magic DPS**: AD coefficient 1.0, AP coefficient 1.2
- **Hybrid DPS**: AD/AP coefficients 1.1
- **Tank Classes**: Higher defense coefficients, lower attack coefficients

If recommended equipment is equipped, each recommended equipment adds an additional 15% power.

### 3. Image Inference and Game Information Query

```python
# Use image inference script
python src/game/image_inference.py \
    --image test.jpg \
    --model models/best_yolo11s_goldenshovel_qiangyinduijue.pt \
    --verbose
```

This script will:
1. Perform YOLO inference on the image
2. Identify detected heroes and equipment
3. Automatically query corresponding game information
4. Display detailed information such as attributes, power, skills, etc.

---

## 📁 Project Structure

```
yolo/
├── configs/                    # Game configuration files
│   ├── goldenshovel_qiangyinduijue.json  # Main configuration file
│   └── README.md              # Configuration documentation
├── dataset/                    # Dataset directory
│   └── GoldenShovel/
│       ├── classes.txt        # Class list
│       ├── data.yaml          # YOLO training configuration
│       ├── origin/            # Original images
│       ├── labelme/            # Labelme annotations
│       ├── yolo/              # YOLO format data
│       ├── train/             # Training set
│       ├── val/               # Validation set
│       └── inference_results/ # Inference results
├── models/                    # Model files
│   ├── best_yolo11s_goldenshovel_qiangyinduijue.pt
│   └── yolo11*.pt            # Pre-trained models
├── runs/                      # Training results
│   └── train/
├── src/
│   ├── game/                  # Game module
│   │   ├── config_loader.py  # Configuration loader
│   │   ├── hero.py           # Hero class
│   │   ├── equipment.py      # Equipment class
│   │   ├── game_manager.py   # Game manager
│   │   ├── image_inference.py # Image inference
│   │   └── generate_config_template.py # Configuration generation
│   └── train/                # Training module
│       ├── extract_frames.py # Video frame extraction
│       ├── labelme_to_yolo.py # Annotation conversion
│       ├── train_yolo.py     # Model training
│       ├── inference_test.py # Inference testing
│       ├── fill_config_attrs_from_labelme.py # Fill attribute config from Labelme
│       └── fill_config_build_from_labelme.py # Fill equipment config from Labelme
├── auto_train_yolo.bat       # Auto training script (Windows)
├── auto_train_yolo.sh        # Auto training script (Linux/Mac)
├── auto_infer_yolo.bat       # Auto inference script (Windows)
├── auto_infer_yolo.sh        # Auto inference script (Linux/Mac)
└── README.md                 # This document
```

---

## 🔧 Common Utility Scripts

### Data Management

```bash
# Clean files in specified directory
python src/train/clean_files.py -d dataset/GoldenShovel/qiangyinduijue/origin -e json -y

# Clean dataset (remove images without labels or labels without images)
python src/train/clean_dataset_files.py -d dataset/GoldenShovel/qiangyinduijue/train -y

# Randomly move files (for dataset splitting)
python src/train/random_move_files.py -i dataset/GoldenShovel/qiangyinduijue/yolo -o dataset/GoldenShovel/qiangyinduijue/train -r 0.75 -y
```

### Annotation Conversion

```bash
# Labelme to YOLO
python src/train/labelme_to_yolo.py -i dataset/GoldenShovel/qiangyinduijue/labelme -o dataset/GoldenShovel/qiangyinduijue/yolo -d dataset/GoldenShovel/qiangyinduijue/data.yaml

# YOLO to Labelme
python src/train/yolo_to_labelme.py \
    --class-file dataset/GoldenShovel/qiangyinduijue/classes.txt \
    --image-dir dataset/GoldenShovel/qiangyinduijue/origin \
    dataset/GoldenShovel/qiangyinduijue/inference_results/labels \
    dataset/GoldenShovel/qiangyinduijue/origin
```

### Visualization

```bash
# Draw label boxes on images
python src/train/draw_labels.py -i dataset/GoldenShovel/qiangyinduijue/train/images -l dataset/GoldenShovel/qiangyinduijue/train/labels -o output
```

### Configuration Filling

```bash
# Fill hero attributes from Labelme tags (parse by rows)
python src/train/fill_config_attrs_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/attrs/labelme \
    --config configs/goldenshovel_qiangyinduijue.json

# Fill equipment configuration from Labelme tags
python src/train/fill_config_build_from_labelme.py \
    --labelme dataset/GoldenShovel/qiangyinduijue/build/labelme \
    --config configs/goldenshovel_qiangyinduijue.json
```

---

## 📚 Reference Documentation

- [Game Configuration Guide](configs/README.md) - Detailed JSON configuration file instructions
- [Game Module Documentation](src/game/README.md) - Game code usage instructions

---

## ⚠️ Important Notes

1. **Class Name Consistency**:
   - Class names in Labelme annotations must exactly match names in `classes.txt`
   - Hero/equipment names in configuration files must match class names

2. **Dataset Splitting**:
   - Recommended: 70-80% training set, 20-30% validation set
   - Ensure no overlap between training and validation sets

3. **Model Training**:
   - Adjust `batch` size according to GPU memory
   - Recommended training epochs: 300-1000
   - Regularly check training curves to avoid overfitting

4. **Configuration Files**:
   - After modifying configuration files, run `generate_config_template.py` to ensure correct format
   - Backup important configuration files

---

## 🐛 Frequently Asked Questions

### Q: Training error "CUDA out of memory"

A: Reduce `batch` size or `imgsz` (image size):
```bash
python src/train/train_yolo.py --data dataset/GoldenShovel/qiangyinduijue/data.yaml --batch 8 --imgsz 416
```

### Q: Inference results are inaccurate

A: Check:
1. Whether the model is fully trained
2. Whether the confidence threshold is appropriate (try adjusting `--conf` parameter)
3. Whether training data is sufficient and accurately annotated

### Q: Configuration file format error

A: Use JSON validation tools to check format, or run:
```bash
python src/game/generate_config_template.py --classes dataset/GoldenShovel/qiangyinduijue/classes.txt --output configs/goldenshovel_qiangyinduijue.json
```

### Q: Class index mismatch

A: Ensure the class order in `classes.txt` matches the order used during annotation. Run:
```bash
python src/train/sort_classes.py -f dataset/GoldenShovel/qiangyinduijue/classes.txt
```

---

## 📝 Changelog

- **v4.0**: Added hero type, skill, and synergy configuration support
- **v3.0**: Refactored equipment configuration, removed visualization fields
- **v2.0**: Added game management module and power calculation system
- **v1.0**: Initial version with basic training and inference functionality

---

## 📄 License

This project is for learning and research purposes only.

---

**Last Updated**: 2025-01-XX

