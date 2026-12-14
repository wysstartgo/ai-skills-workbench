#!/usr/bin/env python3
"""Zero-Cost Google Pro Digital Human CLI: quota calculator, script timing check, and prompt templates."""

from __future__ import annotations

import argparse
import re
import sys

TIERS = {
    "pro": {"label": "Google AI Pro ($20/mo)", "flow_credits": 1000, "colab_units": 200},
    "ultra100": {"label": "Google AI Ultra ($100/mo)", "flow_credits": 10000, "colab_units": 1000},
    "ultra200": {"label": "Google AI Ultra ($200/mo)", "flow_credits": 25000, "colab_units": 2000},
}


def cmd_quota(tier: str, mode: str) -> int:
    cfg = TIERS[tier]
    fc = cfg["flow_credits"]
    cu = cfg["colab_units"]

    if mode == "cn":
        segs_flow = fc // 24
        segs_colab = int(cu // 2.0)
        segs = min(segs_flow, segs_colab)
        bottleneck = "Flow 积分 (24/8s)" if segs_flow <= segs_colab else "Colab 单元 (~2/8s)"
    else:
        segs = fc // 8
        bottleneck = "Flow 积分 (8/8s)"

    mins_avatar = round(segs * 8 / 60, 1)
    # Typical talking-head video only shows digital human ~30% of runtime alongside screen/b-roll
    mins_edited = round(mins_avatar / 0.3, 1)
    print(f"Plan: {cfg['label']} | Route: {'中文定制原声 4 步' if mode == 'cn' else '英文虚拟形象 3 步'}")
    print(f"Monthly Pool: {fc} Flow credits + {cu} Colab units")
    print(f"Max 8s Segments: ~{segs} clips (Bottleneck: {bottleneck})")
    print(f"Pure On-Camera Duration: ~{mins_avatar} min/mo")
    print(f"Combined with 70% Screen/B-Roll Cuts: ~{mins_edited} min finished videos/mo")
    return 0


def cmd_check_script(line: str) -> int:
    clean = line.strip()
    cn_chars = len(re.findall(r"[\u4e00-\u9fff]", clean))
    en_words = len(re.findall(r"[A-Za-z0-9']+", clean))
    # Normal speaking rate: ~4.2 CN chars/sec, ~2.6 EN words/sec
    est_sec = round(cn_chars / 4.2 + en_words / 2.6, 2)
    status = "PASS (fits 8s window comfortably)" if est_sec <= 7.5 else "TOO_LONG (split into multiple 8s segments!)"
    print(f"Line ({len(clean)} chars): ~{cn_chars} CN chars + {en_words} EN words -> est {est_sec}s [{status}]")
    return 0 if est_sec <= 7.5 else 1


def cmd_prompt(args: argparse.Namespace) -> int:
    if args.ptype == "casting":
        print(
            f"""Generate one image of the SAME real person as in the reference photo, strictly following this JSON spec. Keep identity unmistakable (same face shape, eyes, nose, mouth, ears, hairline, {args.glasses}).
{{"critical_constraints": [
 "IDENTITY: exactly the person in the reference photo, not a lookalike",
 "SKIN: real skin texture with visible pores, natural, mild under-eye shadow only, no heavy wrinkles emphasis",
 "TEXT: no text, captions, logos or app interface anywhere; {args.outfit} without print",
 "PHONE: no phone, microphone, tripod or second device visible",
 "EXPRESSION: mouth closed, relaxed slight smile, calm eyes, intensity 4 of 10",
 "MEDIUM: must read as an unretouched phone video frame grab",
 "HANDS: both hands below frame, nothing covering the face or chin"],
"negative_prompt": ["8K, oversharpened, HDR, airbrushed, plastic skin, waxy, doll face", "motion blur, mouth open, hand in front of face, microphone", "text, captions, watermark"],
"scene": "{args.scene}",
"camera": "vertical 9:16 phone front camera at eye level, about 60 cm away, medium close-up from mid-chest up"}}"""
        )
        return 0

    line = args.line or "会员每个月送的积分，其实能直接做数字人。今天我就用谷歌全家桶，给大家跑一遍。"
    if args.ptype == "flow-cn":
        print(
            f"Vertical 9:16 phone selfie talking-head video, one continuous shot. The person from the first frame sits in {args.scene} and talks directly to the phone front camera like a casual Chinese creator vlog, relaxed and genuine, medium pace, with a small natural smile and one easy hand gesture rising into frame. Natural casual Mandarin Chinese voice, warm, conversational, with tiny natural pauses between phrases. The person says exactly, in Mandarin Chinese: {line} The speaker says the line exactly once, word for word, nothing added, then smiles and holds still. Static phone framing with tiny natural micro-movements, real skin, no beauty filter, natural room sound only. Absolutely no text, no captions, no subtitles, no watermark, no background music."
        )
        return 0

    if args.ptype == "flow-en":
        en_line = args.line or "Your Google AI Pro plan already gives you enough credits to make a digital human. Today I'll show you how."
        print(
            f"Vertical 9:16 phone selfie talking-head video, one continuous shot. The person from the first frame sits in {args.scene} and speaks warmly to the phone camera with a light Asian accent, relaxed and conversational. The person says exactly, in English: {en_line} Says the line once, then smiles and holds still. Real skin, no beauty filter, natural room sound only. No text, no captions, no subtitles, no watermark."
        )
        return 0

    print(
        f"""我有一个 Google AI Pro 会员，Colab 命令行已经登录。请在 Colab 上帮我完成数字人的"换声 + 对口型"：

输入：
- Flow 生成的数字人视频：<本地MP4路径>（台词：{line}）
- 我的原声 10 秒：<本地WAV路径>

步骤：
1. 申请 A100（没有就 G4），被拒就每 30 秒重试，别用 T4。开机后每隔几分钟跑一行简单代码保活。
2. 只下载必要的模型文件，硬盘用到 85% 立刻停。
3. 用 IndexTTS 克隆我的声音，念出与视频完全相同的台词；停顿对齐视频里的说话节奏。
4. 用 LatentSync 1.6 按克隆声重画嘴型，视频先转 25 帧。
5. 自己验收：人脸相似度、对口型偏移、关键几秒嘴部截图拼图，不满意就调参数重跑，最多 3 轮。
6. 最终成片用原始克隆音轨封装，不要二次压缩。
7. 产物每分钟拉回本地；跑完立刻关机，确认 colab sessions 为空，把消耗的单元数记下来告诉我。

预算上限 10 个单元，禁止调用任何付费接口。"""
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-Cost Google Pro Digital Human Studio CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_q = sub.add_parser("quota", help="Estimate monthly credits & video minutes")
    p_q.add_argument("--tier", choices=["pro", "ultra100", "ultra200"], default="pro")
    p_q.add_argument("--mode", choices=["cn", "en"], default="cn")

    p_c = sub.add_parser("check-script", help="Check whether spoken line fits inside 8s Flow segment")
    p_c.add_argument("--line", required=True, type=str)

    p_p = sub.add_parser("prompt", help="Generate Nano Banana 3, Flow, or Colab Agent prompt")
    p_p.add_argument("--type", dest="ptype", choices=["casting", "flow-cn", "flow-en", "colab-agent"], required=True)
    p_p.add_argument("--glasses", default="black thin-frame glasses")
    p_p.add_argument("--outfit", default="plain black T-shirt")
    p_p.add_argument("--scene", default="living room in the evening, light grey sofa, warm soft key light from front-left")
    p_p.add_argument("--line", type=str)

    args = parser.parse_args()
    if args.cmd == "quota":
        return cmd_quota(args.tier, args.mode)
    if args.cmd == "check-script":
        return cmd_check_script(args.line)
    if args.cmd == "prompt":
        return cmd_prompt(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
