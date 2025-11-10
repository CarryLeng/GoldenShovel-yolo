@echo off
REM ============================================
REM YOLO 自动训练脚本
REM 功能：清理数据集、转换标注、划分数据集、训练模型
REM ============================================

REM 设置变量
set classes=dataset/GoldenShovel/qiangyinduijue/classes_attrs.txt
set datayaml=dataset/GoldenShovel/qiangyinduijue/data_attrs.yaml

set result=dataset/GoldenShovel/qiangyinduijue/attrs/inference_results
set labelme=dataset/GoldenShovel/qiangyinduijue/attrs/labelme
set yolo=dataset/GoldenShovel/qiangyinduijue/attrs/yolo
set origin=dataset/GoldenShovel/qiangyinduijue/attrs/origin
set train=dataset/GoldenShovel/qiangyinduijue/attrs/train
set val=dataset/GoldenShovel/qiangyinduijue/attrs/val
set test=dataset/GoldenShovel/qiangyinduijue/attrs/test

set model=models/best_yolo11m_goldenshovel_qiangyinduijue_attrs.pt
set script=src/train

set best_model=runs\train\incremental_v4\weights\best.pt

echo ==========================================
echo YOLO 自动训练脚本
echo ==========================================
echo.

REM 清理数据集目录
echo [1/6] 清理数据集目录...
echo   清理训练集目录: %train%
python %script%/clean_dataset_files.py -d %train% -y
if errorlevel 1 (
    echo [错误] 清理训练集目录失败
    pause
    exit /b 1
)

echo   清理验证集目录: %val%
python %script%/clean_dataset_files.py -d %val% -y
if errorlevel 1 (
    echo [错误] 清理验证集目录失败
    pause
    exit /b 1
)

echo   清理YOLO格式目录: %yolo%
python %script%/clean_dataset_files.py -d %yolo% -y
if errorlevel 1 (
    echo [错误] 清理YOLO格式目录失败
    pause
    exit /b 1
)
echo [完成] 数据集目录清理完成
echo.

REM 排序类别文件
echo [2/6] 排序类别文件...
echo   类别文件: %classes%
python %script%/sort_classes.py -f %classes%
if errorlevel 1 (
    echo [错误] 排序类别文件失败
    pause
    exit /b 1
)
echo [完成] 类别文件排序完成
echo.

REM Labelme 转 YOLO 格式
echo [3/6] 转换 Labelme 标注为 YOLO 格式...
echo   输入目录: %labelme%
echo   输出目录: %yolo%
echo   数据配置: %datayaml%
echo   类别文件: %classes%
python %script%/labelme_to_yolo.py -i %labelme% -o %yolo% -d %datayaml% -c %classes%
if errorlevel 1 (
    echo [错误] Labelme 转 YOLO 格式失败
    pause
    exit /b 1
)
echo [完成] Labelme 标注转换完成
echo.

REM 划分数据集：75%% 到训练集
echo [4/6] 划分数据集...
echo   将 75%% 的数据移动到训练集: %train%
python %script%/random_move_files.py -i %yolo% -o %train% -r 0.75 -y
if errorlevel 1 (
    echo [错误] 划分训练集失败
    pause
    exit /b 1
)

REM 剩余数据移动到验证集
echo   将剩余数据移动到验证集: %val%
python %script%/random_move_files.py -i %yolo% -o %val% -r 1.0 -y
if errorlevel 1 (
    echo [错误] 划分验证集失败
    pause
    exit /b 1
)
echo [完成] 数据集划分完成
echo.

REM 开始训练
echo [5/6] 开始训练模型...
echo   数据配置: %datayaml%
echo   训练轮数: 500
echo   模型将保存到: runs\train\incremental_v4\
python %script%/train_yolo.py --weights %model% --data %datayaml% --epochs 500
if errorlevel 1 (
    echo [错误] 模型训练失败
    pause
    exit /b 1
)
echo [完成] 模型训练完成
echo.

REM 复制最佳模型到 models 目录
echo [6/6] 复制最佳模型...

if exist "%best_model%" (
    copy "%best_model%" "%model%"
    if errorlevel 1 (
        echo [错误] 复制模型文件失败
        pause
        exit /b 1
    )
    echo [完成] 模型已复制到: %model%
) else (
    echo [警告] 未找到最佳模型文件: %best_model%
    echo 请检查训练是否成功完成
)
echo.

REM 可选：运行推理测试（默认注释掉）
REM echo [可选] 运行推理测试...
REM python %script%/inference_test.py -m %model% -i %test% -o %result%

python %script%/compare_inference_labels.py -m %model% -i %train%/images -l %train%/labels
if errorlevel 1 (
    echo [错误] 比较推理标签失败
    pause
    exit /b 1
)
echo [完成] 比较推理标签完成
echo.

echo ==========================================
echo 训练流程完成！
echo ==========================================
echo.
pause
