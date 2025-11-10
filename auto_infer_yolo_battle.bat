@echo off
REM ============================================
REM YOLO 自动推理脚本
REM 功能：清理推理结果、运行推理、转换标签格式
REM ============================================

REM 设置变量
set classes=dataset/GoldenShovel/qiangyinduijue/classes_battle_build.txt
set datayaml=dataset/GoldenShovel/qiangyinduijue/data_battle.yaml

set result=dataset/GoldenShovel/qiangyinduijue/battle/inference_results
set labelme=dataset/GoldenShovel/qiangyinduijue/battle/labelme
set yolo=dataset/GoldenShovel/qiangyinduijue/battle/yolo
set origin=dataset/GoldenShovel/qiangyinduijue/battle/origin
set train=dataset/GoldenShovel/qiangyinduijue/battle/train
set val=dataset/GoldenShovel/qiangyinduijue/battle/val
set test=dataset/GoldenShovel/qiangyinduijue/battle/test

set model=models/best_yolo11s_goldenshovel_qiangyinduijue.pt
set script=src/train

echo ==========================================
echo YOLO 自动推理脚本
echo ==========================================
echo.

REM 检查模型文件是否存在
if not exist "%model%" (
    echo [错误] 模型文件不存在: %model%
    echo 请先训练模型或检查模型路径是否正确
    pause
    exit /b 1
)
echo [信息] 使用模型: %model%
echo.

REM 清理推理结果目录
echo [1/4] 清理推理结果目录...
echo   推理结果目录: %result%
python %script%/clean_dataset_files.py -d %result% -y
if errorlevel 1 (
    echo [错误] 清理推理结果目录失败
    pause
    exit /b 1
)
echo [完成] 推理结果目录清理完成
echo.

REM 运行推理测试
echo [2/4] 运行推理测试...
echo   输入目录: %origin%
echo   输出目录: %result%
echo   置信度阈值: 0.25
python %script%/inference_test.py -m %model% -i %origin% -o %result% --conf 0.25
if errorlevel 1 (
    echo [错误] 推理测试失败
    pause
    exit /b 1
)
echo [完成] 推理测试完成
echo.

REM 清理原始图像的 JSON 标签文件
echo [3/4] 清理原始图像的 JSON 标签文件...
echo   目标目录: %origin%
echo   文件扩展名: json
python %script%/clean_files.py -d %origin% -e json -y
if errorlevel 1 (
    echo [错误] 清理 JSON 文件失败
    pause
    exit /b 1
)
echo [完成] JSON 标签文件清理完成
echo.

REM YOLO 标签转 Labelme 格式
echo [4/4] 转换 YOLO 标签为 Labelme 格式...
echo   类别文件: %classes%
echo   图像目录: %origin%
echo   标签目录: %result%\labels
echo   输出目录: %origin%
python %script%/yolo_to_labelme.py --class-file %classes% --image-dir %origin% %result%\labels %origin%
if errorlevel 1 (
    echo [错误] YOLO 转 Labelme 格式失败
    pause
    exit /b 1
)
echo [完成] 标签格式转换完成
echo.

echo ==========================================
echo 推理流程完成！
echo ==========================================
echo.
pause
