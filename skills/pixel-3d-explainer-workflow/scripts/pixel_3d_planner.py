#!/usr/bin/env python3
"""3D 像素科普动画工作流脚手架、节拍计算器、指令导出与质量检查 CLI。

仅依赖 Python 3 标准库，可用于：
  - init: 初始化工程目录（refs / style-refs / output / .agents/skills / 风格说明.md 骨架 / 风格参数 JSON）
  - storyboard: 根据目标时长与 BPM（120 或 128.57）计算 5 段叙事结构精准起止帧、拍数与倍速标签
  - prompts: 打印第 1-5 步实测中文指令或通用审片模板
  - qa: 列出 AI 挑错 (P1/P2/P3) 与人类“最佳几秒”双轮复核清单
  - audit: 校验工程目录是否齐全，检查 output/ 是否存在非覆盖式迭代版本
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


STYLE_TOKENS = {
    "canvas": {
        "final_width": 1080,
        "final_height": 1920,
        "fps": 60,
        "base_width": 270,
        "base_height": 480,
        "upscale_factor": 4,
        "upscale_filter": "NearestFilter",
        "dof": "infinite (disabled)",
    },
    "shading": {
        "toon_steps": "2-3 quantized steps",
        "dithering": "4x4 Bayer ordered dithering",
        "outline_px_base": 1,
        "outline_px_final": 4,
        "outline_hex": ["#080616", "#08112C"],
        "outline_channels": ["Depth", "Normal"],
        "xray_cutaway": True,
    },
    "colors": {
        "dark_bg": ["#08112C", "#09122D", "#181236"],
        "hero_examples": {
            "drill_yellow": "#FBD95F",
            "toothbrush_white_blue": ["#ECF0F9", "#2974AC"],
            "engine_beige": "#FED1A1",
        },
        "semantic_heat_positive_stress": ["#FC574A", "#FC8454"],
        "semantic_cool_negative_even": ["#6898FE", "#5FD8D6"],
    },
    "hud_base_270x480": {
        "top_hud_y": [46, 69],
        "top_hud_final_px_y": [184, 276],
        "title_banner_y": [83, 137],
        "title_banner_final_px_y": [332, 548],
        "callout_style": "right-angle box + polyline + hollow square anchor",
    },
}

PROMPTS = {
    "1": {
        "title": "实测指令 1｜安装 4 套开源 Skill 与本地依赖",
        "model": "免费版 Gemini 4 Hydrogen (~5 min)",
        "prompt": """这次所有工作都在当前项目文件夹里进行。帮我装好下面几个开源 Skill，装完列出你现在能用的 Skill，并用一句话说明每个是干什么的：
① Three.js 技能包 https://github.com/CloudAI-X/threejs-skills （搭 3D 场景、镜头、灯光、动画）
② watch https://github.com/bradautomates/claude-video （一帧一帧看视频）
③ rea-video https://github.com/JuneYaooo/rea-video （按镜头拆解视频，只用离线免费模式，不要配任何付费 API）
④ https://github.com/anthropics/skills 里的 webapp-testing （打开网页检查渲染结果）
如果需要 ffmpeg、yt-dlp、Python 依赖，先检查有没有，没有就装上。遇到要填 API Key 的步骤直接跳过，告诉我跳过了什么。""",
    },
    "2": {
        "title": "实测指令 2｜逐帧拆解参考片生成《风格说明.md》+ style-refs",
        "model": "免费版 Gemini 4 Hydrogen (~9 min)",
        "prompt": """refs 文件夹里有 3 条同一个账号的爆款短视频。我想用代码（Three.js）做出和它们一模一样风格的短视频。请你：
① 用 watch 和 rea-video 把每条视频一帧一帧看完，按镜头拆开。
② 写一份《风格说明.md》，必须写清楚：画面（像素/方块的大小和质感、背景、景深）；灯光和配色（主色、辅色、高光，给出色值）；镜头（每个镜头多长、怎么推拉摇移、转场方式）；节奏（画面变化怎么卡音乐节拍，平均几秒切一次）；文字（字幕/标题出现的位置、字体感觉、动画）；脚本结构（开头钩子怎么写、中间怎么讲、结尾怎么收）；配乐和音效（速度、情绪）。
③ 每条视频挑 3 张最能代表风格的帧，存到 style-refs 文件夹，在说明里标注每张图说明了什么。
④ 最后写一段「复刻检查清单」，以后每做一条都按它逐项对照。
要求一比一还原风格，但不要照抄它的题材和文字内容。""",
    },
    "3": {
        "title": "实测指令 3｜按《风格说明.md》出 15 秒首版小样 (v1)",
        "model": "Google AI Pro / Gemini 4 Neon (~15 min，新开对话)",
        "prompt": """先读完项目里的《风格说明.md》和 style-refs 文件夹里的图，再动手。用 Three.js 按这个风格做一条 15 秒的竖屏（1080x1920）小样，题目：「{topic}」
① 严格按风格说明里的画面、配色、镜头和节奏来做，配上同风格的电子配乐；
② 做完后用浏览器渲染、录成 mp4 存到 output 文件夹；
③ 完成后对照「复刻检查清单」逐项打勾，告诉我哪些还没做到。""",
    },
    "4": {
        "title": "实测指令 4｜AI 审片员找穿帮出 v2（不覆盖 v1）",
        "model": "Google AI Pro / Gemini 4 Neon (~5 min，同一对话)",
        "prompt": """你现在是一个很挑剔的短视频审片员。打开 output 里最新的视频，一帧一帧看，对照《风格说明.md》和 style-refs 的图，找出所有问题：
① 物体有没有互相穿过去、漂在空中；
② 动作是不是僵、有没有该动没动的；
③ 哪些镜头不合逻辑、看不懂在讲什么；
④ 哪里和参考风格不像（颜色、像素大小、节奏）。
按严重程度列一个清单，然后逐条改好，重新渲染一版，存成 output 里的新文件（文件名加 v2，不要覆盖旧版），最后告诉我改前改后的对比。""",
    },
    "5": {
        "title": "实测指令 5｜飞机圆窗 v3 实测锚定示范（可参考写法）",
        "model": "Google AI Pro / Gemini 4 Neon (~6 min)",
        "prompt": """把 v2 和 refs 里的原片对比后，结论是：只有 2–4 秒和 11–13 秒接近原片水平，其他部分都很粗糙。原因：原片每一镜都是「一个有厚度、有透视的 3D 实物特写」，镜头绕着它转、剖开、爆炸拆解，细节丰富；而 v2 的 5–10 秒是平面的 2D 板子加横线，开头和结尾的飞机也是扁平的侧面剪影。请做 v3：
① 保留 2–4 秒和 11–13 秒的做法和质感，把它们当作全片的质量标准；
② 开头改成：3D 镜头从机身外推进到一扇舷窗的特写（有厚度的窗框、铆钉、蒙皮弧度），不要侧面剪影；
③ 方窗、金属疲劳、圆窗这几镜全部改成弯曲机身上的 3D 窗口特写：镜头斜 45 度绕着转，应力用发光的 3D 力线绕窗角流动、在尖角堆积变红，裂纹在蒙皮上真实地裂开；方窗变圆窗用 3D 窗框圆角半径连续变形；
④ 结尾用一个好看的 3D 镜头收尾并无缝接回开头。
其他规范（像素网格、HUD、配色、节奏、配乐）不变，仍然 15 秒。渲染存成 output 里的 v3，不要覆盖旧版。""",
    },
    "review": {
        "title": "通用审片模板｜人类锚定“最佳几秒”拉齐全片标准",
        "model": "Google AI Pro / Gemini 4 Neon",
        "prompt": """对比当前版本和《风格说明.md》、refs 里的原片。
我认为最好的片段是：[时间范围]。
好在：[比如有空间厚度、镜头在动、灯光有层次、信息一眼看懂]。
其他片段的问题是：[时间范围 + 具体问题]。
请把最好片段的做法总结成质量标准，按这个标准修其余镜头。
先保证讲的事实准确、画面看得懂，再追求和参考风格一致。
已经达标的镜头不要动，不要覆盖旧版本。
渲染后输出新版本，逐条说明改了什么，以及还有哪些没解决。""",
    },
}

QA_CHECKLIST = {
    "P1_narrative_and_physics": [
        "世界空间标注箭头与 □ 锚点是否精准落到实体部件表面，未指空玻璃或被前景遮挡",
        "核心机制变化是否有连续因果动画（如圆角半径渐变+应力沿弧线分流，而非白闪硬切）",
        "数值对比是否完整给出对比基准（如舱内 8.2 PSI vs 舱外 3.5 PSI）",
        "物理原理是否经过事实核查，未出现明显科学性错误",
    ],
    "P2_motion_and_craft": [
        "全片是否彻底消除“扁平 2D 侧影”和“板子+横线”，改为斜 45° 绕转的真 3D 实物特写",
        "动态粒子/尾迹/力线是否沿三维曲面切线连续流动，而非离散停滞小方块",
        "主体周边环境（云层、火花、灯光）是否具有纵深层次而非规则正弦锯齿",
    ],
    "P3_style_and_shaders": [
        "是否严格渲染在 270×480 后做 4×4 NearestFilter 放大至 1080×1920 @ 60fps",
        "描边是否同时结合 Depth + Normal 法线通道（#080616 深蓝紫），内部折角接缝锐利",
        "背景星空是否避免 WebGL 低精度 fract(sin(...)) 导致的斜线周期性条纹",
        "主标题是否采用厚重街机像素粗体而非单像素细笔画；全片节奏是否严卡 BPM 拍点且末帧无缝回第 0 帧",
    ],
}


def slugify_topic(topic: str) -> str:
    ascii_only = re.sub(r"[^a-zA-Z0-9]+", "-", topic).strip("-").lower()
    return ascii_only if ascii_only else "pixel-3d-scene"


def compute_storyboard(duration_s: float = 15.0, bpm: float = 120.0, fps: int = 60, topic: str = "Why X Works") -> dict[str, Any]:
    total_frames = int(round(duration_s * fps))
    frames_per_beat = (60.0 / bpm) * fps
    stages_spec = [
        ("1. Hook 钩子", 0.0, 2.0 / 15.0, "REAL SPEED", "真实强场景高速运转，主标题 + 反差数字副标题"),
        ("2. Flip 认知翻转", 2.0 / 15.0, 4.0 / 15.0, "512x / 64x SLOW", "剥开外壳/X光透视，打出 TOO FAST TO SEE 或压差对比"),
        ("3. Breakdown Step 1", 4.0 / 15.0, 7.0 / 15.0, "32x SLOWER", "按能量/因果展开第 1 层内部结构，斜 45° 绕转特写"),
        ("4. Breakdown Step 2", 7.0 / 15.0, 10.0 / 15.0, "16x -> 8x SLOWER", "递进提速 ×2，展示核心机制演化与力线/热流传导"),
        ("5. All Together 归位", 10.0 / 15.0, 13.0 / 15.0, "4x SLOWER -> FLASH", "白闪切回协同运转，叠加右上角/左下角仪表盘峰值读数"),
        ("6. Seamless Loop 循环", 13.0 / 15.0, 1.0, "REAL SPEED", "镜头平稳退回至第 0 帧机位，实现无感重播闭环"),
    ]
    beats = []
    for name, r0, r1, speed_badge, goal in stages_spec:
        f0 = int(round(r0 * total_frames))
        f1 = total_frames if r1 == 1.0 else int(round(r1 * total_frames))
        t0 = round(f0 / fps, 2)
        t1 = round(f1 / fps, 2)
        b_cnt = round((f1 - f0) / frames_per_beat, 2)
        beats.append(
            {
                "stage": name,
                "time_range_s": [t0, t1],
                "frame_range": [f0, f1],
                "beats": b_cnt,
                "hud_speed_badge": speed_badge,
                "visual_goal": goal,
            }
        )
    return {
        "topic": topic,
        "duration_seconds": duration_s,
        "fps": fps,
        "total_frames": total_frames,
        "bpm": bpm,
        "frames_per_beat": round(frames_per_beat, 2),
        "segments": beats,
    }


def cmd_init(args: argparse.Namespace) -> int:
    proj = Path(args.project).expanduser().resolve()
    scene_slug = slugify_topic(args.topic)
    dirs = [
        proj / "refs",
        proj / "style-refs",
        proj / "output",
        proj / ".agents" / "skills",
        proj / scene_slug,
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

    spec_path = proj / "STYLE_SPEC_SKELETON.md"
    if not spec_path.exists() or args.force:
        spec_path.write_text(
            f"""# 风格说明骨架（{args.topic}）

- 底层分辨率：`270×480` → `4×4 NearestFilter` 放大至 `1080×1920 @ 60fps`
- 着色与描边：2–3 阶 Toon + `4×4 Bayer` 抖动 + `Depth+Normal` 双通道 `#080616` 描边（Base 1px /成片 4px）
- 背景色板：`#08112C` – `#181236`，主题主色 1–2 个，高热/正极 `#FC574A`，冷却/负向 `#5FD8D6`
- 节拍引擎：`{args.bpm} BPM`（总时长 `{args.duration}s` / `{int(args.duration * 60)}` 帧）
- HUD 坐标（270×480）：顶部三段条 `y=46..69`，主标题条 `y=83..137`

> 用第 03 步指令跑完 `refs/` 后，将 AI 生成的完整《风格说明.md》放在项目根目录。
""",
            encoding="utf-8",
        )

    cfg_path = proj / "style-config.json"
    cfg_data = {
        "topic": args.topic,
        "scene_dir": scene_slug,
        "style_tokens": STYLE_TOKENS,
        "storyboard": compute_storyboard(args.duration, args.bpm, 60, args.topic),
    }
    cfg_path.write_text(json.dumps(cfg_data, ensure_ascii=False, indent=2), encoding="utf-8")

    result = {
        "status": "initialized",
        "project_dir": str(proj),
        "created_dirs": [str(d.relative_to(proj)) for d in dirs],
        "files": [str(spec_path.relative_to(proj)), str(cfg_path.relative_to(proj))],
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] 已初始化项目：{proj}")
        for d in result["created_dirs"]:
            print(f"  - 目录: {d}/")
        for f in result["files"]:
            print(f"  - 文件: {f}")
        print("下一步：将 2–3 条对标短视频放到 refs/ 目录，再执行实测指令 1 与指令 2。")
    return 0


def cmd_storyboard(args: argparse.Namespace) -> int:
    sb = compute_storyboard(args.duration, args.bpm, args.fps, args.topic)
    if args.json:
        print(json.dumps(sb, ensure_ascii=False, indent=2))
    else:
        print(f"选题: {sb['topic']} | 时长: {sb['duration_seconds']}s | {sb['fps']}fps ({sb['total_frames']} 帧) | {sb['bpm']} BPM ({sb['frames_per_beat']} 帧/拍)")
        print("-" * 88)
        for seg in sb["segments"]:
            t0, t1 = seg["time_range_s"]
            f0, f1 = seg["frame_range"]
            print(f"{seg['stage']:<22} | {t0:>4.1f}-{t1:<4.1f}s | F {f0:>3d}-{f1:<3d} | {seg['beats']:>4.1f}拍 | {seg['hud_speed_badge']:<19} | {seg['visual_goal']}")
    return 0


def cmd_prompts(args: argparse.Namespace) -> int:
    key = args.step
    items = PROMPTS if key == "all" else {key: PROMPTS[key]}
    rendered = {}
    for k, v in items.items():
        rendered[k] = {
            "title": v["title"],
            "model": v["model"],
            "prompt": v["prompt"].replace("{topic}", args.topic),
        }
    if args.json:
        print(json.dumps(rendered, ensure_ascii=False, indent=2))
    else:
        for k, v in rendered.items():
            print(f"=== [{k}] {v['title']} ({v['model']}) ===")
            print(v["prompt"])
            print()
    return 0


def cmd_qa(args: argparse.Namespace) -> int:
    payload = {"style_tokens": STYLE_TOKENS, "checklist": QA_CHECKLIST}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("=== 3D 像素科普成片双轮审片清单 (P1 -> P2 -> P3) ===")
        for cat, items in QA_CHECKLIST.items():
            print(f"\n[{cat}]")
            for idx, item in enumerate(items, 1):
                print(f"  [ ] {idx}. {item}")
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    proj = Path(args.project).expanduser().resolve()
    refs = list((proj / "refs").glob("*")) if (proj / "refs").is_dir() else []
    refs = [p for p in refs if not p.name.startswith(".")]
    style_refs = list((proj / "style-refs").glob("*")) if (proj / "style-refs").is_dir() else []
    style_refs = [p for p in style_refs if not p.name.startswith(".")]
    outputs = sorted([p.name for p in (proj / "output").glob("*.mp4")]) if (proj / "output").is_dir() else []
    has_spec = (proj / "风格说明.md").is_file()
    has_skills = (proj / ".agents" / "skills").is_dir()

    warnings = []
    if len(refs) < 2:
        warnings.append(f"refs/ 中仅发现 {len(refs)} 个文件，建议放入 2–3 条同账号对标短视频")
    if not has_skills:
        warnings.append("尚未发现 .agents/skills/，请先执行第 02 步实测指令 1")
    if not has_spec:
        warnings.append("根目录尚无《风格说明.md》，请先执行第 03 步实测指令 2")
    if len(style_refs) < 6:
        warnings.append(f"style-refs/ 仅 {len(style_refs)} 张图，推荐每条参考片 3 张共 6–9 张代表帧")
    if outputs and not any("v2" in name or "v3" in name for name in outputs):
        warnings.append("output/ 仅有初版视频，建议严格保留旧版并完成 v2(AI挑错) 与 v3(最佳几秒重做)")

    report = {
        "project_dir": str(proj),
        "refs_count": len(refs),
        "style_refs_count": len(style_refs),
        "has_style_spec_md": has_spec,
        "has_agents_skills": has_skills,
        "outputs": outputs,
        "warnings": warnings,
        "ready_for_publish": len(warnings) == 0 and len(outputs) >= 2,
    }
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"工程巡检: {proj}")
        print(f"  - refs 视频/素材: {len(refs)}")
        print(f"  - .agents/skills/: {'已存在' if has_skills else '缺失'}")
        print(f"  - 《风格说明.md》: {'已生成' if has_spec else '缺失'}")
        print(f"  - style-refs 代表帧: {len(style_refs)}")
        print(f"  - output 成片序列: {outputs or ['无']}")
        if warnings:
            print("检查提醒:")
            for w in warnings:
                print(f"  ! {w}")
        else:
            print("[PASS] 工作流关键产物与多版本迭代链路完整。")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="3D 像素科普动画 6 步复刻工作流辅助 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="初始化标准项目目录与风格参数骨架")
    p_init.add_argument("--project", required=True, help="目标项目路径")
    p_init.add_argument("--topic", default="为什么飞机的窗户是圆的？", help="科普选题")
    p_init.add_argument("--duration", type=float, default=15.0, help="目标小样时长（秒）")
    p_init.add_argument("--bpm", type=float, default=120.0, help="音乐 BPM（常用 120 或 128.57）")
    p_init.add_argument("--force", action="store_true", help="覆盖已存在的骨架文档")
    p_init.add_argument("--json", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_sb = sub.add_parser("storyboard", help="计算 BPM 卡点与 5 段结构精确帧号表")
    p_sb.add_argument("--topic", default="为什么飞机的窗户是圆的？")
    p_sb.add_argument("--duration", type=float, default=15.0)
    p_sb.add_argument("--bpm", type=float, default=120.0)
    p_sb.add_argument("--fps", type=int, default=60)
    p_sb.add_argument("--json", action="store_true")
    p_sb.set_defaults(func=cmd_storyboard)

    p_pr = sub.add_parser("prompts", help="导出实测中文指令 1-5 或通用审片模板")
    p_pr.add_argument("--step", choices=["1", "2", "3", "4", "5", "review", "all"], default="all")
    p_pr.add_argument("--topic", default="为什么飞机的窗户是圆的？")
    p_pr.add_argument("--json", action="store_true")
    p_pr.set_defaults(func=cmd_prompts)

    p_qa = sub.add_parser("qa", help="输出 P1/P2/P3 双轮审片核查清单")
    p_qa.add_argument("--json", action="store_true")
    p_qa.set_defaults(func=cmd_qa)

    p_au = sub.add_parser("audit", help="校验项目目录产物与非覆盖多版本输出状态")
    p_au.add_argument("--project", required=True)
    p_au.add_argument("--json", action="store_true")
    p_au.set_defaults(func=cmd_audit)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
