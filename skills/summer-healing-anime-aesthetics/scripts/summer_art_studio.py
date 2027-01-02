#!/usr/bin/env python3
"""
夏日治愈系写实二次元美学引擎 CLI（summer-healing-anime-aesthetics）
基于 Zidan Cao（子丹 @Zidanstudio777）《授人以鱼，不如授人以渔》方法论。
纯 Python 3 标准库 · 零第三方依赖 · 全命令支持 --json。
"""
from __future__ import annotations

import argparse
import json
import re
from typing import Any

PALETTE: list[dict[str, str]] = [
    {"cn": "深钴蓝", "en": "Cobalt Blue", "hex": "#20578F", "role": "60% 冷色环境主色", "usage": "高空、深海"},
    {"cn": "晴空蓝", "en": "Azure Blue", "hex": "#559EDD", "role": "60% 冷色环境主色", "usage": "天空主体"},
    {"cn": "绿松石蓝", "en": "Turquoise", "hex": "#48B8BD", "role": "60% 冷色环境主色", "usage": "浅海、海浪"},
    {"cn": "暖象牙白", "en": "Warm Ivory", "hex": "#FFF5DF", "role": "30% 白灰自然过渡色", "usage": "云朵受光面、衣物、高光"},
    {"cn": "鼠尾草绿", "en": "Sage Green", "hex": "#91A878", "role": "30% 自然过渡色", "usage": "植被、草地"},
    {"cn": "深青灰", "en": "Deep Blue Grey", "hex": "#344957", "role": "30% 阴影锚点", "usage": "阴影、建筑暗部"},
    {"cn": "珊瑚橙", "en": "Coral Orange", "hex": "#ED8060", "role": "10% 暖色视觉点缀", "usage": "花卉、服饰、列车饰带"},
    {"cn": "蜂蜜金", "en": "Honey Gold", "hex": "#E8BD75", "role": "10% 暖色视觉点缀", "usage": "阳光、草叶高光、反光"},
]

COLOR_PROMPT = (
    "Luminous cobalt blue skies, crystal-clear turquoise ocean, warm ivory whites, "
    "natural sage green vegetation, subtle coral orange accents, delicate honey-gold highlights, "
    "sophisticated warm and cool colour contrast, selective saturation, clean and harmonious colour grading."
)

LENSES: list[dict[str, str]] = [
    {"focal": "14mm", "visual": "极强的空间张力", "fit": "巨型建筑、超现实空间", "en": "14mm ultra-wide-angle lens, monumental spatial tension, dramatic low perspective"},
    {"focal": "18mm", "visual": "夸张的近大远小关系", "fit": "滑板、奔跑、运动", "en": "18mm ultra-wide-angle lens, extremely low rear tracking perspective, dynamic Dutch angle, dramatic foreshortening, directional motion blur, sharp subject"},
    {"focal": "24mm", "visual": "开阔且具有电影感（主力）", "fit": "海岸、车站、旅行", "en": "24mm wide-angle lens, low camera position, slightly upward-looking perspective, expansive environmental composition, dramatic spatial depth"},
    {"focal": "35mm", "visual": "自然的环境叙事", "fit": "街头、日常生活", "en": "35mm cinema lens, natural eye-level environmental storytelling, authentic street depth"},
    {"focal": "50mm", "visual": "相对自然的观看感受", "fit": "人物情绪、半身像", "en": "50mm standard prime lens, natural human perspective, intimate mid-shot presence"},
    {"focal": "85mm", "visual": "突出人物、弱化环境", "fit": "肖像、情绪特写", "en": "85mm portrait lens, gentle background compression, creamy bokeh, expressive character focus"},
]

CLOUDS: list[dict[str, str]] = [
    {"en": "Towering cumulus clouds", "cn": "高耸的积云"},
    {"en": "Cumulus congestus", "cn": "浓积云"},
    {"en": "Cumulonimbus clouds", "cn": "积雨云"},
    {"en": "Sunlit cloud edges", "cn": "阳光照亮的云层边缘"},
    {"en": "Voluminous cloud formations", "cn": "富有体积感的云团"},
    {"en": "Deep blue sky gradient", "cn": "深蓝色渐变天空"},
    {"en": "Translucent cloud edges", "cn": "半透明的云层边缘"},
    {"en": "Silver lining", "cn": "云层边缘的银色亮光"},
    {"en": "Atmospheric scattering", "cn": "大气散射"},
]

EMOTIONS: list[dict[str, str]] = [
    {"key": "solitude", "en": "Quiet solitude", "cn": "静谧的孤独"},
    {"key": "nostalgia", "en": "Bittersweet nostalgia", "cn": "苦乐交织的怀旧情绪"},
    {"key": "longing", "en": "A subtle sense of longing", "cn": "淡淡的思念与向往"},
    {"key": "comforting", "en": "Melancholic yet comforting", "cn": "略带忧郁，却又令人感到温暖"},
    {"key": "youth", "en": "The fleeting beauty of youth", "cn": "青春稍纵即逝的美好"},
]

MASTER_PROMPTS: dict[str, dict[str, str]] = {
    "01": {
        "id": "01",
        "title": "蓝色花海与海岸灯塔（The Summer We Never Forgot）",
        "image": "assets/images/01_nemophila_coast_lighthouse.jpg",
        "body": """An extraordinarily beautiful hyperrealistic anime-style cinematic illustration, blending delicate hand-painted Japanese animation aesthetics, realistic environmental photography and fine-art landscape painting.

A breathtaking summer coastline covered in endless fields of delicate blue nemophila flowers, lush green grass and scattered ivory-white wildflowers. A narrow winding footpath leads towards a solitary white lighthouse overlooking a crystal-clear turquoise ocean.

A young East Asian woman with long flowing raven-black hair, wearing an elegant powder-blue and ivory-white classic Lolita dress with delicate lace, embroidered fabric, layered ruffles and a small ribbon in her hair.

Full-body rear view, walking naturally away from the viewer, positioned in the right third of the midground, occupying approximately one-fifth of the image height. A small solitary human figure surrounded by an immense landscape.

A vast cobalt-blue sky occupying nearly half of the composition, magnificent towering summer cumulus clouds, luminous white cloud edges, distant islands and sparkling ocean waves.

24mm wide-angle lens, low camera position, expansive environmental composition, strong leading lines, layered atmospheric perspective, softly blurred foreground flowers and grass.

Intense summer sunlight, warm ivory highlights, cool blue-grey shadows, delicate rim lighting, selective saturation, harmonious blue and green colour palette.

A gentle sea breeze blowing through her hair, dress and surrounding wildflowers.

Quiet solitude, youthful innocence, bittersweet nostalgia, poetic freedom, a subtle sense of longing, deeply comforting summer atmosphere.

Intricate natural textures, refined painterly details, cinematic visual storytelling, anatomically accurate proportions.""",
        "mj_flags": "--ar 9:16 --stylize 350 --chaos 5 --no text, watermark, logo, crowds",
    },
    "02": {
        "id": "02",
        "title": "盛夏的海边车站（Waiting for a Train That Never Came）",
        "image": "assets/images/03_seaside_station_train.jpg",
        "body": """A breathtaking hyperrealistic anime cinematic illustration, combining delicate hand-drawn character design, realistic architectural textures, painterly Japanese animation backgrounds and nostalgic summer photography.

A beautiful young East Asian woman with a short black bob haircut sitting quietly on an old wooden bench at a remote rural seaside railway station.

She wears a loosely fitted ivory cotton shirt, faded light-blue jeans, white vintage high-top trainers and a weathered brown canvas shoulder bag. An antique leather suitcase rests beside her feet.

Her head is slightly raised towards the brilliant summer sky, with a peaceful expression and a subtle trace of melancholy.

A vintage blue-green local train with a faded orange stripe stands alongside the opposite side of the platform. Weathered wooden architecture, overhead railway wires, distant mountains, scattered wildflowers and delicate flowering branches.

Low-angle 24mm wide-angle photography, subject positioned on the right third of the composition, railway tracks and platform roof creating powerful leading lines towards a distant vanishing point.

Deep azure sky, enormous sculptural white summer clouds, intense directional sunlight, intricate dappled shadows falling across her hair, shirt and denim jeans, warm highlights and cool atmospheric shadows.

Softly blurred foreground flowers, a gentle breeze, a few drifting petals, subtle optical lens flare.

A quiet summer afternoon, nostalgic solitude, unspoken emotions, the fleeting beauty of youth, cinematic stillness, extraordinary environmental detail.""",
        "mj_flags": "--ar 9:16 --stylize 300 --chaos 5 --no text, watermark, logo, crowds",
    },
    "03": {
        "id": "03",
        "title": "冲向大海的滑板女孩（Run Towards the Sea）",
        "image": "assets/images/06_coastal_longboard_18mm.jpg",
        "body": """An extraordinary hyperrealistic anime-style cinematic action illustration, blending sophisticated Japanese animation aesthetics, realistic landscape photography and dynamic sports cinematography.

A young East Asian woman with short windblown black hair riding a longboard downhill along a steep coastal road overlooking a breathtaking crescent-shaped turquoise bay.

She wears an oversized ivory-white T-shirt, faded denim shorts and vintage high-top skateboard shoes.

Full-body rear view, naturally athletic posture, knees slightly bent, arms extended effortlessly for balance, both feet firmly planted on a single longboard, believable weight distribution and realistic body mechanics.

Extremely low rear tracking perspective, 18mm ultra-wide-angle lens, camera positioned close to the asphalt behind the skateboard, dynamic diagonal composition, subtle Dutch angle, dramatic spatial depth and powerful leading lines.

A magnificent coastal city stretching into the distance, sparkling turquoise ocean, curved sandy beaches, lush roadside vegetation and an enormous deep cobalt-blue sky filled with towering sunlit cumulus clouds.

Intense summer sunlight, luminous cloud edges, brilliant ocean reflections, warm skin highlights, crisp directional shadows, delicate optical lens flare.

Strong directional motion blur across the road and surrounding vegetation, sharp character and skateboard, windblown hair and fluttering clothing, exhilarating acceleration and cinematic sense of speed.

Youth, freedom, adventure, summer nostalgia, the extraordinary beauty of an ordinary moment.

A single solitary skateboarder on an empty road, anatomically accurate limbs, realistic skateboard geometry, physically believable perspective.""",
        "mj_flags": "--ar 9:16 --stylize 300 --chaos 5 --no pedestrians, traffic, crowds, text, watermark, logo",
    },
}

REPAIR_PACKS: dict[str, dict[str, Any]] = {
    "oversaturated": {
        "symptom": "画面过于艳丽、艳俗发腻",
        "fix_prompt": "Restrained colour grading, selective saturation, natural tonal transitions, 60% cool atmospheric blues, 30% warm ivory and sage neutral transitions, 10% subtle warm coral or honey-gold accents.",
        "action": "压低全图饱和度，仅保留 1 处小面积暖色点缀（如红裙/列车橙条/棕黄皮包）。",
    },
    "dull": {
        "symptom": "画面发灰暗淡、缺乏盛夏温度感",
        "fix_prompt": "Brilliant summer daylight, intense directional sunlight, luminous ivory highlights, clean atmospheric clarity, crisp cast shadows.",
        "action": "明确强直射光源与清晰投影，并把云朵顶部调亮至暖象牙白。",
    },
    "flat": {
        "symptom": "细节虽多但像平面装饰画、缺乏空间纵深",
        "fix_prompt": "Strong directional lighting, defined cast shadows, softly out-of-focus wildflowers and grass framing the extreme foreground, sharply defined character in the midground, layered atmospheric perspective fading towards distant mountains and towering cumulus clouds.",
        "action": "强制补齐前/中/远三层空间分离，并在镜头前缘增加虚化花草前景。",
    },
    "portrait-zoom": {
        "symptom": "AI 自动拉成大头肖像，天空和大海被挤没了",
        "fix_prompt": "Expansive environmental composition, vast cobalt-blue sky occupying 50% of the frame, small solitary full-body figure in the right third of the midground occupying approximately one-fifth of the image height.",
        "action": "删减开头对五官/皮肤的冗长修饰，先把大环境与天空比例写在人物前面。",
    },
    "wind-conflict": {
        "symptom": "头发向右飘、裙摆向左飞，物理风向矛盾",
        "fix_prompt": "A gentle summer sea breeze blowing consistently from left to right, naturally windblown hair, flowing fabric, softly bending grass and drifting petals all following the same wind vector, physically believable movement.",
        "action": "在动态模块显式声明单一风向，禁止混用多个冲突风动描述。",
    },
    "anatomy": {
        "symptom": "低机位广角导致脚过大、腿拉长、多手指或穿模",
        "fix_prompt": "Anatomically accurate proportions, realistic body mechanics, physically believable wide-angle perspective, natural contact shadows grounding feet to the surface.",
        "action": "构图满意切忌整张重抽！按 10 项局部重绘清单先修结构错误，最后再做高清放大。",
    },
    "ai-cliche": {
        "symptom": "堆砌 beautiful lighting / masterpiece / 8K 等空洞词导致光影失控",
        "fix_prompt": "Intense summer sunlight from upper-left, crisp directional cool blue-grey shadows, delicate rim lighting around the hair, dappled sunlight filtering through leaves, subtle blue and warm reflected light on white fabric.",
        "action": "用具体光源位置、投影色温、斑驳光斑与白色反光词替换所有空洞质量后缀。",
    },
}

INPAINT_CHECKLIST = [
    "多余的手指和肢体",
    "不自然的关节弯曲",
    "左右脚方向错误",
    "人物与地面缺乏接触阴影（脚底发飘）",
    "头发与衣服相互穿插穿模",
    "滑板轮子数量与板面几何结构错误",
    "建筑透视与消失点错乱",
    "招牌与路牌文字乱码",
    "不符合主光源方向的逆向投影",
    "莫名其妙乱入的路人与多余物件",
]

COMP_MAP = {
    "thirds": "Subject positioned in the right third of the midground, occupying approximately one-fifth of the image height, vast cobalt-blue sky occupying half of the frame, softly blurred foreground wildflowers and grass creating layered three-dimensional depth.",
    "leading": "Strong leading lines along the road, tracks or coastal path drawing the viewer's eye towards the solitary figure and distant horizon, expansive negative-space sky occupying half the composition, softly out-of-focus foreground foliage.",
    "diagonal": "Dynamic yet restrained diagonal composition with sloping steps or coastal road, tilted horizon creating airy forward momentum, vast sunlit summer sky and layered atmospheric depth.",
    "frame": "Natural frame-within-a-frame composition created by overhanging flowering branches, weathered eaves and blurred foreground wildflowers framing the sharply focused solitary character in the midground.",
    "negative": "Minimalist poetic negative space with towering sculptural cumulus clouds and deep cobalt-blue sky occupying 55% of the frame, emphasizing the small solitary figure in an immense landscape.",
}

LIGHT_MAP = {
    "sunlit": "Intense summer sunlight, crisp directional shadows, warm ivory sunlit highlights, cool blue-grey shadows, subtle sky-blue and warm environmental bounce light on white fabric, natural optical lens flare, preserved highlight details.",
    "dappled": "Intense summer sunlight, intricate dappled shadows filtering through overhead leaves across hair and clothing, warm sunlit highlights, cool blue-grey shadows, delicate rim lighting, subtle reflected light.",
    "rim": "Bright afternoon side-backlit summer sunlight creating luminous rim lighting around flowing hair, shoulders and fabric edges, separating the character cleanly from the deep atmospheric background, cool blue-grey shadows.",
    "volumetric": "Dramatic shafts of golden volumetric sunlight piercing through overgrown canopy into cool blue-grey architectural shadow, strong chiaroscuro contrast, luminous atmospheric mist and poetic stillness.",
}

WIND_MAP = {
    "left-to-right": "A gentle summer sea breeze blowing consistently from left to right, naturally windblown hair, flowing fabric, softly bending grass and drifting petals all following one physically believable wind vector.",
    "right-to-left": "A fresh coastal breeze blowing consistently from right to left, streaming hair, fluttering hem, leaning wildflowers and scattered petals moving harmoniously in one physical direction.",
    "coastal-updraft": "An exhilarating upward sea breeze sweeping consistently up the coastal slope, windblown hair, billowing shirt, swaying roadside grass and crisp white sea spray below.",
}

MOOD_MAP = {
    "solitude": "Quiet solitude, melancholic yet comforting stillness, a subtle sense of longing, deeply healing summer atmosphere.",
    "nostalgia": "Bittersweet nostalgia, quiet solitude, unspoken memories, the fleeting beauty of youth, cinematic summer warmth.",
    "freedom": "Youth, poetic freedom, exhilarating open air, bittersweet summer nostalgia, the extraordinary beauty of an ordinary moment.",
    "longing": "A subtle sense of longing, quiet solitude, bittersweet nostalgia, gazing towards an unseen horizon, poetic visual storytelling.",
}


def _emit(data: Any, as_json: bool, fmt) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(fmt(data))


def cmd_palette(args: argparse.Namespace) -> None:
    payload = {
        "ratio_rule": "60% 冷色环境主色 / 30% 白灰自然过渡色 / 10% 暖色视觉点缀",
        "colors": PALETTE,
        "english_color_prompt": COLOR_PROMPT,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            "=== 夏日治愈系写实二次元 · 8 色参考色卡（Zidan 子丹方法论）===",
            f"核心配色比例：{d['ratio_rule']}\n",
        ]
        for c in d["colors"]:
            lines.append(f"- {c['cn']} ({c['en']}) | {c['hex']} | {c['role']} | 用途：{c['usage']}")
        lines.append(f"\n【推荐英文色彩 Prompt 模块】\n{d['english_color_prompt']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_lenses(args: argparse.Namespace) -> None:
    payload = {"lenses": LENSES, "clouds": CLOUDS, "emotions": EMOTIONS}

    def fmt(d: dict[str, Any]) -> str:
        lines = ["=== 全画幅摄影焦段矩阵（6 档）==="]
        for l in d["lenses"]:
            lines.append(f"- {l['focal']:>4s} | {l['visual']} | 适合：{l['fit']}")
        lines.append("\n=== 天空与积云中英专业词库（9 组）===")
        for cl in d["clouds"]:
            lines.append(f"- {cl['en']:<28s} → {cl['cn']}")
        lines.append("\n=== 明媚×孤独五大高阶情绪词 ===")
        for em in d["emotions"]:
            lines.append(f"- {em['en']:<30s} → {em['cn']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def _format_target_prompt(body: str, mj_flags: str, target: str, ar: str | None = None) -> str:
    if target == "midjourney":
        flags = mj_flags
        if ar:
            flags = re.sub(r"--ar\s+\S+", f"--ar {ar}", flags)
        return f"{body}\n\n{flags}"
    if target == "flux":
        return f"{body}\n\nComposition note: vertical {ar or '9:16'} aspect ratio, single solitary subject, clean frame with no text, no watermarks, no logos, no crowds."
    return f"{body}\n\nNegative / constraints: single subject, natural anatomical proportions, no text, no watermark, no logo, no crowds (select {ar or '9:16'} aspect ratio in UI)."


def cmd_presets(args: argparse.Namespace) -> None:
    ids = [args.id] if args.id else ["01", "02", "03"]
    items = []
    for pid in ids:
        rec = MASTER_PROMPTS[pid]
        items.append({
            "id": rec["id"],
            "title": rec["title"],
            "image": rec["image"],
            "target": args.target,
            "prompt": _format_target_prompt(rec["body"], rec["mj_flags"], args.target),
        })
    payload = {"target": args.target, "count": len(items), "presets": items}

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 子丹原版完整英文 Prompt（适配目标：{d['target']}）===\n"]
        for it in d["presets"]:
            lines.append(f"## {it['id']}｜{it['title']}")
            lines.append(f"参考成片：{it['image']}\n")
            lines.append(it["prompt"])
            lines.append("\n" + "-" * 60 + "\n")
        return "\n".join(lines).rstrip()

    _emit(payload, args.json, fmt)


def cmd_compose(args: argparse.Namespace) -> None:
    lens_rec = next(l for l in LENSES if l["focal"] == f"{args.lens}mm")
    modules = {
        "01_art_style": (
            "An extraordinarily beautiful hyperrealistic anime-style cinematic illustration, "
            "blending delicate hand-drawn Japanese animation character aesthetics, "
            "realistic environmental photography and painterly fine-art sky and lighting."
        ),
        "02_scene": f"A breathtaking midsummer scene set in {args.scene.strip().rstrip('.')}.",
        "03_character": f"A solitary protagonist: {args.character.strip().rstrip('.')}.",
        "04_action": f"{args.action.strip().rstrip('.')}.",
        "05_composition": COMP_MAP[args.composition],
        "06_camera": lens_rec["en"] + ".",
        "07_lighting": LIGHT_MAP[args.lighting],
        "08_color_and_sky": (
            "A vast deep cobalt-blue summer sky filled with towering sunlit cumulus clouds, "
            "luminous ivory-white highlights, subtle lavender midtones and cool blue-grey cloud shadows. "
            + COLOR_PROMPT
        ),
        "09_motion": WIND_MAP[args.wind],
        "10_emotion": MOOD_MAP[args.mood],
        "11_constraints": (
            "Single solitary figure, anatomically accurate proportions, realistic hands and feet grounded with natural contact shadows, "
            "physically believable perspective, intricate natural textures, refined painterly details."
        ),
    }
    body = "\n\n".join(modules.values())
    mj_flags = f"--ar {args.ar} --stylize 320 --chaos 5 --no text, watermark, logo, crowds, extra limbs"
    final_prompt = _format_target_prompt(body, mj_flags, args.target, ar=args.ar)
    payload = {
        "target": args.target,
        "aspect_ratio": args.ar,
        "lens": lens_rec["focal"],
        "wind_vector": args.wind,
        "modules": modules,
        "prompt": final_prompt,
    }

    def fmt(d: dict[str, Any]) -> str:
        return (
            f"=== 11 模块积木式夏日治愈 Prompt（{d['target']} · {d['aspect_ratio']} · {d['lens']} · 风向 {d['wind_vector']}）===\n\n"
            + d["prompt"]
        )

    _emit(payload, args.json, fmt)


def cmd_diagnose(args: argparse.Namespace) -> None:
    findings: list[dict[str, str]] = []
    recommended_fixes: list[str] = []

    if args.issue:
        pack = REPAIR_PACKS[args.issue]
        findings.append({"code": args.issue, "symptom": pack["symptom"], "action": pack["action"]})
        recommended_fixes.append(pack["fix_prompt"])

    if args.prompt:
        low = args.prompt.lower()
        # Check empty AI clichés
        cliches = [w for w in ("beautiful lighting", "cinematic lighting", "masterpiece", "8k", "best quality", "ultra detailed") if w in low]
        if cliches:
            findings.append({
                "code": "ai-cliche",
                "symptom": f"包含空洞质量修饰词：{', '.join(cliches)}（未指明光源方向、投影色温与反光关系）",
                "action": REPAIR_PACKS["ai-cliche"]["action"],
            })
            recommended_fixes.append(REPAIR_PACKS["ai-cliche"]["fix_prompt"])

        # Check portrait-zoom risk
        head = low[:160]
        if any(k in head for k in ("detailed face", "pretty girl", "beautiful girl", "delicate skin", "close-up")) and not any(k in low for k in ("one-fifth", "small", "wide-angle", "expansive", "24mm", "18mm")):
            findings.append({
                "code": "portrait-zoom",
                "symptom": "Prompt 开头过度聚焦人物外貌且缺少环境比例约束，极易被 AI 拉成大头肖像而丢失天空与环境",
                "action": REPAIR_PACKS["portrait-zoom"]["action"],
            })
            recommended_fixes.append(REPAIR_PACKS["portrait-zoom"]["fix_prompt"])

        # Check flat sky wording
        if "white clouds" in low and not any(k in low for k in ("cumulus", "voluminous", "sculptural", "lavender", "sunlit cloud")):
            findings.append({
                "code": "flat-clouds",
                "symptom": "仅写了泛泛的 white clouds，缺少体积积云与三段明暗（象牙白顶/灰紫中/蓝灰底）描述",
                "action": "替换为 towering sunlit cumulus clouds + luminous ivory-white highlights + subtle lavender midtones + cool blue-grey cloud shadows。",
            })

        # Check missing foreground / spatial depth
        if not any(k in low for k in ("foreground", "bokeh", "atmospheric perspective", "midground")):
            findings.append({
                "code": "flat",
                "symptom": "缺少前景虚化与前/中/远三层空间景深描述，画面容易显得扁平像平面插画",
                "action": REPAIR_PACKS["flat"]["action"],
            })
            recommended_fixes.append(REPAIR_PACKS["flat"]["fix_prompt"])

        # Check missing wind direction lock
        if any(k in low for k in ("wind", "breeze", "flowing", "windblown")) and not any(k in low for k in ("left to right", "right to left", "same direction", "consistently")):
            findings.append({
                "code": "wind-conflict",
                "symptom": "提到了风动元素但未锁定单一风向，头发、裙摆与草叶可能向相反方向乱飘",
                "action": REPAIR_PACKS["wind-conflict"]["action"],
            })
            recommended_fixes.append(REPAIR_PACKS["wind-conflict"]["fix_prompt"])

        # Check missing emotional contrast
        if not any(k in low for k in ("solitude", "nostalgia", "longing", "melancholic", "youth", "bittersweet")):
            findings.append({
                "code": "missing-emotion",
                "symptom": "缺少「明媚环境 × 孤独情绪」叙事留白关键词，画面可能漂亮但缺少心动记忆点",
                "action": "追加 Quiet solitude / Bittersweet nostalgia / A subtle sense of longing / The fleeting beauty of youth。",
            })

    if not findings:
        findings.append({
            "code": "pass",
            "symptom": "未检出明显美学结构缺口，已具备完整光影、构图、空间与情绪要素。",
            "action": "按五步工作流执行：先选构图 → 再调冷暖 → 局部重绘 10 项体检 → 最后高清放大。",
        })

    payload = {
        "issue_count": 0 if findings[0]["code"] == "pass" else len(findings),
        "findings": findings,
        "recommended_fix_snippets": list(dict.fromkeys(recommended_fixes)),
        "local_inpaint_10_checklist": INPAINT_CHECKLIST,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 子丹美学审计与修复报告（发现 {d['issue_count']} 项建议优化）===\n"]
        for i, f in enumerate(d["findings"], start=1):
            lines.append(f"{i}. [{f['code']}] {f['symptom']}")
            lines.append(f"   → 建议：{f['action']}")
        if d["recommended_fix_snippets"]:
            lines.append("\n【可直接追加的英文修复词】")
            for s in d["recommended_fix_snippets"]:
                lines.append(f"- {s}")
        lines.append("\n【放大前必查：局部重绘 10 项瑕疵清单（先修结构，后放大）】")
        for idx, ck in enumerate(d["local_inpaint_10_checklist"], start=1):
            lines.append(f"  {idx:02d}. {ck}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="summer_art_studio.py",
        description="夏日治愈系写实二次元美学引擎 CLI（Zidan 子丹方法论 · 纯 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p1 = sub.add_parser("palette", help="输出 8 色 HEX 参考色卡、60/30/10 配色法与英文色彩词")
    p1.add_argument("--json", action="store_true")
    p1.set_defaults(func=cmd_palette)

    p2 = sub.add_parser("lenses", help="输出 6 档全画幅焦段矩阵、9 组积云词库与 5 组孤独情绪词")
    p2.add_argument("--json", action="store_true")
    p2.set_defaults(func=cmd_lenses)

    p3 = sub.add_parser("presets", help="输出子丹原版 3 组完整英文 Prompt（自动适配目标模型）")
    p3.add_argument("--id", choices=["01", "02", "03"], default="", help="留空输出全部 3 组")
    p3.add_argument("--target", choices=["midjourney", "flux", "generic"], default="midjourney")
    p3.add_argument("--json", action="store_true")
    p3.set_defaults(func=cmd_presets)

    p4 = sub.add_parser("compose", help="按 11 模块积木法拼装完整夏日治愈系英文 Prompt")
    p4.add_argument("--scene", required=True, help="场景环境描述（英文或双语）")
    p4.add_argument("--character", required=True, help="人物设定与 10%% 暖色点缀配饰")
    p4.add_argument("--action", required=True, help="人物动作与朝向（如背影/回眸/滑板）")
    p4.add_argument("--lens", choices=["14", "18", "24", "35", "50", "85"], default="24")
    p4.add_argument("--composition", choices=list(COMP_MAP.keys()), default="thirds")
    p4.add_argument("--lighting", choices=list(LIGHT_MAP.keys()), default="sunlit")
    p4.add_argument("--wind", choices=list(WIND_MAP.keys()), default="left-to-right")
    p4.add_argument("--mood", choices=list(MOOD_MAP.keys()), default="nostalgia")
    p4.add_argument("--target", choices=["midjourney", "flux", "generic"], default="midjourney")
    p4.add_argument("--ar", default="9:16")
    p4.add_argument("--json", action="store_true")
    p4.set_defaults(func=cmd_compose)

    p5 = sub.add_parser("diagnose", help="对已有 Prompt 执行美学漏洞审计，或按画面症状输出精准修复词")
    p5.add_argument("--prompt", default="", help="待审计的英文或双语 Prompt")
    p5.add_argument("--issue", choices=list(REPAIR_PACKS.keys()), default="", help="指定成片症状")
    p5.add_argument("--json", action="store_true")
    p5.set_defaults(func=cmd_diagnose)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
