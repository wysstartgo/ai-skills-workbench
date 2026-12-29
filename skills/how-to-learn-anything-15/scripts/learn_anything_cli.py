#!/usr/bin/env python3
"""How to Learn Anything in 15 Rules — Study Habit Auditor & Planner CLI.

Pure Python 3 standard library implementation of the 15 evidence-backed learning rules:
  - audit-habits: Diagnose low-utility study traps and suggest exact replacements
  - first-week-plan: Build a Day 1 / Day 2 / Day 4 / Day 7 sprint + sleep consolidation loop
  - spaced-schedule: Compute exact spaced retrieval review dates (Day 1, 3, 8, 20, 30 or custom)
  - interleave-mix: Generate non-consecutive interleaved practice sets (Rule 4: 38% -> 72%)
  - scope-project: Trim a vague learning wish into a 2-week shippable micro-project (Rule 10)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import sys
from typing import Any

HABIT_TRAPS = [
    {
        "id": "reread",
        "rule": "Rule 1 & 2 (轻松是陷阱 / 考考自己)",
        "keywords": ["重读", "再读", "看书三遍", "看几遍", "多看几遍", "刷视频", "reread", "re-read"],
        "dont": "再读一遍",
        "do": "合上书拿白纸默写能记住的内容，再用红笔对照补漏",
        "evidence": "Roediger & Karpicke (2006)：1 周后重读保留率跌至 40%，主动自测稳在 61%。",
        "penalty": 20,
    },
    {
        "id": "highlight",
        "rule": "Rule 5 (讲给别人听)",
        "keywords": ["划线", "荧光笔", "划重点", "抄笔记", "highlight"],
        "dont": "拿笔划线",
        "do": "禁用术语大声讲给别人听，标出说出“反正/不知怎么”的卡壳漏洞并只补这一处",
        "evidence": "10 种常见学法元分析中，划线排在效果最弱档位。",
        "penalty": 15,
    },
    {
        "id": "cram",
        "rule": "Rule 3 & 11 (间隔复习 / 好好睡觉)",
        "keywords": ["熬夜", "突击", "一晚上", "通宵", "周日学", "cram", "all-nighter"],
        "dont": "一晚上熬夜突击",
        "do": "拆到第 1、3、7、15 天分散学习；睡前学 30 分钟后准点睡觉，次晨刷牙时考自己",
        "evidence": "熬夜亏两次（记忆巩固少 + 次日脑速慢）；最后熬的 1 小时不如拿去睡觉。",
        "penalty": 20,
    },
    {
        "id": "blocked_repeat",
        "rule": "Rule 4 (混着练)",
        "keywords": ["同一种题", "刷到底", "连刷", "一种题", "repeat", "blocked"],
        "dont": "一种题刷到底",
        "do": "挑 3 种题型彻底打乱混练，动笔前先说出这是哪一种题",
        "evidence": "Rohrer 等 (2014)：两周后突击考，单题型连刷仅 38%，混练高达 72%。",
        "penalty": 18,
    },
    {
        "id": "multitask",
        "rule": "Rule 12 (一次一件事)",
        "keywords": ["手机", "回消息", "边学边", "微信", "短视频", "multitask", "phone"],
        "dont": "手机放手边边学边回消息",
        "do": "把手机放到别的屋，先专注 25 分钟，冒出杂念先写纸上学完再办",
        "evidence": "学 40 分钟被打断 6 次，切换成本让有效专注时间大打折扣。",
        "penalty": 15,
    },
    {
        "id": "wait_or_myth",
        "rule": "Rule 13 & 14 (丢掉老说法 / 少量多次)",
        "keywords": ["等有状态", "没天赋", "学不好数学", "视觉型", "一万小时", "visual learner", "wait"],
        "dont": "等有状态 / 贴能力标签",
        "do": "把起步缩到 10 分钟并接在喝咖啡等固定习惯后；按内容选学法，牢记“我还不会”",
        "evidence": "可以漏一次，别连着漏两次（Never miss twice）。",
        "penalty": 12,
    },
]

POSITIVE_SIGNALS = [
    ("主动回忆/默写", ["默写", "考自己", "合上书", "自测", "test myself", "recall"]),
    ("间隔复习", ["间隔", "第1", "第3", "分几天", "space", "anki"]),
    ("交叉混练", ["混着练", "打乱", "混排", "interleav", "mix"]),
    ("费曼讲解", ["讲给", "大白话", "费曼", "explain", "teach"]),
    ("手机隔离专注", ["放别的屋", "番茄钟", "25分钟", "no phone"]),
    ("微项目落地", ["小项目", "两周", "做完一个", "project"]),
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


def parse_date(date_str: str) -> dt.date:
    if not date_str:
        return dt.date.today()
    return dt.date.fromisoformat(date_str)


def cmd_audit_habits(args: argparse.Namespace) -> None:
    text = args.habits.strip()
    lower = text.lower()
    score = 100
    traps_hit = []
    strengths = []

    for trap in HABIT_TRAPS:
        hits = [kw for kw in trap["keywords"] if kw in text or kw in lower]
        if hits:
            score -= trap["penalty"]
            traps_hit.append({
                "trap_id": trap["id"],
                "rule": trap["rule"],
                "matched": hits,
                "dont": trap["dont"],
                "do_instead": trap["do"],
                "evidence": trap["evidence"],
            })

    for label, kws in POSITIVE_SIGNALS:
        if any(kw in text or kw in lower for kw in kws):
            strengths.append(label)

    if not strengths:
        score = min(score, 65)
    score = max(0, min(100, score))
    level = "high_efficiency" if score >= 80 else ("needs_swap" if score >= 50 else "passive_trap_heavy")

    emit(
        {
            "effectiveness_score": score,
            "assessment": level,
            "strengths_detected": strengths,
            "traps_detected": traps_hit,
            "five_desk_swaps": [
                {"dont": "再读一遍", "do": "考考自己"},
                {"dont": "一晚上突击", "do": "分几天学"},
                {"dont": "一种题刷到底", "do": "几种混着练"},
                {"dont": "拿笔划线", "do": "讲给别人听"},
                {"dont": "等有状态", "do": "先学一点点"},
            ],
        },
        args.json,
    )


def cmd_first_week_plan(args: argparse.Namespace) -> None:
    start = parse_date(args.start_date)
    schedule = [
        {
            "day": "Day 1",
            "date": start.isoformat(),
            "focus": "学一小块，合上书写下来",
            "action": f"只学「{args.topic}」中 3–4 个最小核心块（不贪多）；合上材料拿白纸默写，再用红笔对照补漏。",
            "rules_used": ["Rule 2 考考自己", "Rule 6 捆成大块", "Rule 15 第一周"],
        },
        {
            "day": "Day 2",
            "date": (start + dt.timedelta(days=1)).isoformat(),
            "focus": "先考自己，再学新的",
            "action": f"在「{args.habit_anchor}」先闭书默写 Day 1 的内容，核对补漏后再新增 3–4 个新块。",
            "rules_used": ["Rule 2 考考自己", "Rule 3 间隔复习", "Rule 14 少量多次"],
        },
        {
            "day": "Day 4",
            "date": (start + dt.timedelta(days=3)).isoformat(),
            "focus": "再考一次，大声讲出来",
            "action": f"不看资料，用大白话对着朋友或墙完整讲一遍「{args.topic}」；停在所有说“不知怎么”的地方单点补学后重讲。",
            "rules_used": ["Rule 5 讲给别人听", "Rule 8 马上知道对错"],
        },
        {
            "day": "Day 7",
            "date": (start + dt.timedelta(days=6)).isoformat(),
            "focus": "新旧混着练，用到真事上",
            "action": f"把本周所有知识点彻底打乱混练（先判题型再动手），并在真实场景中用「{args.topic}」完成一次真实交付。",
            "rules_used": ["Rule 4 混着练", "Rule 10 挑个小项目"],
        },
    ]
    emit(
        {
            "topic": args.topic,
            "start_date": start.isoformat(),
            "habit_anchor": args.habit_anchor,
            "daily_minimum": "每天 10 分钟即算完成；可以漏一次，别连着漏两次（Never miss twice）。",
            "sleep_consolidation_loop": "晚上睡前学 30 分钟 → 准点睡觉让大脑后台整理 → 早上刷牙时回忆昨晚内容。",
            "phone_rule": "学习时把手机放到别的屋，先从 25 分钟无打扰起步。",
            "first_week_milestones": schedule,
        },
        args.json,
    )


def cmd_spaced_schedule(args: argparse.Namespace) -> None:
    start = parse_date(args.start_date)
    target = max(7, args.target_days)
    if target == 15:
        offsets = [0, 2, 6, 14]
        mode = "15天4次拆分模型（第 1、3、7、15 天，每次 1 小时）"
    elif target == 30:
        offsets = [0, 2, 7, 19, 29]
        mode = "30天经典检索模型（第 1、3、8、20、30 天）"
    else:
        # Rule 3 heuristic: first review around 15-20% of retention horizon (e.g., 28d -> Day 5-6)
        first_gap = max(2, round(target * 0.18))
        second_gap = max(first_gap + 3, round(target * 0.42))
        third_gap = max(second_gap + 4, round(target * 0.72))
        offsets = sorted({0, first_gap - 1, second_gap - 1, third_gap - 1, target - 1})
        mode = f"按 {target} 天目标倒推的自适应间隔检索计划（首轮复习落在第 {first_gap} 天）"

    sessions = []
    for idx, off in enumerate(offsets, 1):
        d = start + dt.timedelta(days=off)
        sessions.append({
            "session": idx,
            "day_number": off + 1,
            "date": d.isoformat(),
            "protocol": (
                "首次学习 3–4 块 + 闭书白纸默写"
                if idx == 1
                else "先闭书回想并写出全部记得的内容 → 红笔核对补漏 → 混入旧题自测"
            ),
        })

    emit(
        {
            "topic": args.topic,
            "start_date": start.isoformat(),
            "target_horizon_days": target,
            "schedule_mode": mode,
            "core_rule": "快要忘掉的时候再复习；每次先想再看。",
            "sessions": sessions,
        },
        args.json,
    )


def cmd_interleave_mix(args: argparse.Namespace) -> None:
    types = [t.strip() for t in args.types.split(",") if t.strip()]
    if len(types) < 2:
        raise SystemExit("Error: please provide at least 2 comma-separated problem types in --types")
    per_type = max(1, args.per_type)
    rng = random.Random(args.seed)

    # Build interleaved queue minimizing adjacent identical types
    counts = {t: per_type for t in types}
    sequence: list[dict[str, Any]] = []
    prev: str | None = None
    step = 1
    while sum(counts.values()) > 0:
        candidates = [t for t, c in counts.items() if c > 0 and t != prev]
        if not candidates:
            candidates = [t for t, c in counts.items() if c > 0]
        # Prefer types with highest remaining count for even spread
        max_rem = max(counts[t] for t in candidates)
        top_candidates = [t for t in candidates if counts[t] == max_rem]
        chosen = rng.choice(top_candidates)
        counts[chosen] -= 1
        occurrence = per_type - counts[chosen]
        sequence.append({
            "order": step,
            "problem_type": chosen,
            "item_in_type": occurrence,
            "pre_action_prompt": "动笔前先说出：这是哪一种题？该选哪种方法？认错了记下容易跟哪种混。",
        })
        prev = chosen
        step += 1

    emit(
        {
            "problem_types": types,
            "per_type": per_type,
            "total_items": len(sequence),
            "evidence_note": "Rohrer 等 (2014)：打乱混练在两周后测试得分 72%，远超单题型连刷的 38%。",
            "interleaved_sequence": sequence,
        },
        args.json,
    )


def cmd_scope_project(args: argparse.Namespace) -> None:
    today = [x.strip() for x in args.learn_today.split(",") if x.strip()]
    next_up = [x.strip() for x in args.learn_next.split(",") if x.strip()]
    ignore = [x.strip() for x in args.ignore_now.split(",") if x.strip()]

    emit(
        {
            "replaced_vague_goal": args.vague_goal,
            "two_week_micro_project": args.project,
            "audience_accountability": args.audience or "找 1 位真实朋友/同事在两周后验收试用",
            "curriculum_filter": {
                "learn_today": today,
                "learn_next": next_up,
                "ignore_for_now": ignore,
            },
            "worked_example_fading": [
                "1. 看（Study）：找 1 份完整成品范例，逐句/逐模块问清每一步为什么这样做。",
                "2. 补（Finish）：遮住后一半代码或段落，自己补全后再对比原版找差距。",
                "3. 做（Do）：独立做出自己的两周微项目；熟练后再改为“先独立做，再查范例”。",
            ],
            "difficulty_upgrade_check": "如果连续一周都没犯错，立即挑 1 项加难度：加快速度 / 去掉提示 / 升级更难素材。",
        },
        args.json,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="《怎样学会任何东西》15 条学习法则诊断、间隔排期与混练工具"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit-habits", help="体检当前学习习惯并输出 5 句替换建议")
    p_audit.add_argument("--habits", required=True, help="描述当前的学习习惯或计划")
    p_audit.add_argument("--json", action="store_true")
    p_audit.set_defaults(func=cmd_audit_habits)

    p_week = sub.add_parser("first-week-plan", help="生成第 1 周 7 天启动计划（Day 1/2/4/7）")
    p_week.add_argument("--topic", required=True, help="本周唯一想学的技能主题")
    p_week.add_argument("--start-date", default="", help="开始日期 YYYY-MM-DD（默认今天）")
    p_week.add_argument("--habit-anchor", default="喝完咖啡后", help="挂钩的既有日常习惯")
    p_week.add_argument("--json", action="store_true")
    p_week.set_defaults(func=cmd_first_week_plan)

    p_space = sub.add_parser("spaced-schedule", help="生成间隔检索复习日期表")
    p_space.add_argument("--topic", required=True, help="学习主题")
    p_space.add_argument("--start-date", default="", help="开始日期 YYYY-MM-DD")
    p_space.add_argument("--target-days", type=int, default=30, help="目标记忆天数（如 15/28/30）")
    p_space.add_argument("--json", action="store_true")
    p_space.set_defaults(func=cmd_spaced_schedule)

    p_mix = sub.add_parser("interleave-mix", help="生成打乱题型的交叉混练序列（Rule 4）")
    p_mix.add_argument("--types", required=True, help="逗号分隔的 2+ 种题型或技能子项")
    p_mix.add_argument("--per-type", type=int, default=4, help="每种题型练习数量，默认 4")
    p_mix.add_argument("--seed", type=int, default=42, help="随机种子，确保可复现")
    p_mix.add_argument("--json", action="store_true")
    p_mix.set_defaults(func=cmd_interleave_mix)

    p_proj = sub.add_parser("scope-project", help="把模糊大目标裁剪成两周可交付微项目（Rule 10）")
    p_proj.add_argument("--vague-goal", required=True, help="原始宏大目标，如“学编程”")
    p_proj.add_argument("--project", required=True, help="两周可做完的具体项目")
    p_proj.add_argument("--learn-today", required=True, help="今天先学的核心项（逗号分隔）")
    p_proj.add_argument("--learn-next", default="", help="接着学的次要项（逗号分隔）")
    p_proj.add_argument("--ignore-now", default="", help="明确先不学的项（逗号分隔）")
    p_proj.add_argument("--audience", default="", help="谁等着使用或验收")
    p_proj.add_argument("--json", action="store_true")
    p_proj.set_defaults(func=cmd_scope_project)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
