#!/usr/bin/env python3
"""
监控指定窗口，按回车键录制2秒视频，提取帧并调用YOLO推理
"""

import argparse
import time
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import List, Tuple, Optional
import threading
import queue

import win32gui
from mss import mss
from ultralytics import YOLO


def get_window_rect_by_title(title_substr: str):
    """根据窗口标题获取窗口位置和大小"""
    target = None

    def enum_handler(hwnd, _):
        nonlocal target
        if win32gui.IsWindowVisible(hwnd):
            text = win32gui.GetWindowText(hwnd)
            if title_substr.lower() in text.lower():
                target = hwnd if target is None else target

    win32gui.EnumWindows(enum_handler, None)
    if target is None:
        return None
    rect = win32gui.GetWindowRect(target)
    return rect  # (left, top, right, bottom)


def create_writer(output_path: Path, fps: int, width: int, height: int):
    """创建视频写入器"""
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open video writer: {output_path}")
    return writer


def record_window_for_duration(
    title: str, 
    output_path: Path, 
    fps: int, 
    duration: float,
    resolution: str = "4k"
):
    """
    录制指定窗口指定时长的视频
    
    Args:
        title: 窗口标题子串
        output_path: 输出视频路径
        fps: 帧率
        duration: 录制时长（秒）
        resolution: 分辨率
        
    Returns:
        视频文件路径
    """
    # 分辨率映射
    resolutions = {
        "720p": (1280, 720),
        "1080p": (1920, 1080),
        "4k": (3840, 2160),
        "8k": (7680, 4320)
    }
    
    if resolution not in resolutions:
        raise ValueError(f"Unsupported resolution: {resolution}")
    
    target_w, target_h = resolutions[resolution]

    rect = get_window_rect_by_title(title)
    if rect is None:
        raise RuntimeError(f"Window with title containing '{title}' not found")

    left, top, right, bottom = rect
    width, height = right - left, bottom - top

    monitor = {"left": left, "top": top, "width": width, "height": height}

    # 创建输出目录
    output_path.parent.mkdir(parents=True, exist_ok=True)

    writer = create_writer(output_path, fps, target_w, target_h)

    with mss() as sct:
        frame_interval = 1.0 / max(1, fps)
        end_time = time.time() + duration
        
        print(f"🎬 开始录制 {duration} 秒...")
        while time.time() < end_time:
            start = time.time()

            img = np.array(sct.grab(monitor))  # BGRA
            frame_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

            # 调整大小并保持宽高比
            h, w = frame_bgr.shape[:2]
            scale = min(target_w / w, target_h / h)
            new_w, new_h = int(w * scale), int(h * scale)
            resized = cv2.resize(frame_bgr, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

            canvas = np.zeros((target_h, target_w, 3), dtype=np.uint8)
            x_off = (target_w - new_w) // 2
            y_off = (target_h - new_h) // 2
            canvas[y_off:y_off + new_h, x_off:x_off + new_w] = resized

            writer.write(canvas)

            # 控制帧率
            elapsed = time.time() - start
            sleep_time = frame_interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    writer.release()
    print(f"✅ 录制完成: {output_path}")
    return output_path


def extract_frames_from_video(
    video_path: Path, 
    output_dir: Path, 
    frame_interval: int = 20,
    frame_format: str = "jpg"
):
    """
    从视频中提取帧
    
    Args:
        video_path: 视频文件路径
        output_dir: 输出目录
        frame_interval: 帧间隔（每N帧提取一帧，例如20表示每20帧提取1帧）
        frame_format: 帧格式
        
    Returns:
        提取的帧文件列表
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"无法打开视频文件: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"📹 视频信息: {total_frames} 帧, {fps:.2f} FPS")
    print(f"📸 提取设置: 每 {frame_interval} 帧提取1帧")
    
    frame_files = []
    frame_count = 0
    video_frame_count = 0
    
    if frame_format.lower() == "jpg":
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, 95]
    else:
        encode_params = []
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if video_frame_count % frame_interval == 0:
                video_name = video_path.stem
                frame_filename = f"{video_name}_frame_{frame_count:06d}.{frame_format}"
                frame_path = output_dir / frame_filename
                
                if frame_format.lower() == "jpg":
                    success = cv2.imwrite(str(frame_path), frame, encode_params)
                else:
                    success = cv2.imwrite(str(frame_path), frame)
                
                if success:
                    frame_files.append(frame_path)
                    frame_count += 1
            
            video_frame_count += 1
    
    finally:
        cap.release()
    
    print(f"✅ 提取完成: {len(frame_files)} 帧")
    return frame_files


def run_yolo_inference(
    model: YOLO,
    image_paths: List[Path],
    conf_threshold: float = 0.25
) -> List:
    """
    对图像列表运行YOLO推理
    
    Args:
        model: YOLO模型
        image_paths: 图像路径列表
        conf_threshold: 置信度阈值
        
    Returns:
        推理结果列表
    """
    print(f"\n🔍 开始推理 {len(image_paths)} 张图像...")
    
    all_results = []
    
    for i, image_path in enumerate(image_paths, 1):
        print(f"  [{i}/{len(image_paths)}] {image_path.name}", end=" ")
        
        try:
            results = model(str(image_path), conf=conf_threshold, verbose=False)
            all_results.append({
                'image_path': image_path,
                'results': results
            })
            
            # 统计检测结果
            detections = 0
            for result in results:
                if result.boxes is not None:
                    detections += len(result.boxes)
            
            print(f"- 检测到 {detections} 个目标")
            
        except Exception as e:
            print(f"- 错误: {e}")
            all_results.append({
                'image_path': image_path,
                'results': None,
                'error': str(e)
            })
    
    return all_results


def print_inference_results(results: List, class_names: dict):
    """
    打印推理结果
    
    Args:
        results: 推理结果列表
        class_names: 类别名称字典
    """
    print("\n" + "=" * 60)
    print("📊 推理结果汇总")
    print("=" * 60)
    
    total_detections = 0
    for item in results:
        image_path = item['image_path']
        if 'error' in item:
            print(f"\n❌ {image_path.name}: {item['error']}")
            continue
        
        result_objs = item['results']
        if result_objs is None:
            continue
        
        print(f"\n🖼️  {image_path.name}")
        detections_in_image = 0
        
        for result in result_objs:
            if result.boxes is not None and len(result.boxes) > 0:
                boxes = result.boxes
                for i in range(len(boxes)):
                    box = boxes.xyxy[i].cpu().numpy()
                    conf = boxes.conf[i].cpu().numpy()
                    cls = int(boxes.cls[i].cpu().numpy())
                    cls_name = class_names.get(cls, f"Class_{cls}")
                    
                    x1, y1, x2, y2 = box
                    print(f"  • {cls_name}: 置信度={conf:.3f}, 位置=({x1:.1f},{y1:.1f},{x2:.1f},{y2:.1f})")
                    detections_in_image += 1
        
        if detections_in_image == 0:
            print("  (未检测到目标)")
        else:
            total_detections += detections_in_image
    
    print("\n" + "=" * 60)
    print(f"总计检测到: {total_detections} 个目标")
    print("=" * 60)


def analyze_inference_results(results: List, class_names: dict):
    """
    分析推理结果（暂时只打印，后续可扩展）
    
    Args:
        results: 推理结果列表
        class_names: 类别名称字典
    """
    # TODO: 在这里添加分析逻辑
    print_inference_results(results, class_names)


def keyboard_listener(key_queue: queue.Queue):
    """
    键盘监听线程，等待回车键
    
    Args:
        key_queue: 用于传递按键事件的队列
    """
    print("⌨️  监听键盘输入（按回车键开始录制，按 'q' 退出）...")
    
    try:
        while True:
            try:
                key = input().strip()
                if key == '' or key.lower() == 'enter':
                    key_queue.put('enter')
                elif key.lower() == 'q':
                    key_queue.put('quit')
                    break
            except EOFError:
                break
            except KeyboardInterrupt:
                key_queue.put('quit')
                break
    except Exception as e:
        print(f"❌ 键盘监听错误: {e}")
        key_queue.put('quit')


def main():
    parser = argparse.ArgumentParser(description="监控窗口，按回车录制视频并进行YOLO推理")
    
    parser.add_argument(
        "--window-title", "-w",
        type=str,
        required=True,
        help="窗口标题子串（用于查找窗口）"
    )
    
    parser.add_argument(
        "--model", "-m",
        type=str,
        required=True,
        help="YOLO模型路径"
    )
    
    parser.add_argument(
        "--output-dir", "-o",
        type=str,
        default="monitor_recordings",
        help="输出目录（默认: monitor_recordings）"
    )
    
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="录制帧率（默认: 30）"
    )
    
    parser.add_argument(
        "--duration",
        type=float,
        default=2.0,
        help="录制时长（秒，默认: 2.0）"
    )
    
    parser.add_argument(
        "--resolution",
        type=str,
        default="4k",
        choices=["720p", "1080p", "4k", "8k"],
        help="录制分辨率（默认: 4k）"
    )
    
    parser.add_argument(
        "--frame-interval",
        type=int,
        default=20,
        help="帧提取间隔（每N帧提取1帧，默认: 20）"
    )
    
    parser.add_argument(
        "--conf",
        type=float,
        default=0.25,
        help="YOLO置信度阈值（默认: 0.25）"
    )
    
    args = parser.parse_args()
    
    # 检查模型文件
    model_path = Path(args.model)
    if not model_path.exists():
        print(f"❌ 模型文件不存在: {model_path}")
        return
    
    # 加载模型
    try:
        print(f"📦 加载模型: {model_path}")
        model = YOLO(str(model_path))
        class_names = model.names
        print(f"✅ 模型加载成功，类别数: {len(class_names)}")
        print(f"📋 类别: {list(class_names.values())}")
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        return
    
    # 检查窗口
    rect = get_window_rect_by_title(args.window_title)
    if rect is None:
        print(f"❌ 未找到包含 '{args.window_title}' 的窗口")
        print("💡 请确保目标窗口已打开")
        return
    else:
        left, top, right, bottom = rect
        print(f"✅ 找到目标窗口: {right-left}x{bottom-top}")
    
    # 创建输出目录
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 创建视频和帧的临时目录
    video_dir = output_dir / "videos"
    frames_dir = output_dir / "frames"
    video_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "=" * 60)
    print("🎯 监控录制推理系统")
    print("=" * 60)
    print(f"窗口标题: {args.window_title}")
    print(f"录制参数: {args.duration}秒, {args.fps}fps, {args.resolution}")
    print(f"帧提取: 每 {args.frame_interval} 帧提取1帧")
    print(f"置信度阈值: {args.conf}")
    print(f"输出目录: {output_dir}")
    print("=" * 60)
    
    # 创建按键队列
    key_queue = queue.Queue()
    
    # 启动键盘监听线程
    keyboard_thread = threading.Thread(target=keyboard_listener, args=(key_queue,), daemon=True)
    keyboard_thread.start()
    
    recording_count = 0
    
    try:
        while True:
            # 检查按键事件
            try:
                key_event = key_queue.get(timeout=0.1)
                if key_event == 'quit':
                    print("\n👋 退出程序")
                    break
                elif key_event == 'enter':
                    recording_count += 1
                    print(f"\n{'='*60}")
                    print(f"🎬 开始第 {recording_count} 次录制")
                    print(f"{'='*60}")
                    
                    try:
                        # 1. 录制视频
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        video_filename = f"recording_{timestamp}_{args.resolution}.mp4"
                        video_path = video_dir / video_filename
                        
                        record_window_for_duration(
                            title=args.window_title,
                            output_path=video_path,
                            fps=args.fps,
                            duration=args.duration,
                            resolution=args.resolution
                        )
                        
                        # 2. 提取帧
                        print(f"\n📸 提取视频帧...")
                        frame_files = extract_frames_from_video(
                            video_path=video_path,
                            output_dir=frames_dir,
                            frame_interval=args.frame_interval
                        )
                        
                        if not frame_files:
                            print("⚠️  未提取到任何帧，跳过推理")
                            continue
                        
                        # 3. YOLO推理
                        inference_results = run_yolo_inference(
                            model=model,
                            image_paths=frame_files,
                            conf_threshold=args.conf
                        )
                        
                        # 4. 分析结果（暂时只打印）
                        analyze_inference_results(inference_results, class_names)
                        
                        print(f"\n✅ 第 {recording_count} 次处理完成")
                        print(f"   视频: {video_path}")
                        print(f"   帧数: {len(frame_files)}")
                        
                    except Exception as e:
                        print(f"❌ 处理失败: {e}")
                        import traceback
                        traceback.print_exc()
            
            except queue.Empty:
                # 没有按键事件，继续循环
                continue
                
    except KeyboardInterrupt:
        print("\n\n👋 程序被用户中断")
    
    print("\n程序结束")


if __name__ == "__main__":
    main()

