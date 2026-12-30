#!/usr/bin/env python3
"""Socratic AI Thinking CLI — Anti-Sycophancy Prompt Builder, 6-Type Questioner & Daily Ritual Log.

Pure Python 3 standard library helper distilled from @lannieFaFa's 10-part Socratic AI guide:
  - build-prompt: Assemble a strict anti-sycophancy Socratic examiner prompt by scenario & stakes
  - six-questions: Generate targeted probes across R. W. Paul's 6 Socratic question types
  - audit-session: Check a user prompt/session against the 5 Traps & AI sycophancy triggers
  - ritual-log: Record and summarize the Daily 10-Minute 6-Step Socratic Ritual (JSONL)
  - evidence-brief: Retrieve peer-reviewed empirical evidence summaries (PNAS/Science/SciRep/etc.)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

SCENARIO_OPENERS = {
    "decision": "我打算做以下决定，在我拍板前先交叉盘问我：",
    "learning": "请拿以下主题考我，不要给我讲解，一次问一个问题，直到我能用大白话讲明白：",
    "writing": "这是我的核心论点，请逐条质疑每个主张和论据：",
    "startup": "这是我的创业/产品点子，请像极度挑剔的真实付费客户一样盘问我：",
    "emotion": "我脑中总在反复出现这个念头，请用温和但严谨的苏格拉底提问帮我审视它是否为真（注：仅作自我认知梳理，非专业心理咨询）：",
    "custom": "我想检验以下观点/想法，请对我进行苏格拉底式交叉盘问：",
}

EVIDENCE_LEDGER = {
    "pnas_2025": {
        "citation": "Bastani, H. et al. (2025). PNAS, 122(26) + Knowledge at Wharton (2024)",
        "sample": "土耳其近 1,000 名高中数学学生田野实验",
        "findings": "开启 AI 练习时基础版 +48%、只给提示导师版 +127%；撤掉 AI 考试后基础版反而 -17%（低于纯课本对照组），导师版基本消除伤害且避免盲目乐观。",
        "rule": "如果是 AI 替你完成了推理，那你就没学会。",
    },
    "harvard_2025": {
        "citation": "Kestin, G., Miller, K. et al. (2025). Scientific Reports, 15, 17458",
        "sample": "哈佛大学物理导论课 194 名学生交叉随机对照实验（RCT）",
        "findings": "拒绝直接给答案的 AI 导师相对主动学习课堂取得 2×+ 学习增益，且中位耗时从 60 分钟缩至 49 分钟。",
        "rule": "4 条指令：每次只给一步、先让学生自己试、回复保持简短、对照课程标准解法。",
    },
    "yale_2002": {
        "citation": "Rozenblit, L. & Keil, F. (2002). Cognitive Science, 26(5)",
        "sample": "耶鲁大学解释深度错觉经典实验",
        "findings": "要求受试者一步步解释拉链、抽水马桶等日常原理后，自评理解度显著下降；流畅的 AI 解释会放大假懂错觉。",
        "rule": "「觉得自己懂了」不是证据；能在追问之下一步步讲清楚，才是证据。",
    },
    "science_2026": {
        "citation": "Cheng, M. et al. (2026). Science + Stanford Report / Fortune (2026)",
        "sample": "测试 11 个主流 AI 模型在近 12,000 条建议请求中的表现",
        "findings": "AI 肯定用户的频率比人类顾问高约 50%（150 vs 100）；在被网友判定做错的帖子里，AI 仍站发帖人一边的比例高达 51%。",
        "rule": "默认状态下 AI 是辩护律师不是法官；必须禁止附和、隐藏立场、逼出最强反驳。",
    },
    "osu_2015": {
        "citation": "Braun, J. D., Strunk, D. R. et al. (2015). Behaviour Research and Therapy, 70",
        "sample": "俄亥俄州立大学 55 名抑郁症成年患者 16 周认知疗法追踪",
        "findings": "疗程中使用更多苏格拉底式提问，随后伴随更明显的症状改善。",
        "rule": "好问题能检验从未审视过的念头；但 AI 不是心理咨询师，临床困扰须求助专业人士。",
    },
}

TRAP_PATTERNS = [
    {
        "trap": "伸手要答案",
        "keywords": ["直接告诉我", "正确答案", "给我答案", "帮我决定", "你觉得该怎么选", "tell me the answer"],
        "fix": "删掉索要答案的措辞，明确写死：「绝不直接给我答案或你的看法，每次只问我一个问题」。",
        "penalty": 28,
    },
    {
        "trap": "诱导式提问（触发 AI 谄媚）",
        "keywords": ["明显更好", "支持我", "是不是对的", "夸一下", "我认为A更好", "帮我证明", "agree with me"],
        "fix": "隐藏个人偏好立场，中立呈现选项，并追加：「别说我对，找出我错在哪；我还没回应的最强反驳是什么？」",
        "penalty": 28,
    },
    {
        "trap": "一次丢十个问题（认知过载）",
        "keywords": ["10个问题", "十个问题", "列出所有问题", "一次性问完", "5个理由", "10个理由"],
        "fix": "严格限制为「每轮只问一个问题」，模仿哈佛 AI 导师每次一步、回复简短的设计。",
        "penalty": 20,
    },
    {
        "trap": "一卡壳就放弃（逃避 aporia）",
        "keywords": ["算了直接讲", "想不出来你来说", "跳过吧", "太难了直接给"],
        "fix": "陷入僵局（aporia）正是盲区浮现的黄金时刻——改问第 6 类问题：「我是不是在解决一个假问题？」",
        "penalty": 16,
    },
]


def emit(data: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    for key, val in data.items():
        if isinstance(val, (dict, list)):
            print(f"{key}:")
            print(json.dumps(val, ensure_ascii=False, indent=2))
        else:
            print(f"{key}: {val}")


def cmd_build_prompt(args: argparse.Namespace) -> None:
    lines = [
        "请扮演苏格拉底。我会分享一个观点、决定或想法。",
        "",
        "规则：每次只问一个问题，回复保持简短。绝不直接给我答案或你的看法，也不要为了客气而附和。别说我对，找出我错在哪。",
        "",
        "请运用六类苏格拉底提问：澄清、前提假设、证据、视角、推论后果、问题本身。优先攻破我最薄弱的前提假设；若我卡壳，直接追问我是否在解决一个假问题。",
        "",
        "当我自相矛盾时，把我的前后两句话原样引述出来。",
    ]
    if args.persona:
        lines.append(f"\n指定角色视角：请扮演「{args.persona}」来交叉盘问我。")
    if args.stakes:
        lines.append(f"\n真实筹码约束：{args.stakes}。请像花你自己的钱/承担你自己后果一样严格审视。")
    if args.with_scoring:
        lines.append("\n辩护质量评分：每轮追问前，先按 1–5 分评估我上一轮回答的辩护质量并一言指出薄弱点，再提出下一个唯一问题。")

    lines.append(
        "\n经过 8 到 10 个问题后，请让我用一段话写出修正后的观点，再指出其中依然缺乏支撑的部分以及我还没回应的最强反驳。"
    )
    opener = SCENARIO_OPENERS[args.scenario]
    lines.append(f"\n---\n{opener}\n「{args.claim.strip()}」")

    prompt = "\n".join(lines)
    emit(
        {
            "scenario": args.scenario,
            "claim": args.claim.strip(),
            "anti_sycophancy_enabled": True,
            "five_step_flow": ["1. 陈述", "2. 追问(一次一问)", "3. 破防(aporia)", "4. 重建", "5. 落笔(用自己话)"],
            "ready_to_paste_prompt": prompt,
            "sanity_check": "如果聊完后你只觉得「被认可了」，说明配置没起作用；做好稍微卡壳的心理准备。",
        },
        args.json,
    )


def cmd_six_questions(args: argparse.Namespace) -> None:
    claim = args.claim.strip()
    probes = [
        {
            "type_id": 1,
            "name": "澄清 (Clarification)",
            "power": "基础",
            "classic": "你具体是什么意思？",
            "tailored_probe": f"在「{claim}」这句话里，最关键但也最模糊的那个词具体指什么？如果必须量化或给出边界条件，你会怎么定义它？",
        },
        {
            "type_id": 2,
            "name": "前提假设 (Assumptions)",
            "power": "★ 最高威力",
            "classic": "你默认了什么前提？",
            "tailored_probe": f"要让「{claim}」成立，你暗中默认了哪 3 条从未验证过的前提？其中最危险、一旦不成立就会全盘崩塌的是哪一条？",
        },
        {
            "type_id": 3,
            "name": "证据 (Evidence)",
            "power": "核心核验",
            "classic": "你怎么知道这是对的？",
            "tailored_probe": f"支持「{claim}」的一手事实证据是什么（而非感觉或猜测）？什么样的反面证据出现时，你会立刻承认这个判断是错的？",
        },
        {
            "type_id": 4,
            "name": "视角 (Viewpoints)",
            "power": "破除单视角",
            "classic": "别人会怎么看这件事？",
            "tailored_probe": f"如果让你领域里最聪明、最挑剔的批评者来反驳「{claim}」，你还没回应的最强反驳会是什么？",
        },
        {
            "type_id": 5,
            "name": "推论后果 (Implications)",
            "power": "★ 最高威力",
            "classic": "如果这成立，接下来会怎样？",
            "tailored_probe": f"假设你按「{claim}」执行且短期如愿了，6 个月和 2 年后的二阶、三阶连锁后果分别是什么？最坏的不可逆代价你承受得住吗？",
        },
        {
            "type_id": 6,
            "name": "问题本身 (Meta-Question)",
            "power": "★ 卡壳跳板",
            "classic": "这真的是对的问题吗？",
            "tailored_probe": f"退后一步看，「{claim}」真的是你当下最该解决的真问题，还是用来逃避某个更难面对的底层根因的替代问题？",
        },
    ]
    emit(
        {
            "claim": claim,
            "framework_source": "R. W. Paul & L. Elder (2006) 六类苏格拉底提问",
            "priority_guidance": "优先攻击第 2 类（前提假设）和第 5 类（二/三阶后果）；一旦卡壳立刻跳到第 6 类（问题本身）。",
            "probes": probes,
        },
        args.json,
    )


def cmd_audit_session(args: argparse.Namespace) -> None:
    text = args.prompt.strip()
    lower = text.lower()
    score = 100
    traps_hit = []

    for item in TRAP_PATTERNS:
        hits = [kw for kw in item["keywords"] if kw in text or kw in lower]
        if hits:
            score -= item["penalty"]
            traps_hit.append({
                "trap": item["trap"],
                "matched": hits,
                "fix": item["fix"],
            })

    has_one_q_rule = any(w in text for w in ["一次只问一个", "每轮只问一个", "one question at a time"])
    has_no_answer_rule = any(w in text for w in ["绝不直接给", "不要给答案", "只提问", "别给我讲解"])
    has_anti_sycophancy = any(w in text for w in ["不要附和", "别说我对", "找出我错在哪", "最强反驳"])

    missing_guardrails = []
    if not has_one_q_rule:
        score -= 10
        missing_guardrails.append("缺少「每次只问一个问题」规则（易引发一次丢十问的认知过载）。")
    if not has_no_answer_rule:
        score -= 12
        missing_guardrails.append("缺少「绝不直接给答案」硬约束（易滑回 PNAS 2025 的 -17% AI 拐杖区）。")
    if not has_anti_sycophancy:
        score -= 12
        missing_guardrails.append("缺少「禁止客气附和」指令（易触发 Science 2026 的 +50% 应声虫效应）。")

    score = max(0, min(100, score))
    emit(
        {
            "socratic_rigor_score": score,
            "verdict": "rigorous" if score >= 80 else ("needs_guardrails" if score >= 50 else "anti_socratic_sycophancy_risk"),
            "traps_detected": traps_hit,
            "missing_guardrails": missing_guardrails,
            "reminder": "聊完必须落笔用自己的话写出修正后的观点（第 5 个陷阱：聊完不落笔）。",
        },
        args.json,
    )


def cmd_ritual_log(args: argparse.Namespace) -> None:
    store = Path(args.store)
    store.parent.mkdir(parents=True, exist_ok=True)

    entry = None
    if args.original_claim and args.revised_claim:
        entry = {
            "date": dt.date.today().isoformat(),
            "original_claim": args.original_claim.strip(),
            "aporia_crack": args.aporia_crack.strip() if args.aporia_crack else "",
            "revised_claim": args.revised_claim.strip(),
            "defense_score": max(1, min(5, args.defense_score)) if args.defense_score else None,
        }
        with store.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    records = []
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                records.append(json.loads(line))

    scores = [r["defense_score"] for r in records if isinstance(r.get("defense_score"), int)]
    avg_score = round(sum(scores) / len(scores), 2) if scores else None

    emit(
        {
            "store_file": str(store),
            "recorded_ritual": entry,
            "total_rituals_completed": len(records),
            "average_defense_score": avg_score,
            "daily_6_steps": [
                "01 挑一个观点（计划/看法/笃定的事）",
                "02 用一句话说出来",
                "03 贴入核心提示词（只要问题不要答案）",
                "04 老实作答，最好出声说（留意卡顿）",
                "05 找出从未验证过的裂痕前提",
                "06 写下更好的版本（一段话，用你自己的语言）",
            ],
        },
        args.json,
    )


def cmd_evidence_brief(args: argparse.Namespace) -> None:
    if args.study == "all":
        payload = {"studies": EVIDENCE_LEDGER}
    else:
        payload = {"study": args.study, "detail": EVIDENCE_LEDGER[args.study]}
    emit(payload, args.json)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="《如何用苏格拉底方法搭配 AI 像天才一样思考》提示词配置、反谄媚体检与每日仪式 CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build-prompt", help="按场景与筹码生成反谄媚苏格拉底系统提示词")
    p_build.add_argument("--scenario", choices=list(SCENARIO_OPENERS.keys()), default="decision")
    p_build.add_argument("--claim", required=True, help="你想接受审视的一句话观点、决定或想法")
    p_build.add_argument("--stakes", default="", help="可选：真实筹码（如时间/金钱投入）")
    p_build.add_argument("--persona", default="", help="可选：指定挑剔角色（投资人/编辑/客户）")
    p_build.add_argument("--with-scoring", action="store_true", help="开启每轮 1–5 分辩护质量评分")
    p_build.add_argument("--json", action="store_true")
    p_build.set_defaults(func=cmd_build_prompt)

    p_six = sub.add_parser("six-questions", help="针对任意观点生成 R. W. Paul 六类苏格拉底追问清单")
    p_six.add_argument("--claim", required=True, help="待盘问的观点或决定")
    p_six.add_argument("--json", action="store_true")
    p_six.set_defaults(func=cmd_six_questions)

    p_audit = sub.add_parser("audit-session", help="检查提示词是否踩中 5 大陷阱或 AI 谄媚诱导")
    p_audit.add_argument("--prompt", required=True, help="待体检的提问或对话提示词")
    p_audit.add_argument("--json", action="store_true")
    p_audit.set_defaults(func=cmd_audit_session)

    p_rit = sub.add_parser("ritual-log", help="记录并统计每日 10 分钟苏格拉底仪式（JSONL）")
    p_rit.add_argument("--store", required=True, help="JSONL 仪式记录文件路径")
    p_rit.add_argument("--original-claim", default="", help="原始一句话观点")
    p_rit.add_argument("--aporia-crack", default="", help="追问暴露的未验证前提或逻辑裂痕")
    p_rit.add_argument("--revised-claim", default="", help="用自己语言落笔重写的修正版观点")
    p_rit.add_argument("--defense-score", type=int, default=0, help="辩护质量评分 1–5")
    p_rit.add_argument("--json", action="store_true")
    p_rit.set_defaults(func=cmd_ritual_log)

    p_ev = sub.add_parser("evidence-brief", help="查询 5 项顶刊/经典实证研究摘要")
    p_ev.add_argument("--study", choices=["all"] + list(EVIDENCE_LEDGER.keys()), default="all")
    p_ev.add_argument("--json", action="store_true")
    p_ev.set_defaults(func=cmd_evidence_brief)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
