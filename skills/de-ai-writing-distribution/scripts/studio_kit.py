#!/usr/bin/env python3
"""De-AI Writing Studio CLI: scaffold workspace, scan drafts for AI slop, and count X weighted length."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BANNED_CONNECTORS = [
    "值得注意的是",
    "不仅如此",
    "综上所述",
    "总而言之",
    "毋庸置疑",
    "显而易见",
    "归根结底",
    "是一把双刃剑",
    "在这个快速发展的时代",
    "当今竞争激烈的社会",
    "随着科技的飞速",
    "毫不夸张地说",
    "机遇与挑战并存",
]

BANNED_BUZZWORDS = [
    "赋能",
    "抓手",
    "闭环",
    "生态",
    "重塑格局",
    "深度剖析",
    "全方位解读",
    "多维度",
    "底层逻辑",
    "降维打击",
]

BANNED_FENCE_SITTERS = [
    "有利有弊",
    "各有优劣",
    "理性选择",
    "结合自身实际情况",
    "让我们一起拥抱变化",
    "奔赴更美好的明天",
    "未来可期",
]

HOLLOW_ADJECTIVES = [
    "非常有效",
    "极大提升",
    "很多痛点",
    "极其震撼",
    "效果立竿见影",
    "令人惊叹",
    "非常强大",
    "惊艳全场",
]

VOICE_TEMPLATE = """# VOICE.md — 个人写作声纹基因（保持 ≤ 120 行）

## 1. 句式与呼吸感
- 平均句长：12–26 字；长句后接短句结论或直接换行。
- 段落控制：单段 ≤ 3 句，狠话单独成行。

## 2. 开篇与转折习惯
- 前 3 句直接抛踩坑现场 / 反常识判断，不做“随着时代发展”式铺垫。

## 3. 词汇偏好与比喻
- 偏爱具象动词、口语表达与实体比喻（禁止空泛抽象术语）。

## 4. 态度与情绪温度
- 一线实操同行视角，该站队时给出清晰边界条件。

## 5. 语言红线（联动 BANNED_WORDS.md）
1. 禁止出现「综上所述、值得注意的是、不仅如此、是一把双刃剑」；
2. 禁止连续工整三段式排比；
3. 禁止使用无具体数字支撑的“极大提升 / 非常强大”。
"""

BANNED_TEMPLATE = """# BANNED_WORDS.md — AI 塑料味处决黑名单

## 死刑连接词与公文腔
- 值得注意的是、不仅如此、综上所述、总而言之、毋庸置疑、归根结底、是一把双刃剑、在这个快速发展的时代

## 死刑黑话与空洞形容词
- 赋能、抓手、闭环、生态、重塑格局、深度剖析、全方位解读
- 非常强大、极其震撼、效果立竿见影、令人惊叹、极大提升、很多痛点

## 死刑句式
- 对称三段式排比（“不仅……更……还……”）→ 打碎为长句配极短句
- 骑墙总结（“各有优劣，理性选择”）→ 必须站队并给出适用边界
- 鸡汤结尾（“拥抱变化，奔赴更美好的明天”）→ 冷峻洞察戛然而止
"""

RAW_NOTES_TEMPLATE = """# raw_notes.md — 本期 5 分钟语音原始弹药

## 1. 我的核心偏见 / 反常识立场
- 

## 2. 一手经历、踩坑现场或实测数字
- 

## 3. 我想留给读者的一句狠话
- 
"""


def cmd_init(target_dir: Path) -> int:
    subdirs = [
        "samples",
        "01_topics",
        "02_raw_notes",
        "03_drafts",
        "04_distribution",
    ]
    target_dir.mkdir(parents=True, exist_ok=True)
    for sub in subdirs:
        (target_dir / sub).mkdir(exist_ok=True)

    created = []
    files = {
        target_dir / "VOICE.md": VOICE_TEMPLATE,
        target_dir / "BANNED_WORDS.md": BANNED_TEMPLATE,
        target_dir / "02_raw_notes" / "raw_notes.md": RAW_NOTES_TEMPLATE,
    }
    for path, content in files.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")
            created.append(str(path))

    print(f"Initialized content-studio at: {target_dir}")
    print(f"Created templates ({len(created)}):")
    for item in created:
        print(f"  - {item}")
    return 0


def count_x_weighted(text: str, replace_urls: bool = True) -> tuple[int, int]:
    """Return (weighted_chars, raw_chars). Standard X weights: CJK/wide=2, ASCII=1, URL=23."""
    working = text.strip()
    url_bonus = 0
    if replace_urls:
        urls = re.findall(r"https?://\S+", working)
        url_bonus = len(urls) * 23
        working = re.sub(r"https?://\S+", "", working)

    weighted = url_bonus
    for ch in working:
        code = ord(ch)
        if code <= 0x7F:
            weighted += 1
        else:
            weighted += 2
    return weighted, len(text.strip())


def cmd_x_len(text: str | None, file_path: Path | None, limit: int) -> int:
    if file_path is not None:
        text = file_path.read_text(encoding="utf-8")
    if text is None:
        print("Error: provide --text or --file", file=sys.stderr)
        return 2
    weighted, raw = count_x_weighted(text)
    status = "PASS" if weighted <= limit else f"OVER (+{weighted - limit})"
    print(f"X Weighted Length: {weighted} / {limit} [{status}] (raw chars: {raw})")
    return 0 if weighted <= limit else 1


def cmd_scan_slop(file_path: Path) -> int:
    if not file_path.is_file():
        print(f"Error: file not found: {file_path}", file=sys.stderr)
        return 2
    text = file_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    findings: list[tuple[str, str, int, str]] = []
    buckets = [
        ("公文/翻译连接词", BANNED_CONNECTORS),
        ("虚浮大词/黑话", BANNED_BUZZWORDS),
        ("骑墙/鸡汤套话", BANNED_FENCE_SITTERS),
        ("空洞形容词", HOLLOW_ADJECTIVES),
    ]
    for idx, line in enumerate(lines, start=1):
        for category, words in buckets:
            for w in words:
                if w in line:
                    findings.append((category, w, idx, line.strip()[:90]))

    parallel_hits: list[tuple[int, str]] = []
    for idx, line in enumerate(lines, start=1):
        if re.search(r"(不仅.{1,25}更.{1,25}还)|(既要.{1,20}又要)|(提升了.{1,16}降低了.{1,16})", line):
            parallel_hits.append((idx, line.strip()[:90]))

    total_hits = len(findings) + len(parallel_hits)
    print(f"De-AI Slop Audit: {file_path.name} ({len(text)} chars, {len(lines)} lines)")
    print(f"Findings: {len(findings)} blacklist hits, {len(parallel_hits)} symmetry/parallelism hits")
    for cat, word, ln, snippet in findings:
        print(f"  [L{ln}] {cat} | 命中「{word}」 -> {snippet}")
    for ln, snippet in parallel_hits:
        print(f"  [L{ln}] 对称排比强迫症 -> {snippet}")

    verdict = "CLEAN (0 slop markers detected)" if total_hits == 0 else "NEEDS_SURGERY (send to isolated Toxic Editor process)"
    print(f"Verdict: {verdict}")
    return 0 if total_hits == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="De-AI Writing & Distribution Studio CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Scaffold a content-studio workspace")
    p_init.add_argument("--dir", type=Path, required=True, help="Target studio directory")

    p_scan = sub.add_parser("scan-slop", help="Scan a markdown/text draft for AI slop markers")
    p_scan.add_argument("--file", type=Path, required=True, help="Draft file path")

    p_xlen = sub.add_parser("x-len", help="Check X weighted character limit (default 256)")
    p_xlen.add_argument("--text", type=str, help="Inline text to measure")
    p_xlen.add_argument("--file", type=Path, help="Text file to measure")
    p_xlen.add_argument("--limit", type=int, default=256, help="Max X weighted chars (default: 256)")

    args = parser.parse_args()
    if args.cmd == "init":
        return cmd_init(args.dir)
    if args.cmd == "scan-slop":
        return cmd_scan_slop(args.file)
    if args.cmd == "x-len":
        return cmd_x_len(args.text, args.file, args.limit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
