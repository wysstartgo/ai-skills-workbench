#!/usr/bin/env python3
"""10x Domain Mastery Loop CLI — Semantic Tree, AI Recursive Feynman & Atomic Concepts.

Pure Python 3 standard library helper operationalizing @yzn_apple's article
"如何10倍速学习，几乎任何东西":
  - domain-tree: Generate a Top-Down Semantic Tree & 3-Element prompt for any unfamiliar domain
  - recursive-prompt: Generate a Round 1–5 AI Recursive Feynman critique prompt
  - recall-check: Structure a Pre-Study / Post-AI-Chat 2-Question Active Recall check
  - atomic-concept: Manage a versioned local "原子概念" directory (upsert / list / review-due)
  - convert-procedural: Convert a declarative concept into a Problem-Oriented procedural workflow
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any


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


def slugify_name(name: str) -> str:
    cleaned = re.sub(r"[\\/:*?\"<>|\s]+", "_", name.strip())
    return cleaned.strip("_") or "unnamed_concept"


def cmd_domain_tree(args: argparse.Namespace) -> None:
    ai_prompt = (
        f"我为了解决真实问题「{args.real_problem}」，需要快速掌握陌生领域「{args.domain}」。\n"
        "请按马斯克「语义树（先树干主枝、后树叶细节）」思路，替我搭出最小可行初始认知框架：\n"
        "1. 【树干概念（3–5个）】：每个概念必须同时交代「必要性」与「无歧义准确定义」；\n"
        "2. 【三大关系网】：分别列出这些概念之间的「分类关系（从属/同属/相交）」「比较关系（大小/异同/递进）」「因果与相关关系」；\n"
        "3. 【程序性流程】：围绕我的真实问题，把理论转化成 4–6 步可立即执行的行动流程；\n"
        "4. 【优先学习清单】：标出我现在必须先攻克的 Top 5 核心概念，以及现阶段应该主动忽略的树叶细节。"
    )
    emit(
        {
            "stage": "Step 1 · 自上而下搭建语义树",
            "domain": args.domain,
            "real_problem": args.real_problem,
            "two_frame_paths": [
                f"路径 A：找「{args.domain}」领域最经典的 1 本教材通读建全景",
                "路径 B：直接将下方 ai_framework_prompt 发给 AI 抽取主干概念、三大关系与学习优先级",
            ],
            "ai_framework_prompt": ai_prompt,
            "next_step": "选出 Top 1 主干概念，运行 recursive-prompt 进入 3–5 轮 AI 递归费曼精修。",
        },
        args.json,
    )


def cmd_recursive_prompt(args: argparse.Namespace) -> None:
    rd = max(1, min(5, args.round))
    prompt = (
        f"我正在用「递归学习（费曼学习法）」理解概念「{args.concept}」，当前为第 {rd} 轮（目标 3–5 轮）。\n"
        f"以下是我合上资料后用自己语言写出的解释：\n\"\"\"\n{args.my_explanation.strip()}\n\"\"\"\n"
        "请按以下 3 条严格评审（严禁跳过我的思考直接喂标准答案）：\n"
        "1. 指出定义中的模糊/歧义处（对照概念的「必要性」与「准确性」）；\n"
        "2. 指出缺失或错误的「分类 / 比较 / 因果」关系；\n"
        "3. 提出 1–2 个精准反问让我自己修补漏洞，待我输出下一轮解释后再复审。"
    )
    emit(
        {
            "stage": "Step 2 · 递归学习（AI 辅助费曼纠偏）",
            "concept": args.concept,
            "round": rd,
            "recommended_rounds": "3–5 轮（以上一轮输出作为下一轮起点）",
            "loop": "理解概念 → 用自己的语言解释 → 发现偏差 → 修正理解 → 再次解释",
            "ai_critic_prompt": prompt,
        },
        args.json,
    )


def cmd_recall_check(args: argparse.Namespace) -> None:
    points = [p.strip() for p in re.split(r"[;；\n]+", args.top_two) if p.strip()]
    emit(
        {
            "stage": "Step 3 · 主动检索（老教授绿茶法则 × AI 防盲看）",
            "source_title": args.source_title,
            "golden_rule": "先由自己独立回忆，再对照原文或让 AI 纠偏；把 AI 长回复当文章读，读完立刻口述两问。",
            "question_1_main_point": args.main_point,
            "question_2_top_two_takeaways": points,
            "next_concrete_action": args.next_action or "基于上述理解立即执行一个可获反馈的小动作",
            "self_check_passed": bool(args.main_point.strip() and len(points) >= 2),
        },
        args.json,
    )


def cmd_atomic_concept(args: argparse.Namespace) -> None:
    root = Path(args.dir)
    root.mkdir(parents=True, exist_ok=True)
    index_path = root / "_index.jsonl"

    records: dict[str, dict[str, Any]] = {}
    if index_path.exists():
        for line in index_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                rec = json.loads(line)
                records[rec["name"]] = rec

    today = dt.date.today().isoformat()

    if args.action == "upsert":
        if not args.name or not args.definition:
            raise SystemExit("Error: --name and --definition are required for --action upsert")
        prev = records.get(args.name)
        version = (prev["version"] + 1) if prev else 1
        revisions = list(prev.get("revisions", [])) if prev else []
        revisions.append({
            "version": version,
            "date": today,
            "note": args.revision_note or ("初次建立原子概念词条" if version == 1 else "实践后更新理解偏差"),
        })
        entry = {
            "name": args.name,
            "slug": slugify_name(args.name),
            "version": version,
            "updated_at": today,
            "necessity": args.necessity or (prev["necessity"] if prev else "具备独立思考价值的核心原子概念"),
            "definition": args.definition,
            "relations": args.relations or (prev["relations"] if prev else ""),
            "revisions": revisions,
        }
        records[args.name] = entry

        # Persist individual readable Markdown card inside 原子概念 directory
        md_path = root / f"{entry['slug']}.md"
        rev_lines = "\n".join(
            f"- `v{r['version']}` ({r['date']})：{r['note']}" for r in revisions
        )
        md_content = (
            f"# 原子概念：{entry['name']} (v{entry['version']})\n\n"
            f"- **更新时间**：{entry['updated_at']}\n"
            f"- **必要性**：{entry['necessity']}\n"
            f"- **准确定义**：{entry['definition']}\n"
            f"- **关系网络（分类/比较/因果）**：{entry['relations'] or '待补充'}\n\n"
            f"## 实践纠偏迭代记录\n{rev_lines}\n"
        )
        md_path.write_text(md_content, encoding="utf-8")

        # Rewrite index cleanly
        with index_path.open("w", encoding="utf-8") as fh:
            for rec in records.values():
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

        emit(
            {
                "action": "upsert",
                "directory": str(root),
                "markdown_file": str(md_path),
                "entry": entry,
                "total_atomic_concepts": len(records),
                "maintenance_cadence": "当日晚间更新偏差词条；每周/每月系统梳理维护关系网络。",
            },
            args.json,
        )
        return

    if args.action == "list":
        emit(
            {
                "action": "list",
                "directory": str(root),
                "total_atomic_concepts": len(records),
                "concepts": list(records.values()),
            },
            args.json,
        )
        return

    # review-due: highlight concepts older than 7 days or at v1 without practice revision
    due = []
    today_date = dt.date.today()
    for rec in records.values():
        updated = dt.date.fromisoformat(rec["updated_at"])
        age_days = (today_date - updated).days
        if age_days >= 7 or rec["version"] == 1:
            due.append({
                "name": rec["name"],
                "version": rec["version"],
                "updated_at": rec["updated_at"],
                "age_days": age_days,
                "reason": "距上次修订已满 7 天，建议周度梳理" if age_days >= 7 else "仍为初始 v1，建议在实战中验证并修订",
            })
    emit(
        {
            "action": "review-due",
            "directory": str(root),
            "due_count": len(due),
            "due_concepts": due,
        },
        args.json,
    )


def cmd_convert_procedural(args: argparse.Namespace) -> None:
    emit(
        {
            "concept": args.concept,
            "target_goal": args.goal,
            "knowledge_shift": "陈述性知识（知道是什么） → 程序性知识（知道如何去做）",
            "problem_oriented_loop": [
                {"step": 1, "phase": "遇到真实问题", "action": f"锚定当前待解决痛点：「{args.goal}」"},
                {"step": 2, "phase": "针对性学习", "action": f"只抽取「{args.concept}」中直接服务该目标的规则与边界条件"},
                {"step": 3, "phase": "行动并获取反馈", "action": "24 小时内在真实工作/生活场景中动手调用该概念一次并记录客观结果"},
                {"step": 4, "phase": "修正认知", "action": "将实操中暴露出的理解偏差写入「原子概念」目录升级版本号"},
                {"step": 5, "phase": "再次行动", "action": "带着修正后的概念与流程发起第二轮实战迭代"},
            ],
            "principle": "不要为了学习而寻找问题，而要为了解决问题去学习；知识唯有在使用中才具价值。",
        },
        args.json,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="《如何10倍速学习，几乎任何东西》语义树、AI 递归费曼与原子概念库 CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_tree = sub.add_parser("domain-tree", help="生成陌生领域的自上而下语义树建图 Prompt")
    p_tree.add_argument("--domain", required=True, help="目标陌生领域")
    p_tree.add_argument("--real-problem", required=True, help="当前要解决的真实问题或目标")
    p_tree.add_argument("--json", action="store_true")
    p_tree.set_defaults(func=cmd_domain_tree)

    p_rec = sub.add_parser("recursive-prompt", help="生成第 1–5 轮 AI 递归费曼纠偏 Prompt")
    p_rec.add_argument("--concept", required=True, help="待精修的核心概念")
    p_rec.add_argument("--round", type=int, default=1, help="当前递归轮次 (1–5)")
    p_rec.add_argument("--my-explanation", required=True, help="合上资料后用自己语言写的解释")
    p_rec.add_argument("--json", action="store_true")
    p_rec.set_defaults(func=cmd_recursive_prompt)

    p_ret = sub.add_parser("recall-check", help="生成书本/课程/AI 长回复后的两问主动检索卡")
    p_ret.add_argument("--source-title", required=True, help="学习来源或 AI 对话主题")
    p_ret.add_argument("--main-point", required=True, help="问题 1：它主要讲了什么")
    p_ret.add_argument("--top-two", required=True, help="问题 2：最重要的两点（分号分隔）")
    p_ret.add_argument("--next-action", default="", help="基于理解的下一步行动")
    p_ret.add_argument("--json", action="store_true")
    p_ret.set_defaults(func=cmd_recall_check)

    p_atom = sub.add_parser("atomic-concept", help="管理本地「原子概念」迭代目录")
    p_atom.add_argument("--dir", required=True, help="原子概念目录路径")
    p_atom.add_argument("--action", choices=["upsert", "list", "review-due"], default="upsert")
    p_atom.add_argument("--name", default="", help="概念名称")
    p_atom.add_argument("--necessity", default="", help="概念必要性")
    p_atom.add_argument("--definition", default="", help="清晰无歧义定义")
    p_atom.add_argument("--relations", default="", help="分类/比较/因果相关关系描述")
    p_atom.add_argument("--revision-note", default="", help="本次实践纠偏记录")
    p_atom.add_argument("--json", action="store_true")
    p_atom.set_defaults(func=cmd_atomic_concept)

    p_proc = sub.add_parser("convert-procedural", help="将陈述性概念转化为问题导向程序性行动清单")
    p_proc.add_argument("--concept", required=True, help="核心概念")
    p_proc.add_argument("--goal", required=True, help="要落地的现实目标")
    p_proc.add_argument("--json", action="store_true")
    p_proc.set_defaults(func=cmd_convert_procedural)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
