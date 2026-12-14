#!/usr/bin/env python3
"""Muse 1:1 Video Replication Pipeline CLI: job scaffolding, hard video probing, and stage gate audit."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

IDENTITY_TEMPLATE = """# 01_identity_lock.md — Step 1 人物锁死档案

## 审批状态
- approved: false
- baseline_ref_image: ""

## 不可变特征定义（拒绝空洞形容词）
- 脸型：
- 肤色与皮肤纹理（拒绝磨皮/塑料感）：
- 眼睛与眼妆细节：
- 眉毛：
- 鼻型与唇色：
- 发型与刘海透肤度：
- 固定配饰：
- 唯一标志性细节（精确到左/右脸及位置，必须先擦除杂斑）：
"""

FOUR_VIEWS_TEMPLATE = """# 02_four_views_checklist.md — Step 2 四张定妆照门禁（全部勾选且文件齐备才准放行）

- approved: false

## 四视图清单（统一先裁 9:16 再放大，禁止拉伸）
- [ ] front.jpg   （正面：核查五官、版型、服装长度）
- [ ] closeup.jpg （特写：核查皮肤肌理、眼妆、条纹密度与标志痣）
- [ ] side.jpg    （侧面：核查侧脸痣位、发型轮廓、侧身条纹一致性）
- [ ] back.jpg    （背面：核查背面发型、服装版型、腿部长细比例）

## 硬核验项
- [ ] 同一件衣服（版型、长度、条纹密度、袖型 4 张完全一致，同色不算同款）
- [ ] 同一个背景（4 张都在目标背景中，无擅自换景）
- [ ] 无参考图意外带入的多余项链/耳饰
"""

QA_TEMPLATE = """# 06_qa_report.md — Step 6 交付前逐帧抽检表（不过关只重做坏段）

- [ ] 1. 开头第一帧朝向与原视频一致（正面/背面绝不反向）
- [ ] 2. 手势节点放大查看手指数（无多指/粘连/拉长变形）
- [ ] 3. 脸与标志痣位置未漂移/消失/换边
- [ ] 4. 服装纽扣、条纹密度、袖型与第 1 帧一致
- [ ] 5. 分段拼接处前后帧连续（无跳帧/姿势瞬移）
- [ ] 6. 脚部与脚趾清晰分明
- [ ] 7. 发丝/手臂边缘无光晕灰边，背景无变形车辆
- [ ] 8. 原音频直拷无嘴型强压错位

## 定向返工记录（只修坏段，好段零修改）
- 问题秒数：
- 漂移维度（构图/动作/表情/脸/衣服/背景）：
- 修复片段：
"""


def cmd_init(target_dir: Path) -> int:
    subdirs = [
        "02_four_views",
        "03_contact_sheet",
        "04_segments",
        "05_bg_plates",
    ]
    target_dir.mkdir(parents=True, exist_ok=True)
    for sub in subdirs:
        (target_dir / sub).mkdir(exist_ok=True)

    writes = {
        target_dir / "01_identity_lock.md": IDENTITY_TEMPLATE,
        target_dir / "02_four_views" / "checklist.md": FOUR_VIEWS_TEMPLATE,
        target_dir / "03_video_spec.json": json.dumps(
            {
                "duration_sec": None,
                "fps": None,
                "width": None,
                "height": None,
                "bpm": None,
                "cuts_sec": [],
                "anchors": [],
                "high_risk_flags": [],
            },
            ensure_ascii=False,
            indent=2,
        ),
        target_dir / "06_qa_report.md": QA_TEMPLATE,
    }
    created = []
    for p, content in writes.items():
        if not p.exists():
            p.write_text(content, encoding="utf-8")
            created.append(str(p))
    print(f"Initialized replication job at: {target_dir}")
    for c in created:
        print(f"  - {c}")
    return 0


def cmd_probe(video_path: Path, out_dir: Path | None, step_sec: float) -> int:
    if not video_path.is_file():
        print(f"Error: video not found: {video_path}", file=sys.stderr)
        return 2
    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe:
        print("Error: ffprobe not found in PATH. Install ffmpeg to measure video metrics.", file=sys.stderr)
        return 1

    res = subprocess.run(
        [
            ffprobe,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    meta = json.loads(res.stdout)
    vstream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), {})
    astream = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = meta.get("format") or {}

    info = {
        "file": str(video_path),
        "duration_sec": round(float(fmt.get("duration", 0) or 0), 3),
        "width": vstream.get("width"),
        "height": vstream.get("height"),
        "r_frame_rate": vstream.get("r_frame_rate"),
        "has_audio": astream is not None,
        "audio_codec": astream.get("codec_name") if astream else None,
    }
    print(json.dumps(info, ensure_ascii=False, indent=2))

    if out_dir is not None:
        if not ffmpeg:
            print("Warning: ffmpeg not found; skipped frame extraction.", file=sys.stderr)
            return 0
        out_dir.mkdir(parents=True, exist_ok=True)
        pattern = str(out_dir / "frame_%04d.jpg")
        subprocess.run(
            [ffmpeg, "-y", "-i", str(video_path), "-vf", f"fps=1/{step_sec}", "-q:v", "2", pattern],
            capture_output=True,
            check=True,
        )
        frames = sorted(out_dir.glob("frame_*.jpg"))
        print(f"Extracted {len(frames)} contact-sheet frames at every {step_sec}s into {out_dir}")
    return 0


def cmd_gate(job_dir: Path) -> int:
    if not job_dir.is_dir():
        print(f"Error: directory not found: {job_dir}", file=sys.stderr)
        return 2

    issues: list[str] = []
    id_file = job_dir / "01_identity_lock.md"
    if not id_file.is_file() or "approved: true" not in id_file.read_text(encoding="utf-8"):
        issues.append("[Step 1 锁人未通过] `01_identity_lock.md` 尚未批准 (`approved: true`)。")

    fv_dir = job_dir / "02_four_views"
    fv_check = fv_dir / "checklist.md"
    if not fv_check.is_file() or "approved: true" not in fv_check.read_text(encoding="utf-8"):
        issues.append("[Step 2 四视图验收未通过] `02_four_views/checklist.md` 尚未批准 (`approved: true`)。")

    for view_name in ("front", "closeup", "side", "back"):
        matches = list(fv_dir.glob(f"{view_name}.*")) if fv_dir.exists() else []
        if not matches:
            issues.append(f"[Step 2 缺失视图] 缺少 `{view_name}.*` 定妆照（四张缺一不进生成）。")

    spec_file = job_dir / "03_video_spec.json"
    if not spec_file.is_file():
        issues.append("[Step 3 未拆解] 缺少 `03_video_spec.json` 实测数据。")
    else:
        spec = json.loads(spec_file.read_text(encoding="utf-8"))
        if spec.get("duration_sec") is None or spec.get("fps") is None:
            issues.append("[Step 3 硬数据未测量] `duration_sec` / `fps` 仍为空，请先运行 `probe`。")

    if issues:
        print(f"GATE BLOCKED ({len(issues)} blocker(s)):")
        for item in issues:
            print(f"  - {item}")
        return 1

    print("GATE PASSED: Step 1 Identity, Step 2 Four Views, and Step 3 Spec are verified.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Muse 1:1 Video Replication Gate CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Scaffold a 1:1 replication workspace")
    p_init.add_argument("--dir", type=Path, required=True)

    p_probe = sub.add_parser("probe", help="Measure video specs & extract contact-sheet frames")
    p_probe.add_argument("--video", type=Path, required=True)
    p_probe.add_argument("--out", type=Path, help="Optional directory to extract 0.5s frames")
    p_probe.add_argument("--step", type=float, default=0.5, help="Interval seconds (default: 0.5)")

    p_gate = sub.add_parser("gate", help="Validate Step 1-3 gates before generation")
    p_gate.add_argument("--dir", type=Path, required=True)

    args = parser.parse_args()
    if args.cmd == "init":
        return cmd_init(args.dir)
    if args.cmd == "probe":
        return cmd_probe(args.video, args.out, args.step)
    if args.cmd == "gate":
        return cmd_gate(args.dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
