# -*- coding: utf-8 -*-
r"""拆参考片：切镜头、算镜长、出总览图

用法：
    python chaipian.py <视频文件> [输出文件夹] [--yuzhi 0.3]

需要：ffmpeg / ffprobe 在系统路径里，Python 装了 Pillow（pip install pillow）。

输出：
    镜头表.csv     镜头号, 开始秒, 结束秒, 时长
    镜头总览.jpg   每个镜头一张中间帧，按顺序拼在一起
    屏幕上打印：总时长、镜头数、平均镜长、前3秒切了几刀
--yuzhi 是判断“切了一刀”的画面变化阈值，0.2 更敏感，0.4 更迟钝，默认 0.3。
"""
import csv
import re
import subprocess
import sys
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")


def duration(video):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(video)])
    return float(r.stdout.strip())


def cut_times(video, yuzhi):
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-filter:v",
             f"select='gt(scene,{yuzhi})',showinfo", "-f", "null", "-"])
    return sorted({round(float(t), 2) for t in re.findall(r"pts_time:([0-9.]+)", r.stderr)})


def grab(video, t, out):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video),
         "-frames:v", "1", "-vf", "scale=320:-2", str(out)])


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    yuzhi = 0.3
    if "--yuzhi" in args:
        i = args.index("--yuzhi")
        yuzhi = float(args[i + 1])
        args = args[:i] + args[i + 2:]
    video = Path(args[0])
    out = Path(args[1]) if len(args) > 1 else video.with_name(video.stem + "_拆解")
    out.mkdir(parents=True, exist_ok=True)

    total = duration(video)
    cuts = [t for t in cut_times(video, yuzhi) if 0.2 < t < total - 0.2]
    bounds = [0.0] + cuts + [total]
    shots = [(i + 1, bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]

    with open(out / "镜头表.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["镜头号", "开始秒", "结束秒", "时长"])
        for n, a, b in shots:
            w.writerow([n, f"{a:.2f}", f"{b:.2f}", f"{b - a:.2f}"])

    frames = []
    tmp = out / "_帧"
    tmp.mkdir(exist_ok=True)
    for n, a, b in shots:
        p = tmp / f"{n:03d}.jpg"
        grab(video, (a + b) / 2, p)
        if p.exists():
            frames.append((n, a, b, p))

    try:
        from PIL import Image, ImageDraw
        ims = [Image.open(p).convert("RGB") for _, _, _, p in frames]
        if ims:
            w, h = ims[0].size
            cols = 6
            rows = (len(ims) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * w, rows * (h + 22)), "white")
            d = ImageDraw.Draw(sheet)
            for k, ((n, a, b, _), im) in enumerate(zip(frames, ims)):
                x, y = (k % cols) * w, (k // cols) * (h + 22)
                sheet.paste(im.resize((w, h)), (x, y + 22))
                d.text((x + 4, y + 4), f"#{n}  {a:.1f}-{b:.1f}s", fill="black")
            sheet.save(out / "镜头总览.jpg", quality=85)
    except ImportError:
        print("没装 Pillow，跳过总览图（pip install pillow）")

    lens = [b - a for _, a, b in shots]
    early = sum(1 for t in cuts if t <= 3)
    print(f"总时长 {total:.1f} 秒，镜头 {len(shots)} 个，平均镜长 {sum(lens) / len(lens):.1f} 秒，"
          f"最长 {max(lens):.1f} 秒，前3秒切了 {early} 刀")
    print(f"结果在：{out}")


if __name__ == "__main__":
    main()
