#!/usr/bin/env python3
"""Offline search, template renderer, and 5-redline auditor for 100 AI Camera Movements."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "references" / "camera_moves_100.json"


def load_data() -> dict:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def cmd_list(args: argparse.Namespace) -> int:
    data = load_data()
    moves = data["moves"]
    if args.cat:
        moves = [m for m in moves if m["category"] == args.cat]
    if args.sub:
        moves = [m for m in moves if m["sub_key"] == args.sub]
    if args.status:
        moves = [m for m in moves if m["status"] == args.status]
    if args.mode:
        moves = [m for m in moves if m["mode"] == args.mode]
    if args.search:
        q = args.search.lower()
        moves = [
            m
            for m in moves
            if q in f"{m['code']} {m['cn_name']} {m['en_name']} {m['performance']} {m['prompt']}".lower()
        ]

    print(f"Matched {len(moves)} / {len(data['moves'])} camera moves:")
    for m in moves[: args.limit]:
        flag = "PASS" if m["status"] == "pass" else "DEV "
        mode = "REF" if m["mode"] == "ref" else "T2V"
        print(f"  {m['code']} [{flag}|{mode}] {m['cn_name']} ({m['en_name']}) — {m['sub_category']}")
    if len(moves) > args.limit:
        print(f"  ... ({len(moves) - args.limit} more; use --limit {len(moves)})")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    data = load_data()
    by_num = {m["num"]: m for m in data["moves"]}
    m = by_num.get(args.id)
    if not m:
        print(f"Unknown move id: {args.id} (expected 1..100)", file=sys.stderr)
        return 1
    print(f"{m['code']} {m['cn_name']} ({m['en_name']})")
    print(f"分类：{m['sub_category']} | 状态：{m['status_label']} | 模式：{m['mode_label']}")
    print(f"实测表现：{m['performance']}")
    if m["deviation_reason"]:
        print(f"偏离原因：{m['deviation_reason']}")
        print(f"修正改法：{m['deviation_fix']}")
    print("\n--- Prompt ---")
    print(m["prompt"])
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    data = load_data()
    by_num = {m["num"]: m for m in data["moves"]}
    m = by_num.get(args.id)
    if not m:
        print(f"Unknown move id: {args.id}", file=sys.stderr)
        return 1

    text = m["prompt"]
    if args.subject:
        text = re.sub(r"\[你的主角[^\]]*\]", args.subject, text)
        text = re.sub(r"<Subject 1>", args.subject, text)
    if args.hero2:
        text = re.sub(r"\[你的角色B[^\]]*\]", args.hero2, text)
    if args.scene:
        text = re.sub(r"\[你的场景[^\]]*\]", args.scene, text)
        text = re.sub(r"<Subject 2>", args.scene, text)

    print(f"# Rendered {m['code']} {m['cn_name']} ({m['en_name']})")
    if m["status"] == "deviated":
        print(f"# ⚠️ 提示：该招式初测部分偏离，建议应用修正：{m['deviation_fix']}\n")
    print(text)
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    prompt = args.file.read_text(encoding="utf-8") if args.file else (args.prompt or "")
    if not prompt.strip():
        print("Error: provide --prompt or --file", file=sys.stderr)
        return 2
    low = prompt.lower()
    warnings: list[str] = []

    if any(k in low for k in ("signboard", "billboard", "shop sign", "neon sign", "招牌", "看板")) and "zero text" not in low:
        warnings.append("[红线 2] 含城市/店招关键词但未锁死无字约束：请改写为无字灯管/反光，并加 `zero text, no signboards, no lettering anywhere`。")
    if any(k in low for k in ("pass-through", "wipe", "occlusion", "pillar", "doorway", "遮挡", "擦镜", "穿门")) and not any(k in low for k in ("0.8", "0.6", "0.5", "zero blackout", "zero dark")):
        warnings.append("[红线 1] 涉及遮挡/穿框但未限定遮挡时长：请补充 `clears completely within 0.8 seconds, zero blackout`。")
    if "360" in low and ("orbit" in low or "环绕" in low) and "unidirectional" not in low:
        warnings.append("[红线 3] 360° 环绕未锁单向不回摆：请加 `strictly unidirectional clockwise 360-degree orbit without reversing`（多人请挂参考图）。")
    if any(k in low for k in ("whip pan", "whip tilt", "甩镜")) and "motion blur" not in low:
        warnings.append("[红线 4] 甩镜未注明单光区单向模糊：请补 `single unidirectional whip with 0.6s continuous motion blur smear, never whipping back`。")
    if any(k in low for k in ("side profile", "side tracking", "侧面", "横跟")) and "90-degree" not in low and "90度" not in low:
        warnings.append("[红线 5] 侧面跟拍建议放宽街/公路并锁死 `strict 90-degree side profile parallel tracking, never drifting behind`。")

    print(f"Redline Audit ({len(prompt)} chars): {len(warnings)} issue(s) found")
    for w in warnings:
        print(f"  - {w}")
    if not warnings:
        print("  PASS: conforms to all 5 camera-movement redlines.")
    return 0 if not warnings else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="100 AI Camera Movements CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="Browse/filter 100 camera moves")
    p_list.add_argument("--cat", choices=["basic", "dynamic", "concept"])
    p_list.add_argument("--sub", choices=["push", "pan", "orbit", "crane", "track", "whip", "zoom", "pov", "drone", "fx"])
    p_list.add_argument("--status", choices=["pass", "deviated"])
    p_list.add_argument("--mode", choices=["t2v", "ref"])
    p_list.add_argument("--search", type=str)
    p_list.add_argument("--limit", type=int, default=25)

    p_show = sub.add_parser("show", help="Show full prompt details by number (1..100)")
    p_show.add_argument("--id", type=int, required=True)

    p_render = sub.add_parser("render", help="Render prompt with custom subject/scene")
    p_render.add_argument("--id", type=int, required=True)
    p_render.add_argument("--subject", type=str)
    p_render.add_argument("--hero2", type=str)
    p_render.add_argument("--scene", type=str)

    p_audit = sub.add_parser("audit", help="Audit a video prompt against the 5 avoidance redlines")
    p_audit.add_argument("--prompt", type=str)
    p_audit.add_argument("--file", type=Path)

    args = parser.parse_args()
    if args.cmd == "list":
        return cmd_list(args)
    if args.cmd == "show":
        return cmd_show(args)
    if args.cmd == "render":
        return cmd_render(args)
    if args.cmd == "audit":
        return cmd_audit(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
