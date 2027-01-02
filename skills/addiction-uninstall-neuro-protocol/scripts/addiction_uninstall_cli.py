#!/usr/bin/env python3
"""
《戒瘾式卸载》反成瘾工程 CLI (addiction-uninstall-neuro-protocol)
Pure Python 3 stdlib · Zero third-party dependencies · Supports --json everywhere.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EMOTION_INTERCEPTIONS: dict[str, dict[str, Any]] = {
    "tired": {
        "label": "真疲惫（脑力耗竭）",
        "surgical_action": "闭眼躺平真睡 10–15 分钟（绝不看屏），比躺床上刷 2 小时手机解乏十倍。",
        "transitions": ["泡 5 分钟热水澡", "闭眼听 15 分钟舒缓长播客", "喝一杯温水拉伸肩颈"],
    },
    "stuck": {
        "label": "任务卡壳 / 怕难题（认知摩擦逃避）",
        "surgical_action": "拿便利贴只写下“我现在卡在哪一句话”，然后起身倒杯水，3 分钟后回座只做最小第一步。",
        "transitions": ["倒杯无糖气泡水或黑咖啡", "原地走动 3 分钟不带手机", "白纸涂写拆解草图"],
    },
    "anxious": {
        "label": "孤独 / 焦虑（情绪紧绷）",
        "surgical_action": "默念“我现在有点焦虑”帮前额叶重新接管，倒杯热水出门散步 5 分钟。",
        "transitions": ["出门散步 15 分钟主动接纳轻微无聊", "给信任的朋友打 5 分钟语音", "做 90 秒冲动冲浪扫描胸口体感"],
    },
    "bored": {
        "label": "无聊空档（多巴胺低谷真空）",
        "surgical_action": "绝不硬忍真空！立刻从“零反噬过渡替代清单”选一项低刺激乐子接盘。",
        "transitions": ["翻两页床头纸质书/漫画", "拼 15 分钟乐高或手工", "听一期深度长播客"],
    },
    "lonely": {
        "label": "深夜孤独 / 报复性补偿",
        "surgical_action": "先识别“这是化学戒断反扑不是我很差劲”，用实体感官替代算法喂养。",
        "transitions": ["冲热水澡物理切换状态", "喝无糖气泡水 + 看纸质小说", "给明天的自己写 3 行便签后关灯"],
    },
}

HABIT_SCRIPTS: dict[str, dict[str, str]] = {
    "late-night-scroll": {
        "name": "睡前熬夜刷手机",
        "if_trigger": "晚上 23:00 闹钟响起 / 躺上床手痒想摸手机",
        "then_5s": "立刻把手机插到客厅充电座 + 打开床头纸质书翻两页（15 分钟自然犯困）",
        "morning_guard": "次日醒来前 60 分钟坚决不碰短视频与信息流，守住全天最高多巴胺基线。",
    },
    "short-video": {
        "name": "下班瘫沙发无限划短视频",
        "if_trigger": "下班推门进屋、身体本能想瘫倒在沙发上掏手机",
        "then_5s": "立刻把手机放进玄关充电座 + 先去冲 5 分钟热水澡（物理切换切断惯性）",
        "morning_guard": "22:00 快捷指令切黑白灰阶，剥掉小红点与高饱和封面（吸引力降 60%）。",
    },
    "work-procrastinate": {
        "name": "工作卡壳切网页摸鱼",
        "if_trigger": "面对难题感到烦躁、光标即将点向娱乐网页/手机",
        "then_5s": "立刻拿便利贴写下“卡在哪一句话” + 起身倒杯水，3 分钟后回座只做第一步",
        "morning_guard": "工作时段将手机移至 >20 秒外的抽屉或隔壁房间，并退出娱乐网页登录。",
    },
    "late-snack": {
        "name": "深夜高糖高油暴食/夜宵",
        "if_trigger": "晚上 22:30 后嘴馋想打开外卖软件或翻零食柜",
        "then_5s": "立刻打开冰箱拿一罐冰镇无糖气泡水或一小把原味坚果 + 按 10 分钟冲浪暂停键",
        "morning_guard": "墙 04 库存清零：家里彻底不囤高糖零食，只在超市忍住 10 秒。",
    },
}


def _emit(data: Any, as_json: bool, formatter) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(formatter(data))


def cmd_audit_walls(args: argparse.Namespace) -> None:
    sec = max(0, args.access_seconds)
    walls = [
        {"wall": "墙 01 · 物理隔离（手机移出卧室插客厅 + 实体闹钟）", "passed": bool(args.phone_outside), "fix": "买 20 元实体闹钟，充电线永久移出卧室插在客厅（Δt > 20s），一条规则根治 80% 熬夜。"},
        {"wall": "墙 02 · 视觉降维（定时开启屏幕黑白灰阶）", "passed": bool(args.grayscale_time), "fix": "在手机快捷指令设 22:00 自动切黑白灰阶色彩滤镜，剥掉高饱和封面与小红点，吸引力腰斩 60%。"},
        {"wall": "墙 03 · 入口清空（移出首屏 / 卸载改网页 + 退出登录）", "passed": bool(args.apps_removed), "fix": "把最杀时间的娱乐 App 卸载改网页版并每次退出登录，把无意识点开变成输密码的有意识决定。"},
        {"wall": "墙 04 · 库存清零（家里不囤高糖零食）", "passed": bool(args.snacks_cleared), "fix": "清理书桌与厨房高糖零食库存，把每晚忍 100 次压缩为超市忍 10 秒。"},
    ]
    passed_cnt = sum(1 for w in walls if w["passed"])

    if sec <= 5:
        relapse_prob = "~95%（极高危：0 秒触手可及，大脑自动滑向阻力最小路径）"
    elif sec < 20:
        relapse_prob = "~60%（高危：仍未跨越 20 秒摩擦临界线）"
    elif sec < 60:
        relapse_prob = "~25%（有效下降：已跨过 20 秒障碍断崖）"
    else:
        relapse_prob = "趋近于 0%（顶级护城河：物理跨房间/退出登录双重锁死）"

    missing = [w for w in walls if not w["passed"]]
    payload = {
        "access_seconds": sec,
        "estimated_relapse_probability": relapse_prob,
        "walls_built": f"{passed_cnt} / 4",
        "walls": walls,
        "priority_repairs": [w["fix"] for w in missing],
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== 框架 05 · 20 秒摩擦高墙体检（已建 {d['walls_built']} · 启动耗时 {d['access_seconds']}s）===",
            f"预估冲动破戒概率：{d['estimated_relapse_probability']}\n",
            "【4 道反人性摩擦墙状态】",
        ]
        for w in d["walls"]:
            mark = "✅" if w["passed"] else "❌"
            lines.append(f"  {mark} {w['wall']}")
        if d["priority_repairs"]:
            lines.append("\n【立刻补修清单】")
            lines.extend(f"  {i}. {r}" for i, r in enumerate(d["priority_repairs"], 1))
        else:
            lines.append("\n4 道摩擦高墙已全部就位！记得配合 22:00 黑白灰阶与早晨 60 分钟断高刺激。")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_trigger_script(args: argparse.Namespace) -> None:
    hab = HABIT_SCRIPTS.get(
        args.habit,
        {
            "name": args.habit,
            "if_trigger": f"高危时段刚萌生执行【{args.habit}】的冲动",
            "then_5s": "立刻把诱惑源放到 20 秒以外 + 5 秒内启动低刺激物理动作（起身倒水/翻开纸质书）",
            "morning_guard": "醒来前 60 分钟断高刺激，并保持 15 分钟轻微无聊配额。",
        },
    )
    emo = EMOTION_INTERCEPTIONS[args.emotion]
    payload = {
        "habit": hab["name"],
        "emotion_root": emo["label"],
        "step1_name_emotion": f"把手停在半空默念：“我现在不是想做【{hab['name']}】，我只是【{emo['label']}】。”",
        "step2_if_then_circuit": {
            "IF": hab["if_trigger"],
            "THEN_within_5s": hab["then_5s"],
        },
        "step3_surgical_emotion_relief": emo["surgical_action"],
        "step4_urge_surfing_90s": "若仍手痒：按 10 分钟暂停键 → 盯住胸口/手指体感 → 旁观 90 秒波峰在 3–10 分钟内自然退潮。",
        "step5_transition_replacement_menu": emo["transitions"],
        "baseline_guard": hab["morning_guard"],
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== 情绪触发解剖 + If-Then 应急电路 + 过渡替代包 ===",
            f"卸载靶标：{d['habit']}  |  3 秒底层情绪：{d['emotion_root']}\n",
            f"1) 命名情绪夺回前额叶：{d['step1_name_emotion']}",
            f"2) 贴在现场的 5 秒 If-Then 脚本：",
            f"   - 如果：{d['step2_if_then_circuit']['IF']}",
            f"   - 立刻：{d['step2_if_then_circuit']['THEN_within_5s']}",
            f"3) 精准对症安抚情绪：{d['step3_surgical_emotion_relief']}",
            f"4) 90 秒冲动冲浪兜底：{d['step4_urge_surfing_90s']}",
            f"5) 前 14 天零反噬过渡替代清单：{' / '.join(d['step5_transition_replacement_menu'])}",
            f"6) 基线防护：{d['baseline_guard']}",
        ]
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_reward_update(args: argparse.Namespace) -> None:
    sens = [s.strip() for s in args.sensations.split(",") if s.strip()]
    delta = args.real_score - args.fantasy_score
    disenchanted = args.real_score <= 0 or delta <= -40
    verdict = (
        "缓存估值已崩盘！大脑眶额皮层已亲眼看穿「其实不好玩」，请立刻停留 30 秒把这种干涩余味刻进新缓存。"
        if disenchanted
        else "仍有残留幻想溢价：下次发生时禁止麻木走神，每 5 分钟大声追问“我现在更开心了还是更累了？”"
    )
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "habit": args.habit,
        "cached_fantasy_score": args.fantasy_score,
        "real_sensory_score": args.real_score,
        "valuation_drop": delta,
        "real_sensations": sens,
        "disenchanted": disenchanted,
        "verdict": verdict,
    }
    if args.store:
        p = Path(args.store)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
        record["stored_to"] = str(p)

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== 框架 04 · 奖赏实时祛魅重估（Judson Brewer 模型）===",
            f"目标行为：{d['habit']}",
            f"过期缓存幻想分：{d['cached_fantasy_score']:+d}  →  清醒实测体感分：{d['real_sensory_score']:+d}（落差：{d['valuation_drop']:+d}）",
            f"真实身体余味：{', '.join(d['real_sensations']) or '未填'}",
            f"判定与动作：{d['verdict']}",
        ]
        if d.get("stored_to"):
            lines.append(f"已写入祛魅日志：{d['stored_to']}")
        return "\n".join(lines)

    _emit(record, args.json, fmt)


def cmd_win_rate(args: argparse.Namespace) -> None:
    total = max(1, args.total_days)
    succ = max(0, min(total, args.success_days))
    rate = round((succ / total) * 100.0, 1)
    misses = max(0, args.consecutive_misses)

    if misses >= 2:
        alert = "🚨 警报：已连续失守 >= 2 天（新旧习惯重启临界）！立刻停下自责，当工程报错排查：哪道 20 秒摩擦墙松了？今晚必须单点回轨！"
    elif misses == 1:
        alert = "⚠️ 第 1 次意外破戒（破窗分叉口）：严禁启动“反正破功了爽个够”完美主义陷阱！记下漏防触发点，明天全部精力押在次日回轨（永不连败 2 天）。"
    else:
        alert = "✅ 稳定在轨：继续死守“永不连败 2 天”底线，用月度胜率复利推进。"

    grade = (
        "巨大胜利（≥ 80%，彻底摆脱断签清零脆弱心态）"
        if rate >= 80.0
        else ("稳步爬坡（60%–79%，重点加固最高危 1 个时段）" if rate >= 60.0 else "摩擦墙不足（< 60%，立刻补齐 4 道物理墙与过渡替代清单）")
    )
    payload = {
        "success_days": succ,
        "total_days": total,
        "monthly_win_rate_pct": rate,
        "grade": grade,
        "consecutive_misses": misses,
        "broken_window_protocol": alert,
    }

    def fmt(d: dict[str, Any]) -> str:
        return "\n".join([
            f"=== 框架 08 · 破窗免疫月度胜率报告 ===",
            f"月度胜率：{d['success_days']} / {d['total_days']} 天 = {d['monthly_win_rate_pct']}%  |  评级：{d['grade']}",
            f"连续失守天数：{d['consecutive_misses']} 天",
            f"防崩溃处方：{d['broken_window_protocol']}",
        ])

    _emit(payload, args.json, fmt)


def cmd_roadmap_30d(args: argparse.Namespace) -> None:
    day = max(1, min(30, args.day))
    if day <= 3:
        phase = "第 1–3 天 · 急性手痒期"
        symptom = "基底核条件反射最强，睡前/下班手会不受控想找旧刺激。"
        strategy = "绝不考验自觉！100% 依赖 4 道 20 秒摩擦高墙硬挡 + 5 秒 If-Then 脚本强制切物理场景。"
        handoff = "尚未到加新习惯时机，先把唯一头号累赘的插头拔牢。"
    elif day <= 14:
        phase = "第 4–14 天 · 多巴胺低谷期（最易放弃窗口）"
        symptom = "受体仍在下调恢复中，会觉得干啥都没意思、隐隐烦躁空虚。"
        strategy = "严禁硬忍真空！放开使用“零反噬过渡替代清单”（听长播客、泡澡、散步、无糖气泡水、纸质书），并用 90 秒冲浪渡过波峰。"
        handoff = "看清低落是化学复位过程，熬过第 14 天即迎拐点。"
    elif day <= 21:
        phase = "第 15–21 天 · 感知回暖期"
        symptom = "多巴胺受体开始上调修复，专注力明显恢复，看书、聊天、运动重新变得有滋味。"
        strategy = "逐步把部分过渡娱乐切换为小剂量复利活动（跑出汗、读 20 页书、写一段输出），继续死守永不连败 2 天。"
        handoff = "准备从姐妹篇《上瘾式学习》挑 1 个好奇心锚点谜题预热。"
    else:
        phase = "第 22–30 天 · 基线复位完成"
        symptom = "自动渴求基本消失，大脑彻底脱离廉价高刺激绑架，进入免自律态。"
        strategy = "完成身份底层重写（每次克制都是给新身份投票），将空出的黄金时段正式移交复利系统。"
        handoff = "🚀 立刻启动姐妹篇《上瘾式学习》（addictive-learning-neuro-architecture），给好习惯装油门！"

    payload = {
        "target_habit": args.habit,
        "current_day": day,
        "phase": phase,
        "symptom": symptom,
        "core_strategy": strategy,
        "identity_mantra": args.identity,
        "sister_skill_handoff": handoff,
        "master_formula": "戒断成功率 = f(物理摩擦阻力 μ × 实时觉察度 A × 身份认同 I)",
    }

    def fmt(d: dict[str, Any]) -> str:
        return "\n".join([
            f"=== 框架 09 & 10 · 30 天神经基线重启导航（Day {d['current_day']} / 30）===",
            f"唯一卸载靶标：{d['target_habit']}（铁律：一次只卸载 1 个头号累赘）",
            f"当前阶段：{d['phase']}",
            f"典型体感：{d['symptom']}",
            f"阶段策略：{d['core_strategy']}",
            f"身份宣言：{d['identity_mantra']}",
            f"双篇接轨：{d['sister_skill_handoff']}",
        ])

    _emit(payload, args.json, fmt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="addiction_uninstall_cli.py",
        description="《戒瘾式卸载》10 套反成瘾工程工具（纯 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_w = sub.add_parser("audit-walls", help="体检 4 道 20 秒摩擦高墙并测算破戒概率")
    p_w.add_argument("--access-seconds", type=int, default=3, help="拿到坏习惯诱惑源所需秒数")
    p_w.add_argument("--phone-outside", action="store_true", help="墙 01：手机睡前是否已移出卧室插客厅")
    p_w.add_argument("--grayscale-time", default="", help="墙 02：黑白灰阶自动开启时间（如 22:00）")
    p_w.add_argument("--apps-removed", action="store_true", help="墙 03：娱乐 App 是否移出首屏/改网页并退登")
    p_w.add_argument("--snacks-cleared", action="store_true", help="墙 04：家里是否已清空高糖囤货零食")
    p_w.add_argument("--json", action="store_true")
    p_w.set_defaults(func=cmd_audit_walls)

    p_t = sub.add_parser("trigger-script", help="生成情绪解剖 + 5 秒 If-Then 应急脚本 + 过渡替代清单")
    p_t.add_argument("--habit", default="late-night-scroll", help="late-night-scroll|short-video|work-procrastinate|late-snack|自定义")
    p_t.add_argument("--emotion", default="tired", choices=["tired", "stuck", "anxious", "bored", "lonely"])
    p_t.add_argument("--json", action="store_true")
    p_t.set_defaults(func=cmd_trigger_script)

    p_r = sub.add_parser("reward-update", help="奖赏实时祛魅重估（过期幻想分 vs 清醒真实体感分）")
    p_r.add_argument("--habit", required=True, help="待祛魅坏习惯行为")
    p_r.add_argument("--fantasy-score", type=int, default=85, help="大脑过期缓存幻想分（如 88）")
    p_r.add_argument("--real-score", type=int, default=-45, help="清醒觉察实测体感分（如 -45）")
    p_r.add_argument("--sensations", default="眼干,脑袋发木,空虚", help="逗号分隔的真实身体余味")
    p_r.add_argument("--store", default="", help="可选：追加写入 JSONL 祛魅日志路径")
    p_r.add_argument("--json", action="store_true")
    p_r.set_defaults(func=cmd_reward_update)

    p_wr = sub.add_parser("win-rate", help="破窗免疫月度胜率记分与永不连败 2 天防崩检测")
    p_wr.add_argument("--success-days", type=int, required=True, help="本月已达标天数")
    p_wr.add_argument("--total-days", type=int, default=30, help="统计总天数（默认 30）")
    p_wr.add_argument("--consecutive-misses", type=int, default=0, help="当前连续失守天数")
    p_wr.add_argument("--json", action="store_true")
    p_wr.set_defaults(func=cmd_win_rate)

    p_rm = sub.add_parser("roadmap-30d", help="查询 30 天神经基线重启阶段与《上瘾式学习》接轨策略")
    p_rm.add_argument("--habit", default="睡前刷手机", help="当前唯一头号卸载目标")
    p_rm.add_argument("--day", type=int, default=1, help="当前处于第几天 (1–30)")
    p_rm.add_argument("--identity", default="我是个把注意力留给重要事情的人", help="核心身份宣言")
    p_rm.add_argument("--json", action="store_true")
    p_rm.set_defaults(func=cmd_roadmap_30d)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
