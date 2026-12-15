#!/usr/bin/env python3
"""UI 精准布局术语检索与零歧义前端 Prompt 组装 CLI（零第三方依赖）。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).resolve().parent.parent / "references" / "catalog.json"

PAGE_PRESETS = {
    "landing": {"title": "产品落地页", "terms": [2, 7, 1, 3, 6, 11]},
    "pricing": {"title": "SaaS 定价页", "terms": [2, 6, 11]},
    "portal": {"title": "内容门户/论坛", "terms": [2, 9, 8, 4]},
    "article": {"title": "长文阅读与移动端详情", "terms": [2, 10, 5]},
    "dashboard": {"title": "数据运营后台", "terms": [12, 4, 1]},
}


def load_catalog() -> list[dict[str, Any]]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def cmd_list(args: argparse.Namespace) -> int:
    rows = load_catalog()
    if args.batch:
        rows = [r for r in rows if r["batch"] == args.batch]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for r in rows:
            print(f"{r['num']:02d}. {r['en']:<18} | {r['zh']:<6} | 常用在: {'/'.join(r['use_cases'])}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    q = args.query.lower()
    rows = [
        r for r in load_catalog()
        if q in r["en"].lower()
        or q in r["zh"].lower()
        or q in r["analogy"].lower()
        or any(q in u.lower() for u in r["use_cases"])
    ]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(f"匹配 '{args.query}' ({len(rows)} 项):")
        for r in rows:
            print(f"  - {r['num']:02d}. {r['en']}（{r['zh']}）: {r['analogy']}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    rows = load_catalog()
    match = [r for r in rows if r["num"] == args.num]
    if not match:
        print(f"未找到编号 {args.num}（有效范围 1–12）", file=sys.stderr)
        return 1
    r = match[0]
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"#{r['num']:02d} {r['en']}（{r['zh']}）")
        print(f"比喻: {r['analogy']}")
        print(f"常用在: {'、'.join(r['use_cases'])}")
        print(f"CSS 骨架: {r['css_pattern']}")
        print(f"提示词: {r['prompt_phrase']}")
    return 0


def cmd_compose(args: argparse.Namespace) -> int:
    by_num = {r["num"]: r for r in load_catalog()}
    if args.page:
        preset = PAGE_PRESETS[args.page]
        nums = preset["terms"]
        label = preset["title"]
    elif args.terms:
        nums = [int(x.strip()) for x in args.terms.split(",") if x.strip()]
        label = "自定义页面组合"
    else:
        print("请指定 --page 或 --terms", file=sys.stderr)
        return 1

    chosen = [by_num[n] for n in nums if n in by_num]
    lines = [
        f"请构建一个「{label}」，严格按以下精确 UI 术语与工程布局生成页面（禁止自行乱改结构）：",
        "",
    ]
    for idx, c in enumerate(chosen, 1):
        lines.append(f"{idx}. 【{c['en']}｜{c['zh']}】{c['prompt_phrase']}（参考实现：`{c['css_pattern']}`）。")
    lines.append("")
    lines.append("请同时确保桌面端与移动端响应式自适应折行，不出现水平溢出或遮挡。")

    payload = {
        "target": label,
        "terms_used": [f"{c['en']} ({c['zh']})" for c in chosen],
        "prompt": "\n".join(lines),
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(payload["prompt"])
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="UI 精准布局术语检索与 Prompt 组装 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="列出全部 12 组标准布局术语")
    p_list.add_argument("--batch", choices=["components", "page_layouts"])
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_s = sub.add_parser("search", help="按场景或关键字检索术语")
    p_s.add_argument("--query", required=True)
    p_s.add_argument("--json", action="store_true")
    p_s.set_defaults(func=cmd_search)

    p_sh = sub.add_parser("show", help="查看单一术语完整信息与 CSS 骨架")
    p_sh.add_argument("--num", type=int, required=True)
    p_sh.add_argument("--json", action="store_true")
    p_sh.set_defaults(func=cmd_show)

    p_cp = sub.add_parser("compose-prompt", help="按页面类型或术语编号组合导出零歧义 Prompt")
    p_cp.add_argument("--page", choices=list(PAGE_PRESETS.keys()))
    p_cp.add_argument("--terms", help="逗号分隔编号，例如 2,7,1,6,11")
    p_cp.add_argument("--json", action="store_true")
    p_cp.set_defaults(func=cmd_compose)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
