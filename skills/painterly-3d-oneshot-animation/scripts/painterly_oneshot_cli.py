#!/usr/bin/env python3
"""Painterly 2.5D/3D One-Shot AI Animation Production CLI.

Pure Python 3 standard library helper distilled from @XinWEN2001's 46s viral film
"Less Mean, More Light" workflow (Midjourney + Kling 4.5 Preview):
  - still-prompt: Build anti-plastic 2.5D/3D painterly Midjourney still prompts
  - character-sheet: Generate 3:4 character anchor trio (full body + 2 close-ups)
  - grid-plan: Generate 3x3 9-panel storyboard progression for Kling 4.5 multi-ref hack
  - kling-script: Assemble 4-part director control + 3 visual anchor one-shot prompt
  - benchmark-model: Inspect 6-model painterly 3D benchmark and pick best engine
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

MODEL_BENCHMARK = [
    {
        "id": "midjourney",
        "name": "Midjourney",
        "rank": 1,
        "recommended_for": ["cinematic_tension", "painterly_3d", "extreme_perspective"],
        "strengths": "艺术审美、极端广角仰角构图、失重碎片调度及「3D 体积感 + 2D 油画厚涂笔触」融合断层第一。",
        "caveats": "多镜一致性需搭配 3:4 定妆图并使用 --oref (V7) 或 --cref (V6.1)。",
    },
    {
        "id": "minimax_h3",
        "name": "MiniMax H3",
        "rank": 2,
        "recommended_for": ["oil_impasto_2d"],
        "strengths": "油画颜料堆积感与手绘肌理非常浓郁。",
        "caveats": "整体偏纯 2D 平面油画，缺少三渲二的空间纵深与镜头冲击力。",
    },
    {
        "id": "seedream_5_5",
        "name": "Seedream 5.5",
        "rank": 3,
        "recommended_for": ["anime_beauty"],
        "strengths": "光影通透度与人物美感极其讨喜。",
        "caveats": "气质天然偏唯美日系动漫，强戏剧冲突与粗粝锋芒略显温顺。",
    },
    {
        "id": "kling_img_4",
        "name": "Kling Img 4",
        "rank": 4,
        "recommended_for": ["romantic_illustration"],
        "strengths": "浪漫文艺油画插画氛围自然柔和。",
        "caveats": "极端透视变形与高张力戏剧构图偏保守。",
    },
    {
        "id": "gpt_image_2_6",
        "name": "GPT-Image 2.6",
        "rank": 5,
        "recommended_for": ["prompt_adherence"],
        "strengths": "复杂提示词指令遵循极强，笔触与光影肌理扎实。",
        "caveats": "构图元素偏满，电影级留白与画面呼吸感略逊。",
    },
    {
        "id": "nano_banana",
        "name": "Nano Banana",
        "rank": 6,
        "recommended_for": ["western_comic"],
        "strengths": "欧美手绘漫画感纯正，线稿干净利落。",
        "caveats": "立体光影偏平，三渲二厚涂体积感偏弱。",
    },
]

PACE_PRESETS = {
    "accel_to_stillness": {
        "camera_path": "超广角贴脸急推 → 360度螺旋拉远甩出 → 低机位广角仰拍高速贴地跟拍 → 情绪峰值处骤然静止留白 2 秒 → 极其缓慢平稳地推轨绕移至眼部微距特写",
        "micro_physics": "高速奔跑时发丝与米白衬衫剧烈猎猎飞扬、暗红巨石火星四溅；骤停瞬间紧绷起伏的肩膀彻底松弛，指尖轻触红石龟裂失重，一口轻气吹散成无数炽红轻烟与细碎光尘飘向右侧，眼底由戒备转为清澈释然浅笑",
        "rhythm_cues": "前半段节奏全面加速、压迫感层层堆叠；转折刹那世界仿佛瞬间静音、呼吸放缓；尾声轻盈舒展",
    },
    "void_dive_oneshot": {
        "camera_path": "极端广角低角度近景锁定主角 → 主角向前俯冲跃出时摄影机同步高速旋转拉远 → 穿越深青蓝失重虚空俯冲急推切入下一悬浮微场景",
        "micro_physics": "衣袂与碎发随重力翻转拖出油画笔触轨迹，前景道具碎裂失重向镜头两侧飞掠，主角落位瞬间姿态自然衔接下一动作",
        "rhythm_cues": "一气呵成的惯性俯冲加速，零停顿丝滑接力，保持流畅的电影长镜呼吸感",
    },
    "warm_golden_release": {
        "camera_path": "中景流畅侧向跟拍（fluid medium tracking shot）沿落日暖金大道轻快平移推进 → 街角微距缓慢绕移捕捉伸手轻拂与相视而笑",
        "micro_physics": "米白色衬衫与发丝在夕阳暖风中柔和飘动，指尖轻拂处暗红重负瞬间化作漫天金色星尘消散，琥珀色体积光与柔和晕光（halation）洒落肩头",
        "rhythm_cues": "如春风拂面般舒展轻快、节奏明朗通透，留出温柔悠长的尾韵",
    },
}


def emit(data: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    for key, val in data.items():
        if isinstance(val, (dict, list)):
            print(f"{key}:")
            print(json.dumps(val, ensure_ascii=False, indent=2))
        else:
            print(f"{key}: {val}")


def cmd_still_prompt(args: argparse.Namespace) -> None:
    base_prefix = "Stylized 2.5D painterly 3D animation film still"
    anti_plastic = (
        "angular sculptural facial planes, rough oil and gouache impasto brushstrokes, "
        "expressive hand-painted matte texture, subtle film grain"
    )
    if args.mood == "cold_tension":
        camera = args.camera or "extreme wide-angle dynamic close-up"
        lighting = (
            "dramatic vivid crimson-orange rim light cutting across shoulder and messy hair, "
            "deep hazy teal-blue surreal atmospheric contrast"
        )
    else:
        camera = args.camera or "joyful fluid medium tracking shot"
        lighting = (
            "radiant golden-hour backlighting, dreamy amber volumetric god rays and soft glowing halation, "
            "visible thick oil paint and palette knife brushstrokes"
        )

    parts = [
        f"{base_prefix}, {camera} of {args.subject}",
        args.action,
        f"set in {args.environment}",
        lighting,
        anti_plastic,
    ]
    prompt = ", ".join(p.strip().rstrip(",") for p in parts if p.strip())
    flags = [f"--ar {args.ar}"]
    if args.ref_url:
        ref_flag = "--oref" if args.mj_version == "v7" else "--cref"
        flags.append(f"{ref_flag} {args.ref_url}")
    full_prompt = f"{prompt} {' '.join(flags)}"

    emit(
        {
            "mood": args.mood,
            "mj_version": args.mj_version,
            "anti_plastic_guardrails": [
                "Stylized 2.5D painterly 3D animation film still",
                "angular sculptural facial planes",
                "rough oil and gouache impasto brushstrokes, expressive hand-painted matte texture",
                "crimson-orange rim light / amber volumetric god rays",
            ],
            "prompt": full_prompt,
        },
        args.json,
    )


def cmd_character_sheet(args: argparse.Namespace) -> None:
    base = (
        "Stylized 2.5D painterly 3D animation character design still, "
        "angular sculptural facial planes, rough oil and gouache impasto brushstrokes, "
        "expressive hand-painted matte texture, subtle film grain"
    )
    cards = [
        {
            "card": "01_full_body_anchor",
            "purpose": "全身定妆：锁身材比例、宽松米白反光衬衫穿搭与帆布包轮廓",
            "prompt": (
                f"{base}, full-body low-angle heroic yet ordinary standing portrait of {args.character}, "
                f"wearing {args.wardrobe}, standing in a moody hazy teal-blue surreal space with warm top-side "
                "golden rim light catching the cream-white shirt fabric --ar 3:4"
            ),
        },
        {
            "card": "02_closeup_cold_red",
            "purpose": "面部特写 A：锁五官棱角切面与冷青蓝/炽红边缘光显色规律",
            "prompt": (
                f"{base}, expressive head-and-shoulders close-up portrait of {args.character} wearing {args.wardrobe}, "
                "looking slightly upward with clear determined eyes, cool hazy teal-blue ambience "
                "with dramatic vivid crimson-orange rim light along cheek and collar --ar 3:4"
            ),
        },
        {
            "card": "03_closeup_resilient_emotion",
            "purpose": "面部特写 B：锁脆弱又坚韧的微表情情绪范围",
            "prompt": (
                f"{base}, intimate emotional close-up portrait of {args.character}, "
                "subtle mix of quiet vulnerability and gentle resilience in her large clear eyes, "
                "soft warm-red bounce light on jaw against deep blue shadow --ar 3:4"
            ),
        },
    ]
    emit(
        {
            "aspect_ratio": "3:4",
            "reflector_wardrobe_tip": "保留米白/奶油白上衣作为天然反光板：前半段在深青蓝背景中醒目且吃红光，后半段吃落日暖金光。",
            "mj_lock_usage": "生成后续 16:9 分镜时，MJ V7 传 --oref <定妆图URL>，MJ V6.1 传 --cref <定妆图URL>。",
            "cards": cards,
        },
        args.json,
    )


def cmd_grid_plan(args: argparse.Namespace) -> None:
    panels = [
        {"panel": "01", "title": "清晨出发", "act": "Act 1 · 承重引入", "palette": "深青蓝 + 炽红边缘光", "beat": "日常元气开场（如广角刷牙），局部场景悬浮于深青蓝失重虚空，埋下跃出动势。"},
        {"panel": "02", "title": "日常受挫", "act": "Act 1 · 无声重量", "palette": "深青蓝 + 暗红压迫", "beat": "进入悬浮工位/日常空间，文件或隐形评判开始堆叠挤压。"},
        {"panel": "03", "title": "冷眼漩涡", "act": "Act 1 · 情绪升压", "palette": "深青蓝 + 刺目红光", "beat": "空间失重旋转成漩涡，周围冷漠剪影与红色视觉隐喻四面袭来。"},
        {"panel": "04", "title": "背负狂奔", "act": "Act 2 · 压力峰值", "palette": "高反差暗蓝 + 炽红火星", "beat": f"视觉隐喻（{args.metaphor}）沉重叠加在背上，低机位高速贴地仰拍在倾斜大道狂奔。"},
        {"panel": "05", "title": "骤停凝视", "act": "Act 2 · 静音转折", "palette": "冷暗定格 + 局部微光", "beat": "速度骤降近乎静止留白 2 秒，主角停步抬头直视重负。"},
        {"panel": "06", "title": "温柔去魅", "act": "Act 2 · 一吹成灰", "palette": "炽红转轻烟光尘", "beat": "肩膀彻底松弛，指尖轻触、温柔一吹，重负龟裂失重散成轻灰光尘。"},
        {"panel": "07", "title": "跨入暖阳", "act": "Act 3 · 色温反转", "palette": "落日暖金 + 琥珀体积光", "beat": "背影跨出阴霾踏入金色大道与摇曳秋树野花，世界色温彻底翻转。"},
        {"panel": "08", "title": "自由奔跑", "act": "Act 3 · 轻盈释怀", "palette": "通透金橙逆光 + 晕光", "beat": "双肩彻底卸载，迎着夕阳微风轻松小跑展露灿烂笑容。"},
        {"panel": "09", "title": "善意闭环", "act": "Act 3 · 接住他人", "palette": "暖金星尘 + 柔和暮光", "beat": "将自救升华为善意传递（轻拂陌生人肩上重负化星尘，或镜像暖心日常收尾）。"},
    ]
    kling_instruction = (
        f"严格遵循所提供的 3×3 九宫格分镜板中 01–09 号关键帧的角色外貌、宽松米白衬衫穿搭、电影级三渲二油画厚涂美术风格"
        f"以及从深青蓝炽红到落日暖金的色温演进，围绕主题「{args.theme}」按编号顺序流畅推进，全程禁止跳回光滑写实 3D。"
    )
    emit(
        {
            "theme": args.theme,
            "visual_metaphor": args.metaphor,
            "grid_layout": "3x3 (9 numbered 16:9 panels stitched into one reference board)",
            "panels": panels,
            "kling_45_multi_ref_instruction": kling_instruction,
        },
        args.json,
    )


def cmd_kling_script(args: argparse.Namespace) -> None:
    preset = PACE_PRESETS[args.pace_arc]
    guardrail = (
        "电影级三渲二油画厚涂动画一镜到底长镜头，全程严守粗犷油画与刮刀笔触肌理、"
        "雕塑感几何切面与高反差冷暖边缘光，高速运动边缘呈现飞散的油画笔触拖尾，严禁转为光滑写实 3D。"
    )
    anchors = {
        "shared_void_anchor": args.shared_space,
        "momentum_vector_anchor": f"主角从「{args.scene_from}」带着连续前冲/俯冲动势切入「{args.scene_to}」，绝不原地站桩切场",
        "particle_wipe_anchor": f"交界处塞入高密度动态粒子遮罩：{args.particles}",
    }
    assembled = (
        f"【质感护栏】{guardrail}\n"
        f"【场景衔接与三大视觉锚点】所有局部场景共享「{args.shared_space}」；"
        f"从「{args.scene_from}」无缝飞渡至「{args.scene_to}」，交界处卷起{args.particles}充当电影级动态遮罩。\n"
        f"【镜头轨迹与焦段】{preset['camera_path']}。\n"
        f"【物理与微表情联动】{preset['micro_physics']}。\n"
        f"【视听节奏暗埋】{preset['rhythm_cues']}。"
    )
    emit(
        {
            "target_engine": "Kling 4.5 Preview (supports up to 45s continuous shot)",
            "pace_arc": args.pace_arc,
            "three_visual_anchors": anchors,
            "four_part_structure": {
                "1_style_guardrail": guardrail,
                "2_camera_trajectory": preset["camera_path"],
                "3_physics_and_micro_expression": preset["micro_physics"],
                "4_audio_visual_rhythm_cues": preset["rhythm_cues"],
            },
            "assembled_director_prompt": assembled,
        },
        args.json,
    )


def cmd_benchmark_model(args: argparse.Namespace) -> None:
    goal = args.goal
    if goal == "all":
        matches = MODEL_BENCHMARK
    else:
        matches = [m for m in MODEL_BENCHMARK if goal in m["recommended_for"]]
    emit(
        {
            "query_goal": goal,
            "top_recommendation": matches[0]["name"] if matches else "Midjourney",
            "benchmark_results": matches or MODEL_BENCHMARK,
        },
        args.json,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="电影级三渲二 AI 动画与 Kling 4.5 一镜到底导演工作流 CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_still = sub.add_parser("still-prompt", help="生成带 4 防塑料感咒语的 Midjourney 三渲二静帧提示词")
    p_still.add_argument("--mood", choices=["cold_tension", "warm_healing"], default="cold_tension")
    p_still.add_argument("--subject", required=True, help="主体人物英文描述")
    p_still.add_argument("--action", required=True, help="主体动作与神态英文描述")
    p_still.add_argument("--environment", required=True, help="悬浮空间/场景环境英文描述")
    p_still.add_argument("--camera", default="", help="可选自定义镜头与景别")
    p_still.add_argument("--mj-version", choices=["v7", "v6.1"], default="v7")
    p_still.add_argument("--ref-url", default="", help="可选 3:4 定妆图参考 URL")
    p_still.add_argument("--ar", default="16:9", help="画幅比例，默认 16:9")
    p_still.add_argument("--json", action="store_true")
    p_still.set_defaults(func=cmd_still_prompt)

    p_char = sub.add_parser("character-sheet", help="生成 3:4 竖屏主角全身+双特写视觉锚点定妆提示词")
    p_char.add_argument("--character", required=True, help="主角特征描述")
    p_char.add_argument("--wardrobe", default="loose cream-white cotton shirt, dark straight trousers, canvas tote bag")
    p_char.add_argument("--json", action="store_true")
    p_char.set_defaults(func=cmd_character_sheet)

    p_grid = sub.add_parser("grid-plan", help="生成 3×3 九宫格分镜板叙事规划与 Kling 4.5 变相多参指令")
    p_grid.add_argument("--theme", required=True, help="短片核心价值观与主题")
    p_grid.add_argument("--metaphor", default="暗红炽光巨石 → 轻吹成灰与金色星尘", help="核心视觉隐喻演变")
    p_grid.add_argument("--json", action="store_true")
    p_grid.set_defaults(func=cmd_grid_plan)

    p_kling = sub.add_parser("kling-script", help="组装 Kling 4.5 四段式导演控制结构与三大视觉锚点脚本")
    p_kling.add_argument("--scene-from", required=True, help="转场前场景")
    p_kling.add_argument("--scene-to", required=True, help="转场后场景")
    p_kling.add_argument("--shared-space", default="深青蓝色失重虚空", help="公共空间锚点")
    p_kling.add_argument("--particles", default="飞溅牙膏泡沫、碎裂瓷砖与爆散白色纸页", help="粒子遮罩元素")
    p_kling.add_argument(
        "--pace-arc",
        choices=list(PACE_PRESETS.keys()),
        default="accel_to_stillness",
        help="情绪加速度与运镜节奏模板",
    )
    p_kling.add_argument("--json", action="store_true")
    p_kling.set_defaults(func=cmd_kling_script)

    p_bench = sub.add_parser("benchmark-model", help="查询 6 大生图模型三渲二实测横评")
    p_bench.add_argument(
        "--goal",
        choices=["all", "cinematic_tension", "oil_impasto_2d", "anime_beauty", "romantic_illustration", "prompt_adherence", "western_comic"],
        default="all",
    )
    p_bench.add_argument("--json", action="store_true")
    p_bench.set_defaults(func=cmd_benchmark_model)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
