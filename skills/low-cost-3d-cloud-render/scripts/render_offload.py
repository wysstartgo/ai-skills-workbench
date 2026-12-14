#!/usr/bin/env python3
"""Low-Cost 3D Cloud Render CLI for Intel Macs & lightweight laptops.

Implements the four offload routes from @leaf_sanren:
  - prompt: Print copy-ready Agent prompts (Colab CLI / RunPod / Three.js 60fps / Cloud Sandbox / Victoria FPV).
  - threejs-recorder-template: Generate a Playwright virtual-clock frame-locked 1080p60 Three.js recorder.
  - check-disk: Enforce the 85% disk ceiling emergency brake before downloading heavy weights.
  - estimate: Estimate Colab compute units or RunPod USD cost for a render duration.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import List


PROMPTS = {
    "colab": {
        "title": "招数 1：Google Colab (`google-colab-cli`) L4 保底转主力渲染指令",
        "body": (
            "用 colab 命令行帮我渲染这个 Blender 场景：\n"
            "1. 开机前跑 colab usage 记下余额。\n"
            "2. 优先开 L4；抢不到就先开 T4 保底，后台每 30 秒按 L4、A100 的顺序重试（COLAB_CLI_ASSIGN_RETRIES=0）。\n"
            "3. 在机器上装好 Blender，打开断点续渲（不覆盖已有帧）；下载前先查硬盘空间，用到 85% 就停。\n"
            "4. 先渲 1 帧给我看，我确认后再渲全段；每 8 分钟执行一次 colab exec 保活，每分钟把渲好的帧拉回本地。\n"
            "5. 渲完合成 MP4 拉回本地。不管成功失败，最后 colab stop，再用 colab sessions 确认没有忘关的机器，10 分钟后再查一次余额。"
        ),
    },
    "runpod": {
        "title": "招数 2：RunPod RTX 4090 /workspace 持久化渲染指令",
        "body": (
            "帮我在 RunPod 租一张 RTX 4090 渲染这个 Blender 场景：\n"
            "1. 社区节点优先，模板用官方 PyTorch 镜像。\n"
            "2. 把装 Blender 的步骤写成 /workspace/setup.sh，以后开机直接跑。\n"
            "3. 素材不要从本地传，让云端按链接自己下载。\n"
            "4. 先渲 1 帧给我看，确认后再渲全段，后台运行并写日志。\n"
            "5. 渲完把 MP4 拉回本地，立刻停机，告诉我开机多久、花了多少钱。"
        ),
    },
    "threejs-record": {
        "title": "招数 3：Three.js 冻结时钟 1080p 60fps 录制指令",
        "body": (
            "帮我把这个 Three.js 网页录成 1920×1080、60fps 的视频：\n"
            "1. 用 Playwright 打开页面，浏览器用带 GPU 的 Chrome（Mac 上开 Metal），不走系统代理。\n"
            "2. 注入脚本接管 requestAnimationFrame、performance.now 和 Date.now，每帧推进 1/60 秒后截图。\n"
            "3. 运镜按帧号写在脚本里，支持断点续录。\n"
            "4. 最后用 ffmpeg 合成 H.264，录完抽 3 帧给我检查。"
        ),
    },
    "cloud-sandbox": {
        "title": "招数 4：Grok Bot / Muse / Renoise 无显卡云沙箱卸载杂活指令",
        "body": (
            "在云电脑里帮我渲染这个 HyperFrames 工程（Grok Bot、Muse 的云电脑或 Renoise 的云沙箱都行）：\n"
            "1. 新建一个以今天日期命名的项目文件夹，把工程放进去。\n"
            "2. 渲染放后台跑，每隔一分钟查一次日志。\n"
            "3. 渲完检查成片的时长和音画，再传回给我。\n"
            "4. 如果是 Blender 场景，只渲一张 640×360 的低采样预览图；正片按分钟租显卡去渲，渲完马上关。"
        ),
    },
    "victoria-fpv": {
        "title": "扩展：Antigravity + Colab + Omni 维港穿越机 FPV 实拍化指令",
        "body": (
            "1) Blender FPV 参数：弃用水平锁死相机，改用 16mm 超广角 + 四元数局部前向轴叠加 ±20°~28° 侧倾滚转 + motion_blur_shutter=0.35；"
            "贴水面 4.5m 高速掠水 → 甩尾垂直拔升 250m 减速俯瞰；Colab L4 跑完立刻 colab stop。\n"
            "2) Omni 实拍化：\n"
            "Transform this 3D FPV drone previsualization into hyper-realistic cinema FPV drone footage skimming just 4 meters above the dark rippling water at high speed, then banking hard and rocketing vertically 250 meters into the night sky before slowing down to reveal the entire skyline. Shot on cinema FPV drone, 24fps, no text, no watermark."
        ),
    },
}

COLAB_UNITS_PER_HOUR = {"T4": 1.2, "L4": 2.5, "A100": 8.0, "G4": 12.0}
RUNPOD_USD_PER_HOUR = {"L4": 0.69, "4090-community": 0.34, "4090-secure": 0.89, "5090": 1.39, "A100": 2.19}


def build_playwright_recorder(url: str, frames: int, fps: int) -> str:
    """Return a clean Playwright virtual-clock frame-locked 1080p Three.js recorder."""
    return f'''#!/usr/bin/env python3
"""Frame-locked Three.js recorder via Playwright (Metal/GPU Chrome, zero proxy, virtual clock)."""

import argparse
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

CLOCK_HOOK_JS = """
(() => {{
  const STEP_MS = 1000.0 / {fps};
  let virtualNow = 0;
  const callbacks = [];
  window.__stepFrame = (count = 1) => {{
    for (let i = 0; i < count; i++) {{
      virtualNow += STEP_MS;
      const batch = callbacks.splice(0, callbacks.length);
      for (const cb of batch) cb(virtualNow);
    }}
  }};
  performance.now = () => virtualNow;
  Date.now = () => 1700000000000 + Math.floor(virtualNow);
  window.requestAnimationFrame = (cb) => {{
    callbacks.push(cb);
    return callbacks.length;
  }};
}})();
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Record Three.js scene frame-by-frame")
    parser.add_argument("--url", default="{url}")
    parser.add_argument("--frames", type=int, default={frames})
    parser.add_argument("--fps", type=int, default={fps})
    parser.add_argument("--out-dir", default="frames_out")
    parser.add_argument("--video", default="output_1080p60.mp4")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        # Use GPU Chrome (Metal on macOS) and bypass proxy to avoid local timeout
        browser = p.chromium.launch(
            channel="chrome",
            headless=False,
            args=["--no-proxy-server", "--use-gl=angle", "--use-angle=metal"],
        )
        page = browser.new_page(viewport={{"width": 1920, "height": 1080}})
        page.add_init_script(CLOCK_HOOK_JS)
        page.goto(args.url, wait_until="networkidle")

        for idx in range(args.frames):
            frame_file = out_dir / f"frame_{{idx:05d}}.png"
            if not frame_file.exists():
                page.evaluate("window.__stepFrame(1)")
                page.screenshot(path=str(frame_file))
        browser.close()

    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", str(args.fps),
            "-i", str(out_dir / "frame_%05d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", args.video,
        ],
        check=True,
    )
    print(f"Saved H.264 video -> {{args.video}}")


if __name__ == "__main__":
    main()
'''


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Low-Cost 3D Cloud Render CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prompt = sub.add_parser("prompt", help="Print copy-ready offload prompts")
    p_prompt.add_argument("--route", default="all", choices=[*PROMPTS.keys(), "all"])

    p_rec = sub.add_parser("threejs-recorder-template", help="Generate Playwright virtual-clock Three.js recorder")
    p_rec.add_argument("--out", required=True)
    p_rec.add_argument("--url", default="http://127.0.0.1:8080")
    p_rec.add_argument("--frames", type=int, default=360)
    p_rec.add_argument("--fps", type=int, default=60)

    p_disk = sub.add_parser("check-disk", help="Check disk usage against 85%% emergency brake")
    p_disk.add_argument("--path", default=".")
    p_disk.add_argument("--warn-pct", type=float, default=85.0)

    p_est = sub.add_parser("estimate", help="Estimate Colab compute units or RunPod USD")
    p_est.add_argument("--route", required=True, choices=["colab", "runpod"])
    p_est.add_argument("--gpu", required=True)
    p_est.add_argument("--hours", type=float, required=True)

    args = parser.parse_args(argv)

    if args.cmd == "prompt":
        keys = list(PROMPTS.keys()) if args.route == "all" else [args.route]
        for k in keys:
            print(f"=== [{k}] {PROMPTS[k]['title']} ===\n{PROMPTS[k]['body']}\n")
        return 0

    if args.cmd == "threejs-recorder-template":
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build_playwright_recorder(args.url, args.frames, args.fps), encoding="utf-8")
        print(f"Generated Three.js virtual-clock recorder -> {out}")
        return 0

    if args.cmd == "check-disk":
        usage = shutil.disk_usage(args.path)
        used_pct = (usage.used / usage.total) * 100.0 if usage.total else 0.0
        free_gb = usage.free / (1024 ** 3)
        status = "ABORT_85PCT" if used_pct >= args.warn_pct else "OK"
        print(json.dumps({
            "path": str(Path(args.path).resolve()),
            "used_pct": round(used_pct, 2),
            "free_gb": round(free_gb, 2),
            "threshold_pct": args.warn_pct,
            "status": status,
        }, ensure_ascii=False, indent=2))
        return 1 if used_pct >= args.warn_pct else 0

    if args.cmd == "estimate":
        if args.route == "colab":
            rate = COLAB_UNITS_PER_HOUR.get(args.gpu)
            if rate is None:
                print(f"Unsupported Colab GPU '{args.gpu}'. Choose {list(COLAB_UNITS_PER_HOUR)}", file=sys.stderr)
                return 2
            units = round(rate * args.hours, 2)
            print(json.dumps({
                "route": "colab",
                "gpu": args.gpu,
                "hours": args.hours,
                "units_per_hour_est": rate,
                "estimated_units": units,
                "pro_monthly_share_pct": round((units / 200.0) * 100.0, 2),
            }, ensure_ascii=False, indent=2))
            return 0
        rate = RUNPOD_USD_PER_HOUR.get(args.gpu)
        if rate is None:
            print(f"Unsupported RunPod tier '{args.gpu}'. Choose {list(RUNPOD_USD_PER_HOUR)}", file=sys.stderr)
            return 2
        print(json.dumps({
            "route": "runpod",
            "gpu": args.gpu,
            "hours": args.hours,
            "usd_per_hour": rate,
            "estimated_usd": round(rate * args.hours, 2),
        }, ensure_ascii=False, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
