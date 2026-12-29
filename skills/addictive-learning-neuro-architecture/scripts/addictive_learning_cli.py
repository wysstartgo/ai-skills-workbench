#!/usr/bin/env python3
"""Addictive Learning Neuro-Architecture CLI (10 Curiosity Flywheel Frameworks).

Pure Python 3 standard library helper implementing the 10 frameworks:
  - anchor-question: Turn a broad discipline into a concrete detective mystery + JIT deliverable
  - sprint-plan: Build a 90-minute cross-domain interleaved 20+2 micro-feedback session
  - calibrate-flow: Evaluate 70/30 golden flow alignment (tau ~= 1.30 * C)
  - audit-friction: Check desk zero-friction setup (mu -> 0) and 20-second phone barrier
  - commonplace-entry: Append/read structured entries across the 4 Commonplace Book drawers
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

DRAWER_LABELS = {
    "observation": "一手观察",
    "mental_model": "思维模型",
    "anomaly": "反常现象",
    "synthesis": "综合洞察",
}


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


def cmd_anchor_question(args: argparse.Namespace) -> None:
    result = {
        "framework": "Framework 1 (好奇心锚定) + Framework 6 (即时应用 JIT)",
        "formula": "好奇心 = f(未知度 × 可解感)",
        "replaced_broad_discipline": args.discipline,
        "detective_anchor_mystery": args.mystery,
        "boundary_map": {
            "known_bedrock": args.known or "请先写下 2–3 条你已经掌握的前置基础",
            "black_box_gap": f"聚焦打穿「{args.mystery}」中间的因果黑盒，拒绝从教材第一页线性硬啃",
        },
        "jit_deliverable_within_hours": (
            args.deliverable or "在数小时内跑通一个可验证产物（代码脚本 / 机制草图 / 500字零术语拆解）"
        ),
        "execution_steps": [
            "1. 仅拉取能直接解开当前锚点谜题的最小资料集合，严禁先囤书囤课。",
            "2. 20 分钟微冲刺后立刻合书做 2 分钟自检与当场验真（Δt ≈ 0）。",
            "3. 跑通交付物后记录冒出的下一个衍生谜题，回流启动下一轮多巴胺飞轮。",
        ],
    }
    emit(result, args.json)


def cmd_sprint_plan(args: argparse.Namespace) -> None:
    topics = [t.strip() for t in args.topics.split(",") if t.strip()]
    if not topics:
        raise SystemExit("Error: please provide 1 to 3 comma-separated topics in --topics")
    # Build 90-min plan: three 25-min (20 focus + 2 recall + 3 blank-paper dump) blocks + 15-min cross-domain synthesis
    blocks = []
    start_min = 0
    for idx in range(3):
        topic = topics[idx % len(topics)]
        blocks.append({
            "block": idx + 1,
            "window": f"{start_min:02d}–{start_min + 25:02d} min",
            "topic": topic,
            "sprint_20min": f"只啃「{topic}」中的 1 个独立变量/黑盒机制（卡在 70/30 黄金难度区）",
            "micro_feedback_2min": "合上资料，2 分钟内跑代码 / 推公式 / 做闪卡并当场对照验真（Δt ≈ 0）",
            "retrieval_3min": "3 分钟「白纸倾倒法」或写下最核心的 3 条原理（绝不偷看原书）",
        })
        start_min += 25

    blocks.append({
        "block": 4,
        "window": "75–90 min",
        "topic": "跨界混练与可变多巴胺收尾",
        "sprint_20min": f"打乱「{' / '.join(topics)}」题型做混合判别",
        "micro_feedback_2min": "挑 1 个卡壳点做「10 岁小孩零术语费曼压缩」并找生活物理类比",
        "retrieval_3min": "寻找至少 1 条跨学科同构规律（“原来这两者底层机制一样！”）存入外置大脑",
    })

    emit(
        {
            "session_duration_minutes": 90,
            "interleaved_topics": topics,
            "neuro_mechanisms": [
                "每 20 分钟收获一次微胜利多巴胺脉冲（Δt < 2 min）",
                "跨科交替打破神经习惯化并触发可变多巴胺奖励",
                "白纸倾倒强制海马体提取与突触物理加粗",
            ],
            "blocks": blocks,
        },
        args.json,
    )


def cmd_calibrate_flow(args: argparse.Namespace) -> None:
    known = max(0, min(100, args.known_pct))
    novelty = 100 - known
    fix_min = max(0, args.error_fix_minutes)

    if known > 82 or fix_min == 0:
        zone = "boredom_coasting"
        status_zh = "认知倦怠 / 无聊区 (τ << C)"
        actions = [
            "熟悉基底过高或几乎零报错，大脑即将掉线摸鱼。",
            "立刻主动注入 30% 陌生变量（三选一）：改读英文原版 / 严格限时加速 / 彻底去掉参考提示。",
        ]
    elif known < 58 or fix_min > 15:
        zone = "anxiety_overload"
        status_zh = "认知过载 / 焦虑区 (τ >> C)"
        actions = [
            "陌生摩擦过大或单次报错卡死超过 15 分钟，正在消耗意志力并触发逃避。",
            "立刻降阶：确认前置基础是否达到约 70%，绝不硬跳三阶；把目标切小到一个独立变量。",
        ]
    else:
        zone = "golden_flow_zone"
        status_zh = "70/30 心流黄金通道 (τ ≈ 1.30 × C)"
        actions = [
            "精准命中合意困难甜区：既有七成熟悉脚手架稳住信心，又有三成可解报错持续拉扯边界。",
            "保持当前步幅，待连续两次微冲刺轻松无错后，再阶梯式加码 30% 新难度。",
        ]

    emit(
        {
            "known_bedrock_pct": known,
            "novelty_friction_pct": novelty,
            "error_fix_minutes": fix_min,
            "flow_zone": zone,
            "zone_label": status_zh,
            "target_benchmark": "70% 熟悉基底 + 30% 陌生摩擦（会犯错，但几分钟内可定位自修）",
            "calibration_actions": actions,
        },
        args.json,
    )


def cmd_audit_friction(args: argparse.Namespace) -> None:
    score = 100
    issues = []
    passed = []

    if args.desk_staged:
        passed.append("已预布置桌面（书已翻开/笔已备齐/IDE 停在当行），学习启动摩擦 μ → 0。")
    else:
        score -= 35
        issues.append("学习前未预布置桌面：建议每次结束前顺手翻到明日目标页并放好纸笔，次日坐下直接干。")

    if args.phone_seconds >= 20:
        passed.append(f"手机物理隔离耗时 {args.phone_seconds}s ≥ 20s 临界线，分心冲动自动衰减。")
    else:
        score -= 40
        issues.append(
            f"拿到手机仅需 {args.phone_seconds}s（低于 20 秒临界线）：请立即将手机锁抽屉或放到隔壁房间。"
        )

    if args.dedicated_zone:
        passed.append("已锚定单用途专属学习区域/台灯，开灯即进入专注状态。")
    else:
        score -= 25
        issues.append("未做单用途场景锚定：请划出专属书桌或台灯区只学习创造，绝不在此刷短视频。")

    emit(
        {
            "environment_score": max(0, score),
            "ready_for_zero_friction_start": len(issues) == 0,
            "twenty_second_rule_passed": args.phone_seconds >= 20,
            "passed_checks": passed,
            "fixes_required": issues,
        },
        args.json,
    )


def cmd_commonplace_entry(args: argparse.Namespace) -> None:
    store = Path(args.store)
    store.parent.mkdir(parents=True, exist_ok=True)

    created = None
    if args.title and args.insight:
        created = {
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
            "drawer": args.drawer,
            "drawer_zh": DRAWER_LABELS[args.drawer],
            "title": args.title,
            "insight": args.insight,
            "analogy": args.analogy or "",
            "open_question": args.open_question or "",
            "peer_test_claim": args.peer_test_claim or "",
        }
        with store.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(created, ensure_ascii=False) + "\n")

    records = []
    if store.exists():
        for line in store.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                records.append(json.loads(line))

    counts = {k: 0 for k in DRAWER_LABELS}
    for rec in records:
        d = rec.get("drawer", "observation")
        counts[d] = counts.get(d, 0) + 1

    emit(
        {
            "store_file": str(store),
            "compounding_formula": "E = f(内部积累密度 C × 同行切磋频率 N)",
            "created_entry": created,
            "total_entries": len(records),
            "drawer_counts": {DRAWER_LABELS[k]: v for k, v in counts.items()},
            "peer_network_tip": "将本条 peer_test_claim 抛入 3–5 人同行切磋圈，主动征集真实反例进行压力测试。",
        },
        args.json,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="《上瘾式学习》10 套神经认知框架工作流与外置大脑 CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_anchor = sub.add_parser("anchor-question", help="将宏大学科改写为好奇心锚点谜题与即时交付物")
    p_anchor.add_argument("--discipline", required=True, help="原始宏大学科名")
    p_anchor.add_argument("--mystery", required=True, help="具体带动作的破案级谜题")
    p_anchor.add_argument("--known", default="", help="已掌握的前置知识边界")
    p_anchor.add_argument("--deliverable", default="", help="数小时内可跑通的真实交付物")
    p_anchor.add_argument("--json", action="store_true")
    p_anchor.set_defaults(func=cmd_anchor_question)

    p_sprint = sub.add_parser("sprint-plan", help="生成 90 分钟跨科穿插 + 20+2 即时微反馈排程")
    p_sprint.add_argument("--topics", required=True, help="逗号分隔的 2–3 个互补学科/主题")
    p_sprint.add_argument("--json", action="store_true")
    p_sprint.set_defaults(func=cmd_sprint_plan)

    p_flow = sub.add_parser("calibrate-flow", help="校准任务是否处于 70/30 黄金心流通道")
    p_flow.add_argument("--known-pct", type=int, required=True, help="熟悉基底占比 (0-100)")
    p_flow.add_argument("--error-fix-minutes", type=int, default=5, help="平均定位修复单个报错耗时(分钟)")
    p_flow.add_argument("--json", action="store_true")
    p_flow.set_defaults(func=cmd_calibrate_flow)

    p_fric = sub.add_parser("audit-friction", help="检查桌面零摩擦预布置与 20 秒手机物理隔离屏障")
    p_fric.add_argument("--desk-staged", action="store_true", help="是否已提前翻开目标页并摆齐工具")
    p_fric.add_argument("--phone-seconds", type=int, default=2, help="起身拿到手机所需秒数")
    p_fric.add_argument("--dedicated-zone", action="store_true", help="是否锚定单用途专属桌/台灯")
    p_fric.add_argument("--json", action="store_true")
    p_fric.set_defaults(func=cmd_audit_friction)

    p_cp = sub.add_parser("commonplace-entry", help="向四抽屉外置大脑写入/统计常识笔记资产")
    p_cp.add_argument("--store", required=True, help="JSONL 外置大脑文件路径")
    p_cp.add_argument("--drawer", choices=list(DRAWER_LABELS.keys()), default="mental_model")
    p_cp.add_argument("--title", default="", help="条目名称")
    p_cp.add_argument("--insight", default="", help="零术语核心洞察")
    p_cp.add_argument("--analogy", default="", help="日常物理类比桥接")
    p_cp.add_argument("--open-question", default="", help="延伸出的下一轮谜题")
    p_cp.add_argument("--peer-test-claim", default="", help="提交给 3–5 人同行切磋圈压力测试的主张")
    p_cp.add_argument("--json", action="store_true")
    p_cp.set_defaults(func=cmd_commonplace_entry)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
