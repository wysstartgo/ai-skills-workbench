#!/usr/bin/env python3
"""只读比对待收录图片与已有素材。仅提示候选，不会改写、合并或删除图片。"""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops, ImageOps, ImageStat

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".svg"}
# 仅用于筛选人工复核候选，不能证明文案、来源或像素一致。
REVIEW_MAE = 3.0


@dataclass
class Sample:
    path: Path
    content: bytes
    pixels: bytes | None = None
    size: tuple[int, int] | None = None
    preview: Image.Image | None = None
    issue: str = ""


def inspect_image(path: Path) -> Sample:
    sample = Sample(path, hashlib.sha256(path.read_bytes()).digest())
    try:
        with Image.open(path) as source:
            if getattr(source, "n_frames", 1) != 1:
                sample.issue = "多帧图片"
                return sample
            if source.mode not in {"L", "LA", "P", "RGB", "RGBA"}:
                sample.issue = f"不支持的色彩模式 {source.mode}"
                return sample
            image = ImageOps.exif_transpose(source).convert("RGBA")
            sample.size = image.size
            sample.pixels = hashlib.sha256(image.tobytes()).digest()
            sample.preview = image.resize((64, 64), Image.Resampling.BOX)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        sample.issue = f"无法解码：{exc}"
    return sample


def samples(folder: Path) -> list[Sample]:
    if folder.is_file():
        return [inspect_image(folder)]
    paths = sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED)
    if not paths:
        raise ValueError(f"找不到待比对图片：{folder}")
    return [inspect_image(p) for p in paths]


def classify(item: Sample, existing: list[Sample]) -> tuple[str, list[Path], float | None]:
    identical = [ref.path for ref in existing if item.content == ref.content]
    if identical:
        return "文件相同", identical, None
    if item.issue:
        return "无法判定", [], None
    exact = [ref.path for ref in existing
             if item.size == ref.size and item.pixels == ref.pixels and not ref.issue]
    if exact:
        return "解码像素相同", exact, None

    candidates = []
    for ref in existing:
        if ref.issue:
            continue
        diff = ImageChops.difference(item.preview, ref.preview)
        # 取差异最大的通道，避免透明度或单色小改动被平均掩盖。
        distance = max(ImageStat.Stat(diff).mean)
        if distance <= REVIEW_MAE:
            candidates.append((distance, ref.path))
    if candidates:
        candidates.sort()
        return "近似待复核", [p for _, p in candidates], candidates[0][0]
    if any(ref.issue for ref in existing):
        return "无法判定", [], None
    return "未命中", [], None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("incoming", type=Path, help="待收录的单张图片或目录")
    parser.add_argument("existing", type=Path, help="已有图片或素材目录")
    args = parser.parse_args()
    try:
        incoming, existing = samples(args.incoming), samples(args.existing)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    counts = Counter()
    issues = [s for s in incoming + existing if s.issue]
    for item in issues:
        print(f"{item.path}：{item.issue}，仅检查文件字节", file=sys.stderr)
    for item in incoming:
        status, matches, distance = classify(item, existing)
        counts[status] += 1
        detail = "" if distance is None else f" 最近缩略图差异={distance:.3f}/255"
        print(f"{status}  {item.path}  {', '.join(map(str, matches))}{detail}")
    print("按待收录图片逐张统计：", dict(counts))
    print("近似或未命中不能证明内容相同或不同，须核对图中文字、来源和增量。")
    return 2 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
