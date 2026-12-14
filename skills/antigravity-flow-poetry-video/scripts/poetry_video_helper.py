#!/usr/bin/env python3
"""Helper CLI for antigravity-flow-poetry-video: prompts, Flow budget math, and FFmpeg mixing."""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from typing import List


STEP_PROMPTS = {
    "1": (
        "Step 1：即梦 CLI 安装与 0.92x 配音+纯乐定长",
        "请用即梦 CLI 处理下面这段逐字稿：【粘贴你的逐字稿】。\n"
        "1. 从音色库里挑最贴合【古诗词意境】的声音配音，要求有感情、有自然停顿；\n"
        "2. 生成一首 70 秒左右的【古琴洞箫】纯音乐（不要带人声歌词）；\n"
        "3. 如果语速太快，将语速微调到 0.92 倍保住原声质感，并在每段切换处垫出 1~2 秒安静留白，控制总时长刚好为【1 分钟 05 秒】，全部下载到本地文件夹。",
    ),
    "2": (
        "Step 2：同一瞬间出 6 种画风盲选",
        "我要做一个【古诗词/意境】短片，请用同一个画面瞬间：【雨刚停，枝头两只小鸟，一只开口鸣叫，另一只侧头听】。\n"
        "用 16:9 横屏画 6 种画风供选择：自然电影感、立体剪纸、透明水彩、二维动画电影、黑白木刻、新中式写意水墨；预留放字留白并制表对比特点。",
    ),
    "natural-cinema": (
        "万能英文写实「自然电影感」主生图提示词",
        "Photorealistic natural cinema still, 16:9 widescreen, shot on 35mm cinema macro lens with shallow depth of field. "
        "Early spring morning in Jiangnan right after rain stops. [Replace scene subject here]. "
        "Soft warm golden morning sunlight filters from the upper left through wet foliage, rim-lighting delicate details against a creamy deep-green natural bokeh background. "
        "Generous clean soft-focus negative space on the left side for vertical poetry text. "
        "Nature documentary realism, authentic optical bokeh, subtle film grain, no AI plastic gloss, no text, no watermark.",
    ),
    "3": (
        "Step 3：锁参考图扩写 5 幕 19 镜多景别分镜",
        "严格保持选中「自然电影感」图的光影和写实质感，结合 5 段文案与配音时长扩写成 19 张 16:9 写实分镜：\n"
        "1. 每一幕内部错排微距、特写、中景、远景；\n"
        "2. 严格保证连戏一致性（例如第 1/2/3/5 幕禁止出现船，仅第 4 幕左岸固定一艘旧木小舟）；\n"
        "3. 画面预留干净留白，方便后期竖排诗句。",
    ),
    "4": (
        "Step 4：Google Flow Veo 3.1-Lite 批量生成",
        "分镜图已拖入 https://labs.google/fx/tools/flow 的「上传的内容」。请用 Veo 3.1 - Lite（16:9、720p、8 秒、x1）批量生成并下载：\n"
        "1. 优先只填「开始」单首帧、「结束」留空；\n"
        "2. 动作克制自然，不要满屏假花瓣雨、不要蜡烛浓烟、不要多飞入无关生物；\n"
        "3. 保留原生环境音。",
    ),
    "5": (
        "Step 5：FFmpeg 免剪辑软件 1080p 24fps 竖排字幕混音",
        "用本机 FFmpeg 按 1080p 24fps 剪辑，禁用 zoompan 改用固定 scale=1920:1080:flags=lanczos：\n"
        "1. 幕内硬切，幕间 0.7 秒淡黑，情绪连贯处 0.6~1.4 秒交叉叠化，片尾留 5 秒纯乐缓缓淡黑；\n"
        "2. 扫描本地宋体字体竖排（从右到左，前三幕靠左留白、后两幕靠右留白），随朗诵逐列淡入淡出；\n"
        "3. 混音：配音 1.18，BGM 0.31 加 sidechaincompress(threshold=0.03:ratio=3.0:attack=80:release=500)，Veo 原生环境音 0.30，最终 alimiter=limit=0.95 导出。",
    ),
}

FLOW_TIERS = {
    "free": {"monthly_usd": 0.0, "daily_pts": 50, "monthly_pts": 0, "cost_per_clip": 10},
    "plus": {"monthly_usd": 4.99, "daily_pts": 50, "monthly_pts": 200, "cost_per_clip": 10},
    "pro": {"monthly_usd": 19.99, "daily_pts": 50, "monthly_pts": 1000, "cost_per_clip": 10},
    "ultra-base": {"monthly_usd": 99.99, "daily_pts": 50, "monthly_pts": 10000, "cost_per_clip": 5},
    "ultra-high": {"monthly_usd": 199.99, "daily_pts": 50, "monthly_pts": 25000, "cost_per_clip": 5},
}


def build_ffmpeg_command(video: str, voice: str, bgm: str, out: str, boost_birdsong: bool) -> str:
    """Build exact FFmpeg command following Elleelledu's non-jitter scale + sidechaincompress spec."""
    bird_chain = (
        "[0:a]volume=0.30,highpass=f=1200,equalizer=f=3800:width_type=h:width=800:g=4[amb];"
        if boost_birdsong
        else "[0:a]volume=0.30[amb];"
    )
    filter_complex = (
        f"[0:v]scale=1920:1080:flags=lanczos,fps=24[vout];"
        f"{bird_chain}"
        f"[1:a]volume=1.18,asplit=2[vmain][vkey];"
        f"[2:a]volume=0.31[bgm_raw];"
        f"[bgm_raw][vkey]sidechaincompress=threshold=0.03:ratio=3.0:attack=80:release=500[bgm_ducked];"
        f"[vmain][bgm_ducked][amb]amix=inputs=3:duration=longest:dropout_transition=2,alimiter=limit=0.95[aout]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", video, "-i", voice, "-i", bgm,
        "-filter_complex", filter_complex,
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        out,
    ]
    return " ".join(shlex.quote(c) for c in cmd)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Antigravity + Google Flow Poetry Video Helper CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prompt = sub.add_parser("prompt", help="Print copy-ready workflow prompts")
    p_prompt.add_argument("--step", default="all", choices=[*STEP_PROMPTS.keys(), "all"])

    p_budget = sub.add_parser("flow-budget", help="Calculate Google Flow Veo 3.1-Lite credit cost")
    p_budget.add_argument("--tier", required=True, choices=list(FLOW_TIERS.keys()))
    p_budget.add_argument("--clips", type=int, default=40, help="Number of 8s clips incl. retries")

    p_ff = sub.add_parser("build-ffmpeg-cmd", help="Print reproducible FFmpeg mastering command")
    p_ff.add_argument("--video", required=True, help="Concatenated 16:9 Veo clip video")
    p_ff.add_argument("--voice", required=True, help="Adjusted 0.92x narration audio")
    p_ff.add_argument("--bgm", required=True, help="Pure instrumental BGM")
    p_ff.add_argument("--out", default="poetry_master_1080p.mp4")
    p_ff.add_argument("--boost-birdsong", action="store_true", help="Enable highpass=1200 + 3.8kHz lift")

    args = parser.parse_args(argv)

    if args.cmd == "prompt":
        keys = list(STEP_PROMPTS.keys()) if args.step == "all" else [args.step]
        for k in keys:
            title, body = STEP_PROMPTS[k]
            print(f"=== [{k}] {title} ===\n{body}\n")
        return 0

    if args.cmd == "flow-budget":
        spec = FLOW_TIERS[args.tier]
        needed = args.clips * spec["cost_per_clip"]
        total_month_pts = spec["monthly_pts"] + spec["daily_pts"] * 30
        print(json.dumps({
            "tier": args.tier,
            "monthly_usd": spec["monthly_usd"],
            "veo_3_1_lite_pts_per_8s_clip": spec["cost_per_clip"],
            "requested_clips": args.clips,
            "credits_needed": needed,
            "daily_free_pts": spec["daily_pts"],
            "monthly_bonus_pts": spec["monthly_pts"],
            "fits_daily_free_alone": needed <= spec["daily_pts"],
            "monthly_bonus_utilization_pct": round((needed / spec["monthly_pts"]) * 100.0, 2) if spec["monthly_pts"] else None,
            "max_monthly_clips_approx": total_month_pts // spec["cost_per_clip"],
        }, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "build-ffmpeg-cmd":
        print(build_ffmpeg_command(args.video, args.voice, args.bgm, args.out, args.boost_birdsong))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
