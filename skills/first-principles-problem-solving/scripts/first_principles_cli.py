#!/usr/bin/env python3
"""
First Principles Problem Solving CLI (pure Python stdlib).

Implements the exact workflows from the 17-section guide:
- triage: Decide whether to copy vs. dig from first principles (Section 12)
- rules: Query the 15 actionable rules (Sections 01-17)
- audit: Classify beliefs (fact vs. assumption), apply 5 Questions, compute minimum gap (Sections 03, 08, 17)
- five-whys: Structure a Five Whys causal chain stopping at an actionable lever (Section 04)
- worksheet: Generate a ready-to-fill One-Page Breakdown Markdown sheet (Section 16)
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List


RULES = [
    {"section": 1, "title": "停下问理由", "zh": "发现自己做某件事只是因为「别人都这么做」，先停下来，问问对方的理由对自己还成不成立。", "en": "When you notice you are doing something because others do it, stop and check whether their reasons are also true for you."},
    {"section": 2, "title": "质疑一切非底层", "zh": "关于问题的一切看法都可以质疑，只有最底层的事实除外。", "en": "Treat everything you believe about a problem as open to question, except the facts at the very bottom."},
    {"section": 3, "title": "亲自核实才算事实", "zh": "把对这个问题的所有看法写下来，逐条标上「事实」或「假设」。只有亲自核实过的，才算事实。", "en": "Write down everything you believe about the problem. Next to each belief, write 'fact' or 'assumption'. Only count something as a fact if you have checked it yourself."},
    {"section": 4, "title": "问到能动手改的那一层", "zh": "问题一再出现，就连着问「为什么」。问到能直接动手改的那一层，再停。", "en": "When a problem keeps happening, ask why it happened, then ask why about your answer. Stop when you reach something you can change directly."},
    {"section": 5, "title": "拆分找真成本", "zh": "把问题拆成几部分，一部分一部分地看。最烧钱的那一块，往往不是你以为的那一块。", "en": "Split the problem into its parts and look at each one separately. The part that costs the most is often not the part you expected."},
    {"section": 6, "title": "目标剔除具体方案", "zh": "找办法之前，先写下真正想达成的目标。目标里不要出现任何具体方案。", "en": "Before you look for solutions, write down what you are really trying to achieve, in a way that does not mention any solution."},
    {"section": 7, "title": "破除过时规矩", "zh": "听到「一直都是这么做的」，就去问：当初是谁定的，为什么这么定。理由没了，规矩也可以放下。", "en": "When someone tells you 'that is just how it is done', ask who first decided it and why. If the reason no longer applies, neither does the rule."},
    {"section": 8, "title": "和最低限度比一比", "zh": "凡是耗掉大量时间或金钱的事，先算出仍能把事办成的最小版本，再问问自己：为什么要做得更多？", "en": "For anything that takes a lot of your time or money, work out the smallest version that would still do the job. Then ask why you are doing more than that."},
    {"section": 9, "title": "只按事实从零搭建", "zh": "拿到事实后，只根据这些事实设计答案。做完了，再拿别人的做法来对照。", "en": "Once you have the facts, design your answer from them alone. Compare it with how others do it only after it is finished."},
    {"section": 10, "title": "用大白话讲给外行听", "zh": "把问题大声讲给完全不懂的人听。讲到卡住，或者想拿个漂亮词糊过去的地方，就是还没弄懂的地方。", "en": "Explain the problem out loud to someone who knows nothing about it. Wherever you get stuck or reach for a fancy word, you have found something you do not yet understand."},
    {"section": 11, "title": "最依赖信念小成本先试", "zh": "找出新计划最依赖的那个信念，投入之前，先用小成本的办法试一次。", "en": "Find the one belief your new plan depends on most, and test it in a small, cheap way before you commit to the plan."},
    {"section": 12, "title": "日常照搬，大事深挖", "zh": "日常小事照搬就好。第一性原理思维，留给卡住的问题和事关重大的决定。", "en": "Copy for small, everyday decisions. Save first principles thinking for the problems where you are stuck or where a lot is at stake."},
    {"section": 15, "title": "忍住别扭照样问", "zh": "问基本问题时，难免会觉得别扭。照样问，然后留意：有多少次，其实没人答得上来。", "en": "Expect to feel awkward when you ask the basic questions. Ask them anyway, and notice how often nobody has an answer."},
    {"section": 16, "title": "一张纸五步拆解", "zh": "顶行写问题 -> 逐行列出所有看法 -> 划掉未亲自核实项 -> 圈出事实 -> 只用事实写三种解法。", "en": "Top problem in one sentence -> list every belief -> cross out unchecked beliefs -> circle remaining facts -> write 3 solutions using only facts."},
    {"section": 17, "title": "重大决定先过五问", "zh": "做重大决定之前，把最依赖的那个信念，用五个问题过一遍。", "en": "Before you make a big decision, run the belief it depends on most through all five questions."},
]

FIVE_QUESTIONS = [
    ("how_known", "我怎么知道这是真的？ (How do I know this is true?)"),
    ("origin", "这个看法是从哪来的？ (Where did this belief come from?)"),
    ("who_gains", "我信了它，谁会受益？ (Who gains if I believe it?)"),
    ("falsify", "怎样才能证明它是错的？ (What would prove it wrong?)"),
    ("if_false", "如果它不是真的，我会怎么做？ (What would I do if it were not true?)"),
]


@dataclass
class BeliefRecord:
    statement: str
    kind: str  # "fact" or "assumption"
    how_known: str
    origin: str
    who_gains: str
    falsify: str
    if_false: str
    red_flags: List[str]


def _parse_belief(raw: str) -> BeliefRecord:
    parts = [p.strip() for p in raw.split("|")]
    while len(parts) < 7:
        parts.append("")
    stmt, kind, how_known, origin, who_gains, falsify, if_false = parts[:7]
    kind_norm = kind.lower() if kind.lower() in {"fact", "assumption"} else "assumption"
    red_flags: List[str] = []
    if kind_norm == "assumption":
        red_flags.append("Marked as assumption (not personally verified)")
    if not how_known or any(k in how_known for k in ("大家都", "听说", "一直", "everyone", "always", "行业常见")):
        red_flags.append("Q1 warning: Consensus/hearsay evidence ('everyone says so')")
    if who_gains and who_gains not in {"无", "none", "n/a", "无第三方利益绑定"}:
        red_flags.append(f"Q3 conflict check: '{who_gains}' benefits if you believe this")
    if not falsify:
        red_flags.append("Q4 unfalsifiable: No falsification condition stated")
    return BeliefRecord(
        statement=stmt,
        kind=kind_norm,
        how_known=how_known or "MISSING",
        origin=origin or "MISSING",
        who_gains=who_gains or "NONE_STATED",
        falsify=falsify or "MISSING",
        if_false=if_false or "MISSING",
        red_flags=red_flags,
    )


def cmd_triage(args: argparse.Namespace) -> dict:
    triggers = []
    if args.stuck == "yes":
        triggers.append("问题已卡住，常规照搬解法失效 (Stuck)")
    if args.stakes == "high":
        triggers.append("决策代价高或不可逆 (High stakes / hard to undo)")
    if args.unexamined_norm == "yes":
        triggers.append("周围人照做却说不出理由 (Consensus without reason)")

    mode = "FIRST_PRINCIPLES_DIG" if triggers else "COPY_ANALOGY_FAST"
    advice = (
        "值得投入精力动用「一页纸五步拆解法 + 戳破假设五问」，避免高昂沉没成本。"
        if triggers
        else "属于低风险/可逆日常决策，遵循规则 #12（不必从头推煮鸡蛋），直接复用成熟经验以节省精力。"
    )
    return {"mode": mode, "triggers_matched": triggers, "advice": advice}


def cmd_rules(args: argparse.Namespace) -> dict:
    items = RULES
    if args.section is not None:
        items = [r for r in items if r["section"] == args.section]
    if args.query:
        q = args.query.lower()
        items = [r for r in items if q in r["title"].lower() or q in r["zh"].lower() or q in r["en"].lower()]
    return {"count": len(items), "rules": items}


def cmd_five_whys(args: argparse.Namespace) -> dict:
    steps = []
    for idx, ans in enumerate(args.whys, start=1):
        steps.append({"level": idx, "why": f"Why #{idx}?", "finding": ans})
    root = steps[-1]["finding"] if steps else args.symptom
    return {
        "symptom": args.symptom,
        "depth": len(steps),
        "chain": steps,
        "actionable_root_lever": root,
        "rule_04_check": "确认已停在「不用改他人性格/空喊口号、今天就能直接动手改」的那一层。",
    }


def cmd_audit(args: argparse.Namespace) -> dict:
    parsed = [_parse_belief(b) for b in args.beliefs]
    facts = [b for b in parsed if b.kind == "fact" and not any("Q1" in f or "Q4" in f for f in b.red_flags)]
    assumptions_or_flagged = [b for b in parsed if b not in facts]

    solution_words = ("买", "考证", "证书", "健身房", "系统", "框架", "工具", "buy ", "course", "certificate", "gym", "tool")
    goal_warnings = [w.strip() for w in solution_words if w in args.goal.lower()]

    min_gap = None
    if args.current_cost_hours is not None and args.min_cost_hours is not None and args.current_cost_hours > 0:
        excess = max(0.0, args.current_cost_hours - args.min_cost_hours)
        ratio = round((excess / args.current_cost_hours) * 100.0, 1)
        min_gap = {
            "current_hours": args.current_cost_hours,
            "minimum_possible_hours": args.min_cost_hours,
            "habit_waste_hours": excess,
            "habit_waste_pct": ratio,
        }

    alt_paths = [b.if_false for b in assumptions_or_flagged if b.if_false and b.if_false != "MISSING"]
    return {
        "problem": args.problem,
        "real_goal": args.goal,
        "goal_solution_leak_warnings": goal_warnings,
        "verified_facts_count": len(facts),
        "crossed_out_assumptions_count": len(assumptions_or_flagged),
        "verified_facts": [asdict(b) for b in facts],
        "crossed_out_assumptions": [asdict(b) for b in assumptions_or_flagged],
        "minimum_benchmark_gap": min_gap,
        "unlocked_options_from_q5": alt_paths,
        "next_rule_11": "从解锁选项中挑出最轻量的方案，先用小成本试一次（如周末摆摊 / 免费试做一个项目），验证通过再重投入。",
    }


def cmd_worksheet(args: argparse.Namespace) -> dict:
    md = f"""# 第一性原理一页纸拆解工作表

- **问题陈述**：{args.problem}
- **纯目标（无方案词）**：{args.goal}

## 1. 信念审查（写下看法 -> 划掉未核实 -> 圈出事实）
- [ ] B1: ____________________ -> [事实 / 假设]
- [ ] B2: ____________________ -> [事实 / 假设]
- [ ] B3: ____________________ -> [事实 / 假设]

## 2. 戳破核心假设五问（针对最关键信念）
"""
    for _, prompt in FIVE_QUESTIONS:
        md += f"- **{prompt}**：\n"
    md += """
## 3. 最低限度基线对比（Section 08）
- 从零开始的最小可行版本耗时/成本：________
- 当前方案多出来的部分（习惯 vs 必要）：________

## 4. 只根据「圈出事实」写出的 3 种解法（Section 09 & 16）
1. ________________________________________
2. ________________________________________
3. ________________________________________

## 5. 费曼大白话检验 & 小测试（Section 10 & 11）
- 讲给外行听卡住的地方：____________________
- 最小测试方案（Works -> Commit / Fails -> Stop）：____________________
"""
    out_path = None
    if args.output:
        p = Path(args.output)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md, encoding="utf-8")
        out_path = str(p)
    return {"output_path": out_path, "markdown": md}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="First Principles Problem Solving CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_triage = sub.add_parser("triage", help="Check whether to copy vs. use first principles")
    p_triage.add_argument("--stakes", choices=["low", "high"], default="low")
    p_triage.add_argument("--stuck", choices=["no", "yes"], default="no")
    p_triage.add_argument("--unexamined-norm", choices=["no", "yes"], default="no")
    p_triage.add_argument("--json", action="store_true")

    p_rules = sub.add_parser("rules", help="List or filter the 15 First Principles rules")
    p_rules.add_argument("--section", type=int)
    p_rules.add_argument("--query")
    p_rules.add_argument("--json", action="store_true")

    p_whys = sub.add_parser("five-whys", help="Trace Five Whys to an actionable lever")
    p_whys.add_argument("--symptom", required=True)
    p_whys.add_argument("--whys", nargs="+", required=True)
    p_whys.add_argument("--json", action="store_true")

    p_audit = sub.add_parser("audit", help="Separate facts vs assumptions & inspect 5 questions")
    p_audit.add_argument("--problem", required=True)
    p_audit.add_argument("--goal", required=True)
    p_audit.add_argument("--beliefs", action="append", required=True, help="stmt|fact/assumption|how_known|origin|who_gains|falsify|if_false")
    p_audit.add_argument("--current-cost-hours", type=float)
    p_audit.add_argument("--min-cost-hours", type=float)
    p_audit.add_argument("--json", action="store_true")

    p_ws = sub.add_parser("worksheet", help="Generate a One-Page Breakdown Markdown sheet")
    p_ws.add_argument("--problem", required=True)
    p_ws.add_argument("--goal", required=True)
    p_ws.add_argument("--output")
    p_ws.add_argument("--json", action="store_true")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    dispatch = {
        "triage": cmd_triage,
        "rules": cmd_rules,
        "five-whys": cmd_five_whys,
        "audit": cmd_audit,
        "worksheet": cmd_worksheet,
    }
    res = dispatch[args.command](args)
    if getattr(args, "json", False):
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if args.command == "worksheet":
            print(res["markdown"])
        else:
            print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
