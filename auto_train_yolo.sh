#!/bin/bash
# YOLO 自动训练脚本
# 功能：清理数据集、转换标注、划分数据集、训练模型

# 设置变量
classes="dataset/GoldenShovel/qiangyinduijue/classes.txt"
labelme="dataset/GoldenShovel/qiangyinduijue/labelme"
yolo="dataset/GoldenShovel/qiangyinduijue/yolo"
datayaml="dataset/GoldenShovel/qiangyinduijue/data.yaml"
origin="dataset/GoldenShovel/qiangyinduijue/origin"
train="dataset/GoldenShovel/qiangyinduijue/train"
val="dataset/GoldenShovel/qiangyinduijue/val"
test="dataset/GoldenShovel/qiangyinduijue/test"

model="models/best_goldenshovel_v1.pt"
result="dataset/GoldenShovel/qiangyinduijue/inference_results"
script="src/train"

echo "=========================================="
echo "YOLO 自动训练脚本"
echo "=========================================="
echo ""

# 清理数据集目录
echo "清理数据集目录..."
python "$script/clean_dataset_files.py" -d "$train" -y
python "$script/clean_dataset_files.py" -d "$val" -y
python "$script/clean_dataset_files.py" -d "$yolo" -y

# 排序类别文件
echo ""
echo "排序类别文件..."
python "$script/sort_classes.py" -f "$classes"

# Labelme 转 YOLO 格式
echo ""
echo "转换 Labelme 标注为 YOLO 格式..."
python "$script/labelme_to_yolo.py" -i "$labelme" -o "$yolo" -d "$datayaml" -c "$classes"

# 划分数据集：75% 到训练集
echo ""
echo "划分数据集：75% 到训练集..."
python "$script/random_move_files.py" -i "$yolo" -o "$train" -r 0.75 -y

# 剩余数据移动到验证集
echo ""
echo "剩余数据移动到验证集..."
python "$script/random_move_files.py" -i "$yolo" -o "$val" -r 1.0 -y

# 开始训练
echo ""
echo "开始训练模型..."
python "$script/train_yolo.py" --data "$datayaml" --epochs 500

# 复制最佳模型到 models 目录
echo ""
echo "复制最佳模型..."
if [ -f "runs/train/incremental_v4/weights/best.pt" ]; then
    cp "runs/train/incremental_v4/weights/best.pt" "models/best_yolo11s_goldenshovel_qiangyinduijue.pt"
    echo "✅ 模型已复制到: models/best_yolo11s_goldenshovel_qiangyinduijue.pt"
else
    echo "⚠️  警告: 未找到最佳模型文件"
fi

# 可选：运行推理测试（默认注释掉）
# echo ""
# echo "运行推理测试..."
# python "$script/inference_test.py" -m "$model" -i "$test" -o "$result"

echo ""
echo "=========================================="
echo "训练流程完成！"
echo "=========================================="

