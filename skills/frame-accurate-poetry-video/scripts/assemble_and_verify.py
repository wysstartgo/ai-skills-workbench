#!/usr/bin/env python3
"""
Frame-Accurate Assembler, 5-Point Visual QC & 4-Variant Faststart Exporter (assemble_and_verify.py)
Implements Rules 2, 4, 5, 9 from @andyfeng2016's production Skill:
  1. 5-point visual QC contact strip per clip (0.3s, 25%, 50%, 75%, end-0.4s)
  2. 2x-upscaled (2560w) smooth Zoompan fallback placeholder generator
  3. Frame-accurate concat-filter assembly with exact ffprobe total-frame assertion
  4. 4-variant +faststart delivery (HD crf19 / Light 480p crf25 / Chat 360p crf27 / Silent) + moov offset check

Usage:
  python3 assemble_and_verify.py qc-strip <clip.mp4> --out qc_strip.jpg
  python3 assemble_and_verify.py zoompan <still.jpg> --frames 90 --fps 30 --out placeholder.mp4
  python3 assemble_and_verify.py concat <manifest.json> --fps 30 --out assembled.mp4
  python3 assemble_and_verify.py export-4 <master.mp4> --outdir deliveries/
  python3 assemble_and_verify.py check-moov <video.mp4>
"""

import argparse
import json
import os
import struct
import subprocess
import tempfile
from fractions import Fraction


def run_cmd(cmd):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stderr[:1200]}")
    return proc.stdout, proc.stderr


def probe_frames_and_dur(video_path):
    out, _ = run_cmd([
        "ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
        "-show_entries", "stream=nb_read_frames,r_frame_rate,avg_frame_rate,duration",
        "-show_entries", "format=duration",
        "-of", "json", video_path,
    ])
    d = json.loads(out)
    s = (d.get("streams") or [{}])[0]
    f = d.get("format") or {}
    fps_str = s.get("avg_frame_rate") or s.get("r_frame_rate") or "30/1"
    fps = float(Fraction(fps_str))
    dur = float(s.get("duration") or f.get("duration") or 0.0)
    nb = int(s.get("nb_read_frames") or round(dur * fps))
    return nb, dur, fps


def qc_five_point_strip(clip_path, out_path):
    """Rule 5: Sample at 0.3s, 25%, 50%, 75%, end-0.4s and tile horizontally."""
    _, dur, _ = probe_frames_and_dur(clip_path)
    pts = [
        min(0.3, max(0.0, dur * 0.05)),
        dur * 0.25,
        dur * 0.50,
        dur * 0.75,
        max(0.0, dur - 0.4),
    ]
    with tempfile.TemporaryDirectory() as td:
        frames = []
        for idx, t in enumerate(pts):
            fp = os.path.join(td, f"p{idx}.jpg")
            run_cmd([
                "ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", clip_path,
                "-frames:v", "1", "-vf", "scale=320:-1", fp,
            ])
            frames.append(fp)
        inputs = []
        for fp in frames:
            inputs.extend(["-i", fp])
        run_cmd(["ffmpeg", "-y", "-v", "error"] + inputs + [
            "-filter_complex", "hstack=inputs=5", out_path,
        ])
    return {"clip": os.path.basename(clip_path), "duration": round(dur, 3), "sample_times": [round(x, 3) for x in pts], "out": out_path}


def make_zoompan_placeholder(image_path, frames, fps=30, width=1280, height=720, out_path="placeholder.mp4"):
    """Upscale still to 2x (2560w) and render smooth Zoompan placeholder for exact frame count."""
    up_w = width * 2
    vf = (
        f"scale={up_w}:-1,"
        f"zoompan=z='min(zoom+0.0008,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={width}x{height}:fps={fps},format=yuv420p"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", image_path,
        "-vf", vf, "-frames:v", str(frames), "-r", str(fps),
        "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-an", out_path,
    ])
    actual_nb, _, _ = probe_frames_and_dur(out_path)
    if actual_nb != frames:
        raise AssertionError(f"Zoompan frame mismatch: expected {frames}, got {actual_nb}")
    return {"out": out_path, "frames": actual_nb, "fps": fps}


def concat_filter_assemble(manifest_path, fps=30, width=1280, height=720, out_path="assembled.mp4", drawbox_sub_cover=False, ass_path=""):
    """Rule 2: Concat-filter re-encode with exact per-slot frame trim and total-frame assertion.
    Manifest format: [{"path": "shot01.mp4", "frames": 90, "trim_start": 0.0}, ...]
    """
    with open(manifest_path, encoding="utf-8") as f:
        items = json.load(f)
    expected_total = sum(int(x["frames"]) for x in items)

    cmd = ["ffmpeg", "-y", "-v", "error"]
    fc_parts = []
    concat_in = []
    for idx, it in enumerate(items):
        t0 = float(it.get("trim_start", 0.0))
        n_fr = int(it["frames"])
        cmd.extend(["-ss", f"{t0:.4f}", "-i", it["path"]])
        fc_parts.append(
            f"[{idx}:v]fps={fps},scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,"
            f"trim=start_frame=0:end_frame={n_fr},setpts=PTS-STARTPTS[v{idx}]"
        )
        concat_in.append(f"[v{idx}]")

    chain = f"{''.join(concat_in)}concat=n={len(items)}:v=1:a=0[vcat]"
    tail = "[vcat]"
    extra = []
    if drawbox_sub_cover:
        # 720p measured blur-shadow cover before burning new ASS dual-line subtitles
        extra.append("drawbox=y=598:h=122:color=black@0.38:t=fill")
    if ass_path:
        esc = ass_path.replace("\\", "/").replace(":", "\\:")
        extra.append(f"ass='{esc}'")
    extra.append("format=yuv420p")
    fc_parts.append(chain)
    fc_parts.append(f"{tail}{','.join(extra)}[vout]")

    cmd.extend([
        "-filter_complex", ";".join(fc_parts),
        "-map", "[vout]",
        "-r", str(fps),
        "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        out_path,
    ])
    run_cmd(cmd)
    actual_nb, actual_dur, actual_fps = probe_frames_and_dur(out_path)
    if actual_nb != expected_total:
        raise AssertionError(f"FRAME ASSERTION FAILED: expected {expected_total}, got {actual_nb}")
    return {
        "out": out_path,
        "expected_frames": expected_total,
        "actual_frames": actual_nb,
        "duration": round(actual_dur, 4),
        "fps": actual_fps,
        "moov_offset": check_moov_offset(out_path),
    }


def check_moov_offset(mp4_path):
    """Verify moov atom sits at head of MP4 (+faststart, typically offset ~32-48 bytes)."""
    offset = 0
    size_total = os.path.getsize(mp4_path)
    with open(mp4_path, "rb") as f:
        while offset + 8 <= size_total:
            f.seek(offset)
            header = f.read(8)
            if len(header) < 8:
                break
            box_size, box_type = struct.unpack(">I4s", header)
            name = box_type.decode("ascii", errors="replace")
            if name == "moov":
                return offset
            if box_size == 1:
                ext = f.read(8)
                box_size = struct.unpack(">Q", ext)[0]
            elif box_size == 0:
                break
            if box_size < 8:
                break
            offset += box_size
    return -1


def export_four_variants(master_mp4, outdir):
    os.makedirs(outdir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(master_mp4))[0]
    specs = [
        ("hd", f"{stem}_hd_720p.mp4", ["-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]),
        ("light", f"{stem}_light_480p.mp4", ["-vf", "scale=854:480", "-c:v", "libx264", "-crf", "25", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k"]),
        ("chat", f"{stem}_chat_360p.mp4", ["-vf", "scale=640:360", "-c:v", "libx264", "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k"]),
        ("silent", f"{stem}_silent_720p.mp4", ["-c:v", "copy", "-an"]),
    ]
    results = []
    for tag, fn, flags in specs:
        dest = os.path.join(outdir, fn)
        run_cmd(["ffmpeg", "-y", "-v", "error", "-i", master_mp4] + flags + ["-movflags", "+faststart", dest])
        moov = check_moov_offset(dest)
        results.append({"variant": tag, "file": dest, "size_mb": round(os.path.getsize(dest) / 1048576, 2), "moov_offset": moov})
    return results


def main():
    p = argparse.ArgumentParser(description="Frame-accurate assembly, 5-point QC & 4-variant faststart export")
    sub = p.add_subparsers(dest="cmd", required=True)

    sq = sub.add_parser("qc-strip")
    sq.add_argument("clip")
    sq.add_argument("--out", default="qc_strip.jpg")

    sz = sub.add_parser("zoompan")
    sz.add_argument("image")
    sz.add_argument("--frames", type=int, required=True)
    sz.add_argument("--fps", type=int, default=30)
    sz.add_argument("--out", default="placeholder.mp4")

    sc = sub.add_parser("concat")
    sc.add_argument("manifest")
    sc.add_argument("--fps", type=int, default=30)
    sc.add_argument("--out", default="assembled.mp4")
    sc.add_argument("--cover-sub-blur", action="store_true")
    sc.add_argument("--ass", default="")

    se = sub.add_parser("export-4")
    se.add_argument("master")
    se.add_argument("--outdir", default="deliveries")

    sm = sub.add_parser("check-moov")
    sm.add_argument("mp4")

    args = p.parse_args()
    if args.cmd == "qc-strip":
        res = qc_five_point_strip(args.clip, args.out)
    elif args.cmd == "zoompan":
        res = make_zoompan_placeholder(args.image, args.frames, args.fps, out_path=args.out)
    elif args.cmd == "concat":
        res = concat_filter_assemble(args.manifest, args.fps, out_path=args.out, drawbox_sub_cover=args.cover_sub_blur, ass_path=args.ass)
    elif args.cmd == "export-4":
        res = export_four_variants(args.master, args.outdir)
    elif args.cmd == "check-moov":
        res = {"file": args.mp4, "moov_offset": check_moov_offset(args.mp4)}
    else:
        raise SystemExit(2)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
