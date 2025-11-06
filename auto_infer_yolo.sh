#!/bin/bash
# YOLO 自动推理脚本
# 功能：清理推理结果、运行推理、转换标签格式

# 设置变量
classes="dataset/GoldenShovel/qiangyinduijue/classes.txt"
labelme="dataset/GoldenShovel/qiangyinduijue/labelme"
yolo="dataset/GoldenShovel/qiangyinduijue/yolo"
datayaml="dataset/GoldenShovel/qiangyinduijue/data.yaml"
origin="dataset/GoldenShovel/qiangyinduijue/origin"
train="dataset/GoldenShovel/qiangyinduijue/train"
val="dataset/GoldenShovel/qiangyinduijue/val"
test="dataset/GoldenShovel/qiangyinduijue/test"

model="models/best_yolo11s_goldenshovel_qiangyinduijue.pt"
result="dataset/GoldenShovel/qiangyinduijue/inference_results"
script="src/train"

echo "=========================================="
echo "YOLO 自动推理脚本"
echo "=========================================="
echo ""

# 清理推理结果目录
echo "清理推理结果目录..."
python "$script/clean_dataset_files.py" -d "$result" -y

# 运行推理测试
echo ""
echo "运行推理测试..."
python "$script/inference_test.py" -m "$model" -i "$origin" -o "$result" --conf 0.25

# 清理原始图像的 JSON 标签文件
echo ""
echo "清理原始图像的 JSON 标签文件..."
python "$script/clean_files.py" -d "$origin" -e json -y

# YOLO 标签转 Labelme 格式
echo ""
echo "转换 YOLO 标签为 Labelme 格式..."
python "$script/yolo_to_labelme.py" \
    --class-file "$classes" \
    --image-dir "$origin" \
    "$result/labels" \
    "$origin"

echo ""
echo "=========================================="
echo "推理流程完成！"
echo "=========================================="

