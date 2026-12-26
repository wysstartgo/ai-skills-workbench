#!/usr/bin/env python3
"""
Executive Articulation 90s CLI (pure Python stdlib).

Implements Michael Hewitt's 5-step framework:
  Dump -> Cut -> Translate -> Picture -> Frame (+ Deliberate Silence)

Subcommands:
- audit: Measure speaking duration (90s gate), 1-breath sentence check, jargon density, story vs stats ratio
- de-jargon: Detect ZH/EN corporate buzzwords and propose dinner-table plain-language rewrites
- pitch-90s: Structure a 10-line / 90-second compressed pitch skeleton
- frame: Wrap an answer in Headline -> Vivid Story -> 1-Line Button -> Deliberate Silence
- reframe-silence: Output silence cognitive reframes for high-stakes conversations
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

JARGON_MAP = {
    # Chinese corporate buzzwords
    "协同": "一起配合 / 多聊几句",
    "对齐": "把话说清楚 / 确认一致",
    "赋能": "帮他们省事 / 给工具",
    "抓手": "具体办法 / 下手点",
    "闭环": "从头做到尾 / 能收尾",
    "颗粒度": "具体细节 / 拆多细",
    "速率": "速度 / 快慢",
    "心智": "记住我们 / 第一印象",
    "拉通": "串起来 / 一起聊",
    "沉淀": "留下来 / 写清楚",
    "底层逻辑": "真正原因 / 根本道理",
    "差异化": "跟别人不一样的地方",
    "组合拳": "几招一起用",
    "全链路": "从头到尾每一步",
    "痛点": "最头疼的麻烦",
    # English corporate buzzwords
    "leverage": "use",
    "cross-functional": "between teams",
    "alignment": "agreement / talking",
    "optimize": "improve / speed up",
    "velocity": "speed",
    "synergy": "working well together",
    "paradigm": "way of working",
    "ecosystem": "system / group",
    "holistic": "complete",
    "bandwidth": "time",
    "deliverables": "work to finish",
    "actionable": "ready to do",
    "utilize": "use",
    "erudite": "bookish / fancy",
    "vernacular": "everyday words",
    "irrespective": "regardless",
    "scalable": "can grow fast",
}

STORY_CUES = ("比如", "上周", "昨天", "那天", "有一次", "举个例子", "故事", "就像", "客户", "for example", "last week", "yesterday", "imagine", "picture", "story", "like a")


def _estimate_seconds(text: str) -> tuple[float, int, int]:
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    en_words = len(re.findall(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*", text))
    # Typical crisp executive speaking pace: ~220 ZH chars/min (~3.67/s), ~145 EN words/min (~2.42/s)
    secs = round(zh_chars / 3.67 + en_words / 2.42, 1)
    return secs, zh_chars, en_words


def _scan_jargon(text: str) -> list[dict[str, str]]:
    lower = text.lower()
    hits = []
    for term, plain in JARGON_MAP.items():
        if re.search(r"[a-z]", term):
            if re.search(rf"\b{re.escape(term)}\b", lower):
                hits.append({"jargon": term, "dinner_table_alternative": plain})
        elif term in text:
            hits.append({"jargon": term, "dinner_table_alternative": plain})
    return hits


def cmd_audit(args: argparse.Namespace) -> dict[str, Any]:
    text = args.text.strip()
    secs, zh_chars, en_words = _estimate_seconds(text)
    jargon_hits = _scan_jargon(text)

    sentences = [s.strip() for s in re.split(r"[。！？.!?;\n]+", text) if s.strip()]
    long_sentences = []
    for s in sentences:
        s_sec, s_zh, s_en = _estimate_seconds(s)
        if s_zh > 35 or s_en > 20:
            long_sentences.append({"sentence": s, "zh_chars": s_zh, "en_words": s_en, "est_sec": s_sec})

    numbers_found = re.findall(r"\d+(?:\.\d+)?%?", text)
    story_cue_hits = [c for c in STORY_CUES if c in text.lower()]

    warnings = []
    if secs > 90:
        warnings.append(f"Step 02 Cut: 预计朗读 {secs}s，超过 90 秒路演上限，需砍至 <= 10 句核心短句。")
    if long_sentences:
        warnings.append(f"Step 02 Cut: 有 {len(long_sentences)} 句超出一口气长度（中文>35字或英文>20词），请追问「重点是什么？再简单一点」。")
    if jargon_hits:
        warnings.append(f"Step 03 Translate: 检测到 {len(jargon_hits)} 处会议室黑话，易触发 Oppenheimer 智商减分效应。")
    if len(numbers_found) > 0 and not story_cue_hits:
        warnings.append("Step 04 Picture: 出现统计数字但缺少画面/故事线索（63% 记故事 vs 5% 记数据），请绑定 1 个固定王牌案例。")

    return {
        "estimated_speaking_seconds": secs,
        "within_90s_target": secs <= 90.0,
        "zh_chars": zh_chars,
        "en_words": en_words,
        "sentence_count": len(sentences),
        "over_one_breath_sentences": long_sentences,
        "jargon_hits_count": len(jargon_hits),
        "jargon_hits": jargon_hits,
        "statistics_count": len(numbers_found),
        "story_cues_detected": story_cue_hits,
        "warnings": warnings,
        "next_step": "套用 Step 05：开头抛标题 (Headline) -> 1 个画面故事 -> 结尾扣钉子 (Button) -> 立刻闭嘴。",
    }


def cmd_de_jargon(args: argparse.Namespace) -> dict[str, Any]:
    hits = _scan_jargon(args.text)
    return {
        "input": args.text,
        "jargon_count": len(hits),
        "replacements": hits,
        "prompt_rule": "先把意思用「喝了两杯酒跟铁哥们吐槽 / 原始人语言」说透，再稍微穿件体面衣服带进会议室。",
    }


def cmd_pitch_90s(args: argparse.Namespace) -> dict[str, Any]:
    lines = [{"line": 1, "role": "核心信念 / Headline", "draft": args.belief, "target_sec": 8}]
    for idx, pt in enumerate(args.points[:8], start=2):
        lines.append({"line": idx, "role": f"支撑点 #{idx - 1}（配 1 个固定画面案例）", "draft": pt, "target_sec": 9})
    lines.append({"line": len(lines) + 1, "role": "结尾钉子 / Button + 立刻闭嘴", "draft": args.button or args.belief, "target_sec": 8})
    return {
        "target_budget": "10 句以内 / 总时长 <= 90 秒",
        "picasso_rule": "每句过「重点是什么 -> 再简单一点」，砍到只剩公牛轮廓。",
        "pitch_skeleton": lines,
    }


def cmd_frame(args: argparse.Namespace) -> dict[str, Any]:
    delivery = f"【开头抛标题 / Headline】{args.headline}\n【画面与案例 / Picture】{args.story}\n【结尾扣钉子 / Button】{args.button}\n【刻意沉默 / Stop】……（停顿 3–5 秒，把麦克风和思考空间交给对方）"
    secs, _, _ = _estimate_seconds(f"{args.headline} {args.story} {args.button}")
    return {
        "estimated_seconds": secs,
        "headline": args.headline,
        "picture_story": args.story,
        "button": args.button,
        "delivery_script": delivery,
    }


def cmd_reframe_silence(_: argparse.Namespace) -> dict[str, Any]:
    return {
        "old_anxious_thought": "完蛋，他们肯定觉得我词穷了、肚子里没货了。(They might think I've run out of value to give.)",
        "new_power_reframes": [
            "我正在认真组织一个深思熟虑的回应，这是对我的观点和你的时间最大的尊重。(I'm being respectful to my ideas and your time by composing a well-considered response.)",
            "这段留白，刚好留给对方消化刚才聊的内容，理清下一个想法。(This pause allows them to digest what we've just discussed, and compose their next thought.)",
        ],
        "golden_rule": "很多时候，你本来按捺不住想插嘴填满的那几秒沉默，恰恰会在沉默对岸引出整场对话里最值钱的一句话。",
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Executive Articulation 90s CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s_aud = sub.add_parser("audit", help="Audit speech/pitch draft against the 5-step rules")
    s_aud.add_argument("--text", required=True)
    s_aud.add_argument("--json", action="store_true")

    s_dj = sub.add_parser("de-jargon", help="Detect corporate buzzwords and suggest plain words")
    s_dj.add_argument("--text", required=True)
    s_dj.add_argument("--json", action="store_true")

    s_p90 = sub.add_parser("pitch-90s", help="Build a 10-line / 90s compressed pitch skeleton")
    s_p90.add_argument("--belief", required=True)
    s_p90.add_argument("--points", nargs="+", required=True)
    s_p90.add_argument("--button", default="")
    s_p90.add_argument("--json", action="store_true")

    s_fr = sub.add_parser("frame", help="Wrap message in Headline -> Story -> Button -> Silence")
    s_fr.add_argument("--headline", required=True)
    s_fr.add_argument("--story", required=True)
    s_fr.add_argument("--button", required=True)
    s_fr.add_argument("--json", action="store_true")

    s_rs = sub.add_parser("reframe-silence", help="Print cognitive reframes for holding silence")
    s_rs.add_argument("--json", action="store_true")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    res = {
        "audit": cmd_audit,
        "de-jargon": cmd_de_jargon,
        "pitch-90s": cmd_pitch_90s,
        "frame": cmd_frame,
        "reframe-silence": cmd_reframe_silence,
    }[args.command](args)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
