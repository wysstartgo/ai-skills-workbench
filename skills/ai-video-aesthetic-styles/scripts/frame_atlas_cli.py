#!/usr/bin/env python3
"""FRAME ATLAS (32 种顶级 AI 视频画风 / 116 组提示词 / 6 色 HEX) 本地检索与组装 CLI。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ATLAS_PATH = Path(__file__).resolve().parent.parent / "references" / "atlas.json"


def load_atlas() -> list[dict[str, Any]]:
    return json.loads(ATLAS_PATH.read_text(encoding="utf-8"))


def cmd_list(args: argparse.Namespace) -> int:
    rows = load_atlas()
    if args.vol:
        rows = [r for r in rows if r.get("vol") == args.vol]
    if args.category:
        rows = [r for r in rows if args.category in r.get("category", "")]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for r in rows:
            keys = "/".join(r.get("keys", []))
            print(f"{r['id']} [Vol.{r['vol']:02d} | {r['category']}] {r['name']} ({r['en']}) -> {keys}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    q = args.query.lower()
    rows = load_atlas()
    hits = [
        r for r in rows
        if q in r.get("name", "").lower()
        or q in r.get("en", "").lower()
        or q in r.get("note", "").lower()
        or q in r.get("style", "").lower()
        or q in r.get("category", "").lower()
        or any(q in k.lower() for k in r.get("keys", []))
    ]
    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        print(f"关键词 '{args.query}' 共命中 {len(hits)} 种画风：")
        for r in hits:
            print(f"  - {r['id']} [{r['category']}] {r['name']} | {' '.join(r['colors'][:4])}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    rows = load_atlas()
    match = [r for r in rows if r["id"] == args.id]
    if not match:
        print(f"未找到画风编号 {args.id}（有效范围 101–113 与 201–219）", file=sys.stderr)
        return 1
    r = match[0]
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"{r['id']}｜{r['name']} ({r['en']}) [Vol.{r['vol']:02d} · {r['category']}]")
        print(f"色板 HEX: {' '.join(r.get('colors', []))}")
        print(f"美术拆解: {r.get('note', '')}")
        print(f"本地参考图: {', '.join(r.get('local_images', []))}")
        print("\n[Style DNA 通用风格词]")
        print(r.get("style", ""))
        for idx, s in enumerate(r.get("scenes", []), 1):
            print(f"\n[场景复现提示词 #{idx}]")
            print(s)
        if r.get("video"):
            print(f"\n[视频动态词]\n{r['video']}")
        if r.get("negative"):
            print(f"\n[负面限制词]\n{r['negative']}")
    return 0


def cmd_compose(args: argparse.Namespace) -> int:
    rows = load_atlas()
    match = [r for r in rows if r["id"] == args.id]
    if not match:
        print(f"未找到画风编号 {args.id}", file=sys.stderr)
        return 1
    r = match[0]
    aspect_line = f"单张{args.aspect}原创动画关键帧，无文字、无水印、无拼图。"
    full_prompt = f"{r['style']}\n\n《{args.title}》：{args.story}\n\n{aspect_line}"
    payload = {
        "style_id": r["id"],
        "style_name": r["name"],
        "palette_hex": r.get("colors", []),
        "keyframe_prompt": full_prompt,
        "negative_prompt": r.get("negative", ""),
        "recommended_i2v_lock": r.get("video", ""),
        "reference_images": r.get("local_images", []),
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"=== 为画风 {r['id']}《{r['name']}》生成的关键帧与视频配方 ===")
        print(f"推荐色板: {' '.join(r.get('colors', []))}")
        print("\n[关键帧生图提示词]")
        print(full_prompt)
        if r.get("negative"):
            print(f"\n[负面提示词]\n{r['negative']}")
        print(f"\n[图生视频动态锁]\n{r.get('video', '')}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Frame Atlas 32 画风与 116 提示词工具")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="列出所有 32 种画风")
    p_list.add_argument("--vol", type=int, choices=[1, 2])
    p_list.add_argument("--category", help="按分类过滤：绘画插画/手工定格/奇幻影像/二维动画/风格化 3D/混合媒介")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", help="关键词检索画风与提示词")
    p_search.add_argument("--query", required=True)
    p_search.add_argument("--json", action="store_true")
    p_search.set_defaults(func=cmd_search)

    p_show = sub.add_parser("show", help="查看单一画风全部详情")
    p_show.add_argument("--id", required=True, help="画风 ID，如 101 或 207")
    p_show.add_argument("--json", action="store_true")
    p_show.set_defaults(func=cmd_show)

    p_comp = sub.add_parser("compose", help="一键套用任意画风 DNA 生成新故事三段式提示词")
    p_comp.add_argument("--id", required=True)
    p_comp.add_argument("--title", default="新场景关键帧")
    p_comp.add_argument("--story", required=True, help="主体、造型、动作、背景与构图描述")
    p_comp.add_argument("--aspect", default="16:9", choices=["16:9", "9:16", "4:3"])
    p_comp.add_argument("--json", action="store_true")
    p_comp.set_defaults(func=cmd_compose)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
