#!/usr/bin/env python3
"""Offline prompt composer & catalog browser for Handraw (yang0/handraw-style + 9 new styles)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CATALOG_PATH = Path(__file__).resolve().parent.parent / "references" / "catalog.json"

PAIRINGS = {
    "FC-034": ("IG-034", "SC-014", "SB-067"),
    "FB-067": ("IG-031", "SC-020", "SB-058"),
    "FB-068": ("IG-026", "SC-019", "SB-044"),
    "FE-069": ("IG-005", "SC-015", "SB-061"),
    "FH-045": ("IP-001", "SC-016", "SB-007"),
    "FH-046": ("IG-035", "SC-021", "SB-049"),
    "FH-047": ("IG-027", "SC-001", "SB-029"),
    "FI-036": ("EC-024", "SC-008", "SB-017"),
    "FI-037": ("EC-021", "SC-017", "SB-023"),
}


def load_catalog() -> dict:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def cmd_list(args: argparse.Namespace) -> int:
    cat = load_catalog()
    styles = cat["styles"]
    if args.new9:
        styles = [s for s in styles if s["number"] in PAIRINGS]
    if args.group:
        grp = args.group.upper()
        styles = [s for s in styles if s["number"].startswith(grp)]
    if args.search:
        q = args.search.lower()
        styles = [
            s
            for s in styles
            if q in f"{s['number']} {s['reference']} {s['generation_name']} {s['traits']}".lower()
        ]

    print(f"Matched {len(styles)} styles (catalog total: {len(cat['styles'])})")
    for s in styles[: args.limit]:
        mark = " ★NEW" if s["number"] in PAIRINGS else ""
        print(f"  {s['number']}{mark} | {s['reference']} | {s['generation_name']}")
    if len(styles) > args.limit:
        print(f"  ... ({len(styles) - args.limit} more; pass --limit {len(styles)} to show all)")
    return 0


def cmd_pairings(args: argparse.Namespace) -> int:
    cat = load_catalog()
    layouts = cat["layouts"]
    target_keys = [args.style.upper()] if args.style else list(PAIRINGS.keys())
    for sk in target_keys:
        if sk not in PAIRINGS:
            print(f"Style {sk} is not in the 9-style pairing table.", file=sys.stderr)
            return 1
        p, sc, sb = PAIRINGS[sk]
        print(f"[{sk}]")
        for label, lid in [("Poster", p), ("Social Card", sc), ("Storyboard", sb)]:
            title = layouts.get(lid, {}).get("title", lid)
            print(f"  - {label:11s}: {lid} ({title})")
    return 0


def cmd_compose(args: argparse.Namespace) -> int:
    cat = load_catalog()
    by_num = {s["number"]: s for s in cat["styles"]}
    sk = args.style.upper()
    if sk not in by_num:
        print(f"Unknown style code: {sk}", file=sys.stderr)
        return 1
    st = by_num[sk]

    tone_desc = ""
    if args.color:
        ck = args.color.upper()
        tones_by_id = {t["id"]: t for t in cat["tones"]}
        if ck not in tones_by_id:
            print(f"Unknown color code: {ck} (expected C-01..C-36)", file=sys.stderr)
            return 1
        t = tones_by_id[ck]
        tone_desc = f"主题色（Theme Color）：{t['id']} {t['name_cn']}（{t['name_en']}）"

    layout_desc = ""
    if args.layout:
        lk = args.layout.upper()
        lay = cat["layouts"].get(lk)
        if lay:
            layout_desc = f"\n排版图型（Layout）：{lk} · {lay['title']}\n版式指导：{lay['prompt_snippet'][:420]}"
        else:
            layout_desc = f"\n排版图型（Layout）：{lk}"

    mode_clause = (
        "【图文一体模式】：让主题关键文案以原生排版字体参与画面构图，视觉隐喻与文字平衡共生。"
        if args.mode == "text"
        else "【纯图模式】：纯粹用视觉主体、材质与光影叙事，画面中不添加多余解释性文字。"
    )

    print("=== 中文生图提示词 ===")
    print(f"主题：{args.topic}")
    print(f"画风编号：{st['number']}（{st['generation_name']} · {st['reference']}）")
    print(f"分组：{st['group']}")
    print(f"视觉特征：{st['traits']}")
    if tone_desc:
        print(tone_desc)
    if layout_desc:
        print(layout_desc)
    print(mode_clause)
    print()
    print("=== English Prompt ===")
    en_color = f" Color palette anchored on {args.color.upper()}." if args.color else ""
    en_layout = f" Composition layout specification: {args.layout.upper()}." if args.layout else ""
    en_mode = (
        " Integrate clean editorial typography harmoniously into the composition."
        if args.mode == "text"
        else " Pure visual storytelling without overlaid explanatory text."
    )
    print(
        f"Subject: {args.topic}. Style: {st['generation_name']} ({st['number']}, {st['reference']}).{en_color}{en_layout}{en_mode}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Handraw Open Style Library CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="Browse Handraw styles")
    p_list.add_argument("--new9", action="store_true", help="Show only the 9 newly released open-source styles")
    p_list.add_argument("--group", type=str, help="Filter by group prefix (FA, FB, FC, FE, FH, FI...)")
    p_list.add_argument("--search", type=str, help="Search keywords in names/traits")
    p_list.add_argument("--limit", type=int, default=20, help="Max rows to display")

    p_pair = sub.add_parser("pairings", help="Show the 27 poster/card/storyboard test pairings")
    p_pair.add_argument("--style", type=str, help="Specific style code from the new 9")

    p_comp = sub.add_parser("compose", help="Compose a bilingual image generation prompt")
    p_comp.add_argument("--style", required=True, type=str, help="Style number e.g. FC-034, FI-036")
    p_comp.add_argument("--layout", type=str, help="Optional layout ID e.g. SC-014, SB-017")
    p_comp.add_argument("--color", type=str, help="Optional theme color e.g. C-01")
    p_comp.add_argument("--mode", choices=["pure", "text"], default="pure", help="Pure visual vs graphic-text")
    p_comp.add_argument("--topic", required=True, type=str, help="Target visual subject or scene")

    args = parser.parse_args()
    if args.cmd == "list":
        return cmd_list(args)
    if args.cmd == "pairings":
        return cmd_pairings(args)
    if args.cmd == "compose":
        return cmd_compose(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
