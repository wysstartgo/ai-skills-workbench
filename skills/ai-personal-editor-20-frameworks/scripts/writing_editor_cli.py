#!/usr/bin/env python3
"""AI Personal Writing Editor (20 Frameworks) CLI — pure Python 3 stdlib.

Subcommands:
1. route         : Pick optimal primary + polish frameworks for a channel & goal.
2. audit-draft   : Diagnose clutter, long sentences, passive voice, jargon & weak asks.
3. score-4u      : Score headlines / subject lines on AWAI's 4 U's (Useful/Urgent/Unique/Ultra-specific).
4. subject-tag   : Build military-precision keyword email subjects (ACTION/SIGN/INFO + deadline).
5. style-profile : Maintain a persistent local JSONL log of recurring writing weaknesses & voice rules.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

FRAMEWORK_CATALOG: dict[str, dict[str, Any]] = {
    "01": {"name": "皮克斯的故事规则 (Pixar's Story Rules)", "best": "故事和长帖", "channel": "X", "core": "故事脊柱（从前/每一天/有一天/因为这样/直到最后），先定结局再简并支线"},
    "02": {"name": "奥格威谈写作的备忘录 (Ogilvy's 10 Hints)", "best": "备忘录和邮件", "channel": "Email", "core": "自然口语短句、禁用行话、隔夜朗读修改、写清唯一行动要求、不超过两页"},
    "03": {"name": "Stripe 的写作文化 (Stripe Writing Culture)", "best": "文档与更新", "channel": "Slack", "core": "旁枝细节进脚注、段落3-4句（首段2-3句）、善用小标题与列表、频繁互改"},
    "04": {"name": "为忙碌的读者写作 (Writing for Busy Readers)", "best": "邮件与通知", "channel": "Email", "core": "少即是多、易读易扫、格式克制、说清与读者何干、把回复阻力降到最低"},
    "05": {"name": "奥威尔的六条规则 (Orwell's 6 Rules)", "best": "编辑任何草稿", "channel": "X", "core": "去陈词滥调、选短词、能删必删、主动语态、用日常词、别扭时先破规则"},
    "06": {"name": "金字塔原理 (Minto Pyramid Principle)", "best": "报告与帖子", "channel": "LinkedIn", "core": "首行先给答案、2-4组支撑理由、事实沉在理由下、逐层检验因果支撑"},
    "07": {"name": "美军的 BLUF 法则 (US Army BLUF)", "best": "更新与请求", "channel": "Email", "core": "结论先行、后补必要背景、主动语态、均句约15词、说清谁必须做什么"},
    "08": {"name": "保罗·格雷厄姆：像说话一样写 (Write Like You Talk)", "best": "帖子和文章", "channel": "X", "core": "非正式语言是思想的运动服；逐句问“我会对朋友这么说吗”，发布前大声朗读"},
    "09": {"name": "亚马逊的六页备忘录 (Amazon 6-Page Memo)", "best": "提案和决策", "channel": "Slack/Doc", "core": "完整句叙事替代PPT要点、讲清背景/选项/建议/风险、静默阅读、反复重写"},
    "10": {"name": "海明威的堪萨斯城《星报》规则 (Hemingway Star Rules)", "best": "帖子和邮件", "channel": "X", "core": "短句、短第一段、有力具体动词、积极肯定表达、避开陈旧俚语"},
    "11": {"name": "AIDA 经典营销公式 (AIDA)", "best": "销售帖子和邮件", "channel": "LinkedIn", "core": "注意（停滑动）→ 兴趣（细节事实）→ 欲望（买家收益）→ 唯一明确行动"},
    "12": {"name": "舒格曼的滑滑梯法则 (Sugarman's Slippery Slide)", "best": "钩子和串文", "channel": "X", "core": "第一句短且唯一任务是拉你读第二句；每行留悬念；删掉一切减速开场白"},
    "13": {"name": "先说你的诉求 (Keyword Subjects / Sehgal)", "best": "工作邮件", "channel": "Email", "core": "主题用 ACTION/SIGN/INFO 标签 + 5-7词 + 诉求与截止时间；正文首句复述诉求"},
    "14": {"name": "Basecamp 的写作规则 (37signals Guide)", "best": "团队消息", "channel": "Slack", "core": "重大决定写成完整想法而非碎聊天、关键信息放标题前部、重复即未写清、拿不准先睡一觉"},
    "15": {"name": "PAS 痛点说服公式 (Problem-Agitate-Solve)", "best": "短帖子和邮件", "channel": "Email", "core": "用读者原话指痛点 → 真实呈现代价 → 给方案 → 明确下一步"},
    "16": {"name": "津瑟的去冗余法则 (Zinsser's Cut Clutter)", "best": "改写初稿", "channel": "LinkedIn", "core": "先写再狠删、一词替长短语、删同义重复、审视每个词是否真的起作用"},
    "17": {"name": "SCQA 情境冲突引言法 (Minto SCQA)", "best": "引言与推介", "channel": "LinkedIn", "core": "认同情境 → 制造张力的冲突 → 顺理成章的问题 → 给出答案"},
    "18": {"name": "标题的 4 个 U (AWAI 4 U's)", "best": "标题与主题", "channel": "Headline", "core": "发布前四项校验：有用(Useful)、紧迫(Urgent)、独特(Unique)、极具体(Ultra-specific)"},
    "19": {"name": "谷歌的技术写作课程 (Google Technical Writing)", "best": "说明与文档", "channel": "Slack/Doc", "core": "同一事物同一术语、主动语态、短句单意、要点前置与编号步骤"},
    "20": {"name": "PASTOR 长销售文案公式 (Ray Edwards PASTOR)", "best": "销售页与帖子", "channel": "LinkedIn", "core": "问题 → 放大 → 故事与方案 → 转变 → 报价 → 明确回应"},
}

CLUTTER_PATTERNS = [
    "我认为真的有必要指出的是",
    "说到底",
    "基本上",
    "在当前这个时间点",
    "为了优化",
    "我想分享",
    "希望你一切都好",
    "我想跟进一下",
    "有空时告诉我",
    "方便时抽空",
    "是这样的",
    "在这篇帖子里",
    "in order to",
    "at this point in time",
    "just checking in",
    "just wanted to follow up",
    "hope this email finds you well",
    "let me know your thoughts",
    "in this post i want to share",
]

JARGON_PATTERNS = [
    "赋能",
    "抓手",
    "闭环",
    "对齐颗粒度",
    "组合拳",
    "全面审查",
    "底层逻辑",
    "synergy",
    "reconceptualize",
    "leverage",
    "utilize",
    "paradigm shift",
    "actionable insights",
]

PASSIVE_PATTERNS = [
    r"被[^\s，。；！？]{1,8}(了|过|着|进行|完成|通过)",
    r"由[^\s，。；！？]{1,8}负责",
    r"\b(was|were|is|are|been|be)\s+\w+ed\b",
]


def _emit(payload: dict[str, Any], as_json: bool, lines: list[str]) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines))


def cmd_route(args: argparse.Namespace) -> int:
    channel = args.channel
    goal = args.goal

    primary_map = {
        ("x", "story"): ["01", "12"],
        ("x", "persuade"): ["15", "12"],
        ("x", "headline"): ["18", "12"],
        ("x", "polish"): ["05", "08", "10"],
        ("thread", "story"): ["12", "01"],
        ("thread", "persuade"): ["12", "15", "11"],
        ("linkedin", "decision"): ["06", "17"],
        ("linkedin", "persuade"): ["11", "20", "17"],
        ("linkedin", "story"): ["17", "01"],
        ("email", "request"): ["13", "07", "04"],
        ("email", "update"): ["07", "04", "02"],
        ("email", "persuade"): ["18", "15", "04"],
        ("email", "headline"): ["18", "13"],
        ("slack", "update"): ["03", "07"],
        ("slack", "decision"): ["14", "09", "06"],
        ("slack", "instruction"): ["19", "03"],
        ("doc", "decision"): ["09", "06", "17"],
        ("doc", "instruction"): ["19", "03"],
        ("sales-page", "persuade"): ["20", "11", "18"],
    }

    goal_fallback = {
        "story": ["01", "12"],
        "persuade": ["15", "11", "20"],
        "decision": ["06", "17", "09"],
        "update": ["07", "03", "04"],
        "request": ["13", "07", "02"],
        "headline": ["18", "12"],
        "polish": ["05", "16", "08", "10"],
        "instruction": ["19", "03", "07"],
    }

    primary_ids = primary_map.get((channel, goal)) or goal_fallback[goal]
    polish_ids = ["16", "05"] if goal != "polish" else ["16", "10"]
    polish_ids = [pid for pid in polish_ids if pid not in primary_ids]

    primary = [{"id": i, **FRAMEWORK_CATALOG[i]} for i in primary_ids]
    polish = [{"id": i, **FRAMEWORK_CATALOG[i]} for i in polish_ids]

    payload = {
        "command": "route",
        "channel": channel,
        "goal": goal,
        "primary_frameworks": primary,
        "polish_frameworks": polish,
        "execution_order": [
            "1. 用结构主框架搭骨架（结论/钩子/痛点先行）",
            "2. 用抛光框架删冗余、换强动词、改主动语态",
            "3. 大声朗读核对自然度，并核查无编造事实与清晰唯一 CTA",
        ],
    }

    lines = [
        f"## 写作框架智能路由（渠道：`{channel}` · 目标：`{goal}`）",
        "",
        "### 一、结构主框架（搭骨架）",
    ]
    for fw in primary:
        lines.append(f"- **`#{fw['id']}` {fw['name']}** — {fw['core']}")
    lines.extend(["", "### 二、语言抛光框架（去冗余与去 AI 味）"])
    for fw in polish:
        lines.append(f"- **`#{fw['id']}` {fw['name']}** — {fw['core']}")
    lines.extend(["", "### 三、推荐执行顺序"])
    for step in payload["execution_order"]:
        lines.append(f"- {step}")

    _emit(payload, args.json, lines)
    return 0


def cmd_audit_draft(args: argparse.Namespace) -> int:
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8").strip()
    elif args.text:
        text = args.text.strip()
    else:
        print("error: provide --text or --file", file=sys.stderr)
        return 2

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    sentences = [s.strip() for s in re.split(r"[。！？!?\.]+(?:\s|$)", text) if s.strip()]
    lower = text.lower()

    found_clutter = [p for p in CLUTTER_PATTERNS if p in lower]
    found_jargon = [j for j in JARGON_PATTERNS if j in lower]
    passive_hits: list[str] = []
    for pat in PASSIVE_PATTERNS:
        passive_hits.extend(m.group(0) for m in re.finditer(pat, text, flags=re.IGNORECASE))

    long_sentences = []
    for s in sentences:
        # Rough length metric supporting both ZH chars and EN words
        zh_chars = len(re.findall(r"[\u4e00-\u9fff]", s))
        en_words = len(re.findall(r"[A-Za-z0-9'-]+", s))
        if zh_chars > 32 or en_words > 22:
            long_sentences.append({"sentence": s[:120], "zh_chars": zh_chars, "en_words": en_words})

    first_para_sents = (
        [s.strip() for s in re.split(r"[。！？!?\.]+(?:\s|$)", paragraphs[0]) if s.strip()]
        if paragraphs
        else []
    )
    has_cta_or_deadline = bool(
        re.search(
            r"(请|回复|点击|私信|签署|批准|确认|周[一二三四五六日天]|今天|明天|\d+点|by\s+\w+|reply|approve|sign|click|dm\b)",
            text,
            flags=re.IGNORECASE,
        )
    )

    issues: list[dict[str, Any]] = []
    score = 100

    if found_clutter:
        pen = min(24, 8 * len(found_clutter))
        score -= pen
        issues.append(
            {
                "rule": "16-津瑟去冗余 / 05-奥威尔规则三",
                "severity": "high",
                "detail": f"检测到 {len(found_clutter)} 处冗余/铺垫废词：{', '.join(found_clutter)}",
                "fix": "直接删掉起跑垫话，让首句直切核心观点或事实。",
            }
        )
    if found_jargon:
        pen = min(18, 6 * len(found_jargon))
        score -= pen
        issues.append(
            {
                "rule": "02-奥格威禁用行话 / 05-奥威尔日常用语",
                "severity": "medium",
                "detail": f"检测到黑话/抽象套词：{', '.join(found_jargon)}",
                "fix": "换成对朋友说话时会用的日常具体词和动词。",
            }
        )
    if passive_hits:
        pen = min(16, 6 * len(passive_hits))
        score -= pen
        issues.append(
            {
                "rule": "07-美军 BLUF / 05-奥威尔 / 19-谷歌技术写作",
                "severity": "medium",
                "detail": f"检测到 {len(passive_hits)} 处被动或弱主语结构：{', '.join(passive_hits[:5])}",
                "fix": "改为主动语态，明确写出「谁 + 做什么」。",
            }
        )
    if long_sentences:
        pen = min(20, 7 * len(long_sentences))
        score -= pen
        issues.append(
            {
                "rule": "10-海明威短句 / 07-BLUF 均句15词",
                "severity": "medium",
                "detail": f"发现 {len(long_sentences)} 句过长句子（>32 汉字或 >22 英文词）",
                "fix": "把复合长句拆成每句只承载 1 个意思的短句。",
            }
        )
    if len(first_para_sents) > 3:
        score -= 10
        issues.append(
            {
                "rule": "03-Stripe 首段 2-3 句 / 10-海明威短首段",
                "severity": "medium",
                "detail": f"第一段包含 {len(first_para_sents)} 句，偏长",
                "fix": "压缩第一段至 1–3 句，把旁枝背景移入后续段落或脚注。",
            }
        )
    if not has_cta_or_deadline:
        score -= 10
        issues.append(
            {
                "rule": "02-奥格威第 9 条 / 04-忙碌读者 / 13-先说诉求",
                "severity": "low",
                "detail": "未检测到明确行动诉求或截止时间",
                "fix": "若是邮件/协作/销售文本，请补上唯一明确动作及截止时间。",
            }
        )

    score = max(0, score)
    payload = {
        "command": "audit-draft",
        "clarity_score": score,
        "stats": {
            "paragraphs": len(paragraphs),
            "sentences": len(sentences),
            "first_paragraph_sentences": len(first_para_sents),
            "clutter_hits": len(found_clutter),
            "jargon_hits": len(found_jargon),
            "passive_hits": len(passive_hits),
            "long_sentences": len(long_sentences),
            "has_cta_or_deadline": has_cta_or_deadline,
        },
        "issues": issues,
    }

    lines = [
        f"## 私人编辑草稿体检报告（清晰度评分：`{score}/100`）",
        f"- **基础统计**：`{len(paragraphs)}` 段 · `{len(sentences)}` 句 · 冗余 `{len(found_clutter)}` 处 · 黑话 `{len(found_jargon)}` 处 · 被动 `{len(passive_hits)}` 处 · 过长句 `{len(long_sentences)}` 句",
        "",
    ]
    if not issues:
        lines.append("初稿整体干净利落，未命中明显冗余、黑话或被动结构；建议大声朗读一遍做最终节奏打磨（Rule 08）。")
    else:
        for it in issues:
            lines.append(f"### [{it['severity'].upper()}] {it['rule']}")
            lines.append(f"- **发现**：{it['detail']}")
            lines.append(f"- **改法**：{it['fix']}")
            lines.append("")

    _emit(payload, args.json, lines)
    return 0


def cmd_score_4u(args: argparse.Namespace) -> int:
    h = args.headline.strip()
    lower = h.lower()

    useful = bool(
        re.search(
            r"(如何|怎么|修改|指南|方法|框架|清单|提升|避免|省|赚|翻倍|打开|写|模板|how to|guide|fix|ways|tips|checklist|save|grow)",
            lower,
        )
    )
    urgent = bool(
        re.search(
            r"(前|今天|明天|本周|周五|周[一二三四六日天]|202[67]|现在|立刻|马上|截止|before|today|now|this week|friday|deadline|stop)",
            lower,
        )
    )
    ultra_specific = bool(re.search(r"(\d+|%|第\d|亚马逊|麦肯锡|奥威尔|奥格威|stripe|bluf|aida|pas|pastor)", lower))
    cliche_generic = bool(re.search(r"^(通讯技巧|一些想法|跟进一下|一个小问题|newsletter tips|some thoughts|following up|quick question)$", lower))
    unique = (not cliche_generic) and len(h) >= 8

    dims = {
        "Useful（有用）": {"pass": useful, "points": 25 if useful else 0, "hint": "写明读者看完能立刻拿到的好处或修正"},
        "Urgent（紧迫）": {"pass": urgent, "points": 25 if urgent else 0, "hint": "加入截止时间、发射前窗口或时效节点（如「周五发送前」「2027 年前」）"},
        "Unique（独特）": {"pass": unique, "points": 25 if unique else 0, "hint": "避免读者见惯的泛泛标题（如「通讯技巧」「一些想法」），给出新视角或反差"},
        "Ultra-specific（极具体）": {"pass": ultra_specific, "points": 25 if ultra_specific else 0, "hint": "加入具体数字、专有名词、对象或可验证结果"},
    }
    total = sum(d["points"] for d in dims.values())
    missing = [k for k, v in dims.items() if not v["pass"]]

    payload = {
        "command": "score-4u",
        "headline": h,
        "score_out_of_100": total,
        "passed_us": 4 - len(missing),
        "dimensions": dims,
        "missing": missing,
        "framework": "18 - AWAI 4 U's",
    }

    lines = [
        f"## 标题 4U 诊断：`{h}`",
        f"- **综合得分**：`{total}/100`（命中 `{4 - len(missing)}/4` 个 U）",
        "",
    ]
    for name, info in dims.items():
        mark = "PASS" if info["pass"] else "MISS"
        lines.append(f"- **[{mark}] {name}**：{info['hint']}")

    _emit(payload, args.json, lines)
    return 0


def cmd_subject_tag(args: argparse.Namespace) -> int:
    tag = args.tag.upper()
    req = args.request.strip()
    deadline = (args.deadline or "").strip()

    if deadline:
        subject = f"{tag} - {deadline}{req}" if re.search(r"[\u4e00-\u9fff]", req) else f"{tag} - {req} by {deadline}"
    else:
        subject = f"{tag} - {req}"

    # Approximate word/token count for 5-7 word Tongue & Quill check
    tokens = re.findall(r"[A-Za-z0-9'-]+|[\u4e00-\u9fff]", subject)
    zh_count = len(re.findall(r"[\u4e00-\u9fff]", subject))
    en_count = len(re.findall(r"[A-Za-z0-9'-]+", subject))
    too_long = (en_count > 8) or (zh_count > 16)

    warnings: list[str] = []
    if tag in ("ACTION", "SIGN", "DECISION", "REVIEW") and not deadline:
        warnings.append("行动/签署/决策类主题建议补上 --deadline（例如「周五前」「今日 15:00 前」），让收件人一眼判断优先级。")
    if too_long:
        warnings.append("主题行偏长，建议对照空军手册《舌头与羽毛笔》精简到 5–7 个英文词或 12–16 个汉字以内。")

    payload = {
        "command": "subject-tag",
        "tag": tag,
        "subject": subject,
        "opening_line_template": (
            f"请{deadline + '完成：' if deadline else ''}{req}。"
            if re.search(r"[\u4e00-\u9fff]", req)
            else f"Please {req}{(' by ' + deadline) if deadline else ''}."
        ),
        "token_count": len(tokens),
        "warnings": warnings,
        "frameworks": ["13 - 先说你的诉求 (Kabir Sehgal / HBR)", "07 - 美军 BLUF"],
    }

    lines = [
        "## 军事精准邮件主题行（Framework #13 + #07）",
        f"- **推荐主题行**：`{subject}`",
        f"- **推荐首句呼应**：`{payload['opening_line_template']}`",
    ]
    for w in warnings:
        lines.append(f"- **提示**：{w}")

    _emit(payload, args.json, lines)
    return 0


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def cmd_style_profile(args: argparse.Namespace) -> int:
    store = Path(args.store).expanduser()
    items = _load_jsonl(store)

    if args.action == "log":
        if not args.weakness:
            print("error: --weakness is required when --action log", file=sys.stderr)
            return 2
        rec = {
            "id": f"SP-{len(items) + 1:03d}",
            "weakness": args.weakness.strip(),
            "fix": (args.fix or "").strip(),
            "framework": (args.framework or "").strip(),
            "keep_voice": (args.keep_voice or "").strip(),
            "logged_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        items.append(rec)
        store.parent.mkdir(parents=True, exist_ok=True)
        store.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in items) + "\n", encoding="utf-8")
        payload = {"command": "style-profile", "action": "log", "store": str(store), "record": rec, "total": len(items)}
        lines = [
            f"## 已记录作者写作习惯档案：`{rec['id']}`",
            f"- **高频弱点**：{rec['weakness']}",
            f"- **修正规则**：{rec['fix'] or '—'}",
            f"- **对应框架**：{rec['framework'] or '—'}",
            f"- **总记录条数**：`{len(items)}`",
        ]
        _emit(payload, args.json, lines)
        return 0

    # summary
    fw_counts = Counter(it.get("framework") for it in items if it.get("framework"))
    weakness_counts = Counter(it.get("weakness") for it in items if it.get("weakness"))
    payload = {
        "command": "style-profile",
        "action": "summary",
        "store": str(store),
        "total_records": len(items),
        "top_weaknesses": weakness_counts.most_common(5),
        "top_frameworks": fw_counts.most_common(5),
        "recent": items[-5:],
    }
    lines = [
        f"## 个人写作风格与弱点档案汇总（共 `{len(items)}` 条）",
        "",
        "### 高频弱点 Top 5",
    ]
    if not weakness_counts:
        lines.append("- 暂无记录。")
    else:
        for w, c in weakness_counts.most_common(5):
            lines.append(f"- {w}（`{c}` 次）")
    if fw_counts:
        lines.extend(["", "### 最常调用的矫正框架"])
        for f, c in fw_counts.most_common(5):
            lines.append(f"- `{f}`（`{c}` 次）")

    _emit(payload, args.json, lines)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="writing_editor_cli.py",
        description="AI Personal Writing Editor (20 Frameworks) CLI",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_route = sub.add_parser("route", help="按渠道和写作目标推荐最优框架组合")
    p_route.add_argument(
        "--channel",
        choices=["x", "thread", "linkedin", "email", "slack", "doc", "sales-page"],
        required=True,
    )
    p_route.add_argument(
        "--goal",
        choices=["story", "persuade", "decision", "update", "request", "headline", "polish", "instruction"],
        required=True,
    )
    p_route.add_argument("--json", action="store_true")
    p_route.set_defaults(func=cmd_route)

    p_audit = sub.add_parser("audit-draft", help="按奥威尔/津瑟/海明威/BLUF 体检草稿问题")
    p_audit.add_argument("--text", default="", help="直接传入草稿文本")
    p_audit.add_argument("--file", default="", help="或从文件路径读取草稿")
    p_audit.add_argument("--json", action="store_true")
    p_audit.set_defaults(func=cmd_audit_draft)

    p_4u = sub.add_parser("score-4u", help="按 AWAI 标题 4U 法则为标题或主题行评分")
    p_4u.add_argument("--headline", required=True)
    p_4u.add_argument("--json", action="store_true")
    p_4u.set_defaults(func=cmd_score_4u)

    p_subj = sub.add_parser("subject-tag", help="生成关键词邮件主题行（ACTION/SIGN/INFO）")
    p_subj.add_argument("--tag", choices=["ACTION", "SIGN", "INFO", "DECISION", "REVIEW"], required=True)
    p_subj.add_argument("--request", required=True)
    p_subj.add_argument("--deadline", default="")
    p_subj.add_argument("--json", action="store_true")
    p_subj.set_defaults(func=cmd_subject_tag)

    p_prof = sub.add_parser("style-profile", help="记录与汇总作者高频写作弱点与风格记忆")
    p_prof.add_argument("--store", required=True)
    p_prof.add_argument("--action", choices=["log", "summary"], default="summary")
    p_prof.add_argument("--weakness", default="")
    p_prof.add_argument("--fix", default="")
    p_prof.add_argument("--framework", default="")
    p_prof.add_argument("--keep-voice", default="")
    p_prof.add_argument("--json", action="store_true")
    p_prof.set_defaults(func=cmd_style_profile)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
