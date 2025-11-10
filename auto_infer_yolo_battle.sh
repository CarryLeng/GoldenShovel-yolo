#!/bin/bash
# ============================================
# YOLO 自动推理脚本
# 功能：清理推理结果、运行批量推理、清理原始图像JSON标签、转换标签格式
# ============================================

set -e  # 遇到错误立即退出

# 设置变量
classes="dataset/GoldenShovel/qiangyinduijue/classes_battle_build.txt"
datayaml="dataset/GoldenShovel/qiangyinduijue/data_battle.yaml"

result="dataset/GoldenShovel/qiangyinduijue/battle/inference_results"
labelme="dataset/GoldenShovel/qiangyinduijue/battle/labelme"
yolo="dataset/GoldenShovel/qiangyinduijue/battle/yolo"
origin="dataset/GoldenShovel/qiangyinduijue/battle/origin"
train="dataset/GoldenShovel/qiangyinduijue/battle/train"
val="dataset/GoldenShovel/qiangyinduijue/battle/val"
test="dataset/GoldenShovel/qiangyinduijue/battle/test"

model="models/best_yolo11s_goldenshovel_qiangyinduijue.pt"
script="src/train"

echo "=========================================="
echo "YOLO 自动推理脚本"
echo "=========================================="
echo ""

# 检查模型文件是否存在
if [ ! -f "$model" ]; then
    echo "[错误] 模型文件不存在: $model"
    echo "请先训练模型或检查模型路径是否正确"
    exit 1
fi
echo "[信息] 使用模型: $model"
echo ""

# 清理推理结果目录
echo "[1/4] 清理推理结果目录..."
echo "  推理结果目录: $result"
python "$script/clean_dataset_files.py" -d "$result" -y
if [ $? -ne 0 ]; then
    echo "[错误] 清理推理结果目录失败"
    exit 1
fi
echo "[完成] 推理结果目录清理完成"
echo ""

# 运行批量推理
echo "[2/4] 运行批量推理..."
echo "  输入目录: $origin"
echo "  输出目录: $result"
echo "  置信度阈值: 0.25"
python "$script/inference_test.py" -m "$model" -i "$origin" -o "$result" --conf 0.25
if [ $? -ne 0 ]; then
    echo "[错误] 批量推理失败"
    exit 1
fi
echo "[完成] 批量推理完成"
echo ""

# 清理原始图像的 JSON 标签文件
echo "[3/4] 清理原始图像的 JSON 标签文件..."
echo "  目标目录: $origin"
echo "  文件扩展名: json"
python "$script/clean_files.py" -d "$origin" -e json -y
if [ $? -ne 0 ]; then
    echo "[错误] 清理 JSON 文件失败"
    exit 1
fi
echo "[完成] JSON 标签文件清理完成"
echo ""

# YOLO 标签转 Labelme 格式
echo "[4/4] 转换 YOLO 标签为 Labelme 格式..."
echo "  类别文件: $classes"
echo "  图像目录: $origin"
echo "  标签目录: $result/labels"
echo "  输出目录: $origin"
python "$script/yolo_to_labelme.py" --class-file "$classes" --image-dir "$origin" "$result/labels" "$origin"
if [ $? -ne 0 ]; then
    echo "[错误] YOLO 转 Labelme 格式失败"
    exit 1
fi
echo "[完成] 标签格式转换完成"
echo ""

echo "=========================================="
echo "推理流程完成！"
echo "=========================================="
echo ""

