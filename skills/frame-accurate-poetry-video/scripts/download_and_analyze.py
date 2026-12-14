#!/usr/bin/env python3
"""
Workflow A & B Slot-Table Analyzer (download_and_analyze.py)
Portable, zero-hardcoded-path utility for:
  1. Probing master video specs (width, height, fps, nb_frames, duration) via ffprobe
  2. Detecting scene cuts (scene > threshold, default 0.35) via ffmpeg
  3. Generating 1fps contact sheets for manual hard-cut verification
  4. Detecting bottom-strip subtitle transitions at 10fps (strictly decoupled from video cuts)
  5. Computing exact cumulative-rounded frame slots: round(t_end * fps) - round(t_start * fps)

Usage:
  python3 download_and_analyze.py probe <video.mp4> --out meta.json
  python3 download_and_analyze.py cuts <video.mp4> --threshold 0.35 --out cuts.json
  python3 download_and_analyze.py contact-sheet <video.mp4> --fps 1 --cols 6 --out contact.jpg
  python3 download_and_analyze.py subtitle-diff <video.mp4> --fps 10 --y-ratio 0.80 --out sub_changes.json
  python3 download_and_analyze.py tts-slots <tts_durations.json> --fps 30 --breath 0.55 --min-dur 2.6 --intro 0.6 --out slots.json
"""

import argparse
import json
import math
import os
import re
import subprocess
import sys
from fractions import Fraction


def run_cmd(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr[:1200]}")
    return proc.stdout, proc.stderr


def probe_video(video_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,nb_frames,duration",
        "-show_entries", "format=duration,size",
        "-of", "json",
        video_path,
    ]
    out, _ = run_cmd(cmd)
    data = json.loads(out)
    stream = (data.get("streams") or [{}])[0]
    fmt = data.get("format") or {}
    fps_str = stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "30/1"
    fps = float(Fraction(fps_str))
    duration = float(stream.get("duration") or fmt.get("duration") or 0.0)
    nb_frames_raw = stream.get("nb_frames")
    if nb_frames_raw and str(nb_frames_raw).isdigit():
        nb_frames = int(nb_frames_raw)
    else:
        cnt_out, _ = run_cmd([
            "ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
            "-show_entries", "stream=nb_read_frames", "-of", "default=nokey=1:noprint_wrappers=1",
            video_path,
        ])
        nb_frames = int(cnt_out.strip())
    return {
        "file": os.path.basename(video_path),
        "width": int(stream.get("width", 0)),
        "height": int(stream.get("height", 0)),
        "fps": round(fps, 6),
        "nb_frames": nb_frames,
        "duration": round(duration, 6),
    }


def compute_cumulative_slots(cut_times, total_duration, fps):
    """Rule 2: cumulative frame rounding round(t_end*fps) - round(t_start*fps)."""
    points = [0.0] + sorted(t for t in cut_times if 0.0 < t < total_duration) + [total_duration]
    slots = []
    for idx in range(len(points) - 1):
        t0, t1 = points[idx], points[idx + 1]
        f0 = round(t0 * fps)
        f1 = round(t1 * fps)
        frames = max(1, f1 - f0)
        slots.append({
            "shot": idx + 1,
            "t_start": round(t0, 4),
            "t_end": round(t1, 4),
            "start_frame": f0,
            "end_frame": f1,
            "frames": frames,
            "duration": round(frames / fps, 4),
        })
    return slots


def detect_cuts(video_path, threshold=0.35):
    meta = probe_video(video_path)
    cmd = [
        "ffmpeg", "-v", "info", "-i", video_path,
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-",
    ]
    _, err = run_cmd(cmd)
    times = []
    for m in re.finditer(r"pts_time:([0-9.]+)", err):
        times.append(float(m.group(1)))
    slots = compute_cumulative_slots(times, meta["duration"], meta["fps"])
    return {
        "master": meta,
        "threshold": threshold,
        "auto_cut_count": len(times),
        "auto_cut_times": [round(t, 4) for t in times],
        "slots": slots,
        "note": "Always manually inspect first/mid/last frames per slot for missed in-shot hard cuts (especially night/monochrome scenes).",
    }


def make_contact_sheet(video_path, fps=1.0, cols=6, out_path="contact_sheet.jpg"):
    meta = probe_video(video_path)
    n_frames = max(1, int(math.ceil(meta["duration"] * fps)))
    rows = max(1, int(math.ceil(n_frames / cols)))
    vf = f"fps={fps},scale=320:-1,tile={cols}x{rows}"
    run_cmd(["ffmpeg", "-y", "-v", "error", "-i", video_path, "-vf", vf, "-frames:v", "1", out_path])
    return {"out": out_path, "fps": fps, "grid": f"{cols}x{rows}", "estimated_tiles": n_frames}


def detect_subtitle_transitions(video_path, fps=10.0, y_ratio=0.80, diff_thresh=18.0):
    """Rule 1: Independent subtitle track change detection via bottom-strip 10fps frame diff."""
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise RuntimeError("opencv-python and numpy are required for subtitle-diff") from exc

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / fps)))
    prev_strip = None
    changes = []
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if frame_idx % step == 0:
            h, _ = frame.shape[:2]
            strip = cv2.cvtColor(frame[int(h * y_ratio):, :], cv2.COLOR_BGR2GRAY)
            if prev_strip is not None:
                mad = float(np.mean(np.abs(strip.astype(np.float32) - prev_strip.astype(np.float32))))
                if mad >= diff_thresh:
                    t = frame_idx / src_fps
                    changes.append({"frame": frame_idx, "time": round(t, 4), "mad": round(mad, 2)})
            prev_strip = strip
        frame_idx += 1
    cap.release()
    return {
        "video": os.path.basename(video_path),
        "sample_fps": fps,
        "y_ratio": y_ratio,
        "diff_thresh": diff_thresh,
        "candidate_transitions": changes,
    }


def build_tts_slots(tts_json_path, fps=30.0, breath=0.55, min_dur=2.6, intro=0.6):
    """Workflow B: TTS-first slot table (slot_dur = max(min_dur, tts_dur + breath))."""
    with open(tts_json_path, encoding="utf-8") as f:
        lines = json.load(f)
    cut_times = []
    cursor = intro
    if intro > 0:
        cut_times.append(cursor)
    enriched = []
    for i, item in enumerate(lines, 1):
        tts_dur = float(item["tts_dur"])
        dur = max(min_dur, tts_dur + breath)
        t0 = cursor
        t1 = cursor + dur
        cursor = t1
        cut_times.append(t1)
        enriched.append({"line_index": i, "text": item.get("text", ""), "tts_dur": tts_dur, "t_start": round(t0, 4), "t_end": round(t1, 4)})
    slots = compute_cumulative_slots(cut_times[:-1], cursor, fps)
    return {
        "fps": fps,
        "intro": intro,
        "breath": breath,
        "min_dur": min_dur,
        "total_duration": round(cursor, 4),
        "total_frames": sum(s["frames"] for s in slots),
        "slots": slots,
        "lines": enriched,
    }


def main():
    p = argparse.ArgumentParser(description="Frame-accurate video analyzer & slot table builder")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("probe")
    sp.add_argument("video")
    sp.add_argument("--out", default="")

    sc = sub.add_parser("cuts")
    sc.add_argument("video")
    sc.add_argument("--threshold", type=float, default=0.35)
    sc.add_argument("--out", default="")

    scs = sub.add_parser("contact-sheet")
    scs.add_argument("video")
    scs.add_argument("--fps", type=float, default=1.0)
    scs.add_argument("--cols", type=int, default=6)
    scs.add_argument("--out", default="contact_sheet.jpg")

    ss = sub.add_parser("subtitle-diff")
    ss.add_argument("video")
    ss.add_argument("--fps", type=float, default=10.0)
    ss.add_argument("--y-ratio", type=float, default=0.80)
    ss.add_argument("--diff-thresh", type=float, default=18.0)
    ss.add_argument("--out", default="")

    st = sub.add_parser("tts-slots")
    st.add_argument("tts_json")
    st.add_argument("--fps", type=float, default=30.0)
    st.add_argument("--breath", type=float, default=0.55)
    st.add_argument("--min-dur", type=float, default=2.6)
    st.add_argument("--intro", type=float, default=0.6)
    st.add_argument("--out", default="")

    args = p.parse_args()
    if args.cmd == "probe":
        res = probe_video(args.video)
    elif args.cmd == "cuts":
        res = detect_cuts(args.video, args.threshold)
    elif args.cmd == "contact-sheet":
        res = make_contact_sheet(args.video, args.fps, args.cols, args.out)
    elif args.cmd == "subtitle-diff":
        res = detect_subtitle_transitions(args.video, args.fps, args.y_ratio, args.diff_thresh)
    elif args.cmd == "tts-slots":
        res = build_tts_slots(args.tts_json, args.fps, args.breath, args.min_dur, args.intro)
    else:
        raise SystemExit(2)

    out_text = json.dumps(res, ensure_ascii=False, indent=2)
    if getattr(args, "out", "") and args.cmd != "contact-sheet":
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out_text + "\n")
        print(f"Wrote {args.out}")
    else:
        print(out_text)


if __name__ == "__main__":
    main()
