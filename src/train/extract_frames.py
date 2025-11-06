import argparse
import cv2
import os
from pathlib import Path
from datetime import datetime


def get_next_frame_number(video_output_dir: Path, frame_format: str) -> int:
    """
    获取下一个帧编号，如果目录中已有帧文件则从最后一个继续
    
    Args:
        video_output_dir: 视频输出目录
        frame_format: 帧格式
        
    Returns:
        下一个帧编号
    """
    if not video_output_dir.exists():
        return 0
    
    # 查找所有现有的帧文件 (支持两种格式: frame_XXXXXX.jpg 和 视频名_frame_XXXXXX.jpg)
    existing_frames = list(video_output_dir.glob(f"*_frame_*.{frame_format}"))
    
    if not existing_frames:
        return 0
    
    # 提取帧编号并找到最大值
    max_frame_num = 0
    for frame_file in existing_frames:
        try:
            # 从文件名中提取数字部分 (支持两种格式)
            # frame_XXXXXX.jpg -> ['frame', 'XXXXXX']
            # video_frame_XXXXXX.jpg -> ['video', 'frame', 'XXXXXX']
            parts = frame_file.stem.split('_')
            if len(parts) >= 2:
                # 取最后一个数字部分
                frame_num_str = parts[-1]
                frame_num = int(frame_num_str)
                max_frame_num = max(max_frame_num, frame_num)
        except (IndexError, ValueError):
            continue
    
    return max_frame_num + 1


def extract_frames_from_video(video_path: Path, output_dir: Path, frame_format: str = "jpg", quality: int = 95, frame_interval: int = 1):
    """
    从单个视频文件提取帧序列
    
    Args:
        video_path: 视频文件路径
        output_dir: 输出目录
        frame_format: 帧格式 (jpg, png)
        quality: JPEG质量 (1-100)
        frame_interval: 帧间隔，每隔几帧提取一帧 (1=每帧都提取, 2=每隔1帧提取1帧)
    """
    # 直接使用输出目录，不创建子目录
    video_output_dir = output_dir
    video_output_dir.mkdir(parents=True, exist_ok=True)
    
    # 检查是否有现有帧文件，确定起始帧编号
    start_frame_num = get_next_frame_number(video_output_dir, frame_format)
    
    # 打开视频文件
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        print(f"❌ 无法打开视频文件: {video_path}")
        return False
    
    # 获取视频信息
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    duration = total_frames / fps if fps > 0 else 0
    
    print(f"📹 处理视频: {video_path.name}")
    print(f"   总帧数: {total_frames}")
    print(f"   帧率: {fps:.2f} FPS")
    print(f"   时长: {duration:.2f} 秒")
    print(f"   输出到: {video_output_dir}")
    print(f"   帧间隔: {frame_interval} (每隔{frame_interval-1}帧提取1帧)")
    
    if start_frame_num > 0:
        print(f"   检测到现有帧文件，从第 {start_frame_num} 帧开始继续提取")
        # 跳转到指定帧位置
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame_num)
    
    frame_count = start_frame_num
    saved_count = 0
    video_frame_count = start_frame_num  # 视频中的实际帧位置
    
    # 设置JPEG质量参数
    if frame_format.lower() == "jpg":
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    else:
        encode_params = []
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 根据帧间隔决定是否保存当前帧
            if video_frame_count % frame_interval == 0:
                # 生成帧文件名，包含视频名称避免冲突 (视频名_frame_XXXXXX.jpg)
                video_name = video_path.stem
                frame_filename = f"{video_name}_frame_{frame_count:06d}.{frame_format}"
                frame_path = video_output_dir / frame_filename
                
                # 保存帧
                if frame_format.lower() == "jpg":
                    success = cv2.imwrite(str(frame_path), frame, encode_params)
                else:
                    success = cv2.imwrite(str(frame_path), frame)
                
                if success:
                    saved_count += 1
                
                frame_count += 1
            
            video_frame_count += 1
            
            # 显示进度
            if video_frame_count % (100 * frame_interval) == 0:
                remaining_frames = total_frames - start_frame_num
                processed_frames = video_frame_count - start_frame_num
                progress = (processed_frames / remaining_frames) * 100 if remaining_frames > 0 else 100
                print(f"   进度: {progress:.1f}% ({video_frame_count}/{total_frames})")
    
    except Exception as e:
        print(f"❌ 提取帧时出错: {e}")
        return False
    
    finally:
        cap.release()
    
    print(f"✅ 完成! 保存了 {saved_count} 帧到 {video_output_dir}")
    if start_frame_num > 0:
        print(f"   本次新增: {saved_count} 帧 (从第 {start_frame_num} 帧开始)")
    return True


def extract_frames_from_directory(input_dir: str, output_dir: str, frame_format: str = "jpg", quality: int = 95, frame_interval: int = 1):
    """
    从目录中的所有视频文件提取帧序列
    
    Args:
        input_dir: 输入视频目录
        output_dir: 输出目录
        frame_format: 帧格式 (jpg, png)
        quality: JPEG质量 (1-100)
        frame_interval: 帧间隔，每隔几帧提取一帧
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    if not input_path.exists():
        print(f"❌ 输入目录不存在: {input_dir}")
        return
    
    # 创建输出目录
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 支持的视频格式
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
    
    # 查找所有视频文件
    video_files = []
    for ext in video_extensions:
        video_files.extend(input_path.glob(f"*{ext}"))
        video_files.extend(input_path.glob(f"*{ext.upper()}"))
    
    # 去重处理，避免重复文件（可能因为大小写不同而重复）
    video_files = list(set(video_files))
    
    if not video_files:
        print(f"❌ 在目录 {input_dir} 中未找到视频文件")
        print(f"支持的格式: {', '.join(video_extensions)}")
        return
    
    print(f"🎬 找到 {len(video_files)} 个视频文件")
    print("📋 视频文件列表:")
    for i, video_file in enumerate(video_files, 1):
        print(f"   {i}. {video_file.name} (路径: {video_file})")
    print(f"📁 输出目录: {output_path}")
    print(f"🖼️  帧格式: {frame_format.upper()}")
    print(f"📊 帧间隔: {frame_interval} (每隔{frame_interval-1}帧提取1帧)")
    if frame_format.lower() == "jpg":
        print(f"📊 JPEG质量: {quality}")
    print("=" * 60)
    
    success_count = 0
    start_time = datetime.now()
    
    for i, video_file in enumerate(video_files, 1):
        print(f"\n[{i}/{len(video_files)}] 处理视频文件...")
        
        if extract_frames_from_video(video_file, output_path, frame_format, quality, frame_interval):
            success_count += 1
        
        print("-" * 40)
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    print(f"\n🎉 批量处理完成!")
    print(f"✅ 成功处理: {success_count}/{len(video_files)} 个视频")
    print(f"⏱️  总耗时: {duration:.2f} 秒")
    print(f"📁 所有帧序列保存在: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="从视频文件提取帧序列")
    parser.add_argument("--input", "-i", type=str, required=True, help="输入视频文件目录")
    parser.add_argument("--output", "-o", type=str, required=True, help="输出帧序列目录")
    parser.add_argument("--format", "-f", type=str, default="jpg", choices=["jpg", "png"], help="帧格式 (默认: jpg)")
    parser.add_argument("--quality", "-q", type=int, default=100, help="JPEG质量 1-100 (默认: 95)")
    parser.add_argument("--interval", "-n", type=int, default=1, help="帧间隔，每隔几帧提取一帧 (默认: 1)")
    
    args = parser.parse_args()
    
    print("🎬 视频帧提取工具")
    print("=" * 60)
    
    extract_frames_from_directory(args.input, args.output, args.format, args.quality, args.interval)


if __name__ == "__main__":
    main()
