#!/usr/bin/env python3
"""Ghibli 3D Web Game Pipeline CLI (based on Haifengban / @MarkBaii) — pure Python 3 stdlib.

Subcommands:
1. atlas-prompt  : Generate an orthographic N×M zero-margin facade atlas prompt (based on Prompt 03).
2. feel-budget   : Compute downhill speed, roof-jump timing, 0.13s input buffer/coyote frames & 60Hz sweep plan.
3. level-pacing  : Plan a multi-act downhill course rhythm (default 616m) avoiding monotonous obstacle spacing.
4. skeleton-spec : Output the 15-bone character rig, cloth skinning weights & foot-first 2-bone IK spec.
5. asset-budget  : Audit a local dist/ web-game folder against the <=5 MB mobile-instant-play budget.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


def _emit(payload: dict[str, Any], as_json: bool, lines: list[str]) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines))


def cmd_atlas_prompt(args: argparse.Namespace) -> int:
    cols = args.cols
    rows = args.rows
    total = cols * rows
    theme = args.theme.strip()
    style = args.style.strip()
    shops = [s.strip() for s in args.shops.split(",") if s.strip()] if args.shops else [
        "奶油色红白棚面包店",
        "浅蓝绿木板渔具店",
        "暖黄柠檬果蔬店",
        "蓝白棚瓷砖咖啡馆",
        "珊瑚粉花店",
        "深木色茶屋",
    ]
    while len(shops) < total:
        shops.append(f"{theme}特色小店 #{len(shops) + 1}")
    shops = shops[:total]

    prompt_zh = (
        f"生成一张 {cols} 比 {rows} 横向构图的 2D 游戏贴图图集，精确均分为 {cols} 列 {rows} 行共 {total} 个正方形格子，"
        "格间紧贴无留白，绝对不含屋顶、天空、马路、行人或边框。"
        f"每格是一间「{theme}」两层小店的平视正立面，墙面严格平行于镜头。"
        f"一层带招牌与遮阳棚，二层带木窗、盆栽或生活细节。{total} 间依次为：{'、'.join(shops)}。"
        f"{style}，不要照片风格，不要透视畸变。"
    )

    payload = {
        "command": "atlas-prompt",
        "theme": theme,
        "grid": {"cols": cols, "rows": rows, "total_cells": total},
        "shops": shops,
        "prompt_zh": prompt_zh,
        "qa_checklist": [
            f"沿 {cols - 1} 条竖线与 {rows - 1} 条横线切分，确认每间店铺完整无裁断。",
            "检查所有墙面与窗框水平垂直，无近大远小透视歪斜。",
            "确认无天空、马路、行人或外边框残留；转 WebP 后再核查招牌小字清晰度。",
        ],
    }

    lines = [
        f"## {cols}×{rows} 零透视正立面贴图图集提示词（基于提示词 03）",
        "",
        "```text",
        prompt_zh,
        "```",
        "",
        "### 切分验收清单",
        *[f"- {c}" for c in payload["qa_checklist"]],
    ]
    _emit(payload, args.json, lines)
    return 0


def cmd_feel_budget(args: argparse.Namespace) -> int:
    speed_mps = args.speed_kmh / 3.6
    fps = args.fps
    dt = 1.0 / fps
    buffer_frames = max(1, round(args.buffer_sec * fps))
    coyote_frames = max(1, round(args.coyote_sec * fps))

    # Parabolic jump kinematics: h = v^2 / (2g) => v0 = sqrt(2*g*h), air_time = 2*v0/g
    g = args.gravity
    v0 = math.sqrt(2.0 * g * args.jump_height_m)
    air_time_s = 2.0 * v0 / g
    jump_horizontal_m = speed_mps * air_time_s

    # Roof contact height window (time descending through roof_y)
    can_clear_height = args.jump_height_m > args.car_height_m
    roof_ride_time_s = args.car_length_m / speed_mps
    roof_ride_frames = round(roof_ride_time_s * fps)
    lead_dist_m = round(speed_mps * (air_time_s * 0.5), 2)

    sweep_cases = [
        "撞击车尾失败（起跳偏晚）",
        "下降阶段轮子精准落上车顶滑行（+350 分 + 解锁二次起跳）",
        "完整飞跃整辆车（+300 分）",
        f"落地前提前 {args.buffer_sec:.2f}s（{buffer_frames} 帧）按跳触发输入缓冲",
        f"刚滑出车顶后 {args.coyote_sec:.2f}s（{coyote_frames} 帧）内起跳触发土狼时间",
    ]

    payload = {
        "command": "feel-budget",
        "inputs": {
            "speed_kmh": args.speed_kmh,
            "speed_mps": round(speed_mps, 2),
            "car_length_m": args.car_length_m,
            "car_height_m": args.car_height_m,
            "jump_height_m": args.jump_height_m,
            "gravity_mps2": g,
            "fps": fps,
        },
        "derived_feel_metrics": {
            "jump_initial_velocity_mps": round(v0, 2),
            "full_air_time_s": round(air_time_s, 3),
            "full_jump_distance_m": round(jump_horizontal_m, 2),
            "can_clear_car_roof": can_clear_height,
            "recommended_takeoff_lead_m": lead_dist_m,
            "roof_ride_duration_s": round(roof_ride_time_s, 3),
            "roof_ride_frames": roof_ride_frames,
            "input_buffer_frames": buffer_frames,
            "coyote_time_frames": coyote_frames,
        },
        "deterministic_60hz_test_plan": {
            "step_dt_s": round(dt, 5),
            "step_increment": f"每局把起跳时刻往后推 1/{fps} 秒，关闭慢动作",
            "required_recordings": sweep_cases,
        },
    }

    lines = [
        f"## 下坡滑板手感与 60Hz 步进验证参数（巡航 `{args.speed_kmh} km/h` ≈ `{speed_mps:.2f} m/s`）",
        f"- **起跳初速 / 滞空 / 水平跨越**：`{v0:.2f} m/s` · `{air_time_s:.3f}s` · `{jump_horizontal_m:.2f} m`（能否越过 `{args.car_height_m}m` 车顶：`{'是' if can_clear_height else '否，需抬高跳跃高度'}`）",
        f"- **车顶滑行窗口**：车长 `{args.car_length_m}m` ≈ `{roof_ride_time_s:.3f}s`（`{roof_ride_frames}` 帧）",
        f"- **手感宽容帧（{fps}Hz）**：输入缓冲 `{args.buffer_sec}s = {buffer_frames} 帧` ｜ 土狼时间 `{args.coyote_sec}s = {coyote_frames} 帧`",
        "",
        "### 必须录制的 5 类确定性 60Hz 步进证据（提示词 05）",
        *[f"- {c}" for c in sweep_cases],
    ]
    _emit(payload, args.json, lines)
    return 0


def cmd_level_pacing(args: argparse.Namespace) -> int:
    total_m = args.length_m
    acts = [
        ("Act 1 · 坡顶启航与无形教学", 0.00, 0.16, "宽车缝、单车减速带，让玩家自然学会 A/D 绕行与空格越车（+300）"),
        ("Act 2 · 车顶连跳爽点段", 0.16, 0.38, "排列适合落顶与连续二段跳的复古小车/公交车队列（+350 车顶滑行）"),
        ("Act 3 · 十字路口节奏突变", 0.38, 0.58, "插入横向电车/十字路口大型障碍与视角压迫，打破单调节奏"),
        ("Act 4 · 木跳台空中花式高潮", 0.58, 0.82, "布置木跳台与子弹时间窗口，触发不重复 4 种花式（后空翻/侧空翻/360°/踢翻板）"),
        ("Act 5 · 海风码头极限冲刺", 0.82, 1.00, "坡度放缓、海面全景敞开、密集收尾连跳冲向海边码头终点"),
    ]
    segments = []
    for name, s_ratio, e_ratio, desc in acts:
        start_m = round(total_m * s_ratio)
        end_m = round(total_m * e_ratio)
        segments.append({"act": name, "start_m": start_m, "end_m": end_m, "span_m": end_m - start_m, "design": desc})

    payload = {"command": "level-pacing", "total_length_m": total_m, "segments": segments}
    lines = [f"## 下坡关卡五段式节奏蓝图（总长 `{total_m} m`）", ""]
    for seg in segments:
        lines.append(f"- **`{seg['start_m']}m – {seg['end_m']}m`（{seg['span_m']}m）· {seg['act']}**：{seg['design']}")
    _emit(payload, args.json, lines)
    return 0


def cmd_skeleton_spec(args: argparse.Namespace) -> int:
    bones = [
        {"group": "torso (3)", "chain": ["pelvis", "spine", "neck"]},
        {"group": "left_arm (3)", "chain": ["left_upper_arm", "left_forearm", "left_hand"]},
        {"group": "right_arm (3)", "chain": ["right_upper_arm", "right_forearm", "right_hand"]},
        {"group": "left_leg (3)", "chain": ["left_thigh", "left_shin", "left_foot"]},
        {"group": "right_leg (3)", "chain": ["right_thigh", "right_shin", "right_foot"]},
    ]
    payload = {
        "command": "skeleton-spec",
        "total_bones": 15,
        "hierarchy": bones,
        "cloth_skinning_rule": "沿肢体轴向生成多圈粗细不同的椭圆截面并放样成网格；膝/肘上环权重=1.0(上骨)，下环=1.0(下骨)，关节正中过渡环=0.5/0.5混合。",
        "ik_solver": {
            "order": "1. 双脚锁定滑板锚点与板面倾斜角 → 2. 骨盆按俯身/落地曲线下沉 → 3. 由固定大腿长 L1、小腿长 L2 和胯-踝向量 d 用余弦定理反算膝盖弯曲坐标。",
            "law_of_cosines": "cos(knee_angle) = clamp((L1^2 + L2^2 - d^2) / (2 * L1 * L2), -1, 1)",
            "qa_camera": "必须临时切换至角色正侧面正交/近景镜头，核对下蹲时鞋底不脱离滑板、膝盖不反向折断。",
        },
        "vehicle_loft_spec": "8 层水平车身轮廓 → 竖向连面封顶 → 映射车尾/车身手绘贴图 → 装配旋转车轮。",
    }
    lines = [
        "## 程序化立体滑手 15 骨骼 + 脚底优先 IK 规格（提示词 04）",
        "- **总骨骼数**：`15`（中轴 3 + 四肢各 3）",
        *[f"  - `{b['group']}`: `{' -> '.join(b['chain'])}`" for b in bones],
        f"- **衣物放样绑骨**：{payload['cloth_skinning_rule']}",
        f"- **脚底优先 2 骨 IK**：{payload['ik_solver']['order']}",
        f"- **核心公式**：`{payload['ik_solver']['law_of_cosines']}`",
        f"- **验收必查**：{payload['ik_solver']['qa_camera']}",
        f"- **车辆 8 层放样**：{payload['vehicle_loft_spec']}",
    ]
    _emit(payload, args.json, lines)
    return 0


def cmd_asset_budget(args: argparse.Namespace) -> int:
    root = Path(args.dir).expanduser().resolve()
    if not root.exists():
        print(f"error: directory does not exist: {root}", file=sys.stderr)
        return 2

    files = sorted(p for p in root.rglob("*") if p.is_file() and not p.name.startswith("."))
    total_bytes = sum(p.stat().st_size for p in files)
    total_mb = round(total_bytes / (1024 * 1024), 2)
    budget_mb = args.budget_mb
    pngs = [
        {"path": p.relative_to(root).as_posix(), "kb": round(p.stat().st_size / 1024, 1)}
        for p in files
        if p.suffix.lower() == ".png" and p.stat().st_size > 150 * 1024
    ]
    large_js = [
        {"path": p.relative_to(root).as_posix(), "kb": round(p.stat().st_size / 1024, 1)}
        for p in files
        if p.suffix.lower() in {".js", ".mjs"} and p.stat().st_size > 500 * 1024
    ]
    status = "PASS" if total_mb <= budget_mb and not pngs else "NEEDS_COMPRESSION"

    recs: list[str] = []
    if pngs:
        recs.append(f"发现 {len(pngs)} 张大于 150 KB 的 PNG 原图，建议用 `cwebp -q 84` 转为 WebP（参考《海风坂》6 店图集 3.47 MB → 0.75 MB）。")
    if large_js:
        recs.append(f"发现 {len(large_js)} 个大于 500 KB 的 JS 文件，建议用 `esbuild --bundle --minify` 摇树压缩。")
    if total_mb > budget_mb:
        recs.append(f"当前总包体 {total_mb} MB 超出手机秒开目标 {budget_mb} MB，请优先压缩贴图与音频。")
    if not recs:
        recs.append(f"包体 {total_mb} MB 已达标（<= {budget_mb} MB），可进行无痕桌面 + 手机双手试玩验收。")

    payload = {
        "command": "asset-budget",
        "dir": str(root),
        "file_count": len(files),
        "total_mb": total_mb,
        "budget_mb": budget_mb,
        "status": status,
        "uncompressed_pngs_gt_150kb": pngs,
        "large_js_gt_500kb": large_js,
        "recommendations": recs,
    }
    lines = [
        f"## 网页游戏移动端极速上线体积审计（`{status}`）",
        f"- **目录**：`{root}`",
        f"- **文件数 / 总大小**：`{len(files)}` 个文件 · **`{total_mb} MB`**（预算线：`<= {budget_mb} MB`，对标《海风坂》9 文件 4.6 MB）",
        *[f"- **建议**：{r}" for r in recs],
    ]
    _emit(payload, args.json, lines)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ghibli_game_cli.py",
        description="Ghibli 3D Web Game Pipeline CLI (Haifengban 6-Stage Toolkit)",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_at = sub.add_parser("atlas-prompt", help="生成 N×M 零透视正立面贴图图集提示词（提示词 03）")
    p_at.add_argument("--theme", default="海边小镇", help="街景主题")
    p_at.add_argument("--cols", type=int, default=3)
    p_at.add_argument("--rows", type=int, default=2)
    p_at.add_argument("--shops", default="", help="逗号分隔各格店铺列表（可选）")
    p_at.add_argument("--style", default="1990 年代手绘水粉动画质感，暖褐细墨线勾边，夏日晴朗日光配浅蓝阴影")
    p_at.add_argument("--json", action="store_true")
    p_at.set_defaults(func=cmd_atlas_prompt)

    p_fb = sub.add_parser("feel-budget", help="计算下坡车顶连跳、0.13s 宽容帧与 60Hz 步进测试参数")
    p_fb.add_argument("--speed-kmh", type=float, default=50.0)
    p_fb.add_argument("--car-length-m", type=float, default=4.2)
    p_fb.add_argument("--car-height-m", type=float, default=1.5)
    p_fb.add_argument("--jump-height-m", type=float, default=2.1)
    p_fb.add_argument("--gravity", type=float, default=24.0)
    p_fb.add_argument("--fps", type=int, default=60)
    p_fb.add_argument("--buffer-sec", type=float, default=0.13)
    p_fb.add_argument("--coyote-sec", type=float, default=0.13)
    p_fb.add_argument("--json", action="store_true")
    p_fb.set_defaults(func=cmd_feel_budget)

    p_lv = sub.add_parser("level-pacing", help="生成五段式下坡赛道节奏蓝图（默认 616m）")
    p_lv.add_argument("--length-m", type=int, default=616)
    p_lv.add_argument("--json", action="store_true")
    p_lv.set_defaults(func=cmd_level_pacing)

    p_sk = sub.add_parser("skeleton-spec", help="输出 15 骨骼层级、放样衣物与脚底优先 IK 规格")
    p_sk.add_argument("--json", action="store_true")
    p_sk.set_defaults(func=cmd_skeleton_spec)

    p_ab = sub.add_parser("asset-budget", help="审计 dist/ 发布包体是否满足 <= 5 MB 手机秒开预算")
    p_ab.add_argument("--dir", required=True)
    p_ab.add_argument("--budget-mb", type=float, default=5.0)
    p_ab.add_argument("--json", action="store_true")
    p_ab.set_defaults(func=cmd_asset_budget)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
