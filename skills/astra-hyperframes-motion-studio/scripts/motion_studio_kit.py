#!/usr/bin/env python3
"""GPT-6.3 Astra × HyperFrames 动效工作室脚手架、环境巡检、HTML 防黑屏预检与 Prompt 导出 CLI。

仅依赖 Python 3 标准库，提供 4 个高频实用子命令：
  - check-env:   检查 Node.js (>=22.19)、npm、FFmpeg、npx 是否就绪
  - init-studio: 创建 /refs、/motion-library、/renders、/music、NOTES.md、CHANGELOG.md 与含 GSAP timeline 注册的 index.html
  - lint-html:   静态检查 HyperFrames index.html 的 data-composition-id、时间轨道与 window.__timelines 注册是否齐全（提前防黑屏）
  - prompts:     按编号 1-10 或 --all 导出可复制实战 Prompt，支持变量替换
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


COURSE_PROMPTS = {
    "1": {
        "name": "Studio setup（工作室初始化）",
        "prompt": (
            "Set up this folder as a motion studio.\n"
            "Check Node 22.19+ and FFmpeg, install the HyperFrames core skills,\n"
            "create /refs, /motion-library, /renders and NOTES.md.\n"
            "Render a 3-second test clip to prove the pipeline works and show me the path."
        ),
    },
    "2": {
        "name": "Reference breakdown（单条参考拆镜或批量逆向组件库）",
        "prompt": (
            "Watch refs/{{FILE}} with sound. Break it into scenes with timestamps.\n"
            "For each scene: what moves, how it eases, how long it holds, what sound lands on it.\n"
            "Then tell me which 5 moves are worth saving as components.\n\n"
            "--- 或批量入库至 /motion-library ---\n"
            "I put {{N}} reference videos in /refs. They are my own work.\n"
            "For each one, use /reverse-any-video to rebuild it as a HyperFrames project.\n"
            "Then pull out every reusable piece as its own component in /motion-library:\n"
            "cursor moves, text reveals, zooms, transitions, UI cards, sound hits.\n"
            "Write a README with one line and one 2-second preview per component.\n"
            "Do not invent new styles. I want exactly how these videos move."
        ),
    },
    "3": {
        "name": "Ideas first（先给 10 个转场创意，严禁直接动工）",
        "prompt": (
            "I want a {{SECONDS}}-second launch video for {{PRODUCT}}.\n"
            "Audience: {{WHO}}. Feeling: {{FEELING}}.\n"
            "Here is the rough flow I see: {{CONCEPT}}.\n"
            "Do not build anything yet. Give me 10 concrete scene ideas that fit this flow,\n"
            "each with the transition into the next scene. Stop and wait for my picks."
        ),
    },
    "4": {
        "name": "First cut（按选定创意与 /motion-library 生成带音效初稿）",
        "prompt": (
            "Build the first cut from ideas {{NUMBERS}}.\n"
            "Use /motion-library as the reference for how things move.\n"
            "Keep the UI realistic but only build the parts the camera sees.\n"
            "Add sound effects on every hit. Target {{SECONDS}} seconds at 60 fps.\n"
            "Render, watch it end to end, fix what you see, then send me the MP4."
        ),
    },
    "5": {
        "name": "Self-review（强制带声看两遍全片按时间戳列错修正）",
        "prompt": (
            "After every render, watch the whole clip with sound before you answer me.\n"
            "Look for: jitter, frame-rate mismatches, elements that pop instead of ease,\n"
            "text on screen for less than 2 seconds, sound hits that miss the picture.\n"
            "Give me a list with timestamps, fix each item, render again.\n"
            "You are done only when a full second watch finds nothing."
        ),
    },
    "6": {
        "name": "Overnight run（Persistent /goal 限时过夜并行精修）",
        "prompt": (
            "/goal Finish cut v2 of the launch video.\n"
            "Apply every note in NOTES.md. Split the scenes across subagents.\n"
            "You have at most {{HOURS}} hours in total.\n"
            "Done means: renders/v2.mp4 exists, you watched it twice,\n"
            "and CHANGELOG.md lists what changed per note."
        ),
    },
    "7": {
        "name": "3D shot（Blender 参考图打光对齐与 60fps 渲染）",
        "prompt": (
            "Build the {{SHOT}} scene in Blender. Generate a reference image first,\n"
            "then match its light, materials and depth of field.\n"
            "Render at 60 fps, watch it, and fix any stutter between frames."
        ),
    },
    "8": {
        "name": "Soundtrack（/music 试听选曲并微调 4 帧内剪辑点对拍）",
        "prompt": (
            "Here are {{N}} tracks in /music. Listen to each against renders/final.mp4.\n"
            "Pick the one whose tempo fits the cuts, tell me why,\n"
            "and move the cut points up to 4 frames so the hits land on the beat."
        ),
    },
    "9": {
        "name": "Animate a still（单张静图分层轨道动效化）",
        "prompt": (
            "Here is {{IMAGE}}. Turn it into a 10-second HyperFrames clip.\n"
            "Split it into layers, give each layer its own track,\n"
            "and bring them in one after another. End on a clean card with {{LINE}}."
        ),
    },
    "10": {
        "name": "Fix a failed render（提交完整报错自动诊断修复重渲）",
        "prompt": (
            "The render failed. Here is the full output: {{PASTE}}.\n"
            "Find the cause, fix it, run the check, render again,\n"
            "and tell me in one line what was wrong."
        ),
    },
}

STARTER_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Motion Studio Starter</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: #050608; color: #f5f7fa; font-family: system-ui, sans-serif; overflow: hidden; }
    #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; }
    .clip { position: absolute; left: 0; width: 100%; text-align: center; }
    #title { top: 360px; font-size: 132px; font-weight: 700; letter-spacing: -0.02em; }
    #moon { top: 640px; height: 600px; border-radius: 50%; background: radial-gradient(circle at 50% 20%, #cfd8dc, #263238 72%); }
    #end { top: 480px; font-size: 56px; opacity: 0; color: #b0bec5; }
  </style>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="10" data-width="1920" data-height="1080">
    <div id="sky" class="clip" data-start="0" data-duration="10" data-track-index="0" style="height:1080px;background:radial-gradient(circle at 50% 0%,#121826,#050608);"></div>
    <h1 id="title" class="clip" data-start="0" data-duration="7.4" data-track-index="1">GPT-6.3 Astra</h1>
    <div id="moon" class="clip" data-start="0" data-duration="10" data-track-index="2"></div>
    <div id="end" class="clip" data-start="7.4" data-duration="2.6" data-track-index="6">This clip is one HTML file.</div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#moon",  { y: 330 }, { y: 0, duration: 2.6, ease: "power3.out" }, 0.2);
    tl.fromTo("#title", { y: 420, opacity: 0 }, { y: 0, opacity: 1, duration: 2.4, ease: "power4.out" }, 1.1);
    tl.to("#title", { opacity: 0, duration: 0.5 }, 6.8);
    tl.fromTo("#end", { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 0.7 }, 7.5);
    window.__timelines = window.__timelines || {};
    window.__timelines["main"] = tl;
  </script>
</body>
</html>
"""


def parse_semver(raw: str) -> tuple[int, int, int] | None:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", raw)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)


def run_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        out = (proc.stdout or proc.stderr or "").strip().splitlines()
        return out[0] if out else exe
    except Exception:
        return None


def cmd_check_env(args: argparse.Namespace) -> int:
    node_raw = run_version(["node", "-v"])
    npm_raw = run_version(["npm", "-v"])
    npx_path = shutil.which("npx")
    ffmpeg_raw = run_version(["ffmpeg", "-version"])
    node_ver = parse_semver(node_raw or "")
    node_ok = bool(node_ver and (node_ver[0] > 22 or (node_ver[0] == 22 and node_ver[1] >= 19)))

    report: dict[str, Any] = {
        "node": {"raw": node_raw, "ok_ge_22_19": node_ok},
        "npm": {"raw": npm_raw, "ok": bool(npm_raw)},
        "npx": {"path": npx_path, "ok": bool(npx_path)},
        "ffmpeg": {"raw": ffmpeg_raw, "ok": bool(ffmpeg_raw)},
        "next_install_commands": [
            "codex plugin marketplace add heygen-com/hyperframes",
            "codex plugin add hyperframes@hyperframes",
            "npx skills add heygen-com/hyperframes",
        ],
    }
    report["ready"] = node_ok and bool(ffmpeg_raw) and bool(npx_path)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Node.js (>=22.19): {node_raw or 'MISSING'} -> {'OK' if node_ok else 'UPGRADE/INSTALL'}")
        print(f"npm / npx:         {npm_raw or 'MISSING'} / {npx_path or 'MISSING'}")
        print(f"FFmpeg:            {ffmpeg_raw or 'MISSING'}")
        print(f"Studio Ready:      {'YES' if report['ready'] else 'NO'}")
    return 0


def cmd_init_studio(args: argparse.Namespace) -> int:
    root = Path(args.project).expanduser().resolve()
    dirs = ["refs", "motion-library", "renders", "music", "src"]
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)

    notes = root / "NOTES.md"
    if not notes.exists() or args.force:
        notes.write_text(
            f"# Director Notes ({args.product})\n\n"
            "- [0:00] Example note: write exact timestamps, never vague adjectives.\n",
            encoding="utf-8",
        )
    changelog = root / "CHANGELOG.md"
    if not changelog.exists() or args.force:
        changelog.write_text("# Render Changelog\n\n- v0: Initialized motion studio.\n", encoding="utf-8")

    html_path = root / "src" / "index.html"
    if not html_path.exists() or args.force:
        html_path.write_text(STARTER_INDEX_HTML.replace("GPT-6.3 Astra", args.product), encoding="utf-8")

    payload = {
        "status": "initialized",
        "project": str(root),
        "dirs": dirs,
        "files": ["NOTES.md", "CHANGELOG.md", "src/index.html"],
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] 已初始化 Motion Studio: {root}")
        print("下一步：检查环境 -> check-env，并尝试运行 npx hyperframes lint / render。")
    return 0


def cmd_lint_html(args: argparse.Namespace) -> int:
    p = Path(args.html).expanduser().resolve()
    text = p.read_text(encoding="utf-8")
    comp_match = re.search(r'data-composition-id=["\']([^"\']+)["\']', text)
    comp_id = comp_match.group(1) if comp_match else None
    has_size = "data-width=" in text and "data-height=" in text
    has_timing = "data-start=" in text and "data-duration=" in text
    has_paused = bool(re.search(r"paused\s*:\s*true", text))
    reg_key = None
    if comp_id:
        reg_match = re.search(rf'window\.__timelines\[["\']{re.escape(comp_id)}["\']\]', text)
        reg_key = comp_id if reg_match else None

    issues = []
    if not comp_id:
        issues.append("缺少 data-composition-id 属性（如 data-composition-id=\"main\"）")
    if not has_size:
        issues.append("缺少 data-width / data-height 画布尺寸声明")
    if not has_timing:
        issues.append("未检测到 .clip 元素的 data-start / data-duration 属性")
    if not has_paused:
        issues.append("GSAP timeline 未设置 { paused: true }，渲染时间轴无法由 HyperFrames 逐帧驱动")
    if comp_id and not reg_key:
        issues.append(f"未注册 window.__timelines[\"{comp_id}\"]，极易触发导出视频全黑故障")

    res = {
        "file": str(p),
        "composition_id": comp_id,
        "black_frame_risk": len(issues) > 0,
        "issues": issues,
    }
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"检查文件: {p}")
        if issues:
            for item in issues:
                print(f"  [WARN] {item}")
        else:
            print(f"  [PASS] composition='{comp_id}' 结构完整，已防黑屏。")
    return 1 if issues and args.strict else 0


def cmd_prompts(args: argparse.Namespace) -> int:
    repls = {
        "{{PRODUCT}}": args.product,
        "{{SECONDS}}": str(args.seconds),
        "{{HOURS}}": str(args.hours),
    }
    keys = list(COURSE_PROMPTS.keys()) if args.step == "all" else [args.step]
    out = {}
    for k in keys:
        txt = COURSE_PROMPTS[k]["prompt"]
        for ph, val in repls.items():
            txt = txt.replace(ph, val)
        out[k] = {"name": COURSE_PROMPTS[k]["name"], "prompt": txt}

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        for k, v in out.items():
            print(f"=== [{k}] {v['name']} ===")
            print(v["prompt"])
            print()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Astra × HyperFrames Motion Studio 辅助工具")
    sub = parser.add_subparsers(dest="command", required=True)

    p_env = sub.add_parser("check-env", help="检查本地 Node (>=22.19) / npm / npx / FFmpeg")
    p_env.add_argument("--json", action="store_true")
    p_env.set_defaults(func=cmd_check_env)

    p_init = sub.add_parser("init-studio", help="初始化标准目录与防黑屏 GSAP starter HTML")
    p_init.add_argument("--project", required=True)
    p_init.add_argument("--product", default="GPT-6.3 Astra")
    p_init.add_argument("--force", action="store_true")
    p_init.add_argument("--json", action="store_true")
    p_init.set_defaults(func=cmd_init_studio)

    p_lint = sub.add_parser("lint-html", help="静态排查 HyperFrames index.html 黑屏隐患")
    p_lint.add_argument("--html", required=True)
    p_lint.add_argument("--strict", action="store_true")
    p_lint.add_argument("--json", action="store_true")
    p_lint.set_defaults(func=cmd_lint_html)

    p_pr = sub.add_parser("prompts", help="导出课程 1-10 条完整指令")
    p_pr.add_argument("--step", choices=[str(i) for i in range(1, 11)] + ["all"], default="all")
    p_pr.add_argument("--product", default="My Product")
    p_pr.add_argument("--seconds", type=int, default=45)
    p_pr.add_argument("--hours", type=float, default=6.0)
    p_pr.add_argument("--json", action="store_true")
    p_pr.set_defaults(func=cmd_prompts)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
