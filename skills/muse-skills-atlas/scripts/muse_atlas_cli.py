#!/usr/bin/env python3
"""
Muse Skills & Playbooks Atlas CLI (pure Python stdlib).

Offline query, roadmap, prompt generator, and architecture guardrail checker
for all 134 open-source skills + 21 open-source plugins (155 entries).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
INDEX_PATH = SKILL_DIR / "references" / "muse-skills-index.json"

ROADMAP = [
    {
        "day": 1,
        "title": "规则与基础管线建基",
        "actions": [
            "挑选视频与内容类基础 SKILL.md 粘贴至 Muse 并用唤醒口令激活",
            "配置 AGENTS.md 获取规则（读 X 走 FxTwitter / 抓取走 Firecrawl / 网页转文本加 Jina Reader 前缀）",
            "接入 gemini-api-cli 扩展多模态能力",
        ],
    },
    {
        "day": 2,
        "title": "数据采集与本地中文生活包",
        "actions": [
            "安装 Scrapling 实现动态网页抓取并导出 Markdown + 表格",
            "按需导入 jasonbitsmith/muse-skills 国内生活技能包（京东保价/12306候补/账单分类）",
        ],
    },
    {
        "day": 3,
        "title": "跑通 10 秒成品短视频闭环",
        "actions": [
            "脚本分镜（muse-video-skill / Storyboard）-> 提示词（muse-video-prompt-skill）",
            "配音字幕（OpenAI speech / WhisperX）-> 自动精剪打包（Concat / FFmpeg / Remotion）",
        ],
    },
    {
        "day": 4,
        "title": "安卓手机 + 魔搭 192G MI300X 跑 ComfyUI 短剧",
        "actions": [
            "到 modelscope.cn/events/247 领 100 小时 MI300X 算力（截止 2026-12-31）",
            "先在免费 8C32G CPU 环境将 ComfyUI + Qwen-Image + Wan2.2 备好于 /mnt/workspace",
            "错峰开卡后绝不直接运行官方 requirements（避免覆盖 ROCm PyTorch）",
            "手机浏览器设电池「无限制」+ 后台锁，牢记 10h 上限与 1h 闲置关机",
        ],
    },
    {
        "day": 5,
        "title": "云端中转 + 本地住宅网络错峰分发",
        "actions": [
            "部署 cloudflare-r2-fileshare（绑定 R2+KV、设置鉴权 Token、开 24h 自动销毁）",
            "配置 Muse 每日定时推送成品+封面+配置文件至 R2",
            "本地提前 5 分钟拉回，再用 PostFlow 在住宅网络错开 10-15 分钟多平台发布",
        ],
    },
]

STACK_CHECKS = {
    "192g": {
        "hardware": "AMD Instinct MI300X (192GB VRAM / 240GB RAM)",
        "apply_url": "https://modelscope.cn/events/247",
        "deadline": "2026-12-31",
        "quota_hours": 100,
        "critical_warning": "绝不要在 MI300X 实例直接运行官方 requirements.txt，会覆盖 ROCm 版 PyTorch",
        "hard_limits": ["单次运行最长 10 小时", "闲置 1 小时自动关机", "文件必须存于 /mnt/workspace 才不丢失"],
    },
    "distribution": {
        "topology": "Muse 云端定时生产 -> Cloudflare R2 FileShare (24h TTL) -> 本地提前5分钟拉取 -> PostFlow 住宅网络分发",
        "redlines": [
            "国内强风控平台（抖音/小红书/视频号）绝不在云端机房 IP 浏览器登录",
            "视频号等登录态仅维持约 1 天多，每隔 1-2 天需本地重新扫码续期",
            "仅使用最小权限 API Token，禁止交付主账号密码；多平台发布错峰 10-15 分钟",
        ],
    },
    "chat": {
        "tools": ["MuseConnect (Docker -> QQ/飞书/钉钉/Telegram/Discord)", "muse-cli (CLI 引擎集成脚本/Cron)"],
        "redlines": ["均为调用账号凭证的非官方第三方接入", "上线前必须先用备用小号隔离测试"],
    },
}


def load_index() -> list[dict[str, Any]]:
    return json.loads(INDEX_PATH.read_text(encoding="utf-8"))


def cmd_summary(_: argparse.Namespace) -> dict[str, Any]:
    items = load_index()
    by_cat: dict[str, dict[str, int]] = {}
    by_source: dict[str, int] = {}
    for it in items:
        cat = it["category"]
        by_cat.setdefault(cat, {"skill": 0, "plugin": 0, "total": 0})
        by_cat[cat][it["kind"]] += 1
        by_cat[cat]["total"] += 1
        by_source[it["source"]] = by_source.get(it["source"], 0) + 1
    return {
        "total": len(items),
        "skills": sum(1 for i in items if i["kind"] == "skill"),
        "plugins": sum(1 for i in items if i["kind"] == "plugin"),
        "by_category": by_cat,
        "by_source": by_source,
    }


def cmd_search(args: argparse.Namespace) -> dict[str, Any]:
    items = load_index()
    if args.category:
        items = [i for i in items if args.category.lower() in i["category"].lower()]
    if args.kind:
        items = [i for i in items if i["kind"] == args.kind]
    if args.source:
        items = [i for i in items if i["source"] == args.source]
    if args.query:
        q = args.query.lower()
        items = [
            i for i in items
            if q in i["title"].lower() or q in i["description"].lower() or q in i["url"].lower()
        ]
    limited = items[: args.limit]
    return {"matched_total": len(items), "returned": len(limited), "items": limited}


def cmd_roadmap(args: argparse.Namespace) -> dict[str, Any]:
    if args.day is not None:
        days = [d for d in ROADMAP if d["day"] == args.day]
        return {"days": days}
    return {"days": ROADMAP}


def cmd_prompt(args: argparse.Namespace) -> dict[str, Any]:
    if args.mode == "awake":
        task = args.task or "[你的任务]"
        return {
            "mode": "awake",
            "prompt": f"记住这条技能，以后我每次让你做{task}时都按它来做。",
        }
    return {
        "mode": "lazy-audit",
        "prompt": (
            "深度读取以上 134 条开源 skill 和 21 个开源插件的 SKILL.md 与脚本逻辑，"
            "严格排查安全与密钥风险，把依赖 Codex CLI 或本地终端的功能全部无缝适配为你自身的工具和沙盒环境，"
            "按需安装并完成全套验收测试！"
        ),
    }


def cmd_check_stack(args: argparse.Namespace) -> dict[str, Any]:
    return {"mode": args.mode, "guidance": STACK_CHECKS[args.mode]}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Muse Skills & Playbooks Atlas CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s_sum = sub.add_parser("summary", help="Show category and source totals")
    s_sum.add_argument("--json", action="store_true")

    s_sch = sub.add_parser("search", help="Search the 155 skills and plugins index")
    s_sch.add_argument("--query", default="")
    s_sch.add_argument("--category", default="")
    s_sch.add_argument("--kind", choices=["skill", "plugin"])
    s_sch.add_argument("--source", choices=["matheusceltic", "openai", "github", "spec"])
    s_sch.add_argument("--limit", type=int, default=20)
    s_sch.add_argument("--json", action="store_true")

    s_rd = sub.add_parser("roadmap", help="Show 5-day onboarding roadmap")
    s_rd.add_argument("--day", type=int, choices=[1, 2, 3, 4, 5])
    s_rd.add_argument("--json", action="store_true")

    s_pr = sub.add_parser("prompt", help="Generate Muse skill activation or lazy audit prompt")
    s_pr.add_argument("--mode", choices=["awake", "lazy-audit"], default="awake")
    s_pr.add_argument("--task", default="")
    s_pr.add_argument("--json", action="store_true")

    s_cs = sub.add_parser("check-stack", help="Inspect setup order and redlines for advanced stacks")
    s_cs.add_argument("--mode", choices=["192g", "distribution", "chat"], required=True)
    s_cs.add_argument("--json", action="store_true")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    res = {
        "summary": cmd_summary,
        "search": cmd_search,
        "roadmap": cmd_roadmap,
        "prompt": cmd_prompt,
        "check-stack": cmd_check_stack,
    }[args.command](args)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
