#!/usr/bin/env python3
"""
transform_sparse.py — 变换已有的稀疏 .h 文件
用法: python transform_sparse.py mi_outline_sparse.h --scale 1.5 --color 218 17 0
"""

import argparse
import re
import sys


def rgb888_to_565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("header", help="输入 .h 文件")
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--color", nargs=3, type=int, metavar=("R","G","B"))
    parser.add_argument("-o", "--output", default=None)
    args = parser.parse_args()

    with open(args.header, "r") as f:
        content = f.read()

    # 提取所有稀疏帧数据: 0xXX,0xXX,0xXX,0xXX ...
    pattern = re.compile(
        r'(static const uint8_t PROGMEM \w+\[\] = \{)(.*?)(\};)',
        re.DOTALL
    )

    hi_override = None
    lo_override = None
    if args.color:
        c565 = rgb888_to_565(*args.color)
        hi_override = (c565 >> 8) & 0xFF
        lo_override = c565 & 0xFF

    frame_idx = 0

    def transform_frame(m):
        nonlocal frame_idx
        prefix, body, suffix = m.group(1), m.group(2), m.group(3)
        # 提取所有字节
        bytes_list = re.findall(r'0x[0-9A-Fa-f]{2}', body)
        pixels = []
        for i in range(0, len(bytes_list), 4):
            x = int(bytes_list[i], 16)
            y = int(bytes_list[i+1], 16)
            ch = int(bytes_list[i+2], 16)
            cl = int(bytes_list[i+3], 16)

            # 缩放坐标
            x = int(x * args.scale)
            y = int(y * args.scale)

            # 覆盖颜色
            if hi_override is not None:
                ch = hi_override
                cl = lo_override

            pixels.append((x, y, ch, cl))

        # 重新格式化
        lines = []
        line = "  "
        for j, (x, y, ch, cl) in enumerate(pixels):
            line += f"0x{x:02X},0x{y:02X},0x{ch:02X},0x{cl:02X}"
            if j < len(pixels) - 1:
                line += ", "
            if (j + 1) % 8 == 0 and j < len(pixels) - 1:
                lines.append(line)
                line = "  "
        lines.append(line)

        # 更新帧注释中的像素数
        frame_str = f"// Frame {frame_idx}: {len(pixels)} px, {len(pixels)*4} bytes\n"
        frame_idx += 1

        return frame_str + prefix + "\n" + "\n".join(lines) + "\n" + suffix

    result = pattern.sub(transform_frame, content)

    # 更新 FRAME_COUNT 和 sparse_counts
    # (这些不变，帧数没改)

    out_path = args.output or args.header
    with open(out_path, "w") as f:
        f.write(result)

    print(f"  Done: {out_path}")
    print(f"  Scale: {args.scale}x")
    if args.color:
        print(f"  Color: RGB{tuple(args.color)} → 0x{rgb888_to_565(*args.color):04X}")


if __name__ == "__main__":
    main()
