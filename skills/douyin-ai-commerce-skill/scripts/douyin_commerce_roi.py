#!/usr/bin/env python3
"""
Douyin AI Commerce ROI, Word-Budget, Compliance & Frame-Gate CLI (pure stdlib).
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

HOOK_FORMULAS = [
    {"type": "损失厌恶 / 节点提醒", "template": "【旧价/上个月】的时候你不买，现在好了，【合理活动理由】", "duration_sec": "2.5-3s"},
    {"type": "反常识颠覆", "template": "【某品类】千万别再瞎买【常见错误特征】，一用就踩坑", "duration_sec": "3s"},
    {"type": "错误用法突入", "template": "给你们示范一下【日常痛点】的错误用法，十个人九个都干错了", "duration_sec": "3-4s"},
    {"type": "情绪反转先声", "template": "气死了！/ 服了！花【旧价】买的【旧方案】居然这么坑", "duration_sec": "2-3s"},
    {"type": "教学省钱承诺", "template": "来教你一招，不用【麻烦动作/高额花销】就能解决【痛点】", "duration_sec": "3-4s"},
    {"type": "拦截冲突悬念", "template": "哎等一下！这么好的【物品】你就要扔？我先拿走试试", "duration_sec": "3-4s"},
    {"type": "信息缺口溯源", "template": "听说了吗，【痛点】终于不用【苦力】了，答案就在身后这个厂里", "duration_sec": "3-5s"},
    {"type": "平替盲测对比", "template": "这两个摆一起，你能分出哪个是【高价】买的吗？", "duration_sec": "3s"},
    {"type": "人群精准叫停", "template": "只有两种人不用【具体功能】：一种不在乎，一种还不知道", "duration_sec": "3.5s"},
]

BANNED_RULES = [
    ("最有效", "我个人用下来最省心的一点 / 实测对比明显"),
    ("全网第一", "手头这几款里最趁手 / 跨场景实测表现稳"),
    ("第一", "优先考虑的日常方案（禁用绝对化“第一”排名）"),
    ("永久不坏", "日常高频使用很抗造 / 附质保与售后兜底"),
    ("根治", "换成视觉对比或日常体感描述，禁止医疗效果承诺"),
    ("医疗级", "改为具体工艺/材质/标准编号说明（需与详情页一致）"),
    ("保证瘦", "禁止绝对效果承诺，改为日常搭配体感"),
    ("保证白", "禁止绝对效果承诺，改为视觉清爽感描述"),
    ("100%", "改为“实测中…… / 按产品详情实测数据为准”"),
    ("绝对", "去掉绝对词，绑定可见动作演示（如倒置甩三下无湿印）"),
    ("智商税", "避免拉踩具体竞品，改对比“旧方案/传统普通做法”"),
    ("最后一天", "绑定真实活动规则与有效时间节点，禁止虚假倒计时"),
    ("全网最低", "说明优惠真实来源（节点大促/组合省运费/源头直发）"),
]

FRAME_GATE_ITEMS = [
    "1. 商品轮廓、比例、主颜色与 3 张实拍锚点图一致，无融化/变形/外星文标签",
    "2. 主角五官、发型、衣服与角色表一致，未中途换脸",
    "3. 手部抓握自然，无多指、无穿透杯壁或物体边缘",
    "4. 画面四角与转场边缘无参考拼图白边、黑分割线渗入",
    "5. 口型节奏与单句 8-12 字呼吸切片匹配；卖点黄字≤6字交由剪映后期叠加",
]


def cmd_roi(args: argparse.Namespace) -> dict[str, Any]:
    if args.price <= 0:
        raise ValueError("price must be positive")
    if args.net_margin_pct is not None:
        margin = args.net_margin_pct / 100.0
        net_profit = round(args.price * margin, 2)
    elif args.net_profit is not None:
        net_profit = args.net_profit
        margin = net_profit / args.price
    else:
        raise ValueError("Provide either --net-profit or --net-margin-pct")

    if margin <= 0:
        raise ValueError("Net margin must be > 0 to compute break-even ROI")

    breakeven_roi = round(1.0 / margin, 2)
    target_gmv = round(args.test_budget * breakeven_roi, 2)
    target_orders = round(target_gmv / args.price, 2)
    return {
        "price_rmb": args.price,
        "net_profit_rmb": net_profit,
        "net_margin_pct": round(margin * 100.0, 2),
        "breakeven_roi": breakeven_roi,
        "small_test_budget_rmb": args.test_budget,
        "recommended_test_window_rmb": "100-300 RMB（随心推/千川基础计划）",
        "breakeven_gmv_target_rmb": target_gmv,
        "breakeven_orders_needed": target_orders,
        "pass_action": "过保本线且稳定：保持中间演示段不变，立刻替换 3 个前3s钩子 + 2 套角色表裂变 5 条变体。",
        "fail_action": "明显低于保本线：果断关停，优先排查前3s留存 / 评论购买意图 / 小黄车CTR，换钩子或换品。",
    }


def cmd_word_budget(args: argparse.Namespace) -> dict[str, Any]:
    dur = args.duration
    min_chars = int(round(dur * 5.5))
    max_chars = int(round(dur * 6.5))
    hook_min, hook_max = int(round(3 * 5.5)), int(round(3 * 6.5))
    if args.format == "short-drama":
        close_pct = "35%-40%"
        close_sec = f"{round(dur * 0.35, 1)}s - {round(dur * 0.40, 1)}s"
    else:
        close_pct = "25%"
        close_sec = f"{round(dur * 0.25, 1)}s"
    return {
        "duration_sec": dur,
        "format": args.format,
        "speed_rule": "5.5-6.5 字/秒（单句建议 8-12 字自然呼吸切片）",
        "total_chars_range": f"{min_chars}-{max_chars} 字",
        "first_3s_hook_chars": f"{hook_min}-{hook_max} 字（只说用户身上发生的事，产品第 4-8s 再露主体）",
        "closing_verification_and_cta_share": f"{close_pct}（约 {close_sec}）",
    }


def cmd_compliance_check(args: argparse.Namespace) -> dict[str, Any]:
    text = args.text
    findings = []
    for bad, fix in BANNED_RULES:
        if bad in text:
            findings.append({"matched_term": bad, "suggested_replacement": fix})
    return {
        "checked_length": len(text),
        "risk_count": len(findings),
        "findings": findings,
        "mandatory_reminders": [
            "发布时务必按抖音平台规则勾选「作者声明：内容由 AI 生成」",
            "剧情重构类需在底部增加艺术化重构小字说明",
            "价格与参数需替换为商品详情页真实在售口径",
        ],
    }


def cmd_hooks(_: argparse.Namespace) -> dict[str, Any]:
    return {"count": len(HOOK_FORMULAS), "formulas": HOOK_FORMULAS}


def cmd_frame_gate(_: argparse.Namespace) -> dict[str, Any]:
    return {
        "cost_rule": "480p 草稿逐段试跑（约 $0.014/s）-> 抽帧全部通过再升 1080p；禁止直接 V2V 返工（双向计费）",
        "checklist": FRAME_GATE_ITEMS,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Douyin AI Commerce Skill Helper CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s_roi = sub.add_parser("roi", help="Calculate break-even ROI and test order target")
    s_roi.add_argument("--price", type=float, required=True)
    s_roi.add_argument("--net-profit", type=float)
    s_roi.add_argument("--net-margin-pct", type=float)
    s_roi.add_argument("--test-budget", type=float, default=200.0)
    s_roi.add_argument("--json", action="store_true")

    s_wb = sub.add_parser("word-budget", help="Calculate spoken word budget at 5.5-6.5 chars/sec")
    s_wb.add_argument("--duration", type=int, required=True)
    s_wb.add_argument("--format", choices=["ugc", "short-drama"], default="ugc")
    s_wb.add_argument("--json", action="store_true")

    s_cc = sub.add_parser("compliance-check", help="Scan script draft for Douyin banned/risk terms")
    s_cc.add_argument("--text", required=True)
    s_cc.add_argument("--json", action="store_true")

    s_hk = sub.add_parser("hooks", help="List the 9 opening hook formulas")
    s_hk.add_argument("--json", action="store_true")

    s_fg = sub.add_parser("frame-gate", help="Show the 480p frame sampling checklist")
    s_fg.add_argument("--json", action="store_true")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    res = {
        "roi": cmd_roi,
        "word-budget": cmd_word_budget,
        "compliance-check": cmd_compliance_check,
        "hooks": cmd_hooks,
        "frame-gate": cmd_frame_gate,
    }[args.command](args)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
