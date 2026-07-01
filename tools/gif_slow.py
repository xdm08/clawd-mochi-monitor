#!/usr/bin/env python3
"""
gif_slow.py — 放慢 GIF + 智能减帧（避免重影）
"""

import argparse
import sys
from pathlib import Path
from PIL import Image, ImageSequence


def main():
    parser = argparse.ArgumentParser(description="放慢 GIF 并可选减帧")
    parser.add_argument("gif", help="输入 GIF 路径")
    parser.add_argument("-o", "--output", default=None, help="输出路径")
    parser.add_argument("--speed", type=float, default=2.0,
                        help="放慢倍数 (默认 2.0 = 慢一倍)")
    parser.add_argument("--keep-every", type=int, default=1,
                        help="每隔 N 帧保留 1 帧 (默认 1=全保留, 2=隔帧, 3=隔两帧)")
    parser.add_argument("--max-frames", type=int, default=0,
                        help="最大帧数限制 (0=不限)")
    parser.add_argument("--info", action="store_true",
                        help="仅显示 GIF 信息，不处理")
    args = parser.parse_args()

    img = Image.open(args.gif)
    frames = [frame.copy() for frame in ImageSequence.Iterator(img)]
    durations = [frame.info.get("duration", 40) for frame in frames]

    if args.info:
        print(f"文件:   {args.gif}")
        print(f"帧数:   {len(frames)}")
        print(f"尺寸:   {img.size[0]}×{img.size[1]}")
        print(f"原始速度: {min(durations)}~{max(durations)} ms/帧")
        print(f"总时长:   {sum(durations)/1000:.2f} 秒")
        return

    # ── 减帧 ────────────────────────
    indices = list(range(0, len(frames), args.keep_every))
    if args.max_frames > 0:
        step = max(1, len(frames) // args.max_frames)
        indices = list(range(0, len(frames), step))[:args.max_frames]

    kept_frames = [frames[i] for i in indices]
    kept_durations = [durations[i] for i in indices]

    # ── 放慢 ────────────────────────
    slowed_durations = [int(d * args.speed) for d in kept_durations]

    # ── 输出 ────────────────────────
    if args.output:
        out_path = args.output
    else:
        stem = Path(args.gif).stem
        out_path = f"{stem}_slow.gif"

    kept_frames[0].save(
        out_path,
        save_all=True,
        append_images=kept_frames[1:],
        duration=slowed_durations,
        loop=0,
    )

    orig_size = len(frames) * img.size[0] * img.size[1] * 2
    new_size = len(kept_frames) * img.size[0] * img.size[1] * 2

    print(f"原始: {len(frames)} 帧 × {img.size[0]}×{img.size[1]}  |  Flash: {orig_size/1024:.0f} KB")
    print(f"输出: {len(kept_frames)} 帧 × {img.size[0]}×{img.size[1]}  |  Flash: {new_size/1024:.0f} KB")
    print(f"速度: ×{args.speed} ({slowed_durations[0]} ms/帧)")
    print(f"节省: {(orig_size-new_size)/1024:.0f} KB ({(1-new_size/orig_size)*100:.0f}%)")
    print(f"输出: {out_path}")


if __name__ == "__main__":
    main()
