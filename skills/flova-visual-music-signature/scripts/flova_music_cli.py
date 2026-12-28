#!/usr/bin/env python3
"""
Flova Koda Visual Music & Xianyu Dynamic Signature CLI (pure Python stdlib).

Subcommands:
- templates: Inspect the 4 visual music templates (mercury_moon, molten_gold, cat_eye, blood_moon)
- gen-config: Output a ready-to-paste Flova Koda JSON template config for a new licensed song
- prompt: Generate customized Flova Koda prompts for visual music or Xianyu dynamic signature orders
- xianyu-quote: Compute mid-tier Xianyu pricing band and delivery format spec (black MP4 vs Alpha MOV/GIF)
- qa-check: Validate pre-export loudness (-14.0 LUFS), true peak, and music copyright whitelist compliance
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

TEMPLATES = {
    "mercury_moon": {
        "name": "水银月",
        "typography": "水银流光",
        "subtitle": "CHAPTER I  //  MERCURY MOON LIQUID DROP",
        "opening": "水银涟漪 + 液态银海",
        "drop_fx": "珠落琴弦撞镜 + 磁流体声波环",
        "best_genres": "国潮混音 / 深夜降调",
        "duration": 20.9,
        "colors": {"主色": "#c8d8f0", "副色": "#a86cff", "波形": "#79c8ff"},
    },
    "molten_gold": {
        "name": "熔金黑洞",
        "typography": "东方映画混排",
        "subtitle": "TRACK 01  //  MOLTEN GOLD VINYL IMPACT",
        "opening": "黑白碎片 + 熔金吸积盘",
        "drop_fx": "微距唱针溅火花 + 黑胶唱片砸镜 + 激光烧出签名",
        "best_genres": "复古港风 / 车载低音",
        "duration": 20.9,
        "colors": {"主色": "#f5b841", "副色": "#ff7a1a", "波形": "#ffd27d"},
    },
    "cat_eye": {
        "name": "裂空猫瞳",
        "typography": "赛博电光",
        "subtitle": "VOLT EDITION  //  CYBER IRIS SPECTRUM",
        "opening": "雷暴劈封 + 巨瞳骤缩",
        "drop_fx": "雷电扑镜 + 四爪撕屏 + 虹膜频谱爆发 + 双瞳闭眼",
        "best_genres": "高燃 DJ / 慢摇电音",
        "duration": 20.9,
        "colors": {"主色": "#a6ff2e", "副色": "#9c5cff", "波形": "#5ef2ff"},
    },
    "blood_moon": {
        "name": "血月焚海",
        "typography": "赤月戏腔",
        "subtitle": "CHAPTER II  //  BLOOD MOON OPERA DROP",
        "opening": "端内 Seedream 5.5 2K 实拍夜海 + 黑曜悬浮播放器",
        "drop_fx": "火凤陨石 9 块三维裂屏 + 烈焰日晷火轮",
        "best_genres": "史诗国风 / 汽水推歌",
        "duration": 29.0,
        "colors": {"主色": "#ff3e38", "副色": "#ffb83d", "波形": "#ff5c4d"},
    },
}

XIANYU_TIERS = {
    "basic_template": {
        "label": "基础模板动态水印（不推荐内卷）",
        "price_rmb": "10-30 元/单",
        "strategy": "放弃 9.9 元低价内卷池，用原创 8 秒前后对比样片引导客户升级至中端定制。",
    },
    "signature": {
        "label": "定制动态签名水印 ★（主力甜点区）",
        "price_rmb": "50-150 元/单",
        "strategy": "收取透明底签名图，Koda 分钟级输出流体/电弧/霓虹手写签名动效。",
    },
    "avatar": {
        "label": "专属动态头像 Logo ★（高利润甜点区）",
        "price_rmb": "150-500 元/单",
        "strategy": "头像光弧徽章 + 签名联动，停帧框选一句精修 + 录 3 秒 V 键前后对比发客户确认。",
    },
    "vi": {
        "label": "商业动态 VI 片头",
        "price_rmb": "800-3000+ 元/单",
        "strategy": "Koda 搭初版高密动效骨架，必要时导出接本机 AE / PR 商业精修收口。",
    },
}


def cmd_templates(args: argparse.Namespace) -> dict[str, Any]:
    if args.name:
        return {"template": args.name, "spec": TEMPLATES[args.name]}
    return {"resolution": "2340x1080 @ 30fps", "count": len(TEMPLATES), "templates": TEMPLATES}


def cmd_gen_config(args: argparse.Namespace) -> dict[str, Any]:
    t = TEMPLATES[args.template]
    cfg = {
        "名称": f"{t['name']}模板 · {args.song}",
        "特效方案": t["name"],
        "排版风格": t["typography"],
        "顶部副标": t["subtitle"],
        "音乐": {"文件": args.audio, "从第几秒开始": 0, "时长": args.duration or t["duration"], "音量": 1.0},
        "节拍": {"每分钟拍数": "自动", "第一拍": "自动", "高潮点": "自动"},
        "签名": {
            "头像": f"定制素材/{args.brand}头像_黑底.png",
            "标志_透明底": f"定制素材/{args.brand}头像_透明底.png",
            "手写签名_透明底": f"定制素材/{args.brand_en}签名_白色透明底.png",
            "飘带上": args.brand,
            "飘带下": args.brand_en,
        },
        "开头文字": args.pov,
        "夜海底图": "素材/夜海底图.jpg",
        "歌曲封面": "素材/新歌封面_方图.png",
        "歌名": args.song,
        "播放器状态标": "NOW PLAYING · 汽水音乐",
        "歌词": [
            {"秒": 0.30, "到": 3.50, "字": "第一句歌词放这里", "唱起": 0.05, "唱止": 2.95},
            {"秒": 10.30, "到": 12.95, "字": "副歌高潮 Drop 踩拍句", "唱起": 0.05, "唱止": 2.42},
        ],
        "颜色": t["colors"],
        "时间微调": {"歌曲封面收": 15.34, "签名": 15.95},
    }
    out_path = None
    if args.output:
        p = Path(args.output)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        out_path = str(p)
    return {"output_path": out_path, "config": cfg}


def cmd_prompt(args: argparse.Namespace) -> dict[str, Any]:
    if args.mode == "music":
        text = (
            f"我已上传一段【{args.duration}秒已授权音频】、一张【方图封面】以及我的【头像、透明底标志与白色透明底手写签名】。\n"
            "请帮我按 2340×1080、30fps 横屏搭建一套可复用的暗黑视觉音乐时间线：\n"
            "1. 自动识别音频 BPM、第一拍和副歌 Drop 高潮点，全部转场踩拍，响度保持平稳（-14.0 LUFS）；\n"
            f"2. 先用端内图像模型生成一张暗调【{args.scene}】实拍感底板，开场叠一块悬浮黑曜磨砂播放器（旋转黑胶边、频谱、进度条和 NOW PLAYING 状态标），重拍扫光揭开彩色封面并点亮红心；\n"
            "3. 顶部留 POV 互动钩子文案，底层过渡到深色 DAW 多轨音频视图；\n"
            "4. 高潮前 11 拍切入我的专属头像动态神徽，Drop 瞬间将画面炸成三维碎片切入歌曲封面与频谱环；\n"
            "5. 后段亮出透明底标志和逐笔流光手写签名，最后 3 秒随尾音淡出；\n"
            "6. 把音频、封面、歌词起止秒、配色和签名路径抽成一份 JSON 配置，方便后续换歌一键复用。"
        )
        return {"mode": "music", "prompt": text}
    text = (
        "我上传了客户的【头像图】和【白色透明底手写签名 PNG】，请制作一段 6–8 秒、30fps 的定制动态签名水印视频（适配黑底滤色叠加与透明通道导出）：\n"
        f"1. 风格选【{args.style}】，主色【{args.primary}】，副色【{args.secondary}】；\n"
        "2. 前 1.5 秒：高能光弧沿头像轮廓扫过，中心亮起头像徽章并带轻微粒子散射；\n"
        "3. 1.5–4.5 秒：头像平滑移至一侧（或上方），按真实笔顺逐笔流光写出客户手写签名，笔画边缘锐利不糊字；\n"
        "4. 尾声停顿 1 秒保持清晰可读，最后自然消散或无缝循环；\n"
        "5. 完成后帮我检查有无裁切边缘或黑框残留。"
    )
    return {"mode": "signature", "prompt": text}


def cmd_xianyu_quote(args: argparse.Namespace) -> dict[str, Any]:
    tier = XIANYU_TIERS[args.tier]
    deliverables = ["纯黑底 MP4（剪映/抖音直接选「滤色」叠加，体积小最省心）"]
    if args.needs_alpha:
        deliverables.append("带 Alpha 透明通道的 MOV（ProRes 4444）或透明 GIF（供专业剪辑师/直播间贴片）")
    addons = []
    if args.needs_static_design:
        addons.append("客户未自备透明底手写签名 PNG：单独加收静态签名设计费（勿免费打包进基础报价）")
    return {
        "tier": args.tier,
        "label": tier["label"],
        "recommended_price_band": tier["price_rmb"],
        "strategy": tier["strategy"],
        "deliverables": deliverables,
        "addon_notices": addons,
        "revision_tip": "客户反馈微调时，在 Flova Koda 停帧框选精修并按 V 键录 3 秒前后对比图发买家确认。",
    }


def cmd_qa_check(args: argparse.Namespace) -> dict[str, Any]:
    issues = []
    if abs(args.lufs - (-14.0)) > 1.0:
        issues.append(f"响度 {args.lufs} LUFS 偏离 -14.0 LUFS 目标（建议控制在 -15.0 ~ -13.0 LUFS）")
    if args.true_peak > -1.0:
        issues.append(f"真峰值 {args.true_peak} dBTP 过高，存在爆音削波风险（建议 <= -1.0 dBTP，实盘范例 -5.3 dBTP）")
    if args.licensed != "yes":
        issues.append("严重版权红线：未走官方推歌白名单 / 授权曲库 / AI 无版权音乐，极易触发账号限制投稿（参考树枝上的渡鸦 45.4 万粉案例）")
    return {
        "passed": len(issues) == 0,
        "lufs": args.lufs,
        "true_peak_dbtp": args.true_peak,
        "licensed": args.licensed,
        "issues": issues,
        "checklist": [
            "响度归一 -14.0 LUFS、零爆音、零卡帧、无过强频闪",
            "歌词不遮挡播放器进度条与底部安全区",
            "签名边缘清晰无黑框或裁切残影",
            "音频已获官方推广任务白名单授权或为原创无版权曲目",
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Flova Koda Visual Music & Xianyu Signature CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s_t = sub.add_parser("templates", help="List or inspect the 4 visual music templates")
    s_t.add_argument("--name", choices=list(TEMPLATES.keys()))
    s_t.add_argument("--json", action="store_true")

    s_gc = sub.add_parser("gen-config", help="Generate a reusable Flova Koda JSON template config")
    s_gc.add_argument("--template", choices=list(TEMPLATES.keys()), default="blood_moon")
    s_gc.add_argument("--song", required=True)
    s_gc.add_argument("--audio", required=True)
    s_gc.add_argument("--brand", default="九猫")
    s_gc.add_argument("--brand-en", default="9 CAT MUSIC")
    s_gc.add_argument("--pov", default="Pov：用一张最[意气风发]的照片 配上这首歌")
    s_gc.add_argument("--duration", type=float)
    s_gc.add_argument("--output")
    s_gc.add_argument("--json", action="store_true")

    s_pr = sub.add_parser("prompt", help="Generate customized Flova Koda prompts")
    s_pr.add_argument("--mode", choices=["music", "signature"], required=True)
    s_pr.add_argument("--scene", default="夜海翻涌/冷夜都市")
    s_pr.add_argument("--duration", default="25-29")
    s_pr.add_argument("--style", default="暗黑液态银")
    s_pr.add_argument("--primary", default="#7fdcff")
    s_pr.add_argument("--secondary", default="#ff8fdc")
    s_pr.add_argument("--json", action="store_true")

    s_xq = sub.add_parser("xianyu-quote", help="Compute Xianyu custom motion order quote & delivery spec")
    s_xq.add_argument("--tier", choices=list(XIANYU_TIERS.keys()), required=True)
    s_xq.add_argument("--needs-static-design", action="store_true")
    s_xq.add_argument("--needs-alpha", action="store_true")
    s_xq.add_argument("--json", action="store_true")

    s_qa = sub.add_parser("qa-check", help="Validate pre-export loudness and copyright redline")
    s_qa.add_argument("--lufs", type=float, default=-14.0)
    s_qa.add_argument("--true-peak", type=float, default=-5.3)
    s_qa.add_argument("--licensed", choices=["yes", "no"], default="yes")
    s_qa.add_argument("--json", action="store_true")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    res = {
        "templates": cmd_templates,
        "gen-config": cmd_gen_config,
        "prompt": cmd_prompt,
        "xianyu-quote": cmd_xianyu_quote,
        "qa-check": cmd_qa_check,
    }[args.command](args)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
