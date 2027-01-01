#!/usr/bin/env python3
"""Mechanical contract, pitfall & 3-gate output validator for kling45-anime-director."""

from __future__ import annotations

import argparse
from difflib import SequenceMatcher
import hashlib
import importlib.util
import json
import math
import re
import struct
import sys
from pathlib import Path

MAX_PROMPT_TOKENS = 16000
WARN_PROMPT_TOKENS = 14500

UNSUPPORTED_MULTI_REF_PATTERNS = [
    (r"@material:\d+", "可灵 4.5 不支持 @material:ID 多参考语法（maxReferenceImages=0）"),
    (r"@图\d+|@图片\d+|@视频\d+|@音频\d+", "可灵 4.5 不支持 @图/@视频/@音频 多参考槽语法"),
    (r"\{\{\s*Image\s*\d+\s*\}\}", "可灵 4.5 不支持 {{Image N}} 多图占位语法"),
]

# Gate 1: Director Meta-Commentary & Payload Purity Gate
DIRECTOR_META_PATTERNS = [
    (r"https?://\S+", "正文中混入外部 URL 链接"),
    (r"\[[^\]\n]+\]\(https?://[^)\n]+\)", "正文中混入 Markdown 外部链接"),
    (r"(?i)\b(?:exit\s+code|process\s+exited|tool\s+output|project_rules\.md)\b", "正文中混入工具运行日志残留"),
    (r"(?im)^\s*(?:PASS|REPAIR|VERDICT|BLOCKING_FINDINGS)\s*[:：]?.*$", "正文中混入校验/审阅结论标签"),
    (
        r"根据用户(?:要求|提供|意图)|按用户要求|用户(?:希望|指定)|"
        r"后期(?:再配|自配|挂接|添加|合成)|授权\s*BGM\s*母带|"
        r"本段独立冷启动|不依赖其他段落|不作为(?:视频)?生成(?:参考)?输入|"
        r"如首帧所示|见参考图|参考原片|还原原片",
        "正文中混入面向人类的流程/后期/用户需求元说明（不直接控制像素或声音）",
    ),
    (
        r"一戏一基底|视觉代偿|防切镜失忆|防失忆|动漫破格|五步物理闭合|五步闭合链|"
        r"段内\s*\d+\s*连快切|节奏松弛呼吸点|节奏呼吸留白|后台背景防失忆",
        "正文中混入内部导演方法论黑话/批注（请直接写可见画面动作或可听声音，删去教学术语批注）",
    ),
]

# Gate 2: Screen-Space Projection Gate (catch unprojected world compass directions)
WORLD_COMPASS_RE = re.compile(
    r"(?<![东西南北])(?:东南|东北|西南|西北|[东南西北])(?:边|侧|面|向|头|端|角|部|"
    r"方(?!口音|人|面孔|女性|男性|美|风|文化|色彩|审美|式|古典|传统|奇幻|神话|元素|气质|特色|题材|语境|武侠|仙侠))(?!西)|"
    r"[朝往向](?:东南|东北|西南|西北|[东南西北])(?![西方面边装服餐瓜式京亚洋海风])|"
    r"(?i:(?<![a-z])world[-_ ]?(?:left|right|north|south|east|west)(?![a-z]))|"
    r"(?i:(?<![a-z])(?:north|south|east|west)wards?(?![a-z]))|"
    r"(?i:\b(?:from|to|toward|towards)\s+(?:the\s+)?(?:north|south|east|west)\b)"
)
SCREEN_PROJECTION_RE = re.compile(
    r"画面?[左右上下中]|画[左右]|左[下上前]|右[下上前]|左后|右后|左侧|右侧|前景|中景|后景|近景|远景|纵深|"
    r"(?:朝|正对|背对|面向|迎面|贴近|远离)镜头|"
    r"(?i:screen[- ](?:left|right|center)|foreground|midground|background|bottom-left|upper-right|top-left|bottom-right|toward\s+camera)"
)

# Gate 3: Binary image header inspection constants
SOF_MARKERS = (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF)
STANDARD_LUMA_SAMPLING = {(1, 1), (2, 1), (2, 2)}

NUCLEAR_SAKUGA_KEYWORDS = [
    "sakuga",
    "smear",
    "obake",
    "涂抹帧",
    "挤压拉伸",
    "squash",
    "kagenashi",
    "无影",
    "kaneda",
    "kanada",
    "starburst",
    "金田透视",
    "金田闪光",
    "吉成爆发",
    "billowing explosion",
    "弧形细线",
    "庵野爆炸",
    "multi-stage explosion",
    "连环爆炸",
    "yutapon",
    "cubic debris",
    "磯光雄",
    "irregular timing",
    "不规则抽帧",
    "桥本敬史",
    "体积化手绘",
    "smoke lobes",
    "大平晋也",
    "表现主义形变",
    "unstable contours",
    "玻璃绘画",
    "paint-on-glass",
    "炭笔擦除",
    "charcoal erasure",
    "胶片刮擦",
    "胶片直接",
    "direct-on-film",
    "film scratch",
    "水墨动画",
    "ink wash",
    "线条沸腾",
    "line boil",
    "剪纸拼贴",
    "cutout",
    "collage",
    "点描",
    "stippling",
    "光效应",
    "视错觉",
    "op-art",
    "op art",
    "黑白反相",
    "color inversion",
    "棱镜色散",
    "prismatic dispersion",
    "镜面闪光",
    "specular glints",
    "飞白",
    "dry-brush",
    "喷溅笔触",
    "paint spattering",
    "绘画式变化",
    "morphing",
    "fisheye",
    "鱼眼",
    "haikei douga",
    "背景旋转",
    "背景动画",
    "itano circus",
    "板野马戏",
    "nakamura",
    "中村丰",
    "方块碎石",
    "方块碎岩",
    "多面体",
    "立方体",
    "impact frame",
    "冲击帧",
    "冲击闪光",
    "hit-stop",
    "命中顿帧",
    "whip-pan",
    "甩镜",
    "一拍一",
    "一拍二",
    "一拍三",
    "on-ones",
    "on-threes",
    "iro-trace",
    "色指定",
    "色トレス",
    "cel shading",
    "赛璐璐",
    "cross-star",
    "十字星芒",
    "十字四角星芒",
    "eye trail",
    "残像光轨",
    "fpv",
    "audio drop",
    "静音抽空",
    "npr",
    "三渲二",
    "2.5d",
    "genga",
    "铅笔草稿",
    "透体冲击环",
    "空气压缩",
    "弹性弯曲",
    "擦镜",
    "犁出",
    "one-take",
    "一镜到底",
    "立体机动",
    "多平面视差",
    "parallax",
    "相机投射",
    "死黑",
    "para-glow",
    "柔光漫射",
    "foley",
    "拟音",
]

FX_TERM_GROUPS = (
    ("光束作画", "ビーム作画", "beam animation", "束芯"),
    ("透过光", "透過光", "t光"),
    ("激波环", "同心冲击环", "同心圆冲击波", "concentric shockwave ring"),
    ("飘带拖尾", "带状拖尾", "ribbon trail"),
    ("粒子消散", "粒子逸散", "能量逸散", "particle dissipation"),
    ("热扰动", "热浪折射", "heat distortion"),
    ("体积光束", "volumetric light shaft"),
    ("空气透视", "atmospheric perspective"),
    ("极远景", "大远景", "extreme long shot"),
    ("延迟冲击", "声画时差", "delayed impact"),
    ("z字折线", "z字突进", "z字折返", "z字变向", "z字位移", "z字抖动", "zig-zag streak"),
    ("画框震颤", "画框短震", "frame judder"),
)

SPLIT_CARD_TRAP_RE = re.compile(r"无缝展开.{0,20}(双卡|卡框|卡牌|边框)|(震碎|撞碎).{0,15}(双卡|卡牌边框).{0,18}无缝")
FIRST_FRAME_LOCK_RE = re.compile(
    r"首帧|首图|作为视频第一帧|唯一角色造型|first[_ -]?frame|initial image|sole reference",
    flags=re.I,
)
PHOTOREAL_3D = r"(?:3d写实(?:材质|渲染|人物)|pbr写实|写实3d渲染)"
GLOBAL_3D_RE = re.compile(r"(?:全片|全程|全局|整片|整体|通篇|^整幅)(?:都|统一|全部|完全)?"
                          r"(?:改为|采用|改用|使用|用|保持|做成|转为|换成|变成|是|为)?\s*" + PHOTOREAL_3D, re.I)
LOCAL_3D_RE = re.compile(PHOTOREAL_3D, re.I)
DRAMA_PSYCH_CLICHE_RE = re.compile(r"(内心委屈|心情沉重|感到无奈|震惊万分|悲伤至极|气氛一下子沉重|心里很纠结)")
DRAMA_BG_ANCHOR_RE = re.compile(r"(身后|背后|左侧|右侧|左后方|右前方|后台背景|背景锚点)")
DRAMA_ENV_FOLEY_RE = re.compile(
    r"全(?:片|程)(?:完全)?无声|静默|拟音|foley|环境声|环境音|现场声|回声|混响|掌声|蝉鸣|风声|雨声|"
    r"电扇|水滴|摩擦声|呼吸|吸气声|虫鸣|[轻脆闷低巨]响|[一两几]声(?:[^。，！？\n]{0,9}(?:响|鸣|叫|啸|叹|喷嚏))|不配\s*bgm",
    flags=re.I,
)

ACTION_VAGUE_CLICHE_RE = re.compile(r"(剑气纵横|爆炸连连|威力巨大|大战三百回合)")
HIGH_DENSITY_SLOWDOWN_RE = re.compile(
    r"(迟滞|死锁\s*[1-9](?:\.\d+)?\s*秒|静止蓄势\s*[1-9](?:\.\d+)?\s*秒|悬空独立)"
)
FRAMING = r"(?:近景|中景|远景|特写|反打|全景|俯拍|仰拍|背影|视点|机位)"


def english_camera(phrases):
    """Allow a phrase next to Chinese text and normalize spacing or hyphens."""
    variants = phrases.replace(" ", r"[ \t‐‑–-]+")
    return rf"(?i:(?<![a-z0-9_])(?:{variants})(?![a-z0-9_]))"


ONE_TAKE_CUT_VIOLATION_RE = re.compile(
    r"硬切|跳切|快切|切镜|正反打(?!构图|角度)|(?:画面|镜头|机位)(?:直接|突然|缓缓|快速)?(?:切[至到回换]|换到)(?!焦点|焦平面|对焦)"
    r"|(?<![横斜竖直侧挥劈刀剑划])(?:切[至到回入]|剪[到回至])(?!焦点|焦平面|对焦)[^，,。！？；;：:\n]{0,12}?" + FRAMING +
    r"|" + english_camera(r"cut to|jump cut|hard cut|smash cut"))
# Mask only an explicitly audio-only edit. A later picture cut in the same
# sentence must remain visible to ONE_TAKE_CUT_VIOLATION_RE.
AUDIO_CUT_RE = re.compile(
    r"硬切\s*(?:掉|至|到)?\s*(?:全部|整条|所有|全)?(?:声轨|音轨|环境声|现场声|声音|音效|配乐|静音|无声(?!的)|雨声|风声)"
    r"|(?:声轨|音轨|环境声|现场声|声音|音效|配乐|雨声|风声|音频|音响)\s*(?:突然|瞬间)?硬切"
    r"(?!\s*(?:至|到)?\s*(?:画面|镜头|近景|远景|中景|全景|特写|反打))"
)
ONE_TAKE_DECLARATION_RE = re.compile(r"(一镜到底|单一连续.{0,12}长镜头|one[- ]take|不间断.{0,10}长镜头|单镜连续|全程不剪接|single continuous shot)", flags=re.I)
CAMERA = r"(?:摄影机|摄像机|相机|镜头|机位|画面)"
CAMERA_PREFIX = CAMERA + (
    r"(?:(?:从|由)[^，,。！？；;\n]{1,8}?)?"
    r"(?:向[前后左右上下]|贴[地身墙]|急速|猛然|突然|缓慢|缓缓|慢慢|再|高速|迅速|持续|快速|轻微|沿地面|"
    r"紧紧|抢先|直接|小幅|轻轻|连续|一路|稍微){0,3}")
CAMERA_MOTION = CAMERA_PREFIX + (
    r"(?:逼近|扑向|撞向|拉开|抢入|冲向|迎面[冲扑]|掠出|绕[过行到]|穿过|环绕|跟随|跟着|跟住|跟进|前推|后拉|后撤|急退|前移|前冲|"
    r"后移|[左右上下]移|后退|上升|下降|摇[向到至]|[上下左右横纵]摇|横移|侧移|平移|移[动向至到]|旋转|翻转|滚转|甩[向到过]|俯冲|"
    r"随[^，,。！？；;\n]{1,6}?(?:前进|后退|移动)|绕[^，,。！？；;\n]{1,6}?[一半]圈|绕[^，,。！？；;\n]{1,6}?一周|"
    r"抬升|滑[向到过行]|升起|下沉|推[近进向至到]|拉[近远回至到]|[推拉摇](?=[，,。！？；;\n]|$)|放大|缩小|震[动颤]|晃动)")
LOCKED_MOTION = re.compile(
    CAMERA_MOTION + r"|[推拉摇移甩]镜(?!框|片|子|架|腿|面)(?:头)?|跟镜(?!头)|运镜跟随|跟拍|环拍|摇摄|移摄|甩摄|变焦|"
    r"(?:移动|旋转|平移|推进|拉远|推近)(?:摄影机|摄像机|镜头|机位)|"
    r"(?:推近|拉近|拉远|推到|拉到)(?:至|到)?(?:大|中|双人)?" + FRAMING +
    r"|" + english_camera(
        r"(?:zoom|dolly) (?:in|out)|(?:crash|snap|dolly) zoom|push in|pull (?:out|back)|"
        r"(?:whip|swish) pan|(?:tracking|arc|orbit|crane) shot|"
        r"(?:the )?camera (?:(?:slowly|quickly|smoothly|gently|suddenly) )?"
        r"(?:rolls?|pans?|tilts?|orbits?|tracks?|pushes in|pulls back|zooms? (?:in|out)|"
        r"moves? (?:forward|backward|left|right|closer|away))|"
        r"(?:pan|truck) (?:left|right)|(?:tilt|pedestal) (?:up|down)"))
AMBIGUOUS_MOTION = re.compile(r"运镜|推近|拉远|移近|拉近(?!距离)|环绕|跟移|转场|换景|换轴|反打|快速推进|转到")
CAMERA_CUE = "(?:" + "|".join((ONE_TAKE_CUT_VIOLATION_RE.pattern, LOCKED_MOTION.pattern,
                              AMBIGUOUS_MOTION.pattern, "推拉摇移|推拉|摇移")) + ")"
NEGATIVE_CAMERA = re.compile(
    r"(?:无须|无需|不需要|不必|不靠|不借助|不依赖|杜绝|不准|不要|不做|不使用|禁止|避免|不得|不允许|不许|没有|绝不|无|未|不"
    r"|(?i:(?<![a-z])(?:no|without|never|zero|avoid|forbid|not|don['’]t)[ \t]+"
    r"(?:(?:use|using|any|a|an|the|sudden|fast|slow|camera)[ \t]+)*))"
    r"(?:任何|画面|镜头|采用|进行|出现|使用|通过|直接|做|用|的|突然|[ \t])*"
    + CAMERA_CUE + r"(?:[ \t]*(?:[、和或及与]|(?i:,?[ \t]*\b(?:and|or|nor)\b|,(?![ \t]*(?:the )?camera\b)))"
    r"[ \t]*(?i:(?:a|an|the)[ \t]+)?" + CAMERA_CUE + r")*")
FULL_SILENCE = re.compile(r"全(?:片|程)(?:完全)?无声|全程静默")
NO_BGM_LOCK_RE = re.compile(
    FULL_SILENCE.pattern + r"|不配乐(?!器)|(?:不配|不带|不要|无|零|禁止|严禁|去除|不(?:设|加|放|使用|用|添加|安排|设置)|没有)\s*(?:任何\s*)?(?:bgm|背景音乐|背景配乐|配乐|音乐(?!盒|剧|厅|声源))|"
    r"纯(?:拟音|音效|环境音|自然音)|"
    r"(?i:\b(?:no|zero|without|free\s+of)\s+(?:any\s+)?(?:bgm|background\s+music|musical\s+score|music\s+score|soundtrack)\b)|"
    r"(?i:\b(?:sfx|sound\s+effects)\s+and\s+foley\s+only\b|\bpure\s+(?:layered\s+)?(?:anime\s+)?(?:sfx|foley)\b)",
    flags=re.I,
)
AFFIRMATIVE_BGM_RE = re.compile(
    r"(?:背景音乐|背景配乐|交响配乐|交响乐|电子摇滚|摇滚乐|配乐|弦乐铺底|器乐铺底|"
    r"(?<![A-Za-z])bgm(?![A-Za-z])|"
    r"musical\s+score|background\s+music|electronic\s+rock|soundtrack)",
    flags=re.I,
)
# Groups 1 and 2 are always the start and end. Consume a CUT title with
# its heading so it can never stand in for action evidence or dialogue.
_TIME_PAIR = r"(\d+(?:\.\d+)?)[ \t]*[-–—~至][ \t]*(\d+(?:\.\d+)?)[ \t]*s"
TIMECODE_LINE_RE = re.compile(
    r"(?m)^[ \t]*(?=(?:CUT[ \t]+\d+[ \t]*[｜|][ \t]*)?" + _TIME_PAIR + r")"
    r"(?:CUT[ \t]+\d+[ \t]*[｜|][^\n]*$|[\d.]+[ \t]*[-–—~至][ \t]*[\d.]+[ \t]*s[ \t]*[｜|：:])"
)
NINE_HEADERS = (
    "01｜全局画风锁定", "02｜角色与素材锁定", "03｜场景与空间锁定",
    "04｜色彩与光影设计", "05｜动作与战斗演出", "06｜特效美术设计",
    "07｜分镜时间轴", "08｜声音设计", "09｜连续性与负面约束",
)
SECTION_LINE = re.compile(r"(?m)^[^\S\n]*【([^】\n]+)】[^\S\n]*$")
CUT_HEADING = re.compile(
    r"CUT (\d{2,})｜(\d{2}(?:\.\d+)?)–(\d{2}(?:\.\d+)?)s(?:｜[^｜\n]+)?"
)


def nine_sections(text):
    """Return numbered content only for present headings, even for a partial review."""
    marks = list(SECTION_LINE.finditer(text))
    return {m[1][:2]: text[m.end():marks[i+1].start() if i+1 < len(marks) else len(text)].strip()
            for i, m in enumerate(marks) if m[1] in NINE_HEADERS}


# Adapt front matter to the existing evidence areas without turning events into CUTs.
PROMPT_MODES = ("timed", "one-take", "causal", "audio-driven", "story", "bomb", "json")
# Hints for quote lookup only. A combined heading can serve several areas.
STORY_HINTS = {
    "01": r"风格|画风|美术|视觉|色彩|光影|线条|作画|绘画|媒介|style|palette",
    "02": r"人物|角色|造型|形象|道具|主体|素材|character|cast|prop",
    "03": r"摄影|镜头|运镜|空间|机位|场景|构图|调度|camera|staging",
    "05": r"动画|动态|动作|表演|演技|运动|表情|animation|acting|motion",
    "06": r"特效|效果|fx",
    "08": r"声|乐|听觉|拟音|音效|音响|audio|sound|foley|music",
}
STORY_END = re.compile(r"连续性|禁项|禁用|禁止|约束|负面|负向|避免|限制|排除|negative|continuity", re.I)
STORY_NEGATIVE = re.compile(r"(?:禁项|禁用|禁止|负面|负向|避免|排除)(?:项|清单|约束|事项|提示词)?|negative(?: prompts?)?", re.I)


def canonical_mode(value):
    # Old CLI invocations are read by the same story parser, never a separate format.
    return "story" if value == "free" else value


def story_parts(text, errors):
    """Index events, never infer shot boundaries from paragraphs or time ranges."""
    event_parser = _local_module("story_events")
    if not re.search(r"(?m)^[ \t]*【[^】\n]+】|【剧情】", text):
        # Preserve plain, unheaded prose and old object/brief checks.
        acts, events, spans = event_parser.parse_events(text, errors)
        return {}, acts, events, spans
    marks = list(SECTION_LINE.finditer(text))
    names = [m[1].strip() for m in marks]
    if names.count("剧情") != 1 or text[:marks[0].start()].strip():
        errors.append("剧本故事流分栏时用独占一行的【剧情】标明正文起点，或直接写无栏故事。")
        return {}, [], [], []
    if not all(names) or len(set(names)) != len(names):
        errors.append("剧本故事流栏名不可为空或重复。")
        return {}, [], [], []

    areas = {}
    start = names.index("剧情")
    for i, (name, mark) in enumerate(zip(names, marks)):
        end = marks[i+1].start() if i+1 < len(marks) else len(text)
        body = text[mark.end():end].strip()
        if re.search(r"(?m)^[ \t]*【[^】\n]+】|【剧情】", body) or any(
                STORY_END.search(label) for label in re.findall(r"【([^】\n]+)】", body)):
            errors.append("剧本故事流各栏标题须独占一行。")
            return {}, [], [], []
        if not body:
            errors.append(f"【{name}】内容为空。")
        if event_parser.CUT_HEADER.search(mark[0]) or (i != start and event_parser.CUT_HEADER.search(body)):
            errors.append("前置说明和禁项不应夹带 CUT 标题。")
        if i == start:
            areas["07"] = body
            continue
        if i > start and not STORY_END.search(name):
            errors.append(f"【{name}】请放在【剧情】前，剧情后只留连续性与禁项。")
        # A blacklist may list bare cues. Mixed continuity notes also contain
        # positive instructions and still need the audio and camera checks.
        if STORY_NEGATIVE.fullmatch(name):
            keys = ["prohibitions"]
        elif i > start:
            keys = ["09"]
        else:
            keys = [key for key, hint in STORY_HINTS.items() if re.search(hint, name, re.I)]
        # A custom preface can supplement an existing heading. Only the
        # dedicated story body supplies evidence of actions.
        for key in keys or ("01", "02", "08"):
            areas[key] = (areas.get(key, "") + "\n\n" + body).strip()

    acts, events, spans = event_parser.parse_events(areas["07"], errors)
    areas["07"] = "\n\n".join(events)
    return areas, acts, events, spans


def time_label(match):
    # Input may use zero-padded CUT times. Internal JSON uses 0-3s, 3-5.5s.
    def fmt(value):
        whole, _, frac = value.partition(".")
        return ((whole.lstrip("0") or "0") + "." + frac.rstrip("0")).rstrip(".")
    if match[0].lstrip().startswith("CUT"):
        return f"{fmt(match[1])}-{fmt(match[2])}s"
    return f"{match[1]}-{match[2]}s"

ULTIMATE_CLIMAX_FX_RE = re.compile(r"(毁天灭地|吞没天地|灭世|横贯苍穹|彻底湮灭|空间崩塌)")


def estimate_tokens(text: str) -> int:
    """Conservative zero-dependency BPE token estimator for mixed CJK + English/JSON text."""
    cjk_chars = len(re.findall(r"[\u3000-\u9fff\uf900-\ufaff\uff00-\uffef]", text))
    non_cjk = re.sub(r"[\u3000-\u9fff\uf900-\ufaff\uff00-\uffef]", " ", text)
    ascii_words = len(re.findall(r"[A-Za-z0-9_]+", non_cjk))
    ascii_punct = len(re.findall(r"[^\sA-Za-z0-9_]", non_cjk))
    return int(math.ceil(cjk_chars * 1.0 + ascii_words * 1.3 + ascii_punct * 0.5))


def parse_aspect_ratio_str(ratio_str: str) -> float | None:
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[:：/]\s*(\d+(?:\.\d+)?)\s*$", ratio_str)
    if not m:
        return None
    w, h = float(m.group(1)), float(m.group(2))
    return (w / h) if w > 0 and h > 0 else None


def detect_declared_aspect(raw_text: str, body: str, mode: str) -> str | None:
    m_setting = re.search(r"画幅\s*[:：]?\s*\[?\s*(\d+\s*[:：/]\s*\d+)\s*\]?", raw_text)
    if m_setting:
        return m_setting.group(1).replace(" ", "")
    if mode == "json":
        try:
            obj = json.loads(body)
            meta = obj.get("meta") if isinstance(obj, dict) else None
            ar = meta.get("aspect_ratio") if isinstance(meta, dict) else None
            if isinstance(ar, str) and parse_aspect_ratio_str(ar):
                return ar.strip()
        except json.JSONDecodeError:
            pass
    return None


def parse_image_header(data: bytes) -> tuple[tuple[int, int] | None, str | None]:
    """Zero-dependency binary parser returning ((width, height), chroma_error)."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24]), None
    if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        return struct.unpack("<HH", data[6:10]), None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 30:
        chunk = data[12:16]
        if chunk == b"VP8X":
            w = 1 + int.from_bytes(data[24:27], "little")
            h = 1 + int.from_bytes(data[27:30], "little")
            return (w, h), None
        if chunk == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1), None
        if chunk == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return (w & 0x3FFF, h & 0x3FFF), None
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            length = int.from_bytes(data[i + 2 : i + 4], "big")
            if marker in SOF_MARKERS:
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                count = data[i + 9] if i + 9 < len(data) else 0
                factors = []
                for idx in range(count):
                    off = i + 10 + idx * 3
                    if off + 1 < len(data):
                        byte = data[off + 1]
                        factors.append((byte >> 4, byte & 0x0F))
                chroma_err = None
                if len(factors) == 3 and not (
                    factors[0] in STANDARD_LUMA_SAMPLING and factors[1] == (1, 1) and factors[2] == (1, 1)
                ):
                    chroma_err = f"JPEG 色度采样非标准（{factors}），部分平台解码易报错，建议重新导出标准 RGB PNG/JPEG"
                return (w, h), chroma_err
            i += 2 + length
    return None, "无法识别的图片文件头（仅支持 PNG / JPEG / WebP / GIF）"


def check_director_meta_pollution(text: str) -> list[str]:
    """Gate 1: Catch director/workflow meta-commentary leaked into model-visible prompt body."""
    found_errors: list[str] = []
    for pat, reason in DIRECTOR_META_PATTERNS:
        m = re.search(pat, text)
        if m:
            snippet = m.group(0).strip()
            found_errors.append(f"载荷纯净门拦截（{reason}）：检测到 '{snippet}'")
    return found_errors


def check_screen_space_projection(text: str) -> list[str]:
    """Gate 2: Catch world-compass directions (东/南/西/北) without screen-space projection in the same clause."""
    unprojected: set[str] = set()
    for clause in re.split(r"[，,。！？；;\n]", text):
        hits = {m.group(0) for m in WORLD_COMPASS_RE.finditer(clause)}
        if hits and not SCREEN_PROJECTION_RE.search(clause):
            unprojected |= hits
    if not unprojected:
        return []
    joined = "、".join(sorted(unprojected)[:8])
    return [
        f"定位到方位词「{joined}」。若用于调度，核对镜头内的参照物与相对方向。地名、台词和风格名称按原意保留。"
    ]


def check_internal_character_consistency(text: str, story=None) -> list[str]:
    """Gate 3 (Internal): Ensure characters defined in 【角色...】 appear consistently in shot dispatch."""
    warnings: list[str] = []
    nine = story or nine_sections(text)
    if nine:
        role_block, shot_block = nine.get("02", ""), nine.get("07", "")
    else:
        m_role = re.search(r"【(?:角色|主体)[^】]*】(.*?)【(?:高优先级作画要求|时间码分镜|连续长镜头)", text, flags=re.S)
        m_shot = re.search(r"【(?:时间码分镜|连续长镜头)[^】]*】(.*?)【原生声效", text, flags=re.S)
        if not (m_role and m_shot):
            return warnings
        role_block, shot_block = m_role[1], m_shot[1]
    for line in role_block.splitlines():
        line = line.strip()
        if not line.startswith("-"):
            continue
        label_part = re.split(r"[（(:：]", line.lstrip("-").strip(), maxsplit=1)[0].strip()
        if not label_part or any(
            skip in label_part for skip in ("三重连续", "空间", "舞台", "环境", "核心主体", "主要主体", "场景")
        ):
            continue
        # Match either full label or its 2-3 char core noun suffix (e.g. "左下角紫发女武神" -> "女武神", "画面左侧白裙少女" -> "少女")
        candidates = {label_part}
        cjk_only = "".join(re.findall(r"[\u4e00-\u9fff]", label_part))
        if len(cjk_only) >= 2:
            candidates.add(cjk_only[-2:])
        if len(cjk_only) >= 3:
            candidates.add(cjk_only[-3:])
        if not any(c in shot_block for c in candidates):
            warnings.append(
                f"角色称谓一致性提醒：角色栏定义的「{label_part}」在分镜调度栏中未找到对应称谓，切忌中途改名导致模型拆成两个角色"
            )
    return warnings


def check_first_frame_image(
    image_path: Path,
    target_aspect: str | None,
    errors: list[str],
    warnings: list[str],
    stats: dict,
    *,
    last: bool = False,
) -> float | None:
    """Read dimensions only. No inferred pose, continuity, cropping or upload."""
    label = "尾帧" if last else "首帧"
    if not image_path.is_file():
        errors.append(f"{label}图片不存在：{image_path}")
        return None
    try:
        with image_path.open("rb") as stream:
            data = stream.read(4 * 1024 * 1024)
    except OSError as exc:
        errors.append(f"{label}图片不可读：{exc}")
        return None
    dims, err = parse_image_header(data)
    if dims is None or min(dims) <= 0:
        errors.append(f"{label}图片尺寸不可用：{err or image_path.name}")
        return None
    if err:
        warnings.append(f"{label}编码提醒：{err}")
    w, h = dims
    ratio = w / h
    key = "last_frame_image" if last else "first_frame_image"
    stats[key] = {"file": image_path.name, "width": w, "height": h, "aspect": round(ratio, 4)}
    if max(w, h) < 720:
        warnings.append(f"{label}图片 {w}×{h}，请核对需要辨认的细节。")
    expected = parse_aspect_ratio_str(target_aspect) if target_aspect else None
    if expected and abs(ratio / expected - 1) > 0.0800001:
        errors.append(f"{label}画幅冲突：实图 {w}×{h}，与目标 {target_aspect} 偏差超过本包阈值 8%。")
    return ratio


def shared_phrases(mj: str, video: str) -> list[str]:
    """Locate shared wording in the drafts, without prescribing objects or art styles."""
    # Discard parameters and common layout syntax. A hit only locates text.
    mj = re.split(r"(?:^|\s)--[a-zA-Z]", mj, maxsplit=1)[0]
    video = re.sub(r"【[^】\n]+】", " ", video)
    generic = {"镜头", "画面", "首图", "首帧", "动画", "第一帧", "the", "and", "with", "of", "from"}
    hits = set()
    # Compare actual wording, without interpreting it. Matching complete
    # Latin words avoids counting the “art” in “cart” as shared evidence.
    def tokens(text):
        return re.findall(r"[a-z]+(?:[-'][a-z]+)*|[^\W\d_]|[^\w]+|\d+", text.casefold())
    left, right = tokens(mj), tokens(video)
    for _, i, length in SequenceMatcher(None, right, left).get_matching_blocks():
        if not length:
            continue
        for chunk in re.findall(r"[^\W\d_]+(?:[-' ][^\W\d_]+)*", "".join(left[i:i+length])):
            if len(chunk) >= 2 and chunk not in generic:
                hits.add(chunk)
    return sorted(hits, key=lambda x: (-len(x), x))


def check_mj_cross_draft(
    mj_file: Path,
    kling_body: str,
    target_aspect: str | None,
    errors: list[str],
    warnings: list[str],
    stats: dict,
    shared_pairs=(),
    mj_style="auto",
) -> None:
    """Gate 3B: Cross-check paired Midjourney v9 first-frame prompt against Kling 4.5 video prompt."""
    if not mj_file.is_file():
        errors.append(f"双步跨稿门拦截：找不到配套 MJ 首帧提示词文件 '{mj_file}'")
        return

    mj_text = mj_file.read_text(encoding="utf-8-sig").strip()
    try:
        mj = _local_module("check_mj_first_frame")
        mj_errs = mj.check(mj_text, mj_style=mj_style)
        style_key, mj_scene = mj.scene_content(mj_text)
        stats["mj_style"] = style_key
    except (OSError, ValueError, ImportError) as exc:
        errors.append(f"无法加载首帧检查器。{exc}")
        return
    for me in mj_errs:
        errors.append(f"配套 MJ v9 首帧未通过检查。{me}")

    m_ar = re.search(r"(?:^|\s)--ar\s+(\d+\s*:\s*\d+)", mj_text, flags=re.I)
    mj_ar = m_ar.group(1).replace(" ", "") if m_ar else None
    if mj_ar and target_aspect:
        r_mj = parse_aspect_ratio_str(mj_ar)
        r_kl = parse_aspect_ratio_str(target_aspect)
        if r_mj and r_kl and abs(r_mj - r_kl) / r_kl > 0.05:
            errors.append(
                f"双步跨稿画幅冲突：MJ v9 首帧参数为 `--ar {mj_ar}`，但可灵视频目标画幅为 `{target_aspect}`，两者必须一致"
            )

    shared = shared_phrases(mj_scene, kling_body)
    stats["cross_draft_shared_anchors"] = shared
    # Different languages or synonyms need no forced literal repetition.
    verified = []
    mj_body = mj_scene
    for left, right in shared_pairs:
        if not left.strip() or left not in mj_body:
            errors.append(f"首帧正文缺少指定对应原文「{left}」。")
        elif not right.strip() or right not in kling_body:
            errors.append(f"视频正文缺少指定对应原文「{right}」。")
        else:
            verified.append([left, right])
    stats["cross_draft_pairs"] = verified
    stats["cross_draft_requires_manual_review"] = True
    if not shared and not shared_pairs:
        warnings.append("两稿未定位共同原文。对读两稿的主体、初态和画法，异词或跨语种可用 --shared-pair 标记对应原句。")


def check_default_no_bgm(
    text: str,
    mode: str,
    allow_bgm: bool,
    errors: list[str],
    warnings: list[str],
) -> None:
    """Enforce default pure-SFX / No-BGM rule unless --allow-bgm is explicitly enabled."""
    if allow_bgm:
        return

    affirmative_hits: list[str] = []
    for clause in re.split(r"[，,。！？；;\n]", text):
        cleaned = re.sub(r'"bgm"\s*:', "", clause, flags=re.I)
        cleaned = NO_BGM_LOCK_RE.sub(" ", cleaned)
        if not cleaned.strip():
            continue
        for m in AFFIRMATIVE_BGM_RE.finditer(cleaned):
            prefix = cleaned[max(0, m.start() - 18) : m.start()]
            if not re.search(r"(?i)(?:绝无|严禁|不要|禁止|拒绝|绝不|不得|不配|不带|无|零|no|without|zero|never)\s*(?:任何\s*)?$", prefix):
                affirmative_hits.append(m.group(0).strip())
                break

    if not affirmative_hits and re.search(r"\d{2,3}\s*bpm", text, re.I):
        warnings.append("BPM 也可描述心跳或动作节奏。核对声源，未要求配乐时不加音乐。")
    if affirmative_hits:
        sample = "、".join(dict.fromkeys(affirmative_hits))
        errors.append(
            f"默认无 BGM 规则拦截：检测到肯定态配乐/BGM 描述「{sample}」；本 Skill 默认仅生成不带 BGM 的纯音效设计（仅在用户明确要求配乐时传 --allow-bgm）"
        )
    elif not NO_BGM_LOCK_RE.search(text):
        warnings.append(
            "默认无 BGM 提醒：未检测到显式「不配BGM / 无背景音乐」锁令，可按目标明确无声或写明「全程不配BGM（无背景音乐），仅生成分层动作拟音与环境声效」"
        )


def affirmative_matches(pattern: re.Pattern[str], text: str):
    for m in pattern.finditer(text):
        prefix = re.split(r"[，,。！？；!\?;\n]|(?:但|随后|转而|接着)", text[max(0, m.start() - 36) : m.start()])[-1]
        if not re.search(r"(?i)(?:绝无|严禁|不要|禁止|禁用|拒绝|绝不|不得|没有|避免|不做|不许|不可|不能|不允许|不使用|无|不|(?:no|without|never|zero)\s+)\s*(?:任何|出现|采用|使用|添加|突然|镜头|进行|多次|画面|直接|通过|插入|用|硬切、|跳切、|正反打、|\s)*$", prefix):
            yield m


def has_affirmative_match(pattern: re.Pattern[str], text: str) -> str | None:
    return next((hit[0] for hit in affirmative_matches(pattern, text)), None)


def picture_only(text):
    """Keep offsets stable so the same visual boundaries can verify shared shots."""
    def blank(match):
        return " " * len(match[0])

    picture = AUDIO_CUT_RE.sub(blank, text)
    picture = re.sub(r"(?:焦点|焦平面|对焦)(?:直接|缓慢|迅速)?切[至到回换]", blank, picture)
    picture = re.sub(r"(?:镜头|摄影机)(?:切换|切到|切回)(?:焦点|焦平面|对焦)", blank, picture)
    # In “演员向镜头逼近” the camera is the destination, not the mover.
    picture = re.sub(r"(?:朝向?|往|向|正对|面对|对着|迎着|冲着)(?:摄影机|摄像机|相机|镜头)", blank, picture)
    picture = re.sub(r"(?i)\b(?:they|actors|characters) (?:push in|pull back|pull out)\b"
                     r"(?! (?:the )?camera\b)", blank, picture)
    picture = re.sub(r"(?i)\b(?:push in|pull back|pull out) "
                     r"(?:(?:the|a|an|his|her|their|my|our) (?!camera\b)|"
                     r"(?:towards?|from|away from) (?:the )?(?:camera|lens)\b)", blank, picture)
    return NEGATIVE_CAMERA.sub(blank, picture)


def picture_cuts(text):
    return (m.start() for m in affirmative_matches(ONE_TAKE_CUT_VIOLATION_RE, picture_only(text)))


def check_camera(text, one_take, locked_frame, errors, warnings):
    picture = picture_only(text)
    label = "锁定构图（--locked-frame）" if locked_frame else "一镜到底"
    if one_take and not has_affirmative_match(ONE_TAKE_DECLARATION_RE, text):
        warnings.append("未定位连续拍摄的声明。复核从头到尾是否为同一镜。")
    cut = has_affirmative_match(ONE_TAKE_CUT_VIOLATION_RE, picture)
    if cut:
        errors.append(f"{label}与画面切镜指令「{cut}」冲突。")
    if locked_frame:
        move = has_affirmative_match(LOCKED_MOTION, picture)
        if move:
            errors.append(f"{label}与「{move}」冲突。请保持机位和取景范围不变。")
        elif not cut and (cue := has_affirmative_match(AMBIGUOUS_MOTION, picture)):
            warnings.append(f"「{cue}」指向不明，复核全程构图是否保持不变。")


def has_affirmative_ending_standoff(text: str, mode: str) -> bool:
    try:
        units = list(combat_units(text, mode))
    except (TypeError, ValueError, KeyError, AttributeError, IndexError):
        return False  # malformed JSON is rejected by the structure checks
    last = units[-1][1] if units else text
    # Judge the ending, not a standoff earlier in the shot.
    parts = [part for part in re.split(r"[。！？；!\?;\n]|随后|接着|最终|结尾|最后", last) if part.strip()]
    part = next((p for p in reversed(parts) if NO_BGM_LOCK_RE.sub("", p).strip(" ，,.")), "")
    return bool(has_affirmative_match(re.compile(r"宿命对峙|硝烟散尽.{0,20}对峙|断木林间.{0,12}对峙|喘息对峙"), part))


def extract_prompt_body(raw_text: str, mode: str) -> str:
    """If validating a markdown file containing fenced blocks, extract the main prompt block if present."""
    if mode == "json":
        m = re.search(r"```json\s*(.*?)```", raw_text, flags=re.S)
        if m:
            return m.group(1).strip()
    m = re.search(r"```(?:text|markdown)?\s*(.*?)```", raw_text, flags=re.S)
    if m:
        body = m.group(1).strip()
    else:
        body = raw_text.strip()
    # Strip standalone external 生成设置 header line if pasted together
    lines = [ln for ln in body.splitlines() if not ln.strip().startswith("**生成设置**")]
    return "\n".join(lines).strip()


def timecode_block(text: str) -> str:
    """Return the same action block for validation and opt-in literal tracing."""
    nine = nine_sections(text)
    if nine:
        return nine.get("07", "")
    _, header, body = text.partition("【时间码分镜")
    if header:
        _, _, body = body.partition("】")
    else:
        body = text
    return re.split(r"【(?:原生声效|画面约束)", body, maxsplit=1)[0]


def _text_leaves(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key != "time":
                yield from _text_leaves(item)
    elif isinstance(value, list):
        for item in value:
            yield from _text_leaves(item)


def trace_shots(text: str, mode: str, terms: list[str]) -> dict[str, list[str]]:
    """Locate literal mentions in validated shots. A hit is not a continuity verdict."""
    hits = {term: [] for term in terms}

    def record(label: str, content: str) -> None:
        folded = content.casefold()
        for term in hits:
            if term.casefold() in folded:
                hits[term].append(label)

    if mode == "story":
        for label, body, _ in combat_units(text, mode):
            record(label, body)
    elif mode == "json":
        for i, shot in enumerate(json.loads(text)["shots"], 1):
            when = shot.get("time") if isinstance(shot, dict) else None
            record(str(when) if when is not None else f"#{i}", "\n".join(_text_leaves(shot)))
    else:
        block = timecode_block(text)
        marks = list(TIMECODE_LINE_RE.finditer(block))
        for i, mark in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(block)
            record(time_label(mark), block[mark.end():end])
    return hits


def validate_timecode_spans(
    spans: list[tuple[float, float]],
    duration: int,
    high_density: bool,
    errors: list[str],
    warnings: list[str],
) -> None:
    if spans[0][0] != 0:
        errors.append(f"首段时间码必须从 0s 开始，当前为 {spans[0][0]}s")
    if spans[-1][1] != duration:
        errors.append(f"末段时间码终点（{spans[-1][1]}s）与目标时长（{duration}s）不一致")
    for idx in range(1, len(spans)):
        prev_end = spans[idx - 1][1]
        curr_start = spans[idx][0]
        if curr_start != prev_end:
            errors.append(f"时间码段 {idx} 与段 {idx + 1} 存在断层或重叠：{prev_end}s -> {curr_start}s")
    for start, end in spans:
        seg_dur = end - start
        if seg_dur <= 0:
            errors.append(f"非法时间码区间：{start}-{end}s")
        if high_density and seg_dur > 7.5:
            warnings.append(
                f"高密度模式下存在过长单段时间窗 {start}-{end}s（{seg_dur:.1f}s），请核对段内的交锋、信息变化与可读性，不要求增加切镜"
            )


# These cues locate passages for review. They do not measure frames, shots or artistic quality.
READY = re.compile(r"满弓|拉满|弦.{0,4}绷紧|已.{0,6}(?:蓄满|逼至|压住|抵住|相交|相撞|夹死|出膛|咬进|贴喉|交锋|劈下)")
COMBAT = re.compile(r"战斗|交锋|攻防|高燃|极速打戏|反击|反攻|搏斗|决斗|追杀|决战|敌[方人]|蓄势|格挡|攻势|出招")
ACTION = re.compile(
    r"松弦|放弦|脱弦|离弦|离弓|撒放|松指|脱手|松开|指.{0,3}(?:开|放)|弹出|射出|出手|劈|砸|扫[向过出中]|"
    r"掠出|刺|斩|击[中飞出落打退]|扭[身腕]|翻腕|滑开|扑|闪[身避过]|架[开住]|卸[开力]|挡|蹬|踹|撞|逼近|"
    r"压[下向低弯入]|拧|抢[先进入]|横切|顶[开住]|撬|甩[出向开]|突进|急折|划[破开]|炸开|崩开|开火|冲向|拔刀|出拳|开枪")
DELAY = re.compile(
    r"(?:静止|停顿|等待|静候|屏息|摆姿势|摆好架势|重新蓄|凝望|迟迟|站定|缓慢蓄|慢慢拉|再度拉弓)|"
    r"(?:风|衣摆|发[丝梢]|叶|羽|雨|水[珠滴]|尘|辫).{0,12}(?:飘|翻|掠|晃|扬|落|摇|挑|吹|滑)|"
    r"(?:瞳|目光|眼|睫|双眸).{0,10}(?:转|亮|映|缩|闭|抬)|吸气|深呼吸")
PREPARATION = re.compile(r"蓄[势力能]|举[弓刀剑]|拉[弓弦满]|瞄准|对准|收束|汇聚|聚[拢集]|摆[好开]|架势|屏息|凝视|酝酿|振翅|展翼|等待|空镜|对峙")
REPLY = re.compile(r"反[击扑手攻挑制弹抽推压]|回[身击斩抽扫敬]|迎击|格挡|截[击住断]|躲|抢|避|拨[开偏]|架[开住]|挡|企图|"
                   r"来不及|趁|不得不|被迫|借[力势]|夹住|绕[回过]|改[招道向]|打断|挣[脱出]|顶住|空处|扑空|拦住|挑开|斜窜|封路|补[拍刀斩]|侧身|卸开|让过")
DRAWING = re.compile(
    r"明面|暗红|亮面|白痕|尖月|线状|水纹|发梢|尖角|轮廓|黑面|硬棱|[白黑]刺|[白亮]沟|弯面|锐角|凹陷|压弯|翻出|尖叶|扁弧|[银圆]泡|涟漪|[细窄]弧|横弧|画边|迎镜|挤扁|反卷|飞散|鼓回|白舌|"
    r"迎光|背光|受光|逆光|折光|折色|反照|刮白|亮面|分色|挤成|压成|膨胀|纤细|明暗|放大|骤窄|点描|干笔|白浪|[水黑爪刀桥掌人]影|"
    r"爆开|绽开|翻[面转卷]|飞掠|近处|画边|前景|镜面|贴[刃地翼]|斜线|细缝|十字|残光|亮斑|拖尾|尖瓣|勾边|墨块|[薄长横]弧|线[条宽稿]|描[边线]|墨|轮廓|飞白|剪影|边光|反光|高光|亮边|暗[部面影线]|色[块阶散边带线]|硬影|平涂|明暗|反相|"
    r"涂抹|拖影|残影|重影|透视|形变|压扁|拉长|扭曲|折线|凝成|收尖|层层|分叉|碎[块片屑]|裂纹|弧[面线光]|贴镜|"
    r"挤满|填满|画框|遮[满住]|骤[缩增停]|抽帧|间距|错[拍开位]|迟[一半]拍|星芒|棱镜|折射|溅|剥[离落]|[青蓝红金黑白紫]色|[亮黑白]线")
SYNCHRONOUS = re.compile(r"同时|同拍|一并|同步|同一[拍瞬刻]|随着|伴随")
COMBAT_JSON_TIME = re.compile(r"\s*(\d+(?:\.\d+)?)\s*[-–—~至]\s*(\d+(?:\.\d+)?)\s*s?\s*")

LEGACY_DIRECTED_HEADERS = (
    "故事核心与导演意图", "全局画风", "角色与空间", "高优先级作画要求",
    "时间码分镜", "原生声效", "画面约束",
)
FRAME_RHYTHM = re.compile(
    r"[一1]\s*拍\s*[一二三四两1-4]|(?<![第每秒\d])(?:[1-9]\d*|[一二两三四五六七八九十]+)\s*帧(?!率)"
    r"|(?:每格换画|逐格换画|每张.{0,6}格|每幅.{0,6}格|(?:曝光|持画|换画)\s*[一二三四两1-9]+格)"
    r"|(?:停|留|压|维持|保持|用|占|前|后|接|共|迟|晚|第)\s*(?:[1-9]\d*|[一二两三四五六七八九十]+)"
    r"(?:[-–至]\d+)?\s*格|on[- ](?:ones|twos|threes)\b", re.I)
SPACING = re.compile(
    r"(?:间距|位移|步幅|距离).{0,10}(?:拉开|收紧|缩|增|减|翻倍|密|疏|变[大窄小宽]|扩大|压紧|骤[短长])"
    r"|(?:拉开|压缩|收窄|放大|加大|扩大|缩小|压紧).{0,4}(?:间距|位移|步幅)"
    r"|密.{0,5}疏|疏.{0,5}密|[从由].{1,8}(?:到|至).{0,8}(?:格|寸|尺|米|倍|步|指|身位)"
    r"|(?:一拍|[一两二三1-3][帧格]|下一张).{0,8}(?:跃|越|跨|窜|跳|冲过|挪|移|掠过)")
LENS = re.compile(r"(?:超)?广角|鱼眼|fisheye|ultra[- ]?wide|(?<!\d)\d{1,2}(?:\.\d+)?\s*(?:mm|毫米)(?![a-z])", re.I)
PROJECTION = re.compile(
    r"[擦出]镜|破框|挤满|遮[住满去掉]|占.{0,5}(?:画|屏)|[缩压]成|(?:放|变)大|[急骤猛][缩胀涨]"
    r"|(?:向外|两侧|四周|上缘|边缘|画边|栏杆|桥栏|钢轨|轨道|门框|门柱|两边).{0,8}(?:弓起|弯|拉成|拱|鼓|撑开)"
    r"|(?:画边|边缘|画框|直线|地平线).{0,8}(?:弯|拉|扭|弧|掠|卷|鼓)|(?:扫|掠|冲|挤|撑|扑).{0,4}(?:画框|前景|镜头|画边)")


def directed_sections(text, errors, legacy=False):
    """Validate standalone ordered headers. Legacy layouts require explicit opt-in."""
    required = LEGACY_DIRECTED_HEADERS if legacy else NINE_HEADERS
    marks = list(SECTION_LINE.finditer(text))
    names = [m[1] for m in marks]
    if not legacy and tuple(names) == LEGACY_DIRECTED_HEADERS:
        errors.append("完整稿请改用九段与 CUT 时间轴。复查既有七栏稿可用 --legacy-layout --directed。")
        return {}
    for name in required:
        if name not in names:
            errors.append(f"缺少独占一行的【{name}】。")
        elif names.count(name) > 1:
            errors.append(f"【{name}】重复。")
    if tuple(names) != required:
        if all(name in names for name in required):
            errors.append("栏位多余或顺序错误，应依次为 " + "、".join(required))
        return {}
    if text[:marks[0].start()].strip():
        errors.append(f"正文须从【{required[0]}】开始。")
    blocks = {}
    for i,m in enumerate(marks):
        end = marks[i+1].start() if i+1 < len(marks) else len(text)
        part = text[m.end():end].strip()
        if not part:
            errors.append(f"【{m[1]}】内容为空。")
        blocks[m[1]] = part
    if legacy:
        if not TIMECODE_LINE_RE.match(blocks["时间码分镜"]):
            errors.append("分镜段首句应从时间码开始。")
        return dict(style=blocks["全局画风"], setup=blocks["角色与空间"],
                    art=blocks["高优先级作画要求"], intent=blocks["故事核心与导演意图"])

    nine = {name[:2]: body for name, body in blocks.items()}
    for no,part in nine.items():
        if no != "07" and re.search(r"(?im)^[ \t]*CUT[ \t]*\d", part):
            errors.append("CUT 标题只能出现在【07｜分镜时间轴】。")
    shots = nine["07"]
    if not shots.startswith("CUT "):
        errors.append("【07｜分镜时间轴】首行应为 CUT 01｜00–03s，下一行开始写画面。")
    count = 0
    for line in shots.splitlines():
        line = line.strip()
        if not (re.match(r"(?i)CUT(?:\b|\d)", line) or TIMECODE_LINE_RE.match(line)):
            continue
        m = CUT_HEADING.fullmatch(line)
        if not m:
            errors.append(f"分镜标题格式错误「{line[:48]}」，请用独行 CUT 01｜00–03s。")
            continue
        count += 1
        if m[1] != f"{count:02d}":
            errors.append(f"CUT 编号须从 01 连续递增。第 {count} 镜应为 CUT {count:02d}。")
    if not count:
        errors.append("【07｜分镜时间轴】至少需要一镜。")
    return dict(style=nine["01"], setup=nine["02"]+"\n"+nine["03"],
                art=nine["05"], intent=nine["05"])


def directed_combat_review(sections, units, errors, warnings, *, detailed=False):
    """Locate omissions for a human reader. Timing and geometry are not scores."""
    art = sections["art"]
    # Storytelling emphasis is the writer's decision. Only expect an
    # explicit timing treatment in 07 when 05 promises it or detail was requested.
    rhythm = has_affirmative_match(FRAME_RHYTHM, art)
    spacing = has_affirmative_match(SPACING, art)
    unchecked = []
    if not rhythm:
        # General fps, labels and ordinal frame numbers alone give no local beat.
        residue = re.sub(r"每秒\s*\d+\s*[格帧]|\d+\s*fps|第[一二三四五六七八九十\d]+[帧格]|"
                         r"逐帧手绘|手绘|原画节奏|时间间距(?:变化)?|间距|位移|步幅|距离|拉开|变化|[\W_]",
                         "", art, flags=re.I)
        if not residue or detailed:
            (warnings if residue else errors).append("动作作画段未定位局部原画节奏。核对动作如何分配用拍或停留时间。")
        else:
            unchecked.append("05 用拍")
    if not spacing:
        # A bare label is unambiguous. Natural descriptions can express spacing many ways.
        rest = re.sub(r"[\s、，。；,/]|原画节奏|时间间距|间距|位移|变化", "", FRAME_RHYTHM.sub("", art))
        if not rest or detailed:
            (warnings if rest else errors).append("动作作画段未定位具体间距变化，请核对相邻姿势移动了多远。")
        else:
            unchecked.append("05 间距")

    first, last = units[0][0], units[-1][0]
    where = first if first == last else f"{first} 至 {last}"
    if not any(has_affirmative_match(FRAME_RHYTHM, body) for _, body, _ in units):
        if rhythm or detailed:
            warnings.append(f"分镜段{where} 未定位原画节奏，复核关键动作如何变拍或停留。")
        else:
            unchecked.append("07 用拍")
    if not any(has_affirmative_match(SPACING, body) for _, body, _ in units):
        if spacing or detailed:
            warnings.append(f"分镜段{where} 未定位间距变化，核对爆发与制动时相邻姿势的位移。")
        else:
            unchecked.append("07 间距")

    previous_prep = False
    for i, (label, body, _) in enumerate(units):
        active = actions_only(body)
        prep = PREPARATION.search(active) and not (ACTION.search(active) or REPLY.search(active))
        if i and ((previous_prep and prep) or has_affirmative_match(
                re.compile(r"重新摆好|回到(?:原位|起始姿势)|重置(?:姿势|站位)|重新蓄[力势]"), body)):
            warnings.append(f"{units[i-1][0]} → {label} 疑似重复准备或复位，核对支点、方向或余势能否接力。")
        previous_prep = prep
    return unchecked


def directed_projection_review(sections, units, warnings):
    """Locate missing visible geometry even in noncombat drama."""
    art = sections["art"]
    first, last = units[0][0], units[-1][0]
    where = first if first == last else f"{first} 至 {last}"
    # A global lens request needs some local projection. A local lens request
    # cannot borrow the effect from an unrelated time window.
    global_lens = has_affirmative_match(LENS, sections["style"] + "\n" + art)
    projected = False
    local_lens = False
    for label, body, _ in units:
        lens = has_affirmative_match(LENS, body)
        projection = has_affirmative_match(PROJECTION, body)
        projected |= bool(projection)
        local_lens |= bool(lens)
        if lens and not projection:
            warnings.append(f"{label}「{lens}」未定位同窗透视表现，复核近远尺度、遮挡或边缘形变。")
    if global_lens and not local_lens and not projected:
        warnings.append(f"分镜段{where} 未定位「{global_lens}」的透视表现，复核近远尺度、遮挡或边缘形变。")


def has_text_leaf(value):
    if isinstance(value, dict):
        return any(has_text_leaf(item) for item in value.values())
    if isinstance(value, list):
        return any(has_text_leaf(item) for item in value)
    return isinstance(value, str) and bool(value.strip())


CAMERA_ONLY = re.compile(
    CAMERA_MOTION + "|" + CAMERA + r"(?:保持|始终|全程|暂时|短暂){0,2}(?:静止|停顿|停住|等待|迎面)"
    r"|迎面(?:大?特写|镜头|近景)|(?:前景)?遮挡(?:镜头|画面)?")


def actions_only(body):
    # Drop only the camera predicate. A fighter may move or wait in the same clause.
    return CAMERA_ONLY.sub(" ", body)


def combat_units(text, mode):
    """Separate action from headings, audio, camera and global claims."""
    if mode == "story":
        _, _, events, spans = story_parts(text, [])
        for i, event in enumerate(events, 1):
            yield f"#{i}", event, spans[i - 1] if len(spans) == len(events) else None
        return
    if mode == "json":
        for i, shot in enumerate(json.loads(text).get("shots", []), 1):
            if isinstance(shot, dict):
                label = str(shot.get("time", f"#{i}"))
                m = COMBAT_JSON_TIME.fullmatch(label)
                yield label, "\n".join(_text_leaves(shot.get("action_chain"))), (
                    (float(m[1]), float(m[2])) if m else None)
        return
    block = timecode_block(text)
    marks = list(TIMECODE_LINE_RE.finditer(block))
    if marks:
        for i, m in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(block)
            yield time_label(m), block[m.end():end].strip(), (float(m[1]), float(m[2]))
    else:
        for i, part in enumerate(re.split(r"\n\s*\n", block.strip()), 1):
            if part.strip():
                yield f"#{i}", part.strip(), None


# Opt-in locators. Keep a shape change close to its subject so an unrelated
# trailing effect or a line of speed blur cannot supply the missing action.
BODY_PART = r"(?:肩|胯|腰|(?<![刀剑弓钩拳手])背(?!景|光|后|影)|胸|肋|脊|髋|骨盆|颈|下巴|肘|(?<![弓钩锤])臂|腕|掌|膝|脚|腿|踝|足|重心|躯干)"
# Compare separate parts of the pose. Synonyms in one area do not establish a second.
BODY_ZONES = tuple(map(re.compile, (
    r"肩|胸|肋|颈|下巴|头部|后脑|仰头|低头",
    r"胯|腰|髋|脊|骨盆|重心|躯干|(?<![刀剑弓钩拳手])背(?!景|光|后|影)",
    r"肘|(?<![弓钩锤])臂|腕|掌|(?<![对反])手(?!绘|法)",
    r"膝|脚|腿|踝|足|靴",
)))
STRUCTURE = r"(?:直线|边线|棱线|地平线|[砖地墙板]缝|[门窗]框|柱|栏[杆板]?|[钢铁]轨|轨道|屋檐|墙角|横梁|路沿)"
LOCAL = r"(?:(?!发[丝梢]|头发)[^，,。；;！!?？\n不未没无]){0,10}?"
BODY_RESPONSE = re.compile(
    BODY_PART + LOCAL + r"(?:压|挤|陷|沉|折|拧|扭|仰|反弓|弓起|弯|绷|拖|甩|翻|坠|滞|迟|落|着地|离地|腾空|踏空|撑|滑|偏|失衡|撞|弹|脱力)"
    r"|(?:屈|扭|压|撞|砸|顶|震|掀|抬|折|弓|撑|沉)(?:中|开|到|回|住)?[他她的左右双两]{0,3}" + BODY_PART)
EDGE_CURVE = re.compile(
    STRUCTURE + LOCAL + r"(?:弯|鼓|弓起|拱|弧线|成.{0,3}弧|曲成|弧形|弧变)")
CURVE_REFERENCE = re.compile(
    r"(?:中心|中央|画心|正中|中轴|远处|远端|远景|光心|视轴|中缝)"
    + LOCAL + r"(?:稳|定住|不[动弯移偏变]|笔直|仍直|竖直|平直|垂直|清晰|可辨|只剩|一点|成直线)")


def trace_order(units, visible, terms, warnings):
    """Consume distinct literal hits left to right, including within one window."""
    def locate(term, start, offset):
        for i in range(start, len(units)):
            pos = visible[i].find(term, offset if i == start else 0)
            if pos >= 0:
                return i, pos
        return None

    rows = []
    start = offset = 0
    for term in terms:
        hit = locate(term, start, offset)
        if hit:
            status = "found"
            start, pos = hit
            offset = pos + len(term)
        else:
            hit = locate(term, 0, 0)
            status = "out_of_order" if hit else "missing"
            issue = f"仅在此前或已用位置出现（{units[hit[0]][0]}）" if hit else "未在动作区找到"
            warnings.append(f"--trace-order「{term}」{issue}，请核对原句和先后顺序。")
        label, text, _ = units[hit[0]] if hit else (None, None, None)
        rows.append(dict(term=term, status=status, range=label, offset=hit[1] if hit else None, text=text))
    return rows


def action_review(text, body_at, curve_at, terms, warnings):
    """Index the requested windows only. Adjacent windows provide context, never evidence."""
    units = list(combat_units(text, "timed"))
    # Mask shot titles without shifting character offsets in the original lines.
    titles = re.compile(r"(?m)【[^】\n]*】|^[ \t]*#{1,6}[ \t]+.*$")
    visible = [titles.sub(lambda m: " " * len(m[0]), body) for _, body, _ in units]
    review = {"requires_manual_review": True}
    for kind, points in (("body", body_at), ("curve", curve_at)):
        for at in points:
            i = next(i for i, (_, _, (a, b)) in enumerate(units) if a <= at < b)
            label, original, _ = units[i]
            local = visible[i]
            if kind == "body":
                parts = [m for zone in BODY_ZONES if (m := has_affirmative_match(zone, local))]
                evidence = dict(structure=parts if len(parts) >= 2 else None,
                                response=has_affirmative_match(BODY_RESPONSE, local))
                hint = "核对人体两个部位的相对姿势和受力、失衡或落势。被击飞、发丝或特效不能交代身体怎样动。"
            else:
                evidence = dict(bend=has_affirmative_match(EDGE_CURVE, local),
                                reference=has_affirmative_match(CURVE_REFERENCE, local))
                hint = "核对哪条结构边线发生弧变，画心如何保持稳定或什么可作相对参照。"
            if not all(evidence.values()):
                warnings.append(f"--{kind}-at {at:g}s（{label}）同窗线索不足，请{hint}")
            review.setdefault(kind, []).append(dict(
                at=at, range=label, previous=units[i-1][0] if i else None,
                next=units[i+1][0] if i+1 < len(units) else None, text=original, evidence=evidence))
    if terms:
        review["trace_order"] = trace_order(units, visible, terms, warnings)
    return review


def combat_review(text, mode, duration, source, combat, high, hold, artists, errors, warnings, stats,
                  sections=None, *, deep_review=False):
    units = list(combat_units(text, mode))
    if not units:
        return
    timing_unmatched = []
    opening = units[0][1]
    # Do not use a later re-load or the sound track as evidence of the initial pose.
    context = text.partition("【时间码分镜")[0] if "【时间码分镜" in text else ""
    if mode == "story":
        areas = story_parts(text, [])[0]
        context = areas.get("02", "") + "\n" + areas.get("03", "")
    if mode == "json":
        ctx = json.loads(text)
        context = str(ctx.get("meta")) + str(ctx.get("characters"))
    if sections:
        # Story intent, drawing notes and subsequent reloads are not starting poses.
        context = sections["setup"]
        initial = re.split(r"随后|再度|之后|尾帧|尾图|结束时|最终", context, maxsplit=1)[0]
        first_clause = re.split(r"[，,。！？；;\n]|随后|再度|之后", opening, maxsplit=1)[0]
        pose = initial + "\n" + first_clause
        if combat:
            timing_unmatched = directed_combat_review(
                sections, units, errors, warnings, detailed=bool(high or artists or deep_review))
    else:
        pose = context + opening
    prepared = source in ("first", "pair") and READY.search(pose)
    if not (combat or high or artists or (prepared and COMBAT.search(text))):
        return
    # For prose, a static input description may precede the first moving clause.
    first = actions_only(opening)
    if mode not in ("json", "timed") and first.startswith(("承接", "从首", "直接从")):
        first = re.sub(r"^[^。]{0,36}(?:首帧|首图)[^。]{0,16}(?:起动|开始|出发)。", "", first)
    launch = ACTION.search(first)
    before = first[:launch.start()] if launch else first
    # A stable background is a visual anchor, not a delay by the fighter.
    before = re.sub(r"(?:背后|背景|后景|远处|前景)(?:的|里)?[^。！？，；\n]{0,10}?"
                    r"(?:石栏|栏杆|桥墩|墙|地平线|景物|柱|门框|楼群|山峰)(?:保持|始终)?静止(?:不动)?", "", before)
    lead = [c for c in re.split(r"[。！？，；\n]", before) if has_affirmative_match(DELAY, c)]
    # A later sentence cannot retroactively turn an earlier delay into overlap.
    overlap = False
    if lead and launch:
        start = before.find(lead[0])
        overlap = (not re.search(r"[。！？；\n]", before[start:])
                   and SYNCHRONOUS.search(first[start:launch.end()+4]))
    waiting = has_affirmative_match(re.compile(r"静止|等待|停顿|静候|摆姿势|重新蓄|迟迟|先.{0,8}再|才$"), before)
    if not hold and lead and (waiting or not overlap) and (combat or high or prepared):
        issue = f"首帧即战 {units[0][0]}：先出现「{lead[0][:26]}」。先出招、卸力或避险，微动与受力同步。"
        if waiting or (prepared and len(lead) >= 2):
            errors.append(issue)
        else:
            warnings.append(issue)

    preparation_start = None
    review = []
    no_drawing = []
    for i, (label, body, span) in enumerate(units):
        active = actions_only(body)
        prep = PREPARATION.search(active)
        reply = REPLY.search(active)
        drawn = DRAWING.search(body)
        if not drawn:
            no_drawing.append(label)
        review.append(dict(range=label, opening=body[:32], response_hint=reply[0] if reply else None,
                           drawing_hint=drawn[0] if drawn else None))
        if span and high and not (hold and i == 0):
            if prep and not (reply or ACTION.search(active)):
                if preparation_start is None:
                    preparation_start = span[0]
                if span[1] - preparation_start >= (2 if sections else 2.5):
                    warnings.append(f"{preparation_start:g}–{span[1]:g}s 连续准备，检查此间谁迫使对方改招。")
            else:
                preparation_start = None
            if span[1] - span[0] >= 5 and not reply and i < len(units) - 1:
                warnings.append(f"{label} 较长且未定位反制，复核是否仅在换角度展示同一招。")
    # A short connecting passage can inherit the surrounding treatment.
    # Keep its location without asking the writer to add drawing vocabulary.
    partial_drawing = 0 < len(no_drawing) < len(units)
    if artists and partial_drawing:
        warnings.append("未定位常见局部作画线索，回看技法、受力和光色：" + "、".join(no_drawing))
    if (combat or artists) and len(no_drawing) == len(units):
        location = "、".join(no_drawing) + " " if sections else ""
        warnings.append(location + "动作正文未定位局部技法。遮去全局画风、人名与声效，需人工确认每个关键动作的画法。")
    if high and duration >= 6 and not any(item["response_hint"] for item in review):
        warnings.append("全段未定位常见攻防回应，复核对手抢先、反制、落空或受阻的后果。")
    stats["combat_review"] = dict(opening_exception=hold, units=review,
                                  requires_manual_review=True,
                                  note="仅文字线索。缺命中不等于缺技法，命中不等于达标；逐镜复核首击、变速、迫近、反抢与画法。")
    if timing_unmatched:
        stats["combat_review"]["timing_unmatched"] = timing_unmatched
    if combat and partial_drawing and not artists:
        stats["combat_review"]["drawing_unmatched"] = no_drawing



def _local_module(name):
    """Resolve sibling scripts under isolated Python and when called via scene_replay."""
    spec = importlib.util.spec_from_file_location(
        "_kling_" + name, Path(__file__).resolve().with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Only explicit legacy shortcuts and literal template residue are deterministic.
# A raw style name in a character's identity elsewhere is outside this guard.
STYLE_REFERENCE = re.compile(
    r"某知名动画公司|某某动画公司|热门番剧同款|吉卜力同款|新海诚同款|官方同款画风", re.I)
STYLE_BLANK = re.compile(
    r"[\[【]\s*(?:动画媒介|绘画工具|绘画载体|上色技法|线条特征|色块与阴影特征|材质肌理|"
    r"标志性视觉符号|整体明暗色调|绘画媒介及图形设计规则)\s*[\]】]")


def check_visual_style(style, artists, errors):
    """Scope the check to 01. Explicitly requested credits remain supported."""
    if STYLE_BLANK.search(style):
        errors.append("01 仍有未填写的画风占位符，换成本片可见的线色、材质与运动。")
    credits = {name.casefold() for name in artists}
    for hit in STYLE_REFERENCE.finditer(style):
        if hit[0].casefold() not in credits:
            errors.append(f"01 检出旧风格引用「{hit[0]}」。写出绘制方法和运动中的可见结果，明确要求保留的署名可用 --artist 核对。")
            break


def validate(
    text: str,
    mode: str,
    duration: int,
    no_ending_standoff: bool,
    high_density: bool,
    first_frame: bool = False,
    scene_type: str = "action",
    image_path: Path | None = None,
    mj_prompt_path: Path | None = None,
    target_aspect: str | None = None,
    allow_bgm: bool = False,
    input_mode: str | None = None,
    last_image_path: Path | None = None,
    combat: bool = False,
    opening_hold: bool = False,
    artists: tuple[str, ...] = (),
    strict: bool = False,
    directed: bool = False,
    avoid_names: tuple[str, ...] = (),
    object_review_path: Path | None = None,
    brief_path: Path | None = None,
    shared_pairs: tuple[tuple[str, str], ...] = (),
    locked_frame: bool = False,
    preflight: bool = False,
    fx_study: tuple[Path, Path] | None = None,
    legacy_layout: bool = False,
    mj_style: str = "auto",
    deep_review: bool = False,
    continuous: bool = False,
    sound_driven: bool = False,
) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    # Scope is selected by the task, not by running out of evidence mid-check.
    combat = combat or deep_review
    deep = high_density or deep_review or (combat and bool(brief_path or object_review_path or fx_study))
    if scene_type == "drama" and (combat or high_density):
        errors.append("文戏与战斗专项参数冲突。纯文戏使用 --scene-type drama。")
    if directed and mode != "timed":
        errors.append("--directed 仅适用于 --mode timed。")
    if legacy_layout and mode != "timed":
        errors.append("--legacy-layout 只用于 timed 旧稿。")
    if mj_style != "auto" and not mj_prompt_path:
        errors.append("--mj-style 需与 --mj-prompt 一起使用。")
    sections = None
    story = None
    if mode == "story":
        story, acts, events, event_spans = story_parts(text, errors)
        if event_spans:
            validate_timecode_spans(event_spans, duration, False, errors, warnings)
        if not preflight:
            check_visual_style(story.get("01", ""), artists, errors)
        if any(acts):
            if all(acts):
                validate_timecode_spans(acts, duration, False, errors, warnings)
            else:
                errors.append("分幕时间范围须全部标明或全部省略。")
    if mode == "timed" and (directed or not legacy_layout):
        sections = directed_sections(text, errors, legacy_layout)
        if sections and not legacy_layout and not preflight:
            check_visual_style(sections["style"], artists, errors)
    if not text.strip():
        errors.append("提示词正文为空")
    if target_aspect and not parse_aspect_ratio_str(target_aspect):
        errors.append(f"无效的目标画幅：{target_aspect}")
    if not (3 <= duration <= 45):
        errors.append(f"目标时长 {duration}s 超出本包编写范围（3–45 秒）")

    est_tokens = estimate_tokens(text)
    if est_tokens > MAX_PROMPT_TOKENS:
        errors.append(
            f"提示词估算长度为 {est_tokens} tokens，超过本包估算上限（{MAX_PROMPT_TOKENS} tokens）"
        )
    elif est_tokens > WARN_PROMPT_TOKENS:
        warnings.append(
            f"提示词估算长度为 {est_tokens} tokens，接近本包估算上限（{MAX_PROMPT_TOKENS} tokens），建议适当去重"
        )

    for pat, msg in UNSUPPORTED_MULTI_REF_PATTERNS:
        if re.search(pat, text):
            errors.append(msg)

    # Output Gate 1: Director meta-commentary & payload purity
    errors.extend(check_director_meta_pollution(text))

    # Output Gate 2: Screen-space projection (no unprojected world compass directions)
    # An isolated compass command lacks any picture reference. In prose
    # nearby landmarks, dialogue or style terms can supply a different sense.
    bare_compass = re.fullmatch(r"\s*(?:向|朝|往)(?:东南|东北|西南|西北|[东南西北])(?:跑|走|冲|飞|移动)[。！!.\s]*", text)
    (errors if bare_compass else warnings).extend(check_screen_space_projection(text))

    # Output Gate 3 (Internal character naming consistency)
    warnings.extend(check_internal_character_consistency(text, story))

    # Default Audio Policy: Pure SFX without BGM unless --allow-bgm
    # Section and event titles label content. For example, 【配乐与声音】
    # can explicitly request silence and a timed event title can name a cut.
    content = text
    if mode == "story":
        content = "\n".join(dict.fromkeys(v for k, v in story.items() if k != "prohibitions")) if story else "\n".join(events)
    elif mode == "json":
        # Evaluate decoded values. Field labels and escaped Chinese are not camera cues.
        try:
            content = "\n".join(_text_leaves(json.loads(text)))
        except json.JSONDecodeError:
            pass  # The structural check below reports the parse location.
    check_default_no_bgm(content, mode, allow_bgm, errors, warnings)
    silent = has_affirmative_match(FULL_SILENCE, content)
    if (sound_driven or mode == "audio-driven") and silent:
        errors.append("声音驱动与全片无声冲突，请给可见触发或选择有声方案。")

    if has_affirmative_match(SPLIT_CARD_TRAP_RE, text):
        warnings.append(
            "检查分屏首帧。保留原始边框与画幅，写清何时移入某一格或怎样退出分屏。一镜到底不能强加硬切。"
        )

    # Only an explicit change to the whole production is a scope conflict.
    # A temporary rendering shift can be the intended visual payoff.
    if global_style := has_affirmative_match(GLOBAL_3D_RE, content):
        errors.append(f"「{global_style}」与本包的二维动画和 2.5D 范围冲突，请核对整片方向。")
    elif local_style := has_affirmative_match(LOCAL_3D_RE, content):
        warnings.append(f"「{local_style}」请核对适用的对象和时段。保留有意的混合媒介与局部转风格。")

    source = input_mode
    if source is None:
        if last_image_path:
            source = "pair"
        elif first_frame or image_path or mj_prompt_path:
            source = "first"
    if source is None and mode == "json":
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            payload = None
        descriptor = payload.get("meta") if isinstance(payload, dict) else None
        if isinstance(descriptor, dict) and descriptor.get("input_mode") in ("text", "first", "pair"):
            source = descriptor["input_mode"]
    if source == "text":
        if first_frame or image_path or last_image_path or mj_prompt_path:
            errors.append("纯文生不接受首帧、尾帧或 MJ 首帧检查参数。")
        # “从首帧到末帧” describes duration, not a referenced image. Retain
        # “从提供的首帧到末帧” and independently named image instructions.
        claims = re.sub(r"从首帧(?:一直)?(?:到|至)(?:末帧|尾帧|最后一帧)", "", content)
        if re.search(r"(?:提供|上传|指定|参考|承接|输入|给定|沿用|继承|直接从|从)(?:的)?(?:首尾帧|首帧|首图|尾图|尾帧|图片|参考图)|first_frame_directive|first_frame_only|provided (?:image|keyframe)", claims, re.I):
            errors.append("纯文生稿引用了外部图片。直接写出画面的初始状态。")
    elif source in ("first", "pair"):
        if not FIRST_FRAME_LOCK_RE.search(text):
            warnings.append("首帧模式下请核对第一拍与实图的姿势和取景是否衔接。")
        if source == "first" and (last_image_path or re.search(r"(?:指定|提供的|输入|对齐|所给的)(?:尾帧|尾图)", text)):
            errors.append("单首帧模式冲突。若有尾图，请明确使用 pair。")
        if source == "pair":
            if re.search(r"尾帧留空|首帧.{0,15}唯一(?:的)?(?:角色造型|参考图)|first_frame_only|sole reference", text, re.I):
                errors.append("首尾帧稿不能同时要求尾帧留空或首图是唯一参考。")
            if not re.search(r"尾帧|尾图|结束帧|last[_ -]?frame|end[_ -]?frame", text, re.I):
                warnings.append("首尾帧稿需写清到达尾图的路径和终态。")
            if bool(image_path) != bool(last_image_path):
                warnings.append("只检查到一端的图片，未比对两端尺寸。")

    if silent:
        if re.search(r"听见|响起|发出.{0,6}声|[“「][^”」]+[”」].{0,4}说道|旁白说", content):
            warnings.append("静默稿含发声线索，请核实是否改成可见提示。")

    if scene_type == "drama":
        cliche = has_affirmative_match(DRAMA_PSYCH_CLICHE_RE, text)
        if cliche:
            warnings.append(
                f"文戏出现抽象心理词 '{cliche}'，请核对是否能从动作、视线、选择或有意义的不回应看出变化"
            )
        if re.search(r"正反打|反打|换轴|越轴", text) and not DRAMA_BG_ANCHOR_RE.search(text):
            warnings.append(
                "反打或换轴时检查视线落点、入画方向、光源或声位能否接续"
            )
        if not DRAMA_ENV_FOLEY_RE.search(content if mode == "story" else text):
            warnings.append(
                "核对静默、场景声、对白或呼吸的意图；不要求强加环境动态"
            )
    else:
        vague_action = has_affirmative_match(ACTION_VAGUE_CLICHE_RE, text)
        if vague_action:
            warnings.append(
                f"打戏检测到无力学因果的空洞大词 '{vague_action}'（易导致原地对波或滑冰飘移），请在单镜内按物理传递顺序写透完整动作链（或明确使用特殊动漫表现手法）"
            )
        if high_density:
            slow_trigger = has_affirmative_match(HIGH_DENSITY_SLOWDOWN_RE, text)
            if slow_trigger:
                warnings.append(
                    f"高密度极速打戏检测到减速/罚站触发词 '{slow_trigger}'，请核对这是有意留白还是无效等待，保留明确要求的停顿"
                )

    if no_ending_standoff and has_affirmative_ending_standoff(text, mode):
        errors.append("当前任务要求无定尾（--no-ending-standoff），但检测到肯定态“宿命对峙/硝烟散尽对峙”站桩收尾词")

    lower_text = text.lower()
    matched_terms = [kw for kw in NUCLEAR_SAKUGA_KEYWORDS if kw in lower_text]
    if "whip pan" in lower_text and not {"甩镜", "whip-pan"}.intersection(matched_terms):
        matched_terms.append("whip pan")
    fx_text = re.sub(r"(?<![a-z])z\s+字", "z字", lower_text)
    for aliases in FX_TERM_GROUPS:
        match = next((term for term in aliases if term in fx_text), None)
        if match:
            matched_terms.append(match)

    # Term hits are descriptive. Do not reward vocabulary stuffing.
    char_len = len(text)
    stats: dict = {
        "mode": mode,
        "input_mode": source or "unspecified",
        "char_length": char_len,
        "estimated_tokens": est_tokens,
        "max_tokens_limit": MAX_PROMPT_TOKENS,
        "activated_sakuga_terms_count": len(matched_terms),
        "activated_sakuga_terms_sample": matched_terms[:15],
    }

    # Output Gate 3A & 3B: Real first-frame binary check & MJ <-> Kling cross-draft check
    first_ratio = None
    if image_path is not None:
        first_ratio = check_first_frame_image(image_path, target_aspect, errors, warnings, stats)
        if not target_aspect and first_ratio:
            target_aspect = f"{first_ratio}:1"
    if last_image_path is not None:
        last_ratio = check_first_frame_image(last_image_path, target_aspect, errors, warnings, stats, last=True)
        if first_ratio and last_ratio and abs(last_ratio / first_ratio - 1) > 0.0800001:
            if not any("尾帧画幅冲突" in error for error in errors):
                errors.append("两端画幅差异超过本包阈值 8%，请核对首尾图。")
    if mj_prompt_path is not None:
        check_mj_cross_draft(mj_prompt_path, text, target_aspect, errors, warnings, stats, shared_pairs, mj_style)
    elif shared_pairs:
        errors.append("--shared-pair 需要 --mj-prompt。")

    if mode == "one-take" or continuous or locked_frame:
        check_camera(content, mode == "one-take", locked_frame, errors, warnings)
    shot_block = timecode_block(text)
    marks = list(TIMECODE_LINE_RE.finditer(shot_block))
    # Timing beats in a long take are fine. Multiple explicit CUTs are not.
    if (mode == "one-take" or continuous or locked_frame) and sum(
            m[0].lstrip().startswith("CUT") for m in marks) > 1:
        rule = "锁定构图" if locked_frame else "一镜到底"
        errors.append(f"{rule}禁止切镜，连续动作请写在一个 CUT 内。")
    for i, mark in enumerate(marks):
        stop = marks[i + 1].start() if i + 1 < len(marks) else len(shot_block)
        if not shot_block[mark.end():stop].strip():
            errors.append(f"分镜 {mark[1]}-{mark[2]}s 缺少正文。")
    if mode == "timed":
        required_headers = [
            "【全局画风",
            "【角色",
            "【时间码分镜",
            "【原生声效",
            "【画面约束】",
        ]
        for h in required_headers if legacy_layout and not directed else ():
            if h not in text:
                errors.append(f"秒级时间戳分镜流缺少必需栏位前缀：{h}...")

        spans = [(float(m[1]), float(m[2])) for m in marks]
        stats["timecode_segments"] = len(spans)
        stats["layout"] = ("legacy-seven" if directed else "legacy-five") if legacy_layout else "nine"
        if not spans:
            errors.append("未检测到分镜时间码。" if legacy_layout else "未检测到 CUT 01｜00–03s 形式的分镜标题。")
        else:
            validate_timecode_spans(spans, duration, high_density, errors, warnings)
            if scene_type == "action" and len(spans) >= 4:
                early_ultimate_hits = sum(
                    1 for _, body, span in combat_units(text, mode)
                    if span and span[1] <= duration * 0.72 and has_affirmative_match(ULTIMATE_CLIMAX_FX_RE, body)
                )
                if early_ultimate_hits >= 2:
                    warnings.append(
                        "多次大范围特效集中在前段，请核对主次是否可读，保留用户要求的开场强攻"
                    )

    elif mode in ("one-take", "causal", "audio-driven"):
        spans = [(float(m[1]), float(m[2])) for m in marks]
        if spans or mode != "one-take":
            stats["timecode_segments"] = len(spans)
        if spans:
            validate_timecode_spans(spans, duration, high_density, errors, warnings)

    elif mode == "story":
        stats["story"] = {"acts": len(acts), "events": len(events), "act_spans": acts,
                          "event_spans": event_spans,
                          "scope": "#序号定位剧情事件，时段内可有多段文字、多个镜头。"}
        if not story and not event_spans:
            stats["paragraphs"] = len(events)

    elif mode == "bomb":
        if TIMECODE_LINE_RE.search(text):
            errors.append("单段浓缩自动拆镜版不应包含显式时间码")
        body_lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if len(body_lines) > 2:
            warnings.append(f"单段浓缩版应为单段一气呵成，当前检测到 {len(body_lines)} 个非空行")

    elif mode == "json":
        try:
            obj = json.loads(text)
        except json.JSONDecodeError as exc:
            errors.append(f"结构化 JSON 锁控流解析失败：{exc}")
            return errors, warnings, stats
        if not isinstance(obj, dict):
            errors.append("JSON 顶层应为对象。")
            return errors, warnings, stats
        for key in ("meta", "characters", "shots", "audio", "constraints"):
            if key not in obj:
                errors.append(f"结构化 JSON 锁控流缺少顶层必需键：'{key}'")
        if strict and not has_text_leaf(obj.get("world")):
            errors.append("新交付 JSON 必须提供非空 world。")
        elif "world" not in obj:
            warnings.append("旧版 JSON 缺少 world，请核对场地和空间关系。")
        shots = obj.get("shots", [])
        stats["json_shots"] = len(shots) if isinstance(shots, list) else 0
        if not isinstance(shots, list) or not shots:
            errors.append("JSON 的 shots 需要非空数组。")
        else:
            times = []
            for i, shot in enumerate(shots, 1):
                if not isinstance(shot, dict):
                    errors.append(f"JSON 第 {i} 段需要对象。")
                    continue
                if strict and not shot.get("time"):
                    errors.append(f"新交付 JSON 第 {i} 段缺少 time。")
                for field in ("camera", "action_chain"):
                    if field not in shot:
                        (errors if strict else warnings).append(f"第 {i} 段缺少 {field}，请核对镜头与动作内容。")
                    elif not shot[field] or not str(shot[field]).strip() or (strict and not has_text_leaf(shot[field])):
                        errors.append(f"第 {i} 段 {field} 为空。")
                if "time" in shot:
                    span = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[-–—~至]\s*(\d+(?:\.\d+)?)\s*s?\s*", str(shot["time"]))
                    if span:
                        times.append((float(span[1]), float(span[2])))
                    else:
                        (errors if strict else warnings).append(f"第 {i} 段时间格式未识别，未核对完整时间线。")
            if len(times) == len(shots):
                validate_timecode_spans(times, duration, high_density, errors, warnings)
            elif len(times) < len(shots):
                warnings.append("JSON 存在未标时段，未核对完整时间线。")
        meta = obj.get("meta")
        if not isinstance(meta, dict):
            errors.append("JSON 的 meta 需要对象。")
        elif "duration_seconds" in meta and meta["duration_seconds"] != duration:
            errors.append("JSON 声明的时长与目标时长不一致。")

        if isinstance(meta, dict):
            declared = meta.get("input_mode")
            if "input_mode" in meta and declared not in ("text", "first", "pair"):
                errors.append("JSON 的 input_mode 应为 text、first 或 pair。")
            elif source and declared is not None and declared != source:
                errors.append("JSON 声明的输入模式与检查参数不同。")
            if "aspect_ratio" in meta and not parse_aspect_ratio_str(str(meta["aspect_ratio"])):
                errors.append("JSON 声明的画幅无效。")

    if (strict and mj_prompt_path and "cross_draft_shared_anchors" in stats
            and not stats["cross_draft_shared_anchors"] and not shared_pairs):
        errors.append("配套稿尚无可核对的对应原文。确认是同一内容后，用 --shared-pair 分别引用两稿原句，无需改写成相同用词。")
    if sections and not errors:
        directed_projection_review(sections, list(combat_units(text, mode)), warnings)
    if artists or avoid_names:
        # Match the same literal names in raw Chinese and JSON Unicode escapes.
        name_text = (json.dumps(obj, ensure_ascii=False) if mode == "json" else text).casefold()
        for name in artists:
            if name.casefold() not in name_text:
                errors.append(f"正文缺少要求署名的画师「{name}」。")
        for name in avoid_names:
            if name.casefold() in name_text:
                errors.append(f"正文出现要求避用的姓名「{name}」。")
    if (not preflight and not (combat or high_density) and sections and scene_type == "action"
            and has_affirmative_match(re.compile(r"激烈交锋|连续攻防|近身快攻|贴身抢攻|激烈战斗|极速打戏"),
                                      sections["intent"])):
        errors.append("动作与战斗演出出现明确交锋，完整战斗稿请带 --combat。")
    if scene_type == "action" and not errors:
        combat_review(text, mode, duration, source, combat or (high_density and not preflight), high_density, opening_hold,
                      artists, errors, warnings, stats, sections, deep_review=deep)
    if (combat or high_density or object_review_path or brief_path or fx_study) and not errors:
        commitments = {}
        brief = _local_module("brief_review")
        units = list(combat_units(text, mode))
        checked_shots = {}
        shot_sections = [] if object_review_path and brief_path else None
        if combat or high_density or object_review_path:
            stats["object_review"] = _local_module("object_review").review(
                text, mode, source, units, object_review_path, errors, warnings,
                checked_shots=checked_shots, sections=shot_sections,
                role_options=brief.role_options(brief_path) if brief_path else None,
                nine=nine_sections(text) if mode == "timed" else story)
        if brief_path:
            stats["brief_review"] = brief.review(
                text, mode, units, brief_path, checked_shots, combat or high_density, errors, warnings,
                sections=shot_sections, commitments=commitments, cut_offsets=picture_cuts,
                nine=nine_sections(text) if mode == "timed" else story)
        else:
            stats["brief_review"] = {"requires_manual_review": True, "note": "未提供起稿依据，未核对前期取舍。"}
        if not preflight:
            if not (combat or high_density) and (fx_study or {"战法", "交锋", "能力设计"} & commitments.keys()):
                errors.append("战斗终检需 --combat。非战斗主技按需使用 fx_study.py check。")
            if deep:
                if not brief_path or not object_review_path:
                    errors.append("战斗深度核对需要 --brief 和 --object-review。缺少起稿依据或逐镜记录，不能确认归属。")
                if not errors:
                    try:
                        fx = _local_module("fx_study") if fx_study else None
                        stats["combat_lint"] = _local_module("combat_lint").review(
                            commitments, checked_shots, shot_sections, brief._first,
                            errors, warnings, fx, fx_study)
                    except (OSError, ValueError, ImportError) as exc:
                        errors.append(f"战斗终检不能完成。{exc}")
    return errors, warnings, stats


def main() -> int:
    parser = argparse.ArgumentParser(
        description=f"Validate Kling 4.5 2D/2.5D Anime prompts (16000 tokens, {len(PROMPT_MODES)} playbooks, 3 output gates)."
    )
    parser.add_argument("file", type=Path, help="Path to Kling 4.5 prompt text/markdown/json file")
    parser.add_argument(
        "--mode",
        type=canonical_mode, choices=PROMPT_MODES,
        default="timed",
        help="核对已选写法。旧命令省略此项时仍按 timed 检查，创作时先由用户选写法。",
    )
    parser.add_argument("--duration", type=int, default=45, help="Target duration in seconds (3-45)")
    parser.add_argument("--first-frame", action="store_true", help="Check first-frame continuity cues")
    parser.add_argument("--input-mode", choices=["text", "first", "pair"], help="Text-only, first frame, or first and last frames")
    parser.add_argument("--last-image", type=Path, help="Optional last-frame file for header and aspect checks")
    parser.add_argument("--image", type=Path, default=None, help="Gate 3A: Path to actual uploaded first-frame image for binary dimensions & aspect ratio check")
    parser.add_argument("--mj-prompt", type=Path, default=None, help="Gate 3B: Path to paired Midjourney v9 first-frame prompt for cross-draft consistency check")
    parser.add_argument("--aspect", type=str, default=None, help="Target aspect ratio (e.g. 16:9 or 9:16); auto-detected from 生成设置 if omitted")
    parser.add_argument(
        "--scene-type",
        choices=["action", "drama"],
        default="action",
        help="Scene category: action or drama",
    )
    parser.add_argument("--no-ending-standoff", action="store_true", help="Forbid ending standoff/aftermath pose")
    parser.add_argument("--high-density", action="store_true", help="Check high-density combat timing & anti-slowdown")
    parser.add_argument("--continuous", action="store_true", help="跨写法核对视觉连续，不禁止相机运动。九段稿只用一个 CUT")
    parser.add_argument("--sound-driven", action="store_true", help="跨写法标明声音驱动，检查明确的全片无声冲突")
    parser.add_argument("--locked-frame", action="store_true", help="明确要求整片锁定构图且无切镜时使用，适用全部写法")
    parser.add_argument("--allow-bgm", action="store_true", help="Allow native BGM/musical score only when explicitly requested by user")
    parser.add_argument("--trace", action="append", metavar="TEXT", help="Locate a phrase in story events, timed shots or JSON, also timecoded one-take, causal, audio-driven (repeatable)")
    parser.add_argument("--body-at", type=float, action="append", default=[], metavar="SEC",
                        help="timed 按秒定位人体受力与落势，可重复，含段首不含段末")
    parser.add_argument("--curve-at", type=float, action="append", default=[], metavar="SEC",
                        help="timed 按秒定位结构边线弧变和参照，可重复，含段首不含段末")
    parser.add_argument("--trace-order", action="append", default=[], metavar="TEXT",
                        help="timed 在动作区依次定位原文短语，至少重复两次，可在同一段")
    parser.add_argument("--combat", action="store_true", help="核对战斗正文。传入战斗材料时自动深查")
    parser.add_argument("--deep-review", action="store_true", help="战斗深查，需 --brief 和 --object-review。--high-density 同样深查")
    parser.add_argument("--object-review", type=Path, metavar="FILE",
                        help="用内部 JSON 逐对象核对首帧外造型和每镜的独立原文")
    parser.add_argument("--brief", type=Path, metavar="FILE",
                        help="对照起稿前从输入提取的分工、首拍、画风、先后、同镜与声音条件")
    parser.add_argument("--directed", action="store_true", help="核对 timed 九段完整稿与 CUT 时间码，旧七栏另加 --legacy-layout")
    parser.add_argument("--legacy-layout", action="store_true", help="明确复核旧五栏，旧七栏同时加 --directed")
    parser.add_argument("--mj-style", choices=("auto", "A", "A-en", "custom"), default="auto",
                        help="配套 MJ 固定前缀。仅旧词或用户指定自定义画风使用 custom")
    parser.add_argument("--opening-hold", action="store_true", help="仅用户明确要求静候或延迟入战时使用")
    parser.add_argument("--artist", action="append", default=[], help="核对用户要求写入的姓名，可重复")
    parser.add_argument("--avoid-name", action="append", default=[], help="禁止正文出现指定姓名，可重复")
    parser.add_argument("--shared-pair", nargs=2, action="append", default=[], metavar=("MJ", "VIDEO"),
                        help="分别核对首帧词与视频中的对应原文，可跨语言、可重复，语义一致性由写作者确认")
    parser.add_argument("--strict", action="store_true", help="新交付的 JSON 必需字段和 MJ 跨稿锚点检查")
    parser.add_argument("--preflight", action="store_true", help="仅旧稿回放或单项诊断，不给出终检通过")
    parser.add_argument("--fx-study", type=Path, nargs=2, metavar=("HITS", "TAKES"),
                        help="可选。战斗终检按需附查库和试写记录。用 --fx-study - takes.json 仅核对试写和落点")
    args = parser.parse_args()
    if args.preflight and args.fx_study:
        parser.error("--fx-study 是战斗终检的可选项，不与 --preflight 同用。")
    if any(not name.strip() for name in args.artist):
        parser.error("--artist 需要非空姓名")
    if any(not name.strip() for name in args.avoid_name):
        parser.error("--avoid-name 需要非空姓名")
    if args.directed and args.mode != "timed":
        parser.error("--directed 仅适用于 --mode timed。")
    if args.preflight and args.deep_review:
        parser.error("--deep-review 要求完整战斗深查，不能与 --preflight 同用。")
    for artist in args.artist:
        if any(name.strip().casefold() in artist.strip().casefold() for name in args.avoid_name):
            parser.error(f"--artist 与 --avoid-name 冲突，无法同时满足「{artist.strip()}」的姓名要求。")
    if args.trace and (args.mode == "bomb" or not all(t.strip() for t in args.trace)):
        parser.error("--trace 需要非空词语和剧情事件、时间码动作段或 JSON。")
    review_requested = args.body_at or args.curve_at or args.trace_order
    if review_requested and args.mode != "timed":
        parser.error("--body-at、--curve-at 和 --trace-order 仅适用于 --mode timed。")
    for option, points in (("--body-at", args.body_at), ("--curve-at", args.curve_at)):
        if any(not 0 <= at < args.duration for at in points):
            parser.error(f"{option} 秒点须满足 0 ≤ 秒点 < {args.duration}。")
    terms = [term.strip() for term in args.trace_order]
    if terms and (len(terms) < 2 or not all(terms)):
        parser.error("--trace-order 需要至少两个非空原文短语，每个短语前都加 --trace-order。")

    try:
        raw = args.file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        parser.error(f"无法读取纯文本稿件：{exc}")
    body = extract_prompt_body(raw, args.mode)
    if args.trace and not body and args.mode == "story":
        parser.error("--trace 需要非空剧情正文。")
    declared_aspect = detect_declared_aspect(raw, body, args.mode)
    target_aspect = args.aspect or declared_aspect or (None if args.image else "16:9")

    errors, warnings, stats = validate(
        body,
        mode=args.mode,
        duration=args.duration,
        no_ending_standoff=args.no_ending_standoff,
        high_density=args.high_density,
        locked_frame=args.locked_frame,
        continuous=args.continuous,
        sound_driven=args.sound_driven,
        deep_review=args.deep_review,
        first_frame=args.first_frame,
        scene_type=args.scene_type,
        image_path=args.image,
        mj_prompt_path=args.mj_prompt,
        target_aspect=target_aspect,
        allow_bgm=args.allow_bgm,
        input_mode=args.input_mode,
        last_image_path=args.last_image,
        combat=args.combat,
        opening_hold=args.opening_hold,
        artists=tuple(name.strip() for name in args.artist),
        strict=args.strict,
        shared_pairs=tuple(map(tuple, args.shared_pair)),
        directed=args.directed,
        legacy_layout=args.legacy_layout,
        mj_style=args.mj_style,
        avoid_names=tuple(name.strip() for name in args.avoid_name),
        object_review_path=args.object_review,
        brief_path=args.brief,
        preflight=args.preflight,
        fx_study=args.fx_study,
    )
    if args.aspect and declared_aspect and parse_aspect_ratio_str(args.aspect) != parse_aspect_ratio_str(declared_aspect):
        errors.append("目标画幅与稿件设置不一致。")

    if args.trace and not errors:
        if args.mode not in ("json", "story") and not stats.get("timecode_segments"):
            parser.error("--trace 找不到标准时间码行。无时间码的正文请去掉该参数，按动作顺序人工检查。")
        stats["shot_trace"] = trace_shots(body, args.mode, [t.strip() for t in args.trace])
    if review_requested and not errors:
        stats["action_review"] = action_review(body, args.body_at, args.curve_at, terms, warnings)

    status = ("仅诊断" if args.preflight else "未通过" if errors else
              "有提醒待复核" if warnings else "文字核对通过")
    result = {
        "lint": {"status": status, "passed": not (args.preflight or errors or warnings),
                 "combat": bool(args.combat or args.high_density or args.deep_review),
                 "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                 "requires_manual_review": True},
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "stats": stats,
    }
    # Keep existing complete reports unchanged. Never present a text-only run
    # as verification of the actors, weapons or abilities in the scene.
    if (args.combat and not (args.deep_review or args.high_density or args.preflight
                             or args.brief or args.object_review or args.fx_study)):
        result["lint"].update(scope="combat-text", note="仅查战斗正文，未核对逐镜归属与主技。")
    if args.continuous or args.sound_driven:
        stats["composition"] = dict(continuous=bool(args.continuous or args.locked_frame or args.mode == "one-take"),
                                    sound_driven=bool(args.sound_driven or args.mode == "audio-driven"),
                                    note="按明确的切镜和静默约定核对。实际机位可达性与声音如何推动动作请复读。")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))  # sibling imports under -I
    sys.exit(main())
