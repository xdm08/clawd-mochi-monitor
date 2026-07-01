#!/usr/bin/env python3
"""
extract_frames.py — 提取 GIF 每一帧为独立图片
"""

import argparse
import os
from pathlib import Path
from PIL import Image, ImageSequence


def main():
    parser = argparse.ArgumentParser(description="提取 GIF 每一帧")
    parser.add_argument("gif", help="输入 GIF 路径")
    parser.add_argument("-o", "--output", default=None, help="输出目录 (默认: GIF 同目录)")
    parser.add_argument("-f", "--format", default="png", choices=["png", "jpg", "bmp"],
                        help="输出格式 (默认: png)")
    args = parser.parse_args()

    if not os.path.exists(args.gif):
        print(f"[ERR] 文件不存在: {args.gif}")
        return

    img = Image.open(args.gif)
    basename = Path(args.gif).stem
    out_dir = args.output or f"{basename}_frames"
    os.makedirs(out_dir, exist_ok=True)

    for i, frame in enumerate(ImageSequence.Iterator(img)):
        out_path = os.path.join(out_dir, f"{basename}_{i:03d}.{args.format}")
        frame.save(out_path)
        print(f"  [{i+1}/{img.n_frames}] {out_path}")

    print(f"\n完成: {img.n_frames} 帧 → {out_dir}/")


if __name__ == "__main__":
    main()
