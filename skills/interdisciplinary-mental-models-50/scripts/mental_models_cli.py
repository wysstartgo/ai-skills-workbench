#!/usr/bin/env python3
"""
Interdisciplinary Mental Models (50 Weapons) CLI (pure Python stdlib).

Subcommands:
- catalog: Browse any of the 10 models and their 5 lessons (01-50)
- search: Search across all 50 mental model weapons and chart insights
- rule72: Compounding doubling time and multi-decade multiplier (Model #04)
- barbell: 85/15 barbell + 20% safety margin capacity allocator (Model #05)
- bayesian: Posterior probability updater from base rate + evidence likelihood ratio (Model #08)
- decide: Cross-model decision audit (opportunity cost, 10-10-10, pre-mortem, leverage)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = SKILL_DIR / "references" / "mental-models-50.json"


def load_models() -> list[dict[str, Any]]:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def cmd_catalog(args: argparse.Namespace) -> dict[str, Any]:
    models = load_models()
    if args.model is not None:
        models = [m for m in models if m["id"] == args.model]
    return {"model_count": len(models), "models": models}


def cmd_search(args: argparse.Namespace) -> dict[str, Any]:
    models = load_models()
    q = args.query.lower()
    hits = []
    for m in models:
        m_match = q in m["name_zh"].lower() or q in m["name_en"].lower() or q in m["core_idea"].lower()
        for l in m["lessons"]:
            if m_match or q in l["title"].lower() or q in l["body"].lower() or q in l["chart"].lower():
                hits.append(
                    {
                        "model_id": m["id"],
                        "model": m["name_zh"],
                        "global_no": l["global"],
                        "title": l["title"],
                        "body": l["body"],
                        "chart": l["chart"],
                    }
                )
    return {"query": args.query, "hit_count": len(hits), "hits": hits}


def cmd_rule72(args: argparse.Namespace) -> dict[str, Any]:
    r = args.rate
    if r <= 0:
        raise ValueError("Annual rate (%) must be positive")
    doubling_years = round(72.0 / r, 2)
    mult_10 = round((1.0 + r / 100.0) ** 10, 2)
    mult_20 = round((1.0 + r / 100.0) ** 20, 2)
    mult_30 = round((1.0 + r / 100.0) ** 30, 2)
    return {
        "model": "04 · 复利效应 (Rule of 72)",
        "annual_rate_pct": r,
        "doubling_years_approx": doubling_years,
        "multiplier_10y": mult_10,
        "multiplier_20y": mult_20,
        "multiplier_30y": mult_30,
        "rule_warning": "复利第一铁律：永不清零（绝不要在任何一年乘以 0）。",
    }


def cmd_barbell(args: argparse.Namespace) -> dict[str, Any]:
    res: dict[str, Any] = {"model": "05 · 反脆弱 (85/15 杠铃 + 20% 安全冗余)"}
    if args.total_capital is not None:
        safe = round(args.total_capital * 0.85, 2)
        convex = round(args.total_capital * 0.15, 2)
        res["capital"] = {
            "total": args.total_capital,
            "safe_floor_85pct": safe,
            "asymmetric_convex_15pct": convex,
            "middle_trap_allocation": 0,
        }
    if args.weekly_hours is not None:
        active = round(args.weekly_hours * 0.80, 1)
        buffer = round(args.weekly_hours * 0.20, 1)
        res["time_margin"] = {
            "weekly_hours": args.weekly_hours,
            "routine_max_80pct": active,
            "antifragile_reserve_20pct": buffer,
        }
    return res


def cmd_bayesian(args: argparse.Namespace) -> dict[str, Any]:
    prior = args.prior
    lr = args.likelihood_ratio
    if not (0.0 < prior < 1.0):
        raise ValueError("prior must be strictly between 0 and 1 (e.g. 0.30)")
    if lr <= 0.0:
        raise ValueError("likelihood-ratio must be positive")
    prior_odds = prior / (1.0 - prior)
    post_odds = prior_odds * lr
    post = round(post_odds / (1.0 + post_odds), 4)
    return {
        "model": "08 · 贝叶斯更新 (Bayesian Updating)",
        "label": args.label,
        "prior_base_rate_pct": round(prior * 100, 2),
        "likelihood_ratio": lr,
        "posterior_probability_pct": round(post * 100, 2),
        "delta_pct_points": round((post - prior) * 100, 2),
        "disproof_prompt": "下一步主动找 2 条最有可能推翻当前判断的反向证据，并设计最小实测。",
    }


def cmd_decide(args: argparse.Namespace) -> dict[str, Any]:
    buy_back_worth = None
    if args.hourly_rate is not None and args.outsource_cost is not None:
        net_gain = round(args.hourly_rate - args.outsource_cost, 2)
        buy_back_worth = {
            "target_hourly_rate": args.hourly_rate,
            "outsource_cost": args.outsource_cost,
            "net_value_saved_per_hour": net_gain,
            "verdict": "BUY_TIME_IMMEDIATELY" if net_gain > 0 else "DO_IT_OR_ELIMINATE",
        }
    perm_map = {
        "code+content": "OPT_HIGH (无许可零边际杠杆，下有底上无限)",
        "capital": "MID (需融资门槛，忌高息债务加错方向)",
        "labor": "MID_HIGH_FRICTION (管人高内耗，非首选)",
        "time-only": "LOW_CAP (纯卖时间天花板锁死在 24 小时)",
    }
    return {
        "decision": args.decision,
        "model_01_first_principles": "剥掉默认前提，检查砍掉 90% 预算/时间后唯一必须保住的灵魂步骤。",
        "model_02_10_10_10": {
            "10_minutes": args.second_order_10m or "UNSPECIFIED",
            "10_months": args.second_order_10mo or "UNSPECIFIED",
            "10_years": args.second_order_10y or "UNSPECIFIED",
        },
        "model_03_04_downside_floor": args.worst_loss or "MISSING_WORST_CASE",
        "model_07_buy_back_time": buy_back_worth,
        "model_09_leverage_assessment": perm_map[args.leverage_type],
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="50 Interdisciplinary Mental Models CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s_cat = sub.add_parser("catalog", help="List models or inspect one model (1..10)")
    s_cat.add_argument("--model", type=int, choices=list(range(1, 11)))
    s_cat.add_argument("--json", action="store_true")

    s_sch = sub.add_parser("search", help="Search all 50 mental model weapons")
    s_sch.add_argument("--query", required=True)
    s_sch.add_argument("--json", action="store_true")

    s_72 = sub.add_parser("rule72", help="Compute Rule of 72 doubling years & compounding multipliers")
    s_72.add_argument("--rate", type=float, required=True)
    s_72.add_argument("--json", action="store_true")

    s_bb = sub.add_parser("barbell", help="Calculate 85/15 barbell split and 20% safety margin")
    s_bb.add_argument("--total-capital", type=float)
    s_bb.add_argument("--weekly-hours", type=float)
    s_bb.add_argument("--json", action="store_true")

    s_by = sub.add_parser("bayesian", help="Update prior base rate with new evidence likelihood ratio")
    s_by.add_argument("--prior", type=float, required=True)
    s_by.add_argument("--likelihood-ratio", type=float, required=True)
    s_by.add_argument("--label", default="Decision Belief")
    s_by.add_argument("--json", action="store_true")

    s_dc = sub.add_parser("decide", help="Cross-model structured decision audit")
    s_dc.add_argument("--decision", required=True)
    s_dc.add_argument("--hourly-rate", type=float)
    s_dc.add_argument("--outsource-cost", type=float)
    s_dc.add_argument("--worst-loss", default="")
    s_dc.add_argument("--second-order-10m", default="")
    s_dc.add_argument("--second-order-10mo", default="")
    s_dc.add_argument("--second-order-10y", default="")
    s_dc.add_argument("--leverage-type", choices=["code+content", "capital", "labor", "time-only"], default="code+content")
    s_dc.add_argument("--json", action="store_true")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    res = {
        "catalog": cmd_catalog,
        "search": cmd_search,
        "rule72": cmd_rule72,
        "barbell": cmd_barbell,
        "bayesian": cmd_bayesian,
        "decide": cmd_decide,
    }[args.command](args)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
