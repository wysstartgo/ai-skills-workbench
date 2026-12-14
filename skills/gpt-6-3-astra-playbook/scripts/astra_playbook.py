#!/usr/bin/env python3
"""GPT-6.3 Astra Playbook CLI: unified prompt generator, readiness audit, and cost calculator.

Combines high-scale Persistent Mode workflows (@AYi_AInotes) with practical
verification-first prompts and 3-turn iteration rules (@Mileson07).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List


TEMPLATES = {
    "threejs-game": {
        "title": "零外部素材 Blender + Three.js 网页成品（持久模式 ∞）",
        "body": (
            "做一个能在浏览器里直接打开的【{topic}】3D 场景，严禁使用任何外部素材。\n"
            "用 Python 在 Blender 里从零生成全部 3D 模型、纹理与骨骼动画，再交回 Three.js 渲染。\n"
            "环境音效与交互声音也由模型代码实时合成，最终打包成单个可运行 HTML 文件交付。\n"
            "开启持久模式（∞），使用 Clock 工具控制总时长不超过 {hours} 小时，期间持续查看渲染画面与声音自检返工。"
        ),
    },
    "blender-rebuild": {
        "title": "历史/科幻建筑 Blender 3D 世界重建（区分史实与推断）",
        "body": (
            "使用 Blender + Python 脚本从零重建【{topic}】三维可漫游世界。\n"
            "先将图上可确认结构、合理推断部分、无法确认装饰分成三组说明，无依据的颜色/材质给候选方案，严禁杜撰成史实。\n"
            "开启持久模式（∞），最长预算 {hours} 小时，先交 10 秒核心片段验收再渲染 60 秒 1080p/4K 成片。"
        ),
    },
    "qa-screencast": {
        "title": "需求文档 × 录屏 × 聊天记录一致性验收（@Mileson07）",
        "body": (
            "你是第一次跟着我操作【{topic}】的新手用户。请对照需求文档与操作录屏，找出最容易跟丢的一步。\n"
            "逐条列出：需求原句（条款位置）、口播原话、画面内容及起止秒数。\n"
            "把【已演示 / 演示失败 / 没有拍到】严格分开，没拍到的步骤严禁脑补；最后只建议我补录一段（写清起始动作与结束画面）。"
        ),
    },
    "3turn-scene-iterate": {
        "title": "三轮“每次只改一件事”空间/视频精修法（@venturetwins/@Mileson07）",
        "body": (
            "本轮主题：【{topic}】。\n"
            "Turn 1（只搭空间骨架）：按平面图与照片排出路线，先做两个机位给我看，看不清的连接处先提问。\n"
            "Turn 2（锁定镜头，只改材质）：机位确认后锁定结构，只重做地板与墙面质感。\n"
            "Turn 3（最后出片）：材质站稳后再切 9:16 竖屏并配全程同步旁白。每次只改一件事，保留已做对部分。"
        ),
    },
    "under-100kb-html": {
        "title": "单文件 <100KB 纯代码离线交互页（@gabrielchua 极限约束）",
        "body": (
            "做一个能在浏览器离线直接打开的单文件 HTML：【{topic}】。\n"
            "严禁引用外部字体、外部图片、外部脚本或调用生图接口，总文件大小必须严格小于 100000 字节。\n"
            "交付时返回文件、实际字节数，并列出你在断网、点击交互后真实执行过的检查步骤。"
        ),
    },
    "audio-reconstruct": {
        "title": "纯音频先推测、再对原视频（@lawery_rolin/@Mileson07）",
        "body": (
            "针对这段关于【{topic}】的环境音/朗读音频，先只按时间列出你听清的声音。\n"
            "每段给出两种可能来源并注明把握高低，严禁瞎猜人名和地名。\n"
            "如需精准核实，列出第几秒到第几秒分别听到的声音与看到的动作；等我发原视频后再逐项对答案纠偏。"
        ),
    },
    "video-explainer": {
        "title": "原生音视频分析与战术/教学解说成片",
        "body": (
            "我给你一段我有合法使用权的音视频素材，主题为【{topic}】。\n"
            "请同时结合多帧视觉与原生声波分析关键失误、技巧拆解与时间线节点。\n"
            "先只输出分镜剪辑表/最难 10 秒供审核；确认后输出含高亮框、箭头、距离/数据标注、中文口播及原创配乐的成片。"
        ),
    },
    "persistent-goal": {
        "title": "单一目标长程多子代理攻坚（Clock 预算控制）",
        "body": (
            "目标产物：【{topic}】（必须可直接运行或点开验收）。\n"
            "开启持久模式（∞），总工时上限 {hours} 小时（搭配 Clock 工具实时盘点剩余时间）。\n"
            "可拆分子代理分别负责规划建模、渲染/功能测试与缺陷批评，在预算耗尽或全部子代理验收通过之前不要停止。"
        ),
    },
    "custom-gpu-renderer": {
        "title": "C++/Rust 自定义 GPU 渲染器长程成片（@dkundel 6h 范式）",
        "body": (
            "Create a custom renderer in C++ or Rust to render on GPUs for a 40-second cinematic clip of 【{topic}】.\n"
            "Specify exact camera POV, low sunset angle from the left, and physical lens light/reflection behavior.\n"
            "Enable Persistent mode (∞) with a {hours}-hour budget; review rendered frames and fix temporal frame drops."
        ),
    },
    "meeting-triage": {
        "title": "会议纪要三分类待办校准",
        "body": (
            "请整理关于【{topic}】的会议记录，严格拆分成三组：\n"
            "1. 已承诺事项（附负责人与截止时间）\n"
            "2. 附条件推进（写清前置触发条件）\n"
            "3. 未确定待确认（标明缺失的决策人/日期）\n"
            "每条必须附上支持它的原话；只提建议的人禁止写成最终负责人。"
        ),
    },
    "slop-video": {
        "title": "高传播抽象短视频原话样本 (@MatthewBerman)",
        "body": "Make the most AI-slop video you possibly can",
    },
}


@dataclass
class PromptFinding:
    """Readiness check item for GPT-6.3 Astra prompts."""

    severity: str
    rule: str
    message: str


def audit_prompt_text(text: str) -> List[PromptFinding]:
    """Check prompt text against GPT-6.3 Astra operational & verification guardrails."""
    findings: List[PromptFinding] = []
    lowered = text.lower()

    is_3d_or_game = bool(
        re.search(r"(?:three\.js|blender|3d\s*场景|网页游戏|rpg|fps)", lowered)
    )
    if is_3d_or_game and not re.search(r"(?:严禁.*外部素材|零外部素材|zero external asset)", lowered):
        findings.append(
            PromptFinding(
                severity="warn",
                rule="no-external-assets",
                message="检测到 3D/网页游戏需求但未声明“严禁外部素材”，容易生成失效外链贴图或无法单文件运行。",
            )
        )

    is_persistent = bool(re.search(r"(?:持久模式|persistent|∞|24\s*小时|24h)", lowered))
    if is_persistent and not re.search(r"(?:clock|预算|上限|小时|分钟|额度|%|budget)", lowered):
        findings.append(
            PromptFinding(
                severity="error",
                rule="persistent-budget-cap",
                message="启用持久模式 (∞) 必须写死时间或额度上限（如 Clock 预算 / 2 小时 / 2% 额度），防止算力失控跑满。",
            )
        )

    is_lowlevel_sec = bool(
        re.search(r"(?:驱动|driver|内核|kernel|汇编|assembly|抓包|漏洞|渗透|exploit|payload)", lowered)
    )
    if is_lowlevel_sec and not re.search(r"(?:合规|授权|本地测试|防御|authorized|local\s+test)", lowered):
        findings.append(
            PromptFinding(
                severity="warn",
                rule="critical-safety-context",
                message="GPT-6.3 Astra 网安风控评级为 Critical，底层驱动/汇编/排查类 Prompt 建议显式声明“本地授权合规测试”并拆小任务防误杀。",
            )
        )

    has_space = bool(re.search(r"(?:户型|机位|空间|建模|render)", lowered))
    has_material = bool(re.search(r"(?:材质|纹理|texture|地板|墙面)", lowered))
    has_cut = bool(re.search(r"(?:9:16|竖屏|旁白|配音|voiceover|成片)", lowered))
    if has_space and has_material and has_cut and not re.search(r"(?:turn\s*1|先.*确认|每次只改|分.*轮|先交.*再)", lowered):
        findings.append(
            PromptFinding(
                severity="warn",
                rule="one-change-per-turn",
                message="同时要求空间搭建、纹理材质修改与最终竖屏配音成片；建议拆成“先空间→再材质→最后出片”分轮验收（每次只改一件事）。",
            )
        )

    if len(text.strip()) < 15:
        findings.append(
            PromptFinding(
                severity="warn",
                rule="clear-deliverable",
                message="Prompt 过短，若非有意整活，请补充可验收产物形态与不许瞎猜的边界。",
            )
        )
    return findings


def estimate_api_cost(input_k: float, cached_k: float, output_k: float, fast: bool) -> dict:
    """Calculate GPT-6.3 Astra API cost considering the 272K cliff and Fast multiplier."""
    total_context_k = input_k + cached_k
    long_context = total_context_k > 272.0
    in_mult = 2.0 if (long_context or fast) else 1.0
    out_mult_low = 1.5 if (long_context or fast) else 1.0
    out_mult_high = 2.0 if (long_context or fast) else 1.0

    uncached_in_cost = (input_k / 1000.0) * 8.0 * in_mult
    cached_cost = (cached_k / 1000.0) * 0.4 * in_mult
    out_cost_low = (output_k / 1000.0) * 40.0 * out_mult_low
    out_cost_high = (output_k / 1000.0) * 40.0 * out_mult_high

    return {
        "model": "gpt-6.3-astra",
        "total_context_k": round(total_context_k, 2),
        "long_context_cliff_gt_272k": long_context,
        "fast_mode": fast,
        "input_multiplier": in_mult,
        "output_multiplier_range": [out_mult_low, out_mult_high],
        "estimated_usd_min": round(uncached_in_cost + cached_cost + out_cost_low, 4),
        "estimated_usd_max": round(uncached_in_cost + cached_cost + out_cost_high, 4),
        "advice": (
            "已触发 >272K 或 Fast 跳档加价（输入 2×、输出 1.5×~2×）；持久模式长程任务建议优先使用订阅端 3× 额度。"
            if (long_context or fast)
            else "处于标准 <=272K 计费区间（输入 $8/M、缓存 $0.4/M、输出 $40/M）。"
        ),
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="GPT-6.3 Astra Unified Playbook & Guardrail CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prompt = sub.add_parser("prompt", help="Print reusable GPT-6.3 Astra prompt templates")
    p_prompt.add_argument(
        "--template",
        default="all",
        choices=[*TEMPLATES.keys(), "all"],
        help="Template key",
    )
    p_prompt.add_argument("--topic", default="暴雨废墟丧尸城", help="Target scene or topic")
    p_prompt.add_argument("--hours", type=float, default=2.0, help="Persistent mode time budget (hours)")

    p_audit = sub.add_parser("audit-prompt", help="Audit prompt against Astra rules & pitfalls")
    p_audit.add_argument("--text", help="Inline prompt text to check")
    p_audit.add_argument("--file", help="Path to file containing prompt text")
    p_audit.add_argument("--json", action="store_true", help="Output JSON")

    p_cost = sub.add_parser("estimate-cost", help="Estimate API cost and warn on >272K / Fast jump")
    p_cost.add_argument("--input-k", type=float, required=True, help="Uncached input tokens (in K)")
    p_cost.add_argument("--cached-k", type=float, default=0.0, help="Cached input tokens (in K)")
    p_cost.add_argument("--output-k", type=float, required=True, help="Output tokens (in K)")
    p_cost.add_argument("--fast", action="store_true", help="Whether Fast mode is enabled")

    args = parser.parse_args(argv)

    if args.cmd == "prompt":
        keys = list(TEMPLATES.keys()) if args.template == "all" else [args.template]
        for k in keys:
            item = TEMPLATES[k]
            rendered = item["body"].format(topic=args.topic, hours=args.hours)
            print(f"=== [{k}] {item['title']} ===\n{rendered}\n")
        return 0

    if args.cmd == "audit-prompt":
        if args.text:
            text = args.text
        elif args.file:
            p = Path(args.file)
            if not p.is_file():
                print(f"File not found: {p}", file=sys.stderr)
                return 2
            text = p.read_text(encoding="utf-8")
        else:
            print("Provide --text or --file", file=sys.stderr)
            return 2

        findings = audit_prompt_text(text)
        if args.json:
            print(json.dumps([asdict(f) for f in findings], ensure_ascii=False, indent=2))
        elif not findings:
            print("[PASS] Prompt 已包含清晰交付目标与安全/预算/分轮护栏。")
        else:
            print(f"[AUDIT] 发现 {len(findings)} 项提示建议：")
            for f in findings:
                print(f"- [{f.severity.upper()}] ({f.rule}): {f.message}")
        return 1 if any(f.severity == "error" for f in findings) else 0

    if args.cmd == "estimate-cost":
        res = estimate_api_cost(args.input_k, args.cached_k, args.output_k, args.fast)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
