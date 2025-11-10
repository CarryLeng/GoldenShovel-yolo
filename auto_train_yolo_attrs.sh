#!/bin/bash
# ============================================
# YOLO 自动训练脚本
# 功能：清理数据集、转换标注、划分数据集、训练模型
# ============================================

set -e  # 遇到错误立即退出

# 设置变量
classes="dataset/GoldenShovel/qiangyinduijue/classes_attrs.txt"
datayaml="dataset/GoldenShovel/qiangyinduijue/data_attrs.yaml"

result="dataset/GoldenShovel/qiangyinduijue/attrs/inference_results"
labelme="dataset/GoldenShovel/qiangyinduijue/attrs/labelme"
yolo="dataset/GoldenShovel/qiangyinduijue/attrs/yolo"
origin="dataset/GoldenShovel/qiangyinduijue/attrs/origin"
train="dataset/GoldenShovel/qiangyinduijue/attrs/train"
val="dataset/GoldenShovel/qiangyinduijue/attrs/val"
test="dataset/GoldenShovel/qiangyinduijue/attrs/test"

model="models/best_yolo11m_goldenshovel_qiangyinduijue_attrs.pt"
script="src/train"

best_model="runs/train/incremental_v4/weights/best.pt"

echo "=========================================="
echo "YOLO 自动训练脚本"
echo "=========================================="
echo ""

# 清理数据集目录
echo "[1/6] 清理数据集目录..."
echo "  清理训练集目录: $train"
python "$script/clean_dataset_files.py" -d "$train" -y
if [ $? -ne 0 ]; then
    echo "[错误] 清理训练集目录失败"
    exit 1
fi

echo "  清理验证集目录: $val"
python "$script/clean_dataset_files.py" -d "$val" -y
if [ $? -ne 0 ]; then
    echo "[错误] 清理验证集目录失败"
    exit 1
fi

echo "  清理YOLO格式目录: $yolo"
python "$script/clean_dataset_files.py" -d "$yolo" -y
if [ $? -ne 0 ]; then
    echo "[错误] 清理YOLO格式目录失败"
    exit 1
fi
echo "[完成] 数据集目录清理完成"
echo ""

# 排序类别文件
echo "[2/6] 排序类别文件..."
echo "  类别文件: $classes"
python "$script/sort_classes.py" -f "$classes"
if [ $? -ne 0 ]; then
    echo "[错误] 排序类别文件失败"
    exit 1
fi
echo "[完成] 类别文件排序完成"
echo ""

# Labelme 转 YOLO 格式
echo "[3/6] 转换 Labelme 标注为 YOLO 格式..."
echo "  输入目录: $labelme"
echo "  输出目录: $yolo"
echo "  数据配置: $datayaml"
echo "  类别文件: $classes"
python "$script/labelme_to_yolo.py" -i "$labelme" -o "$yolo" -d "$datayaml" -c "$classes"
if [ $? -ne 0 ]; then
    echo "[错误] Labelme 转 YOLO 格式失败"
    exit 1
fi
echo "[完成] Labelme 标注转换完成"
echo ""

# 划分数据集：75% 到训练集
echo "[4/6] 划分数据集..."
echo "  将 75% 的数据移动到训练集: $train"
python "$script/random_move_files.py" -i "$yolo" -o "$train" -r 0.75 -y
if [ $? -ne 0 ]; then
    echo "[错误] 划分训练集失败"
    exit 1
fi

# 剩余数据移动到验证集
echo "  将剩余数据移动到验证集: $val"
python "$script/random_move_files.py" -i "$yolo" -o "$val" -r 1.0 -y
if [ $? -ne 0 ]; then
    echo "[错误] 划分验证集失败"
    exit 1
fi
echo "[完成] 数据集划分完成"
echo ""

# 开始训练
echo "[5/6] 开始训练模型..."
echo "  数据配置: $datayaml"
echo "  训练轮数: 500"
echo "  模型将保存到: runs/train/incremental_v4/"
python "$script/train_yolo.py" --weights "$model" --data "$datayaml" --epochs 500
if [ $? -ne 0 ]; then
    echo "[错误] 模型训练失败"
    exit 1
fi
echo "[完成] 模型训练完成"
echo ""

# 复制最佳模型到 models 目录
echo "[6/6] 复制最佳模型..."

if [ -f "$best_model" ]; then
    cp "$best_model" "$model"
    if [ $? -ne 0 ]; then
        echo "[错误] 复制模型文件失败"
        exit 1
    fi
    echo "[完成] 模型已复制到: $model"
else
    echo "[警告] 未找到最佳模型文件: $best_model"
    echo "请检查训练是否成功完成"
fi
echo ""

# 可选：运行推理测试（默认注释掉）
# echo "[可选] 运行推理测试..."
# python "$script/inference_test.py" -m "$model" -i "$test" -o "$result"

python "$script/compare_inference_labels.py" -m "$model" -i "$train/images" -l "$train/labels"
if [ $? -ne 0 ]; then
    echo "[错误] 比较推理标签失败"
    exit 1
fi
echo "[完成] 比较推理标签完成"
echo ""

echo "=========================================="
echo "训练流程完成！"
echo "=========================================="
echo ""

