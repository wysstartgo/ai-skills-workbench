#!/usr/bin/env python3
"""GPT-6.3 Astra 21 个社区案例图谱检索与工程架构生成 CLI（零第三方依赖）。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).resolve().parent.parent / "references" / "catalog.json"

BENCHMARK_ROWS = [
    {"id": 2, "domain": "3D Flight Sim", "metric": "28h+ 连续 Persistent 运行，夜间自主补充程序化建筑与地标"},
    {"id": 5, "domain": "Blender Fluid", "metric": "15 分钟完成 13.5s 鲸鱼跃海仿真"},
    {"id": 6, "domain": "Racing Game", "metric": "1 条 Prompt + 24h Persistent 模式产出完整 75s 可玩赛车"},
    {"id": 9, "domain": "Sagrada Familia", "metric": "1 条 Prompt + 20h 自动采集图纸卫星图，重建 144 年历史 4K Blender 延展片"},
    {"id": 10, "domain": "Robotics CAD", "metric": "直接解析 CAD 与 100Hz 关节运动轨迹生成 Blender 数字孪生科普片"},
    {"id": 11, "domain": "Demoscene", "metric": "4,093 字节程序实现轨道→地面俯冲 + 立体声配乐"},
    {"id": 15, "domain": "Embodied Robotics", "metric": "Embodied First Exam 首破 4/7；USB 插拔步数降 32%（1,071→727）；色差降 14.5%"},
    {"id": 17, "domain": "High-Density PCB", "metric": "~1 天走通曾耗时 1 个月的 BGA 多层板（564 封装 / 9,627 线 / 1,450 过孔）"},
    {"id": 18, "domain": "KiCad Pocket PC", "metric": "31 分钟将 8 层压至 6 层，挪动 87 器件，走线长度 -22%，过孔 -33%"},
    {"id": 20, "domain": "Microfilm Scanner", "metric": "4 秒/高清图自动扫描，预计压缩 2/3 工期，单卷成本近乎 0（约 $100 月额度的 2%）"},
    {"id": 21, "domain": "1840s Cipher", "metric": "无密钥破译 5,703 位萨克森外交数字密文（2–4 位变长音节/姓名编码）"},
]

BLUEPRINTS = {
    "A": "用 {stack} 构建交互式实时 3D 场景/游戏；若启用 Persistent 模式，声明 20–24h 运行预算、自由数据源节流规则、与每阶段自动录屏自审标准。",
    "B": "采用历史档案/CAD 模型/100Hz 遥测作为硬真实底座，先出灰模验证镜头调度与材质光线，再逐镜渲染至 4K；可拆分 Blender 几何脚本与独立渲染循环。",
    "C": "对输入实拍视频/音频进行逐帧+波形联合感知，输出带时间戳的 3D AR 空间标注或反事实最佳运动叠加层（Shadow Coaching / Stem 混音协同）。",
    "D": "对于硬件 PCB，锁定不可移动的连接器/屏幕坐标 (`locked footprints`)，把缩减层数、过孔数与总走线长度设为定量优化目标；对于具身控制，强优先检查环境物理安全交互。",
    "E": "将物理外设软件界面/光学微调设为观察-动作闭环（target: 4s/帧），或对未解数据先建立统计学频率锚点再做领域词假设推演。",
}


def load_catalog() -> list[dict[str, Any]]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def cmd_list(args: argparse.Namespace) -> int:
    rows = load_catalog()
    if args.track:
        rows = [r for r in rows if r["track"].upper() == args.track.upper()]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for r in rows:
            print(f"#{r['idx']:02d} [Track {r['track']}] {r['author']} | {'/'.join(r['stack'])} -> {r['highlight_zh']}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    q = args.query.lower()
    rows = load_catalog()
    hits = [
        r for r in rows
        if q in r["text"].lower()
        or q in r["highlight_zh"].lower()
        or q in r["author"].lower()
        or any(q in s.lower() for s in r["stack"])
    ]
    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        print(f"关键词 '{args.query}' 共匹配 {len(hits)} 个案例：")
        for r in hits:
            print(f"  - #{r['idx']:02d} [Track {r['track']}] {r['author']}: {r['highlight_zh']}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    rows = load_catalog()
    match = [r for r in rows if r["idx"] == args.id]
    if not match:
        print(f"未找到编号 #{args.id}", file=sys.stderr)
        return 1
    r = match[0]
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"#{r['idx']:02d} [Track {r['track']} - {r['track_name']}]")
        print(f"作者: {r['author']} | 原推: {r['tweet_url']}")
        print(f"技术栈: {', '.join(r['stack'])}")
        print(f"核心战绩: {r['highlight_zh']}")
        if r["external_urls"]:
            print(f"外链: {', '.join(r['external_urls'])}")
        if r["local_sample_video"]:
            print(f"本地视频样本: {r['local_sample_video']}")
        print("-" * 72)
        print(r["text"])
    return 0


def cmd_benchmarks(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps(BENCHMARK_ROWS, ensure_ascii=False, indent=2))
    else:
        print("GPT-6.3 Astra 社区实测硬核量化战绩速览：")
        for b in BENCHMARK_ROWS:
            print(f"  #{b['id']:02d} [{b['domain']:<17}] {b['metric']}")
    return 0


def cmd_blueprint(args: argparse.Namespace) -> int:
    t = args.track.upper()
    tpl = BLUEPRINTS[t].replace("{stack}", args.stack)
    payload = {"track": t, "stack": args.stack, "prompt_blueprint": tpl}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"[Track {t} 工程起手式模板]")
        print(tpl)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="GPT-6.3 Astra 21 案例图谱与模式检索 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="按赛道筛选并列出案例")
    p_list.add_argument("--track", choices=["A", "B", "C", "D", "E"])
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", help="按关键词全文检索 21 案例")
    p_search.add_argument("--query", required=True)
    p_search.add_argument("--json", action="store_true")
    p_search.set_defaults(func=cmd_search)

    p_show = sub.add_parser("show", help="查看指定编号案例完整图文、视频与全文")
    p_show.add_argument("--id", type=int, required=True)
    p_show.add_argument("--json", action="store_true")
    p_show.set_defaults(func=cmd_show)

    p_bm = sub.add_parser("benchmarks", help="导出全部量化战绩对照表")
    p_bm.add_argument("--json", action="store_true")
    p_bm.set_defaults(func=cmd_benchmarks)

    p_bp = sub.add_parser("prompt-blueprint", help="按赛道导出工程级 Prompt 约束架构")
    p_bp.add_argument("--track", choices=["A", "B", "C", "D", "E"], required=True)
    p_bp.add_argument("--stack", default="Blender / Three.js / KiCad")
    p_bp.add_argument("--json", action="store_true")
    p_bp.set_defaults(func=cmd_blueprint)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
