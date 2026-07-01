#!/usr/bin/env python3
"""
mi_outline.py — mi.gif 帧处理：只保留深色轮廓 + 蓝色眼睛，背景改白
"""

from PIL import Image, ImageSequence
import sys


def is_blue(r, g, b):
    """蓝色眼睛像素"""
    return b > r + 30 and b > g + 20 and b > 80


def is_dark_outline(r, g, b):
    """深色轮廓像素（低亮度 = 深色线条）"""
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return luminance < 80


def is_near_white(r, g, b):
    """已经很接近白色"""
    return r > 240 and g > 240 and b > 240


def process_frame(frame):
    """
    处理一帧：保留轮廓边缘 + 蓝色眼睛，其余变白
    """
    f = frame.convert("RGBA")
    pixels = list(f.getdata())
    new_pixels = []

    for r, g, b, a in pixels:
        if a < 128:
            # 完全透明 → 白色
            new_pixels.append((255, 255, 255, 255))
        elif is_near_white(r, g, b):
            # 原本就是白色背景 → 保持白色
            new_pixels.append((255, 255, 255, 255))
        elif is_blue(r, g, b):
            # 蓝色眼睛 → 保留
            new_pixels.append((r, g, b, 255))
        elif is_dark_outline(r, g, b):
            # 深色轮廓 → 保留
            new_pixels.append((r, g, b, 255))
        else:
            # 米色猫身/渐变 → 变白色
            new_pixels.append((255, 255, 255, 255))

    out = Image.new("RGBA", frame.size, (255, 255, 255, 255))
    out.putdata(new_pixels)
    return out


def main():
    if len(sys.argv) < 2:
        gif_path = "tools/mi.gif"
    else:
        gif_path = sys.argv[1]

    output = gif_path.replace(".gif", "_outline.gif")

    img = Image.open(gif_path)
    frames = []
    durations = []

    for i, frame in enumerate(ImageSequence.Iterator(img)):
        sys.stdout.write(f"\r  处理帧 {i+1}/{img.n_frames}")
        sys.stdout.flush()
        processed = process_frame(frame)
        frames.append(processed)
        durations.append(frame.info.get("duration", 40))

    # 保存
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=0,
    )

    kept_pixels = sum(
        1 for r, g, b, a in frames[0].getdata()
        if not (r > 240 and g > 240 and b > 240)
    )
    total = frames[0].size[0] * frames[0].size[1]
    print(f"\n  完成: {output}")
    print(f"  帧数: {len(frames)}, 尺寸: {frames[0].size}")
    print(f"  非白像素/帧: ~{kept_pixels} / {total} ({kept_pixels/total*100:.1f}%)")


if __name__ == "__main__":
    main()
