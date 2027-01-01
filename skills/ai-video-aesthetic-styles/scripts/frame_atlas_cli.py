#!/usr/bin/env python3
"""FRAME ATLAS (三弹合一：42 种顶级 AI 视频与国漫画风 / 156 组提示词 / 6 色 HEX) 本地检索与组装 CLI。"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ATLAS_PATH = Path(__file__).resolve().parent.parent / "references" / "atlas.json"


def load_atlas() -> list[dict[str, Any]]:
    return json.loads(ATLAS_PATH.read_text(encoding="utf-8"))


def cmd_stats(args: argparse.Namespace) -> int:
    rows = load_atlas()
    by_vol = Counter(r.get("vol") for r in rows)
    by_cat = Counter(r.get("category") for r in rows)
    total_prompts = sum(
        (1 if r.get("style") else 0)
        + len(r.get("scenes", []))
        + (1 if r.get("video") else 0)
        + (1 if r.get("negative") else 0)
        for r in rows
    )
    total_images = sum(len(r.get("local_images", [])) for r in rows)
    payload = {
        "total_styles": len(rows),
        "total_prompts_incl_i2v_and_neg": total_prompts,
        "total_style_reference_images": total_images,
        "by_volume": {f"Vol.{k:02d}": by_vol[k] for k in sorted(by_vol)},
        "by_category": dict(by_cat.most_common()),
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"=== FRAME ATLAS 三弹合一统计（共 {payload['total_styles']} 种画风 · {payload['total_prompts_incl_i2v_and_neg']} 组提示词 · {payload['total_style_reference_images']} 张画风参考图）===")
        print("按辑数：", " | ".join(f"{k}: {v} 种" for k, v in payload["by_volume"].items()))
        print("按媒介：", " | ".join(f"{k}: {v} 种" for k, v in payload["by_category"].items()))
    return 0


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
            work = f"《{r['work']}》" if r.get("work") else ""
            print(f"{r['id']} [Vol.{r['vol']:02d} | {r['category']}] {work}{r['name']} ({r['en']}) -> {keys}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    q = args.query.lower()
    rows = load_atlas()
    hits = [
        r for r in rows
        if q in r.get("name", "").lower()
        or q in r.get("en", "").lower()
        or q in r.get("work", "").lower()
        or q in r.get("shot", "").lower()
        or q in r.get("suitable", "").lower()
        or q in r.get("note", "").lower()
        or q in r.get("description", "").lower()
        or q in r.get("adapt", "").lower()
        or q in r.get("style", "").lower()
        or q in r.get("category", "").lower()
        or any(q in k.lower() for k in r.get("keys", []))
    ]
    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        print(f"关键词 '{args.query}' 共命中 {len(hits)} 种画风：")
        for r in hits:
            work = f"《{r['work']}》" if r.get("work") else ""
            print(f"  - {r['id']} [Vol.{r['vol']:02d} | {r['category']}] {work}{r['name']} | {' '.join(r.get('colors', [])[:4])}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    rows = load_atlas()
    match = [r for r in rows if r["id"] == args.id]
    if not match:
        print(f"未找到画风编号 {args.id}（有效范围 101–113、201–219 与 301–310）", file=sys.stderr)
        return 1
    r = match[0]
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        work = f"《{r['work']}》" if r.get("work") else ""
        print(f"{r['id']}｜{work}{r['name']} ({r['en']}) [Vol.{r['vol']:02d} · {r['category']}]")
        if r.get("shot"):
            print(f"代表定格: {r['shot']} | 适合题材: {r.get('suitable', '')}")
        print(f"色板 HEX: {' '.join(r.get('colors', []))}")
        print(f"美术拆解: {r.get('note', '')}")
        if r.get("adapt"):
            print(f"重绘思路: {r['adapt']}")
        if r.get("source"):
            print(f"原作参考: {r.get('label', '参考链接')} ({r['source']})")
        print(f"本地参考图: {', '.join(r.get('local_images', []))}")
        print("\n[Style DNA 通用风格词]")
        print(r.get("style", ""))
        for idx, s in enumerate(r.get("scenes", []), 1):
            print(f"\n[场景复现 / 绘画提示词 #{idx}]")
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
        print(f"未找到画风编号 {args.id}（有效范围 101–113、201–219 与 301–310）", file=sys.stderr)
        return 1
    r = match[0]
    aspect_line = f"单张{args.aspect}原创动画关键帧，严格保持该画风的材质、笔触与色板比例，无文字、无水印、无拼图。"
    full_prompt = f"{r['style']}\n\n《{args.title}》：{args.story}\n\n{aspect_line}"
    work = f"《{r['work']}》" if r.get("work") else ""
    payload = {
        "style_id": r["id"],
        "style_name": f"{work}{r['name']}",
        "vol": r.get("vol"),
        "palette_hex": r.get("colors", []),
        "keyframe_prompt": full_prompt,
        "negative_prompt": r.get("negative", ""),
        "recommended_i2v_lock": r.get("video", ""),
        "reference_images": r.get("local_images", []),
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"=== 为画风 {r['id']} {work}《{r['name']}》生成的关键帧与视频配方 ===")
        print(f"推荐色板: {' '.join(r.get('colors', []))}")
        print("\n[关键帧生图提示词]")
        print(full_prompt)
        if r.get("negative"):
            print(f"\n[负面提示词]\n{r['negative']}")
        print(f"\n[图生视频动态锁]\n{r.get('video', '')}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Frame Atlas 三弹合一（42 画风 / 156 提示词）本地工具")
    sub = parser.add_subparsers(dest="command", required=True)

    p_stats = sub.add_parser("stats", help="查看 3 辑 42 画风与提示词统计概览")
    p_stats.add_argument("--json", action="store_true")
    p_stats.set_defaults(func=cmd_stats)

    p_list = sub.add_parser("list", help="列出全部 42 种画风（支持按辑数与媒介过滤）")
    p_list.add_argument("--vol", type=int, choices=[1, 2, 3])
    p_list.add_argument("--category", help="按分类过滤：绘画插画/手工定格/奇幻影像/二维动画/风格化 3D/混合媒介")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", help="按关键词、国漫作品名、材质或色彩检索画风")
    p_search.add_argument("--query", required=True)
    p_search.add_argument("--json", action="store_true")
    p_search.set_defaults(func=cmd_search)

    p_show = sub.add_parser("show", help="查看单一画风全部详情与 4 组提示词")
    p_show.add_argument("--id", required=True, help="画风 ID，如 101、207 或 301")
    p_show.add_argument("--json", action="store_true")
    p_show.set_defaults(func=cmd_show)

    p_comp = sub.add_parser("compose", help="一键套用任意画风 DNA 生成新故事或跨题材混搭提示词")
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
