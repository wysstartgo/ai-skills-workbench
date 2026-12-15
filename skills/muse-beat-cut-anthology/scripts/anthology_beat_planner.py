#!/usr/bin/env python3
"""Muse 百集音乐卡点大合集自动排片器、时间差计算器与 ASS 双语字幕生成 CLI。

仅使用 Python 3 标准库，支持：
  - plan:        根据歌曲 BPM / 首拍 / 总长 / 集数生成高潮锚定轮切表 + 每 30 切片 Chunk 分组（含 +0.09s xfade 补偿）
  - intro-offset: 计算片头 0 秒起奏正片提前量，输出 FFmpeg eq / loudnorm / zoompan / xfade 模板
  - ass-gen:     生成符合 Noto Serif/Sans CJK SC + #F7F3E8 + #C9A227 + 70ms 淡入淡出 + 片头 \fad(300,1200) 的 .ass 字幕文件
  - dynasties:   输出 10 个朝代标准中英双语映射表
  - prompts:     导出全套 7 条 Muse 实战中文指令
  - qa:          输出 5 项发版前硬质检清单
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DYNASTY_GLOSSARY = [
    ("S01", "先秦", "Pre-Qin"),
    ("S02", "秦汉", "Qin-Han"),
    ("S03", "魏晋", "Wei-Jin"),
    ("S04", "隋唐", "Sui-Tang"),
    ("S05", "两宋", "Song Dynasty"),
    ("S06", "辽金元", "Liao-Jin-Yuan"),
    ("S07", "明", "Ming Dynasty"),
    ("S08", "清", "Qing Dynasty"),
    ("S09", "近现代", "Modern Era"),
    ("S10", "民族融合", "Ethnic Fusion"),
]

PROMPT_LIST = {
    "single_ep": "保持人物形象一致：仅用我上传的 3 张参考图锁定同一位少女（同脸、黑色低盘发髻、银色孔雀羽发簪）。生成 10 秒、竖屏 720p、一镜到底、中景跟拍轻微环绕的傣族孔雀舞。本集场景：<场景>；服装：<与场景成套的舞服，带一处孔雀羽眼纹>；音乐：<时代乐器>纯器乐＋场景自然音，去掉全部人声。编排五段式，6–8 秒弹起开屏、正对镜头，结尾睁眼浅笑定格。文件名：傣族孔雀舞<集名>SxxExx日期V1.mp4。生成后抽 5 帧自检（1/3/5/7/9.3 秒），脸变了、发簪丢了、袖子遮脸就重做。",
    "step1_beat": "分析这首歌：解码成单声道音频，用频谱通量做起音包络，自相关测出拍周期，再搜索相位对齐第一拍；最后逐拍算能量（RMS），告诉我哪里是低能量段、哪里是副歌高潮。结果存成一张逐拍表（拍号、时间、能量）。",
    "step2_slice": "按节拍表生成切片清单：从第 0 拍开始逐段走，当前拍的能量决定切片长度（高 0.5–1.5 拍、中 1–2 拍、低 2–3 拍轮换取值），切点只许落在拍点或半拍上；集数按 S01E01 到 S10E10 顺序轮换，每集至少两次；每个切片用高潮锚定公式算源起点，第二次出镜锚点前移 1.5 拍。清单列出：起止拍、时长、集数、源起点。",
    "step3_ass": "每个画面配文字说明：是什么朝代、什么场景，双语（中文在上、英文小字在下），随切片切换，头尾 70ms 淡入淡出；左上角加 21px 小号半透明水印「<你的署名>」。",
    "step4_render": "每 30 个切片先渲染成一段中间文件（拼接 xfade=0.09 秒前务必两路都过 fps=30 统一时间基，每片实际截片时长 = 拍数 × T + 0.09），多尺寸素材统一用虚化背景填充（gblur sigma 24）+ 原图居中。",
    "step5_grade": "在叠字幕之前对分段素材加调色 eq=brightness=0.05:contrast=1.03:gamma=1.10:saturation=1.03，音轨 loudnorm=-13 LUFS，同时渲染带字幕水印版与无水印无字幕纯净版。",
    "step6_intro": "给带字幕版加 3 秒片头：用正片里高颜值定格底图做 zoompan 1.00→1.05，叠 5 层中英标题并用 \\fad(300,1200) 淡出接 0.4s 叠化；全片音乐从第 0 秒开始，让正片画面从自身 (片头时长 - 第一拍时间) 处接入以保证整片拍点不偏移。",
}

QA_ITEMS = [
    "ffprobe 核对总时长（如 232.4s）、竖屏 720×1280、统一 30fps 与音频流完整性",
    "抽 4 帧肉眼确认：1.5s 片头主标题未贴边、2.9s 文字半透明消退、副歌高潮段朝代双语匹配、结尾水印不缺位",
    "检查片头前 3 秒音频响度（确认从 0 秒起播非静音，参考均值约 -15.2 dB）",
    "纯净版任意抽 3 帧确认：无字幕、无水印、无残留边缘文字",
    "文件命名自带日期与版本标签（如 xxx_调亮版片头_20261124.mp4），严防覆盖前版",
]


def fmt_ass_time(seconds: float) -> str:
    cs_total = max(0, int(round(seconds * 100)))
    cs = cs_total % 100
    s_total = cs_total // 100
    s = s_total % 60
    m_total = s_total // 60
    m = m_total % 60
    h = m_total // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_energy_band(t_sec: float, total_duration: float) -> str:
    # Default canonical energy arch matching 10-20% intro, 3 chorus peaks, 10% outro
    r = t_sec / max(1.0, total_duration)
    if r < 0.11 or (0.41 <= r < 0.45) or r > 0.92:
        return "low"
    if (0.26 <= r < 0.41) or (0.62 <= r < 0.72) or (0.75 <= r <= 0.92):
        return "high"
    return "mid"


def generate_slice_plan(
    duration: float = 234.6,
    bpm: float = 79.5,
    first_beat: float = 0.570,
    episodes: int = 100,
    default_peak: float = 7.0,
    xfade_sec: float = 0.09,
    chunk_size: int = 30,
) -> dict[str, Any]:
    beat_t = 60.0 / bpm
    high_cycle = [0.5, 1.0, 1.5]
    mid_cycle = [1.0, 1.5, 2.0]
    low_cycle = [2.0, 3.0]
    counters = {"high": 0, "mid": 0, "low": 0}
    ep_appearances: dict[int, int] = {}

    slices = []
    cur_t = first_beat
    cur_beat = 0.0
    idx = 0

    while cur_t + beat_t * 0.5 <= duration - 2.0:
        band = build_energy_band(cur_t, duration)
        if band == "high":
            n_beats = high_cycle[counters["high"] % len(high_cycle)]
            counters["high"] += 1
        elif band == "mid":
            n_beats = mid_cycle[counters["mid"] % len(mid_cycle)]
            counters["mid"] += 1
        else:
            n_beats = low_cycle[counters["low"] % len(low_cycle)]
            counters["low"] += 1

        seg_dur = round(n_beats * beat_t, 4)
        if cur_t + seg_dur > duration:
            break

        ep_idx = idx % episodes
        season = (ep_idx // 10) + 1
        ep_in_season = (ep_idx % 10) + 1
        ep_code = f"S{season:02d}E{ep_in_season:02d}"
        appear_round = ep_appearances.get(ep_idx, 0) + 1
        ep_appearances[ep_idx] = appear_round

        # Climax anchor formula + round >= 2 shift by -1.5 beats
        round_shift = 1.5 * beat_t if appear_round >= 2 else 0.0
        src_start = max(0.0, round(default_peak - (n_beats - 1.0) * beat_t - round_shift, 3))
        src_render_dur = round(seg_dur + xfade_sec, 4)

        dyn_meta = DYNASTY_GLOSSARY[min(season - 1, len(DYNASTY_GLOSSARY) - 1)]
        slices.append(
            {
                "slice_no": idx + 1,
                "chunk_id": (idx // chunk_size) + 1,
                "episode": ep_code,
                "round": appear_round,
                "dynasty_zh": dyn_meta[1],
                "dynasty_en": dyn_meta[2],
                "energy_band": band,
                "beats": n_beats,
                "start_beat": round(cur_beat, 2),
                "end_beat": round(cur_beat + n_beats, 2),
                "out_start_s": round(cur_t, 3),
                "out_end_s": round(cur_t + seg_dur, 3),
                "src_start_s": src_start,
                "src_render_dur_s": src_render_dur,
            }
        )
        cur_t += seg_dur
        cur_beat += n_beats
        idx += 1

    return {
        "params": {
            "song_duration_s": duration,
            "bpm": bpm,
            "beat_period_T_s": round(beat_t, 4),
            "first_beat_s": first_beat,
            "episodes_total": episodes,
            "default_climax_peak_s": default_peak,
            "xfade_compensation_s": xfade_sec,
            "chunk_size": chunk_size,
        },
        "summary": {
            "total_slices": len(slices),
            "total_chunks": (len(slices) + chunk_size - 1) // chunk_size if slices else 0,
            "total_beats_covered": round(cur_beat, 2),
            "feature_end_s": round(cur_t, 2),
            "min_appearances_per_ep": min(ep_appearances.values()) if ep_appearances else 0,
            "max_appearances_per_ep": max(ep_appearances.values()) if ep_appearances else 0,
        },
        "slices": slices,
    }


def cmd_plan(args: argparse.Namespace) -> int:
    result = generate_slice_plan(
        duration=args.duration,
        bpm=args.bpm,
        first_beat=args.first_beat,
        episodes=args.episodes,
        default_peak=args.peak,
        xfade_sec=args.xfade,
        chunk_size=args.chunk_size,
    )
    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        p = result["params"]
        s = result["summary"]
        print(f"歌长 {p['song_duration_s']}s | {p['bpm']} BPM (T={p['beat_period_T_s']}s) | 首拍 {p['first_beat_s']}s")
        print(f"产出切片: {s['total_slices']} 条 | 分段: {s['total_chunks']} 段 (每 {p['chunk_size']} 片/段) | 每集出镜 {s['min_appearances_per_ep']}–{s['max_appearances_per_ep']} 次")
        print("-" * 92)
        for row in result["slices"][: args.head]:
            print(
                f"#{row['slice_no']:03d} [C{row['chunk_id']}] {row['episode']} R{row['round']} ({row['dynasty_zh']:<4}) | "
                f"{row['energy_band']:<4} {row['beats']:>3.1f}拍 | 歌曲 {row['out_start_s']:>6.2f}-{row['out_end_s']:<6.2f}s | "
                f"源起点 {row['src_start_s']:>5.2f}s (+xfade={row['src_render_dur_s']:>5.3f}s)"
            )
        if len(result["slices"]) > args.head:
            print(f"... 共 {len(result['slices'])} 条（使用 --json 或 --out 保存完整明细）")
    return 0


def cmd_intro_offset(args: argparse.Namespace) -> int:
    lead_offset = round(args.intro_len - args.first_beat, 3)
    payload = {
        "intro_duration_s": args.intro_len,
        "first_beat_s": args.first_beat,
        "main_video_seek_start_s": lead_offset,
        "fade_in_out_ass_tag": "\\fad(300,1200)",
        "crossfade_to_main_s": 0.4,
        "ffmpeg_templates": {
            "brighten_eq": "eq=brightness=0.05:contrast=1.03:gamma=1.10:saturation=1.03",
            "blur_pillarbox_720x1280": "split[bg][fg];[bg]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,gblur=sigma=24[b];[fg]scale=720:1280:force_original_aspect_ratio=decrease[f];[b][f]overlay=(W-w)/2:(H-h)/2,fps=30",
            "loudnorm_audio": "loudnorm=I=-13:TP=-1.5:LRA=11",
            "intro_zoompan": "zoompan=z='min(zoom+0.0005,1.05)':d=102:s=720x1280:fps=30",
        },
        "explanation": (
            f"音乐从第 0 秒起播；{args.intro_len}s 片头结束后正片从自身第 {lead_offset}s 接入，"
            f"保证正片之后每个切片在歌曲时间轴上的绝对拍点零偏移。"
        ),
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"片头时长: {args.intro_len}s | 歌曲首拍: {args.first_beat}s -> 正片提前切入点: {lead_offset}s")
        print(f"说明: {payload['explanation']}")
        print("\n常用 FFmpeg 滤镜模板:")
        for k, v in payload["ffmpeg_templates"].items():
            print(f"  - {k}: {v}")
    return 0


def cmd_ass_gen(args: argparse.Namespace) -> int:
    plan = generate_slice_plan(duration=args.duration, bpm=args.bpm, first_beat=args.first_beat, episodes=args.episodes)
    slices = plan["slices"]
    lead_offset = max(0.0, args.intro_len - args.first_beat)

    header = f"""[Script Info]
Title: {args.title_zh}
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CapZh,Noto Serif CJK SC,37,&H00E8F3F7,&H000000FF,&H80000000,&H60000000,0,0,0,0,100,100,1,0,1,1.5,1,2,36,36,84,1
Style: CapEn,Noto Serif CJK SC,24,&H0027A2C9,&H000000FF,&H80000000,&H60000000,0,-1,0,0,100,100,0.5,0,1,1.2,1,2,36,36,48,1
Style: Watermark,Noto Sans CJK SC,21,&H66FFFFFF,&H000000FF,&H40000000,&H00000000,0,0,0,0,100,100,0.5,0,1,1,0,7,28,28,24,1
Style: IntroMain,Noto Serif CJK SC,68,&H002F45E2,&H000000FF,&H40FFFFFF,&H00000000,1,0,0,0,100,100,2,0,1,2,1,5,40,40,10,1
Style: IntroSub,Noto Serif CJK SC,38,&H005B4733,&H000000FF,&H40FFFFFF,&H00000000,0,0,0,0,100,100,1,0,1,1.5,0,5,40,40,10,1
Style: IntroMeta,Noto Serif CJK SC,26,&H007A8F9A,&H000000FF,&H40000000,&H00000000,0,0,0,0,100,100,0.5,0,1,1,0,5,40,40,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    total_video_end = round(args.duration - args.first_beat, 2) if args.include_intro else round(args.duration, 2)
    events = [
        f"Dialogue: 2,0:00:00.00,{fmt_ass_time(total_video_end)},Watermark,,0,0,0,,{args.watermark}"
    ]
    if args.include_intro:
        intro_end = fmt_ass_time(args.intro_len)
        events.extend([
            f"Dialogue: 3,0:00:00.00,{intro_end},IntroMain,,0,0,0,,{{\\fad(300,1200)\\pos(360,520)}}{args.title_zh}",
            f"Dialogue: 3,0:00:00.00,{intro_end},CapEn,,0,0,0,,{{\\fad(300,1200)\\pos(360,595)}}{args.title_en}",
            f"Dialogue: 3,0:00:00.00,{intro_end},IntroSub,,0,0,0,,{{\\fad(300,1200)\\pos(360,670)}}{args.subtitle_zh}",
            f"Dialogue: 3,0:00:00.00,{intro_end},IntroMeta,,0,0,0,,{{\\fad(300,1200)\\pos(360,740)}}{args.note_zh}",
        ])

    for s in slices:
        # Map song timeline onto output timeline
        t0 = s["out_start_s"]
        t1 = s["out_end_s"]
        if args.include_intro:
            # Main starts after intro crossfade; slices before first_beat + lead_offset are trimmed at intro boundary
            if t1 <= args.first_beat + lead_offset:
                continue
            out_t0 = max(args.intro_len, t0)
            out_t1 = t1
        else:
            out_t0 = max(0.0, t0 - args.first_beat)
            out_t1 = max(0.0, t1 - args.first_beat)
        if out_t1 <= out_t0:
            continue
        zh_txt = f"{s['dynasty_zh']} · {s['episode']} 华裳时刻"
        en_txt = f"{s['dynasty_en']} · {s['episode']} Splendid Moment"
        events.append(
            f"Dialogue: 1,{fmt_ass_time(out_t0)},{fmt_ass_time(out_t1)},CapZh,,0,0,0,,{{\\fad(70,70)}}{zh_txt}"
        )
        events.append(
            f"Dialogue: 1,{fmt_ass_time(out_t0)},{fmt_ass_time(out_t1)},CapEn,,0,0,0,,{{\\fad(70,70)}}{en_txt}"
        )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    summary = {
        "ass_file": str(out_path),
        "events_count": len(events),
        "include_intro": args.include_intro,
        "watermark": args.watermark,
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] 已生成 ASS 字幕: {out_path} (共 {len(events)} 条事件)")
    return 0


def cmd_dynasties(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps([{"season": s, "zh": zh, "en": en} for s, zh, en in DYNASTY_GLOSSARY], ensure_ascii=False, indent=2))
    else:
        for s, zh, en in DYNASTY_GLOSSARY:
            print(f"{s}  {zh:<6}  ->  {en}")
    return 0


def cmd_prompts(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps(PROMPT_LIST, ensure_ascii=False, indent=2))
    else:
        for k, v in PROMPT_LIST.items():
            print(f"=== {k} ===")
            print(v)
            print()
    return 0


def cmd_qa(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps(QA_ITEMS, ensure_ascii=False, indent=2))
    else:
        print("=== 百集大合集发版前 5 项硬质检 ===")
        for idx, item in enumerate(QA_ITEMS, 1):
            print(f"  [ ] {idx}. {item}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Muse 百集音乐卡点大合集排片与 ASS 生成 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="生成高潮锚定切片清单与 30-slice 分段索引")
    p_plan.add_argument("--duration", type=float, default=234.6, help="歌曲总秒数（例：234.6）")
    p_plan.add_argument("--bpm", type=float, default=79.5, help="歌曲 BPM（例：79.5）")
    p_plan.add_argument("--first-beat", type=float, default=0.570, help="歌曲第一拍时间（秒）")
    p_plan.add_argument("--episodes", type=int, default=100, help="轮切总集数")
    p_plan.add_argument("--peak", type=float, default=7.0, help="单集统一高潮锚点秒数（如 7.0）")
    p_plan.add_argument("--xfade", type=float, default=0.09, help="切片间淡化时长补偿（秒）")
    p_plan.add_argument("--chunk-size", type=int, default=30, help="每个中间段包含切片数")
    p_plan.add_argument("--head", type=int, default=12, help="终端预览条数")
    p_plan.add_argument("--out", help="将完整 JSON 排片清单写入文件")
    p_plan.add_argument("--json", action="store_true")
    p_plan.set_defaults(func=cmd_plan)

    p_io = sub.add_parser("intro-offset", help="计算 0 秒音乐接入的正片提前量及 FFmpeg 模板")
    p_io.add_argument("--intro-len", type=float, default=3.0)
    p_io.add_argument("--first-beat", type=float, default=0.570)
    p_io.add_argument("--json", action="store_true")
    p_io.set_defaults(func=cmd_intro_offset)

    p_ass = sub.add_parser("ass-gen", help="直接生成标准双语 + 水印 + 淡出片头 ASS 文件")
    p_ass.add_argument("--out", required=True, help="输出 .ass 路径")
    p_ass.add_argument("--duration", type=float, default=234.6)
    p_ass.add_argument("--bpm", type=float, default=79.5)
    p_ass.add_argument("--first-beat", type=float, default=0.570)
    p_ass.add_argument("--episodes", type=int, default=100)
    p_ass.add_argument("--intro-len", type=float, default=3.0)
    p_ass.add_argument("--include-intro", action="store_true", help="包含 3 秒五层标题片头事件")
    p_ass.add_argument("--title-zh", default="千年一舞 · 华裳孔雀")
    p_ass.add_argument("--title-en", default="A Millennium in One Dance — The Peacock in Splendid Robes")
    p_ass.add_argument("--subtitle-zh", default="十季 · 一百集 · 全系列大合集")
    p_note = "配乐《琵琶曲》· 一舞千年"
    p_ass.add_argument("--note-zh", default=p_note)
    p_ass.add_argument("--watermark", default="安富佳中华文化出海团队Muse制作")
    p_ass.add_argument("--json", action="store_true")
    p_ass.set_defaults(func=cmd_ass_gen)

    p_dyn = sub.add_parser("dynasties", help="输出 10 朝代中英双语标准对照表")
    p_dyn.add_argument("--json", action="store_true")
    p_dyn.set_defaults(func=cmd_dynasties)

    p_pr = sub.add_parser("prompts", help="导出全套 Muse 实战指令")
    p_pr.add_argument("--json", action="store_true")
    p_pr.set_defaults(func=cmd_prompts)

    p_qa = sub.add_parser("qa", help="输出发版前 5 项质检清单")
    p_qa.add_argument("--json", action="store_true")
    p_qa.set_defaults(func=cmd_qa)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
