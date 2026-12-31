#!/usr/bin/env python3
"""Focus Science 8 Rules CLI (pure Python 3 standard library).

Evidence-based focus toolkit built on The Focus Manual (@DivyamT001 / @MaiYangAI):
1. audit-focus : Diagnose a workday or focus problem against all 8 empirical rules.
2. if-then     : Build & validate "If [trigger], then I [action]" plans (d = 0.65).
3. park-loops  : Manage a local JSONL Open-Loop Parking Lot with scheduled times.
4. tune-task   : Adjust task difficulty (Flow) and break sizing (Micro vs Long break).
5. sleep-debt  : Evaluate chronic <=6h sleep restriction and subjective blindspot risk.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VAGUE_CUE_PATTERNS = [
    r"有空",
    r"想起来",
    r"有灵感",
    r"状态好",
    r"尽量",
    r"随时",
    r"抽空",
    r"when i feel like",
    r"whenever",
    r"try to",
    r"maybe",
]

CONCRETE_CUE_PATTERNS = [
    r"\d{1,2}[:：]\d{2}",
    r"\d{1,2}\s*点",
    r"(上午|下午|晚上|早上|午饭后|开完|坐到|到工位|下班|起床|洗漱|喝完|关机|铃响|会议结束)",
    r"(am|pm|after|before|when\s+the|at\s+\d|as\s+soon\s+as|once\s+i)",
]

VAGUE_ACTION_PATTERNS = [
    r"^专注",
    r"^好好",
    r"^努力",
    r"^尽量",
    r"^搞定全部",
    r"^try\s+to\s+focus",
    r"^be\s+productive",
    r"^work\s+hard",
]


def _emit(payload: dict[str, Any], as_json: bool, markdown_lines: list[str]) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("\n".join(markdown_lines))


def cmd_audit_focus(args: argparse.Namespace) -> int:
    findings: list[dict[str, Any]] = []
    score = 100
    scenario_text = (args.scenario or "").strip()
    lower = scenario_text.lower()

    def add_finding(
        rule_no: int,
        rule_name: str,
        severity: str,
        penalty: int,
        signal: str,
        action: str,
        citation: str,
        note: str = "",
    ) -> None:
        nonlocal score
        score = max(0, score - penalty)
        item = {
            "rule": rule_no,
            "name": rule_name,
            "severity": severity,
            "penalty": penalty,
            "signal": signal,
            "action": action,
            "citation": citation,
        }
        if note:
            item["evidence_note"] = note
        findings.append(item)

    # Rule 1: Attention residue
    switches = args.switches_without_finish
    if switches >= 1 or any(k in lower for k in ["频繁切换", "多任务", "没做完就切", "脑子停在上一个", "switch"]):
        sev = "high" if switches >= 3 else "medium"
        pen = 16 if sev == "high" else 10
        add_finding(
            1,
            "注意力残留（Attention Residue）",
            sev,
            pen,
            f"未收尾切换任务 {switches} 次" if switches else "描述中存在未收尾多任务切换信号",
            "在截止时间前收尾或写明断点坐标与下次第一动作，再切换任务。",
            "Leroy, 2009, OBHDP",
        )

    # Rule 2: 47% mind-wandering
    if args.self_blaming_drift or any(k in lower for k in ["走神", "自责", "意志力差", "总分心", "wander", "drift"]):
        add_finding(
            2,
            "47% 走神基线（Mind-Wandering）",
            "low",
            6,
            "存在走神挫败或过度追求零走神信号",
            "接受 46.9% 的人类走神基线；一经察觉立刻无责备拉回当前最小动作。",
            "Killingsworth & Gilbert, 2010, Science (n=2,250)",
        )

    # Rule 3: Phone pickups vs silent presence (disputed nuance preserved!)
    pickups = args.phone_pickups
    if pickups >= 3 or any(k in lower for k in ["刷手机", "拿手机", "看消息", "微信", "短视频", "pick up phone"]):
        sev = "high" if pickups >= 6 else "medium"
        pen = 14 if sev == "high" else 8
        add_finding(
            3,
            "手机拿起干扰（Phone Use vs Presence）",
            sev,
            pen,
            f"工作段内主动拿起手机 {pickups} 次" if pickups else "存在频繁拿起或查看手机信号",
            "重点管住「拿起它」而非焦虑「看到它」：开启专注模式并将手机放到起身才够得到的距离。",
            "Ward 2017; Böttger 2023; Hartanto 2024 (d=-0.02, n.s.)",
            note="学界对静音手机仅放手边是否耗脑力尚存争议（Hartanto 2024 33项研究 d=-0.02 无显著性），真正确定伤专注的是拿起使用。",
        )

    # Rule 4: Implementation intentions
    if not args.has_if_then or any(k in lower for k in ["硬逼", "靠意志", "拖延开工", "不知道什么时候开始"]):
        add_finding(
            4,
            "缺少「如果……那么……」触发器（Implementation Intentions）",
            "medium",
            10,
            "尚未为关键任务设定客观时间/事件触发条件",
            "立刻写一条：「如果到了 [具体时间/事件]，那么我就 [2分钟内可启动的具体动作]。」",
            "Gollwitzer & Sheeran, 2006 (94 tests, d=0.65 ≈ 68/100)",
        )

    # Rule 5: Unplanned open loops
    loops = args.unplanned_loops
    if loops >= 1 or any(k in lower for k in ["没做完的事", "杂事", "老想着", "惦记", "未闭环", "unfinished"]):
        sev = "high" if loops >= 4 else "medium"
        pen = 14 if sev == "high" else 9
        add_finding(
            5,
            "未闭环事项认知噪音（Unfinished Tasks）",
            sev,
            pen,
            f"脑中有 {loops} 件未排期闭环的杂事" if loops else "存在未完成事项反复打断思路信号",
            "把所有未做完的事写入未闭环停车场，并逐条定好具体处理时间，即可提前止噪。",
            "Masicampo & Baumeister, 2011, JPSP",
        )

    # Rule 6: Challenge-skill mismatch
    state = args.state
    if state in ("bored", "anxious") or any(k in lower for k in ["无聊", "太简单", "压力大", "太难", "焦虑", "卡壳"]):
        if state == "bored" or any(k in lower for k in ["无聊", "太简单"]):
            action = "当前偏无聊（挑战 < 能力）：给任务加一条限制（限时冲刺、提高交付标准或自动化）。"
            sig = "任务偏简单导致无聊走神"
        else:
            action = "当前偏焦虑（挑战 > 能力）：把任务直接砍半，拆成 15 分钟可验证的最小子步。"
            sig = "任务过难导致压力焦虑"
        add_finding(
            6,
            "挑战与能力失配（Challenge-Skill Balance）",
            "medium",
            10,
            sig,
            action,
            "Csikszentmihalyi, 1975; Fong et al., 2015 (28 studies)",
        )

    # Rule 7: Micro-break boundary
    if args.intensity == "heavy" and args.break_minutes <= 10:
        add_finding(
            7,
            "高强度工作后休息不足（Micro-Break Boundary）",
            "medium",
            10,
            f"高强度深度工作后仅休息 {args.break_minutes} 分钟",
            "≤10 分钟短休可补精力(d=0.36)与降疲劳(d=0.35)，但提升产出未证实(d=0.16)；高强度攻坚后请安排 20–45 分钟真正离线长休。",
            "Albulescu et al., 2022, PLOS ONE (22 samples)",
        )
    elif args.break_minutes == 0:
        add_finding(
            7,
            "持续硬扛未安排短休（Break Before You're Fried）",
            "medium",
            8,
            "工作段内完全未安排休息",
            "在精力彻底见底前插入 5–10 分钟离屏短休以重置精力。",
            "Albulescu et al., 2022, PLOS ONE (22 samples)",
        )

    # Rule 8: Chronic sleep debt
    sleep_h = args.sleep_hours
    sleep_n = args.sleep_nights
    if sleep_h is not None and sleep_h <= 6.0 and sleep_n >= 3:
        sev = "critical" if sleep_n >= 7 else "high"
        pen = 24 if sev == "critical" else 16
        add_finding(
            8,
            "慢性睡眠债与主观钝化盲区（Chronic Sleep Debt）",
            sev,
            pen,
            f"连续 {sleep_n} 晚平均仅睡 {sleep_h:.1f} 小时",
            "别信「我已经习惯了」：连续 14 晚 ≤6h 的专注损伤等价于 2 晚通宵不睡。请把连续 3–5 晚恢复 7.5–8h 睡眠设为 P0。",
            "Van Dongen et al., 2003, Sleep (48 adults)",
        )
    elif sleep_h is not None and sleep_h < 7.0:
        add_finding(
            8,
            "轻度睡眠不足累积（Sleep Margin Warning）",
            "low",
            6,
            f"近 {sleep_n} 晚平均睡眠 {sleep_h:.1f} 小时（低于 7 小时保护线）",
            "提前 30–45 分钟上床，防止滑入 ≤6h 慢性透支区间。",
            "Van Dongen et al., 2003, Sleep",
        )

    severity_rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    findings.sort(key=lambda x: (severity_rank.get(x["severity"], 9), x["rule"]))

    if score >= 85:
        grade = "专注系统健康（Ready for Deep Focus）"
    elif score >= 65:
        grade = "存在中度专注泄漏（Needs Targeted Fixes）"
    elif score >= 45:
        grade = "专注带宽明显受限（High Cognitive Drag）"
    else:
        grade = "高危过载/透支态（Immediate Recovery Needed）"

    payload = {
        "command": "audit-focus",
        "focus_readiness_score": score,
        "grade": grade,
        "triggered_rules_count": len(findings),
        "findings": findings,
        "top_3_actions": [f"Rule {f['rule']}: {f['action']}" for f in findings[:3]],
    }

    lines = [
        f"## 专注力科学 8 法则诊断报告",
        f"- **专注就绪分**：`{score}/100` — {grade}",
        f"- **命中损耗项**：`{len(findings)} / 8`",
        "",
    ]
    if not findings:
        lines.append("当前输入未命中高风险专注损耗项，继续保持单线程收尾、触发计划与充足睡眠即可。")
    else:
        for f in findings:
            lines.append(
                f"### [{f['severity'].upper()}] 结论 {f['rule']} · {f['name']}（-{f['penalty']}）"
            )
            lines.append(f"- **观测信号**：{f['signal']}")
            lines.append(f"- **优先动作**：{f['action']}")
            lines.append(f"- **研究出处**：{f['citation']}")
            if f.get("evidence_note"):
                lines.append(f"- **证据边界**：{f['evidence_note']}")
            lines.append("")

    _emit(payload, args.json, lines)
    return 0


def cmd_if_then(args: argparse.Namespace) -> int:
    cue = args.cue.strip()
    action = args.action.strip()
    fallback = (args.fallback or "").strip()

    warnings: list[str] = []
    cue_lower = cue.lower()
    action_lower = action.lower()

    if any(re.search(p, cue_lower) for p in VAGUE_CUE_PATTERNS):
        warnings.append("触发条件（如果）偏模糊/主观，建议替换为具体时钟时间或固定前置事件（如「上午 9:00 坐到工位后」）。")
    if not any(re.search(p, cue_lower) for p in CONCRETE_CUE_PATTERNS):
        warnings.append("触发条件未检测到明确时间点或日常锚点事件，执行时可能错过识别时机。")
    if any(re.search(p, action_lower) for p in VAGUE_ACTION_PATTERNS):
        warnings.append("执行动作（那么）偏抽象意志词汇，请改为 2 分钟内可直接落手的物理动作（如「打开文档并写下第 1 段」）。")
    if len(action) < 4:
        warnings.append("执行动作过短，建议明确具体对象与第一步交付物。")

    statement_zh = f"如果 {cue}，那么我就 {action}。"
    statement_en = f'If {cue}, then I {action}.'
    quality = "pass" if not warnings else "needs_refinement"

    payload: dict[str, Any] = {
        "command": "if-then",
        "domain": args.domain,
        "cue": cue,
        "action": action,
        "fallback": fallback or None,
        "statement_zh": statement_zh,
        "statement_en": statement_en,
        "quality": quality,
        "warnings": warnings,
        "evidence": {
            "rule": 4,
            "citation": "Gollwitzer & Sheeran, 2006",
            "studies": 94,
            "effect_size_d": 0.65,
            "win_rate_conversion": "68 in 100 (card conversion of d = 0.65)",
        },
    }

    lines = [
        "## 「如果……那么……」执行意图卡（Rule 4）",
        f"> **{statement_zh}**",
        "",
        f"- **校验状态**：`{quality}`",
        f"- **实证依据**：Gollwitzer & Sheeran (2006)，94 项实验元分析 `d = 0.65`（约 100 次里有 68 次制定者胜过未制定者）。",
    ]
    if fallback:
        lines.append(f"- **防打断兜底计划**：{fallback}")
    if warnings:
        lines.append("")
        lines.append("### 建议打磨项")
        for w in warnings:
            lines.append(f"- {w}")

    _emit(payload, args.json, lines)
    return 0


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    items: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        items.append(json.loads(line))
    return items


def _save_jsonl(path: Path, items: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(it, ensure_ascii=False) for it in items)
    if text:
        text += "\n"
    path.write_text(text, encoding="utf-8")


def cmd_park_loops(args: argparse.Namespace) -> int:
    store = Path(args.store).expanduser()
    items = _load_jsonl(store)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if args.action == "add":
        if not args.task:
            print("error: --task is required when --action add", file=sys.stderr)
            return 2
        next_num = len(items) + 1
        existing_ids = {it.get("id") for it in items}
        loop_id = args.id or f"OL-{next_num:03d}"
        while loop_id in existing_ids and not args.id:
            next_num += 1
            loop_id = f"OL-{next_num:03d}"

        when_val = (args.when or "").strip()

        # Preserve existing fields if updating an existing id
        updated = False
        record: dict[str, Any] = {}
        for idx, it in enumerate(items):
            if it.get("id") == loop_id:
                record = dict(it)
                record["task"] = args.task.strip()
                if when_val:
                    record["when"] = when_val
                if args.next_step:
                    record["next_step"] = args.next_step.strip()
                if args.notes:
                    record["notes"] = args.notes.strip()
                record["updated_at"] = now_iso
                items[idx] = record
                updated = True
                break

        if not updated:
            record = {
                "id": loop_id,
                "task": args.task.strip(),
                "when": when_val or "UNSCHEDULED",
                "next_step": (args.next_step or "").strip(),
                "notes": (args.notes or "").strip(),
                "status": "open",
                "created_at": now_iso,
                "updated_at": now_iso,
            }
            items.append(record)

        warnings: list[str] = []
        if record.get("when") in ("", "UNSCHEDULED", None):
            warnings.append(
                "未填写 --when 处理时间！Masicampo & Baumeister (2011) 指出，只有定好具体执行计划（何时做），才能有效平息未闭环任务的认知干扰。"
            )

        _save_jsonl(store, items)
        payload = {
            "command": "park-loops",
            "action": "add",
            "updated_existing": updated,
            "store": str(store),
            "record": record,
            "warnings": warnings,
            "open_count": sum(1 for i in items if i.get("status") == "open"),
        }
        lines = [
            f"## 未闭环事项已入库（Rule 5 · Masicampo & Baumeister 2011）",
            f"- **ID**：`{record['id']}`",
            f"- **事项**：{record['task']}",
            f"- **排期时间**：`{record['when']}`",
            f"- **下一步**：{record['next_step'] or '（未填）'}",
            f"- **当前未闭环总数**：`{payload['open_count']}`",
        ]
        for w in warnings:
            lines.append(f"- **提示**：{w}")
        _emit(payload, args.json, lines)
        return 0

    if args.action == "close":
        if not args.id:
            print("error: --id is required when --action close", file=sys.stderr)
            return 2
        target = None
        for idx, it in enumerate(items):
            if it.get("id") == args.id:
                rec = dict(it)
                rec["status"] = "closed"
                rec["closed_at"] = now_iso
                rec["updated_at"] = now_iso
                if args.notes:
                    rec["notes"] = args.notes.strip()
                items[idx] = rec
                target = rec
                break
        if target is None:
            print(f"error: loop id not found: {args.id}", file=sys.stderr)
            return 1
        _save_jsonl(store, items)
        payload = {
            "command": "park-loops",
            "action": "close",
            "store": str(store),
            "record": target,
            "open_count": sum(1 for i in items if i.get("status") == "open"),
        }
        lines = [
            f"## 未闭环事项已关闭：`{target['id']}`",
            f"- **事项**：{target['task']}",
            f"- **剩余未闭环数**：`{payload['open_count']}`",
        ]
        _emit(payload, args.json, lines)
        return 0

    # action == list
    show_all = args.include_closed
    visible = items if show_all else [i for i in items if i.get("status") == "open"]
    unscheduled = [i for i in visible if i.get("status") == "open" and i.get("when") in ("", "UNSCHEDULED", None)]
    payload = {
        "command": "park-loops",
        "action": "list",
        "store": str(store),
        "total_shown": len(visible),
        "unscheduled_open_count": len(unscheduled),
        "items": visible,
    }
    lines = [
        f"## 未闭环事项停车场（共展示 {len(visible)} 条，未排期 {len(unscheduled)} 条）",
    ]
    if not visible:
        lines.append("- 当前无未闭环事项。")
    else:
        for it in visible:
            lines.append(
                f"- `{it.get('id')}` [{it.get('status')}] **{it.get('task')}** | 排期：`{it.get('when')}` | 下一步：{it.get('next_step') or '—'}"
            )
    _emit(payload, args.json, lines)
    return 0


def cmd_tune_task(args: argparse.Namespace) -> int:
    state = args.state
    intensity = args.intensity
    duration = args.duration_min
    task = args.task or "当前任务"

    if state == "bored":
        difficulty_strategy = "加一条限制（Add a limit）"
        tactics = [
            "压缩时间盒：把原定时长缩减 25%–30% 进行限时冲刺。",
            "提高质量约束：限定字数/代码行数，或强制一次写出无草稿高标准版本。",
            "升级挑战：顺手沉淀成模板或脚本，让大脑重新进入专注通道。",
        ]
    elif state == "anxious":
        difficulty_strategy = "把任务砍半（Cut it in half）"
        tactics = [
            "物理砍半：只交付当前目标的前 50% 或最核心 1 个子模块。",
            "降维启动：先用 15 分钟产出粗糙骨架/大纲，允许初稿不完美。",
            "补齐卡点：单独花 10 分钟查清卡住你的 1 个前置未知问题，再回主任务。",
        ]
    elif state == "fatigued":
        difficulty_strategy = "先恢复精力，暂缓拉高难度"
        tactics = [
            "先完成 2 分钟断点记录（防注意力残留），再离开屏幕休息。",
            "恢复后再按实际剩余精力决定是否把剩余任务砍半。",
        ]
    else:
        difficulty_strategy = "维持心流通道（挑战 ≈ 能力）"
        tactics = [
            "保护当前连续专注段，避免主动切屏或微调工具。",
            "设置阶段性收尾提醒，在彻底累垮前优雅退出。",
        ]

    if intensity == "heavy" or duration >= 60:
        break_plan = {
            "type": "长休息（Longer Break）",
            "recommended_minutes": "20–45 分钟真正离线休息",
            "rationale": "Albulescu et al. (2022, 22 samples) 表明 ≤10 分钟短休可恢复精力(d=0.36)并降低疲劳(d=0.35)，但提升产出未证实(d=0.16)；高强度深度攻坚后需要更长休息。",
        }
    else:
        break_plan = {
            "type": "微休息（Micro-Break）",
            "recommended_minutes": "5–10 分钟离屏短休",
            "rationale": "在彻底精疲力竭前安排 ≤10 分钟微休息，有助于重置主观精力(d=0.36)与降低疲劳(d=0.35)，但切勿用刷信息流替代休息。",
        }

    payload = {
        "command": "tune-task",
        "task": task,
        "state": state,
        "intensity": intensity,
        "duration_min": duration,
        "rule_6_difficulty_tuning": {
            "strategy": difficulty_strategy,
            "tactics": tactics,
            "citation": "Csikszentmihalyi, 1975; Fong et al., 2015 (28 studies)",
        },
        "rule_7_break_plan": break_plan,
    }

    lines = [
        f"## 任务难度与休息调参方案：{task}",
        f"- **当前状态**：`{state}` | **任务强度**：`{intensity}` | **工作时长**：`{duration} 分钟`",
        "",
        f"### Rule 6 · 挑战-能力调参：{difficulty_strategy}",
    ]
    for t in tactics:
        lines.append(f"- {t}")
    lines.extend(
        [
            "",
            f"### Rule 7 · 休息分级建议：{break_plan['type']}（{break_plan['recommended_minutes']}）",
            f"- {break_plan['rationale']}",
        ]
    )

    _emit(payload, args.json, lines)
    return 0


def cmd_sleep_debt(args: argparse.Namespace) -> int:
    avg_h = args.avg_hours
    nights = args.consecutive_nights
    self_sleepiness = args.self_rated_sleepiness

    baseline_h = 7.5
    cumulative_deficit_h = round(max(0.0, baseline_h - avg_h) * nights, 1)

    if avg_h <= 6.0 and nights >= 14:
        risk_level = "critical"
        equivalent = "注意力衰减近似连续 2 晚完全通宵不睡（Van Dongen et al., 2003 14晚≤6h实证区间）"
    elif avg_h <= 6.0 and nights >= 7:
        risk_level = "high"
        equivalent = "已进入显著慢性睡眠债区间，客观专注力正逼近 1–2 晚通宵水平"
    elif avg_h <= 6.0 and nights >= 3:
        risk_level = "elevated"
        equivalent = "连续多晚 ≤6 小时，客观警觉性已开始累积滑坡"
    elif avg_h < 7.0 and nights >= 5:
        risk_level = "moderate"
        equivalent = "低于 7 小时保护线，持续累积会逐步压缩深度工作峰值时长"
    else:
        risk_level = "low"
        equivalent = "处于安全或可快速自然恢复的睡眠区间"

    blindspot_alert = False
    if avg_h <= 6.0 and nights >= 5 and self_sleepiness is not None and self_sleepiness <= 5:
        blindspot_alert = True

    actions: list[str] = []
    if risk_level in ("critical", "high"):
        actions = [
            "停止相信「我已经习惯 6 小时睡眠」的主观感觉——主观困倦曲线已平台化，不再可靠。",
            "立刻设置连续 3–5 晚的 8 小时睡眠恢复窗口（固定关屏触发器：如果 23:00 铃响，那么我就把手机放门外充电去洗漱）。",
            "恢复前尽量避免把高风险决策、复杂架构设计或长途驾驶安排在疲惫时段。",
        ]
    elif risk_level in ("elevated", "moderate"):
        actions = [
            "接下来 3 晚每晚提前 45–60 分钟入睡，及时止损。",
            "白天高难任务优先放在上午前半段，下午避免无节制靠咖啡因掩盖睡眠债。",
        ]
    else:
        actions = [
            "保持当前睡眠节律与固定起床时间，这是所有专注力技巧的底层地基。",
        ]

    payload = {
        "command": "sleep-debt",
        "avg_hours": avg_h,
        "consecutive_nights": nights,
        "self_rated_sleepiness_1_to_10": self_sleepiness,
        "estimated_deficit_vs_7_5h": cumulative_deficit_h,
        "risk_level": risk_level,
        "objective_impact_summary": equivalent,
        "subjective_blindspot_alert": blindspot_alert,
        "actions": actions,
        "citation": "Van Dongen et al., 2003, Sleep (48 adults)",
    }

    lines = [
        "## 慢性睡眠债风险评估（Rule 8 · Van Dongen et al., 2003）",
        f"- **输入记录**：连续 `{nights}` 晚，平均每晚 `{avg_h:.1f}` 小时（相对 7.5h 基线累积欠账约 `{cumulative_deficit_h}` 小时）",
        f"- **客观风险等级**：`{risk_level.upper()}`",
        f"- **认知影响**：{equivalent}",
    ]
    if blindspot_alert:
        lines.append(
            f"- **⚠️ 主观适应错觉警报**：你自评困倦仅 `{self_sleepiness}/10`，但持续 `{nights}` 晚 `≤6h` 睡眠正是 Van Dongen (2003) 揭示的「主观感觉还行、客观早已透支」经典盲区！"
        )
    lines.append("")
    lines.append("### 保护与修复动作")
    for act in actions:
        lines.append(f"- {act}")

    _emit(payload, args.json, lines)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="focus_science_cli.py",
        description="Focus Science 8 Rules CLI — 专注力科学 8 条实证法则工具箱",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_audit = sub.add_parser("audit-focus", help="按 8 条实证专注法则诊断当前工作状态")
    p_audit.add_argument("--scenario", default="", help="自由文本描述当前分心或工作场景")
    p_audit.add_argument("--switches-without-finish", type=int, default=0, help="未收尾即切换任务的次数")
    p_audit.add_argument("--self-blaming-drift", action="store_true", help="是否因走神频繁自责")
    p_audit.add_argument("--phone-pickups", type=int, default=0, help="工作段内主动拿起手机次数")
    p_audit.add_argument("--has-if-then", action="store_true", help="是否已设定「如果……那么……」触发计划")
    p_audit.add_argument("--unplanned-loops", type=int, default=0, help="未排期未闭环杂事数量")
    p_audit.add_argument("--state", choices=["flow", "bored", "anxious"], default="flow", help="当前任务体感状态")
    p_audit.add_argument("--intensity", choices=["light", "moderate", "heavy"], default="moderate", help="任务认知强度")
    p_audit.add_argument("--break-minutes", type=int, default=10, help="每次休息分钟数")
    p_audit.add_argument("--sleep-hours", type=float, default=None, help="近期每晚平均睡眠小时数")
    p_audit.add_argument("--sleep-nights", type=int, default=7, help="持续天数")
    p_audit.add_argument("--json", action="store_true", help="以 JSON 输出")
    p_audit.set_defaults(func=cmd_audit_focus)

    p_if = sub.add_parser("if-then", help="构建并校验「如果……那么……」执行意图（Rule 4）")
    p_if.add_argument("--cue", required=True, help="具体触发条件（时间/地点/前置事件）")
    p_if.add_argument("--action", required=True, help="2 分钟内可启动的具体动作")
    p_if.add_argument("--fallback", default="", help="可选：遇到打断时的应对方案")
    p_if.add_argument("--domain", default="work", help="适用领域标签（work/study/code/writing）")
    p_if.add_argument("--json", action="store_true", help="以 JSON 输出")
    p_if.set_defaults(func=cmd_if_then)

    p_park = sub.add_parser("park-loops", help="管理未闭环事项停车场 JSONL（Rule 5）")
    p_park.add_argument("--store", required=True, help="JSONL 存储文件路径")
    p_park.add_argument("--action", choices=["add", "list", "close"], default="list", help="操作类型")
    p_park.add_argument("--id", default="", help="事项 ID（更新或关闭时指定）")
    p_park.add_argument("--task", default="", help="未闭环事项描述")
    p_park.add_argument("--when", default="", help="具体计划处理时间（强烈建议填写）")
    p_park.add_argument("--next-step", default="", help="下一步具体动作")
    p_park.add_argument("--notes", default="", help="补充备注")
    p_park.add_argument("--include-closed", action="store_true", help="list 时包含已关闭项")
    p_park.add_argument("--json", action="store_true", help="以 JSON 输出")
    p_park.set_defaults(func=cmd_park_loops)

    p_tune = sub.add_parser("tune-task", help="调整任务难度与休息时长（Rule 6 + Rule 7）")
    p_tune.add_argument("--task", default="", help="任务名称")
    p_tune.add_argument("--state", choices=["bored", "anxious", "flow", "fatigued"], required=True, help="当前状态")
    p_tune.add_argument("--intensity", choices=["light", "moderate", "heavy"], default="moderate", help="任务强度")
    p_tune.add_argument("--duration-min", type=int, default=45, help="持续工作分钟数")
    p_tune.add_argument("--json", action="store_true", help="以 JSON 输出")
    p_tune.set_defaults(func=cmd_tune_task)

    p_sleep = sub.add_parser("sleep-debt", help="评估慢性睡眠债与主观困倦盲区（Rule 8）")
    p_sleep.add_argument("--avg-hours", type=float, required=True, help="近期每晚平均睡眠小时数")
    p_sleep.add_argument("--consecutive-nights", type=int, required=True, help="持续晚数")
    p_sleep.add_argument("--self-rated-sleepiness", type=int, default=None, help="自评困倦度 1-10（可选）")
    p_sleep.add_argument("--json", action="store_true", help="以 JSON 输出")
    p_sleep.set_defaults(func=cmd_sleep_debt)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
