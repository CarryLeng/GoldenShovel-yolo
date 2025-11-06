import argparse
import time
from pathlib import Path
from datetime import datetime

import cv2
import numpy as np
from mss import mss
import win32gui
import win32con
import win32ui


def get_window_rect_by_title(title_substr: str):
    target = None

    def enum_handler(hwnd, _):
        nonlocal target
        if win32gui.IsWindowVisible(hwnd):
            text = win32gui.GetWindowText(hwnd)
            if title_substr.lower() in text.lower():
                # Prefer the first match
                target = hwnd if target is None else target

    win32gui.EnumWindows(enum_handler, None)
    if target is None:
        return None
    rect = win32gui.GetWindowRect(target)
    return rect  # (left, top, right, bottom)


def create_writer(output_path: Path, fps: int, width: int, height: int):
    # mp4v is widely supported; on some systems 'avc1' may also work
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Failed to open video writer: {output_path}")
    return writer


def record_window(title: str, output_dir: str, fps: int, duration: int, resolution: str):
    # Create output directory and generate timestamped filename
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"recording_{timestamp}_{resolution}.mp4"
    out_path = out_dir / filename
    
    print(f"Recording to: {out_path}")

    # Resolution mapping
    resolutions = {
        "720p": (1280, 720),
        "1080p": (1920, 1080),
        "4k": (3840, 2160),
        "8k": (7680, 4320)
    }
    
    if resolution not in resolutions:
        raise ValueError(f"Unsupported resolution: {resolution}. Choose from: {list(resolutions.keys())}")
    
    target_w, target_h = resolutions[resolution]

    rect = get_window_rect_by_title(title)
    if rect is None:
        raise RuntimeError(f"Window with title containing '{title}' not found")

    left, top, right, bottom = rect
    width, height = right - left, bottom - top

    # MSS uses monitor dict with left/top/width/height
    monitor = {"left": left, "top": top, "width": width, "height": height}

    writer = create_writer(out_path, fps, target_w, target_h)

    with mss() as sct:
        frame_interval = 1.0 / max(1, fps)
        end_time = time.time() + duration if duration > 0 else None
        while True:
            start = time.time()

            img = np.array(sct.grab(monitor))  # BGRA
            frame_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

            # Resize to target resolution while keeping aspect ratio by letterboxing
            h, w = frame_bgr.shape[:2]
            scale = min(target_w / w, target_h / h)
            new_w, new_h = int(w * scale), int(h * scale)
            resized = cv2.resize(frame_bgr, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

            canvas = np.zeros((target_h, target_w, 3), dtype=np.uint8)
            x_off = (target_w - new_w) // 2
            y_off = (target_h - new_h) // 2
            canvas[y_off:y_off + new_h, x_off:x_off + new_w] = resized

            writer.write(canvas)

            if end_time is not None and time.time() >= end_time:
                break

            # Sleep to maintain fps
            elapsed = time.time() - start
            sleep_time = frame_interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    writer.release()
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Record a specific window to high-resolution MP4")
    parser.add_argument("--title", type=str, required=True, help="Substring of the window title to capture")
    parser.add_argument("--output", type=str, default="recordings", help="Output directory for MP4 files")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second")
    parser.add_argument("--duration", type=int, default=0, help="Duration in seconds (0 for until Ctrl+C)")
    parser.add_argument("--resolution", type=str, default="4k", choices=["720p", "1080p", "4k", "8k"], help="Output resolution (default: 4k)")
    args = parser.parse_args()

    try:
        output_path = record_window(args.title, args.output, args.fps, args.duration, args.resolution)
        print(f"Recording completed and saved to: {output_path}")
    except KeyboardInterrupt:
        print("\nRecording stopped by user")


if __name__ == "__main__":
    main()


