#!/usr/bin/env python3
"""生成符合中国国家知识产权局（CNIPA）网申规范的黑白纯文字商标图样（JPG）。

CNIPA 网申图样技术规范：
- 文件格式：JPG（RGB / 灰度，严禁 CMYK）
- 像素尺寸：400×400 ~ 1500×1500（默认 1000×1000）
- 文件体积：<= 200 KB
- 视觉要求：白底黑字、清晰居中、四周留白适中、不指定颜色（保护范围最大）

用法：
  python3 generate_specimen.py --text "KOVAFLOW" --out ./KOVAFLOW.jpg
  python3 generate_specimen.py --batch "KOVAFLOW,青云笔记,星河手账" --out-dir ./specimens
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as exc:  # pragma: no cover
    raise SystemExit("需要 Pillow 库才能生成 JPG 图样，请先运行：pip install pillow") from exc

MIN_PX = 400
MAX_PX = 1500
MAX_BYTES = 200 * 1024

CJK_FONT_CANDIDATES = [
    # macOS
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    # Linux
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    # Windows
    "C:/Windows/Fonts/msyhbd.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/msyh.ttc",
]

LATIN_FONT_CANDIDATES = [
    # macOS
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    # Windows
    "C:/Windows/Fonts/arialbd.ttf",
]


def _has_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text))


def pick_font_path(text: str, custom_font: str = "") -> str:
    if custom_font:
        if not os.path.isfile(custom_font):
            raise FileNotFoundError(f"找不到指定字体文件：{custom_font}")
        return custom_font
    pool = CJK_FONT_CANDIDATES if _has_cjk(text) else (LATIN_FONT_CANDIDATES + CJK_FONT_CANDIDATES)
    for path in pool:
        if os.path.isfile(path):
            return path
    raise RuntimeError("未找到可用的系统字体，请通过 --font 指定 .ttf / .ttc 字体文件路径")


def _safe_filename(text: str) -> str:
    cleaned = re.sub(r"[\\/:*?\"<>|\s]+", "_", text.strip())
    return cleaned or "trademark"


def render_specimen(
    text: str,
    out_path: Path,
    size: int = 1000,
    font_path: str = "",
    margin_ratio: float = 0.14,
    uppercase_latin: bool = False,
) -> dict:
    """渲染单张合标黑白商标图样 JPG 并返回校验元数据。"""
    text = text.strip()
    if not text:
        raise ValueError("商标文字不能为空")
    if not (MIN_PX <= size <= MAX_PX):
        raise ValueError(f"图片尺寸必须在 {MIN_PX} ~ {MAX_PX} 像素之间（当前 {size}）")
    if uppercase_latin and not _has_cjk(text):
        text = text.upper()

    resolved_font = pick_font_path(text, font_path)
    img = Image.new("RGB", (size, size), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    max_w = int(size * (1 - 2 * margin_ratio))
    max_h = int(size * 0.48)

    # 二分搜索最大合适字号，保证字形饱满且不贴边
    lo, hi = 12, int(size * 0.45)
    best_font = ImageFont.truetype(resolved_font, lo)
    while lo <= hi:
        mid = (lo + hi) // 2
        candidate = ImageFont.truetype(resolved_font, mid)
        bbox = draw.textbbox((0, 0), text, font=candidate)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if w <= max_w and h <= max_h:
            best_font = candidate
            lo = mid + 1
        else:
            hi = mid - 1

    bbox = draw.textbbox((0, 0), text, font=best_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    if tw > max_w or th > max_h:
        raise ValueError(f"文字「{text}」在 {size}px 画布下过长，请增大 --size 或缩短文本")
    x = (size - tw) / 2 - bbox[0]
    y = (size - th) / 2 - bbox[1]
    draw.text((x, y), text, fill=(0, 0, 0), font=best_font)

    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 自动调节压缩质量并写入 300 DPI，确保体积 <= 200KB 且边缘锐利
    final_quality = 92
    for quality in (92, 85, 78, 70, 60):
        img.save(out_path, format="JPEG", quality=quality, subsampling=0, optimize=True, dpi=(300, 300))
        final_quality = quality
        if out_path.stat().st_size <= MAX_BYTES:
            break

    file_bytes = out_path.stat().st_size
    if file_bytes > MAX_BYTES:
        raise RuntimeError(f"生成的图样超过 200KB 上限（{file_bytes} bytes），请减小 --size")

    return {
        "text": text,
        "path": str(out_path),
        "width": size,
        "height": size,
        "bytes": file_bytes,
        "quality": final_quality,
        "font": resolved_font,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成符合中国商标局（CNIPA）规范的黑白文字商标图样 JPG")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="单个商标文字（如 KOVAFLOW 或 青云笔记）")
    group.add_argument("--batch", help="逗号分隔的多个商标文字（如 KOVAFLOW,青云笔记,星河手账）")
    parser.add_argument("--out", help="单图输出路径（配合 --text 使用）")
    parser.add_argument("--out-dir", default="./specimens", help="批量输出目录（默认 ./specimens）")
    parser.add_argument("--size", type=int, default=1000, help="正方形像素尺寸，400-1500（默认 1000）")
    parser.add_argument("--font", default="", help="自定义字体路径（.ttf / .ttc）")
    parser.add_argument("--upper", action="store_true", help="纯英文商标自动转大写（常见标准字体申报样式）")
    args = parser.parse_args(argv)

    if args.text:
        target = Path(args.out) if args.out else Path(args.out_dir) / f"{_safe_filename(args.text)}.jpg"
        info = render_specimen(args.text, target, size=args.size, font_path=args.font, uppercase_latin=args.upper)
        print(f"OK {info['text']} -> {info['path']} ({info['width']}x{info['height']}, {info['bytes'] / 1024:.1f} KB)")
        return 0

    marks = [m.strip() for m in args.batch.split(",") if m.strip()]
    out_dir = Path(args.out_dir)
    for mark in marks:
        target = out_dir / f"{_safe_filename(mark)}.jpg"
        info = render_specimen(mark, target, size=args.size, font_path=args.font, uppercase_latin=args.upper)
        print(f"OK {info['text']} -> {info['path']} ({info['width']}x{info['height']}, {info['bytes'] / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
