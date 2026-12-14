#!/usr/bin/env python3
"""First-Draft UI Iteration CLI for the gemini-neon-first-draft skill.

Provides three subcommands:
  - prompt: Print copy-ready Chinese prompts for Steps 1-6.
  - init-showcase: Generate a 4:3 warm-white 3-scheme single-file HTML scaffold.
  - audit-html: Run an anti-AI-slop & Liquid Glass discipline check on HTML drafts.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List


STEP_PROMPTS = {
    1: {
        "title": "Step 1：拆透参考机制 + 定义感受/画面/做法",
        "prompt": (
            "打开参考站并切到浅色模式（Light Mode），把所有可交互组件点开和拖一遍，回答两个问题：\n"
            "1. 让界面成立的最核心交互与视觉机制是什么？\n"
            "2. 哪些地方用过头会显得廉价、刺眼或看不清字？\n\n"
            "拆透后，用以下约束做第一轮尝试：\n"
            "- 感受：安静、高级、轻盈、有真实物理呼吸感；\n"
            "- 画面：整体使用浅暖白画廊底，卡片采用克制的极浅灰；\n"
            "- 做法：只在真正需要按压或拖拽的主按钮、开关和滑块上放有真实边缘折射的浅色 Liquid Glass，绝不把整屏背景和纯文字卡片糊成玻璃。"
        ),
    },
    2: {
        "title": "Step 2：三版同台探方向（严禁偷懒复用）",
        "prompt": (
            "在一个单文件 HTML 里并排展示三版完全不同的布局方案（Scheme A / B / C），全部使用真实一致的业务数据：\n"
            "1. 盖住标题，仅凭骨架和主视觉重心能一眼分出三版差异；\n"
            "2. 禁止照抄参考 demo 的彩虹装饰条或无意义角标；\n"
            "3. 禁止只换上半截大图、下半截控制区直接复制粘贴；三版控光与参数区必须按各自布局重心独立重排。"
        ),
    },
    3: {
        "title": "Step 3：拆硬框 + 单主角生长",
        "prompt": (
            "按以下 3 条纪律精简当前方案：\n"
            "1. 拆掉硬框：拆掉主画面和底层区域外多余的圆角矩形外壳，让控件和文字直接从浅暖白背景里“长”出来；\n"
            "2. 单主角纪律：每一屏只立一个写实主角（例如只保留俯视户型或正面吊灯，砍掉抢戏的 3D 旋钮外壳，只留纤细弧形滑条）；\n"
            "3. 清理废字：删掉角落看不清、无操作意义的微字角标，仅保留核心数据与动作。"
        ),
    },
    4: {
        "title": "Step 4：200% 放大自查 + 红框定点精修（锁定基准）",
        "prompt": (
            "先在无头浏览器里把所有控件放大到 200% 自查，再按以下清单做手术级精修：\n"
            "1. 消除塑料白边与脏阴影，改用贴近浅暖白的柔和微光轮廓；\n"
            "2. 静态滑块必须呈干净实心白，只在按住拖动时展开为折射玻璃透镜，绝不静态透底；\n"
            "3. 把文本 `+` `-` 换成精确居中的 SVG 矢量图标，纠正光学偏轴；\n"
            "4. 先以效果最好的 Scheme A 为质量基准，再同步 B/C。\n"
            "【锁定铁律】只改圈出来的这几处，其他做好的排版、配色和比例千万别动。"
        ),
    },
    5: {
        "title": "Step 5：4:3 暖白画布同框收齐整体感",
        "prompt": (
            "进入终稿收官：\n"
            "1. 把三版放进同一块 4:3 浅暖白画布里，拉齐三版之间的冷暖背景色温差；\n"
            "2. 给亮面手机/卡片边缘加极克制的 1px 微光描边，防止亮角化在背景里；\n"
            "3. 平衡三版底部主操作按钮重量（克制放置深色实心主 CTA）；\n"
            "4. 从头核对每处数值、温度、百分比与状态标签，保证全局真实自洽。"
        ),
    },
    6: {
        "title": "Step 6：优胜版扩多屏 + 克制微动效",
        "prompt": (
            "1. 基于选中的优胜方案横向扩成 3 屏关联视图（单空间焦点 → 全屋多空间状态 → 能源/统计详情）；\n"
            "2. 给界面加一版克制的微动效：按钮别乱抖、别加花哨弹跳，只在真实点击、拖动和切换时给自然顺滑的物理过渡，拖动全程跟手，状态和位置变化连续过渡不要突然跳变。"
        ),
    },
}


@dataclass
class AuditFinding:
    """Single anti-AI-slop or Liquid Glass discipline check result."""

    severity: str
    rule: str
    message: str
    count: int = 1


def build_showcase_html(page_title: str) -> str:
    """Return a clean 4:3 warm-white three-scheme single-file HTML showcase."""
    safe_title = html.escape(page_title)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{safe_title} — Three First-Draft Directions</title>
<style>
  :root {{
    --canvas-bg: radial-gradient(circle at 50% 30%, #faf8f4 0%, #f1ede4 100%);
    --shell-bg: #faf9f6;
    --shell-rim: rgba(255, 255, 255, 0.92);
    --shell-border: rgba(45, 42, 36, 0.06);
    --card-matte: #f4f2ec;
    --ink-primary: #1c1d1f;
    --ink-secondary: #6e6c66;
    --ink-muted: #9b9890;
    --accent-warm: #e6a84c;
    --accent-dark: #1f242d;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    min-height: 100vh;
    background: var(--canvas-bg);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", sans-serif;
    color: var(--ink-primary);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 32px 24px;
  }}
  .stage {{
    width: min(1240px, 100%);
    aspect-ratio: 4 / 3;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 36px;
    align-items: center;
    padding: 28px;
  }}
  .phone {{
    background: var(--shell-bg);
    border-radius: 36px;
    border: 1px solid var(--shell-border);
    box-shadow:
      inset 0 1px 0 var(--shell-rim),
      0 24px 48px rgba(32, 28, 22, 0.08);
    padding: 20px 18px 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 620px;
    position: relative;
    overflow: hidden;
  }}
  .topbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    height: 40px;
  }}
  .glass-pill {{
    height: 36px;
    padding: 0 14px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid rgba(30, 30, 30, 0.06);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
    font-size: 13px;
    font-weight: 500;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), background 0.22s ease;
  }}
  .glass-pill:active {{
    transform: scale(1.03);
    background: rgba(255, 255, 255, 0.58);
    backdrop-filter: blur(10px) saturate(135%);
  }}
  .glass-icon-btn {{
    width: 36px;
    height: 36px;
    border-radius: 999px;
    border: 1px solid rgba(30, 30, 30, 0.06);
    background: #ffffff;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }}
  .hero-num {{ font-size: 46px; font-weight: 300; letter-spacing: -0.03em; line-height: 1.05; }}
  .sub-meta {{ font-size: 12px; color: var(--ink-secondary); margin-top: 6px; }}
  .hero-canvas {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    margin: 10px 0;
  }}
  .room-backdrop {{
    width: 100%;
    height: 100%;
    border-radius: 24px;
    background: linear-gradient(180deg, #f8f6f0 0%, #efebe1 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--ink-muted);
    font-size: 12px;
    position: relative;
  }}
  .floorplan-box {{
    width: 196px;
    height: 196px;
    background: linear-gradient(145deg, #f6f3ec, #e9e4d9);
    box-shadow: 0 18px 34px rgba(34, 30, 22, 0.1);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    color: var(--ink-secondary);
  }}
  .pendant-hero {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 14px;
  }}
  .pendant-lamp {{
    width: 128px;
    height: 54px;
    border-radius: 64px 64px 12px 12px;
    background: radial-gradient(circle at 50% 25%, #ffffff, #d9d6ce);
    box-shadow: 0 18px 42px rgba(230, 168, 76, 0.28);
  }}
  /* Resting solid slider thumb; refractive only while active */
  .dimmer-track {{
    height: 10px;
    border-radius: 999px;
    background: linear-gradient(90deg, #f2d08a 0%, #e7dfd0 100%);
    position: relative;
    margin: 10px 0;
  }}
  .dimmer-thumb {{
    position: absolute;
    left: 66%;
    top: 50%;
    transform: translate(-50%, -50%);
    width: 24px;
    height: 18px;
    border-radius: 999px;
    background: #ffffff;
    border: 1px solid rgba(0, 0, 0, 0.08);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
    cursor: grab;
    transition: width 0.2s ease, background 0.2s ease;
  }}
  .dimmer-thumb:active {{
    width: 40px;
    background: rgba(255, 255, 255, 0.45);
    backdrop-filter: blur(8px) saturate(140%);
  }}
  .matte-row {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin-bottom: 10px;
  }}
  .matte-panel {{
    background: var(--card-matte);
    border-radius: 16px;
    padding: 12px;
  }}
  .panel-label {{ font-size: 11px; color: var(--ink-secondary); }}
  .panel-val {{ font-size: 22px; font-weight: 400; margin-top: 4px; }}
  .stepper {{ display: inline-flex; gap: 8px; margin-top: 6px; }}
  .cta-dark {{
    height: 44px;
    width: 100%;
    border-radius: 999px;
    border: none;
    background: var(--accent-dark);
    color: #ffffff;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    margin-top: 8px;
  }}
  .seg-tabs {{
    height: 40px;
    padding: 4px;
    border-radius: 999px;
    background: #ece9e1;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 4px;
  }}
  .seg-tab {{
    border: none;
    border-radius: 999px;
    background: transparent;
    font-size: 12px;
    color: var(--ink-secondary);
    cursor: pointer;
  }}
  .seg-tab.active {{
    background: #ffffff;
    color: var(--ink-primary);
    font-weight: 500;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  }}
</style>
</head>
<body>
  <main class="stage" aria-label="{safe_title} three scheme comparison">
    <!-- Scheme A: Editorial Hero + Vertical Lighting Focus -->
    <section class="phone" aria-label="Scheme A">
      <div class="topbar">
        <button class="glass-pill" type="button">{safe_title}</button>
        <button class="glass-icon-btn" type="button" aria-label="Auto mode">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5">
            <circle cx="8" cy="8" r="5" />
          </svg>
        </button>
      </div>
      <div style="margin-top: 12px;">
        <div class="hero-num">22.5°</div>
        <div class="sub-meta">46% RH · Quiet Air · 72% 3800K</div>
      </div>
      <div class="hero-canvas">
        <div class="room-backdrop">[Scheme A Hero: Bright Living Room + Vertical Dimmer]</div>
      </div>
      <div class="matte-row">
        <div class="matte-panel">
          <div class="panel-label">Daylight</div>
          <div class="panel-val">3800K</div>
        </div>
        <div class="matte-panel">
          <div class="panel-label">Target</div>
          <div class="panel-val">22.0°</div>
          <div class="stepper">
            <button class="glass-icon-btn" type="button" aria-label="Decrease target">
              <svg width="12" height="12" viewBox="0 0 12 12"><path d="M2.5 6h7" stroke="#1c1d1f" stroke-width="1.6" stroke-linecap="round"/></svg>
            </button>
            <button class="glass-icon-btn" type="button" aria-label="Increase target">
              <svg width="12" height="12" viewBox="0 0 12 12"><path d="M6 2.5v7M2.5 6h7" stroke="#1c1d1f" stroke-width="1.6" stroke-linecap="round"/></svg>
            </button>
          </div>
        </div>
      </div>
      <div class="seg-tabs" role="tablist">
        <button class="seg-tab active" type="button">Morning</button>
        <button class="seg-tab" type="button">Focus</button>
        <button class="seg-tab" type="button">Lounge</button>
        <button class="seg-tab" type="button">Dusk</button>
      </div>
    </section>

    <!-- Scheme B: Spatial Top-Down Floorplan + Single Primary Dark CTA -->
    <section class="phone" aria-label="Scheme B">
      <div class="topbar">
        <button class="glass-pill" type="button">{safe_title}</button>
        <span class="glass-pill">Shades 65%</span>
      </div>
      <div class="hero-canvas">
        <div class="floorplan-box">[Scheme B Hero: Top-Down Plan]</div>
      </div>
      <div class="matte-row">
        <div class="matte-panel">
          <div class="panel-label">Climate · Steady</div>
          <div class="panel-val">22.5°</div>
        </div>
        <div class="matte-panel">
          <div class="panel-label">Daylight · Soft Sun</div>
          <div class="panel-val">72%</div>
        </div>
      </div>
      <div class="dimmer-track" aria-label="Daylight dimmer">
        <div class="dimmer-thumb" title="Drag to engage refractive glass"></div>
      </div>
      <button class="cta-dark" type="button">Apply Scene</button>
    </section>

    <!-- Scheme C: Minimalist Single Pendant + Curved Warmth Control -->
    <section class="phone" aria-label="Scheme C">
      <div class="topbar">
        <button class="glass-pill" type="button">Living Room</button>
        <button class="glass-pill" type="button">Auto</button>
      </div>
      <div class="hero-canvas">
        <div class="pendant-hero">
          <div class="pendant-lamp" aria-hidden="true"></div>
          <div class="hero-num">72%</div>
          <span class="glass-pill">3800K Soft Sun</span>
        </div>
      </div>
      <div class="matte-row">
        <div class="matte-panel">
          <div class="panel-label">Climate</div>
          <div class="panel-val">22.5°</div>
        </div>
        <div class="matte-panel">
          <div class="panel-label">Air · Quiet Air</div>
          <div class="panel-val">46%</div>
        </div>
      </div>
      <div class="seg-tabs" role="tablist">
        <button class="seg-tab active" type="button">Morning</button>
        <button class="seg-tab" type="button">Focus</button>
        <button class="seg-tab" type="button">Lounge</button>
        <button class="seg-tab" type="button">Dusk</button>
      </div>
    </section>
  </main>
</body>
</html>
"""


def audit_html_content(content: str) -> List[AuditFinding]:
    """Inspect HTML content for common AI UI slop and Liquid Glass overuse."""
    findings: List[AuditFinding] = []

    backdrop_hits = len(re.findall(r"backdrop-filter\s*:", content, re.I))
    if backdrop_hits > 4:
        findings.append(
            AuditFinding(
                severity="warn",
                rule="glass-restraint",
                message=(
                    f"检测到 {backdrop_hits} 处 backdrop-filter，需确认没有把纯信息卡片/整屏背景糊成毛玻璃（玻璃仅限交互控件使用）。"
                ),
                count=backdrop_hits,
            )
        )

    pure_black_hits = len(re.findall(r"(?:#000000\b|#000\b|rgb\(\s*0\s*,\s*0\s*,\s*0\s*\))", content, re.I))
    if pure_black_hits > 0:
        findings.append(
            AuditFinding(
                severity="warn",
                rule="avoid-pure-black",
                message="检测到纯黑 #000/#000000，浅色质感稿建议改用暖深炭灰（如 #1c1d1f / #1f242d）降低生硬对比。",
                count=pure_black_hits,
            )
        )

    neon_purple_hits = len(re.findall(r"(?:#6366f1|#8b5cf6|#a855f7|linear-gradient\([^)]*#(?:6366f1|8b5cf6))", content, re.I))
    if neon_purple_hits > 0:
        findings.append(
            AuditFinding(
                severity="warn",
                rule="avoid-ai-neon-gradient",
                message="检测到典型 AI 紫蓝渐变色，建议切回浅暖白画廊底与克制浅灰材质。",
                count=neon_purple_hits,
            )
        )

    raw_stepper_hits = len(re.findall(r"<button[^>]*>\s*[+-]\s*</button>", content, re.I))
    if raw_stepper_hits > 0:
        findings.append(
            AuditFinding(
                severity="error",
                rule="optical-svg-stepper",
                message="发现按钮内直接使用纯文本 `+` 或 `-`，易出现视觉偏轴，请替换为居中绘制的 SVG 图标。",
                count=raw_stepper_hits,
            )
        )

    lorem_hits = len(re.findall(r"\b(?:lorem ipsum|dolor sit amet|placeholder text)\b", content, re.I))
    if lorem_hits > 0:
        findings.append(
            AuditFinding(
                severity="error",
                rule="real-domain-copy",
                message="检测到 Lorem Ipsum 占位假字，第一稿探索必须使用真实业务数据和准确状态词。",
                count=lorem_hits,
            )
        )

    tiny_font_matches = [
        int(px) for px in re.findall(r"font-size\s*:\s*(\d+)px", content, re.I) if int(px) < 10
    ]
    if tiny_font_matches:
        findings.append(
            AuditFinding(
                severity="warn",
                rule="no-tiny-clutter",
                message=f"发现 {len(tiny_font_matches)} 处小于 10px 的超小字号（最小 {min(tiny_font_matches)}px），建议清理角落装饰废字。",
                count=len(tiny_font_matches),
            )
        )

    return findings


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gemini 4 Neon First-Draft UI Workflow CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_prompt = sub.add_parser("prompt", help="Print copy-ready prompt for Steps 1-6")
    p_prompt.add_argument("--step", default="all", help="Step number 1..6 or 'all'")

    p_init = sub.add_parser("init-showcase", help="Create 4:3 warm-white 3-scheme HTML draft")
    p_init.add_argument("--out", required=True, help="Output HTML file path")
    p_init.add_argument("--title", default="Talo Living Room", help="App/Screen domain title")

    p_audit = sub.add_parser("audit-html", help="Audit an HTML draft for AI slop & glass overuse")
    p_audit.add_argument("--file", required=True, help="Path to HTML file to audit")
    p_audit.add_argument("--json", action="store_true", help="Print structured JSON output")

    args = parser.parse_args(argv)

    if args.cmd == "prompt":
        if args.step == "all":
            for idx in sorted(STEP_PROMPTS):
                item = STEP_PROMPTS[idx]
                print(f"=== {item['title']} ===\n{item['prompt']}\n")
            return 0
        try:
            idx = int(args.step)
        except ValueError:
            print(f"Invalid step: {args.step}", file=sys.stderr)
            return 2
        if idx not in STEP_PROMPTS:
            print(f"Step must be 1..6 or 'all', got {idx}", file=sys.stderr)
            return 2
        item = STEP_PROMPTS[idx]
        print(f"=== {item['title']} ===\n{item['prompt']}")
        return 0

    if args.cmd == "init-showcase":
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(build_showcase_html(args.title), encoding="utf-8")
        print(f"Generated 4:3 3-scheme showcase HTML: {out_path}")
        return 0

    if args.cmd == "audit-html":
        target = Path(args.file)
        if not target.is_file():
            print(f"HTML file not found: {target}", file=sys.stderr)
            return 2
        findings = audit_html_content(target.read_text(encoding="utf-8", errors="ignore"))
        if args.json:
            print(json.dumps([asdict(f) for f in findings], ensure_ascii=False, indent=2))
        elif not findings:
            print(f"[PASS] {target}: 未检出典型 AI 味、玻璃滥用或偏轴字符瑕疵。")
        else:
            print(f"[AUDIT] {target}: 发现 {len(findings)} 类可优化项")
            for f in findings:
                print(f"- [{f.severity.upper()}] ({f.rule}, x{f.count}): {f.message}")
        return 1 if any(f.severity == "error" for f in findings) else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
