#!/usr/bin/env python3
"""
抖音爆款 AI 视频号 3 步拆解与 Skill 化复刻 CLI（douyin-viral-video-breakdown）
基于卡尔（@toolkaer）video-breakdown 四步门禁方法论与 5 大实案库。
纯 Python 3 标准库 · 零第三方依赖 · 全命令支持 --json。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = SKILL_ROOT / "references"

STAGE_MAP = {
    "01": {
        "file": "01-video-breakdown-prompt.md",
        "name": "01 原片拆解与 5 视频横向对比",
        "gate_before": "选定稳定更新且多条万赞的对标号，准备 01–05 号视频（或 Gemini 拆解报告 / 关键帧+带时间字幕）。",
        "gate_after": "输出 01.md..05.md 与 对照表.md 后立即暂停，等用户选定改编点子再进 Step 02。",
    },
    "02": {
        "file": "02-script-and-storyboard-prompt.md",
        "name": "02 原创新剧本、人物小传与标准分镜表",
        "gate_before": "已从 Step 01 选定改编方向；科普题材已完成事实核验。",
        "gate_after": "完成口播朗读时长自检（留 15%-20% 动作停顿缓冲）后暂停，等用户确认剧本再进 Step 03。",
    },
    "03": {
        "file": "03-reference-assets-prompt.md",
        "name": "03 角色三视图、场景空镜与道具参考图",
        "gate_before": "剧本、人物小传与场景道具清单已确认。",
        "gate_after": "输出分块生图提示词与纯英文文件名（char_1.jpg/scene.jpg/prop.jpg），等用户生图选定传回再进 Step 04。",
    },
    "04": {
        "file": "04-segmented-video-and-bible-prompt.md",
        "name": "04 声线锁定、分段视频提示词与制作总案",
        "gate_before": "用户已传回定版参考图并确认英文名与角色/场景/道具一一对应。",
        "gate_after": "交付带图制作总案与剪映去重帧指引；实际调用平台生视频与发布须获单独授权。",
    },
}

CASES: list[dict[str, Any]] = [
  {
    "track": "tanding",
    "title": "3步教会你如何做出抖音爆火的 AI 探店视频",
    "url": "https://x.com/toolkaer/status/2131332541932085282",
    "stats": "12.8 万浏览 · 382 赞 · 707 收藏",
    "pain_and_hook": "中小门店请真人达人贵、老板没空拍；AI 探店几乎零成本，可换不同人设（如红发甜酷风 / 浅蓝开衫清纯风）日更批量出片。",
    "workflow": [
      "Step 1 拍齐 4 类实拍素材：AI 出镜人物四格设定图（FRONT/SIDE/BACK/面部特写）+ 清晰门头照 + 店内环境照 + 4–6 道招牌菜清晰实拍（文件用真实菜名命名）。",
      "Step 2 照片修图必须回看原图：核对门头文字未被改乱、菜品未被偷换、场景仍是同一家店，跑偏则退回原图仅做亮度裁切。",
      "Step 3 补齐城市/真实店名/主要客群/菜名照片对照，让 AI 写 30 秒分镜（0–10 秒门头进店环境，10–30 秒菜品近景/夹菜/试吃），丢给即梦或 Muse 出片。"
    ],
    "pitfalls": [
      "画面乱跳：镜头切换太多所致，减少切镜、优先一镜到底。",
      "拼接人物变脸/麻花辫换边：每段重算外貌所致；必须逐字复用人物描述或全段锚定同一张定版图，拼接处抽帧用硬切替代交叉淡化。"
    ],
    "monetization": [
      "专找美团/团购低分或急需引流的本地小店，按真人达人报价 1/3 收费批量代做 30 秒探店视频。",
      "自建本地探店矩阵号，结合团购达人 CPS 分佣变现。"
    ]
  },
  {
    "track": "kids-science",
    "title": "79 万粉 AI 儿童知识科普号拆解（171 作品，每 5 条出 1 条万赞）",
    "url": "https://x.com/toolkaer/status/2132799483440226404",
    "stats": "8.45 万浏览 · 697 赞 · 1,091 收藏",
    "pain_and_hook": "精准切中家长教育焦虑与孩子好奇心，正能量动画平台友好，宝妈/老人/老师群体高频收藏转发。",
    "workflow": [
      "Step 1 生成 150–200 字儿童科普口播文案：开头抛问句（“小朋友，<问题>？”）→ 生活比喻分步讲因果（如变色龙“纳米晶体小镜子”）→ 拓展趣味知识（变色不是躲天敌而是发消息）→ 互动结尾。",
      "Step 2 锁定统一 3D 动画小主角（如双丸子头黄色探险背心小女孩“小悦”）生成独立角色设定图 + 8 帧 16:9 连续分镜图。",
      "Step 3 逐帧进 Muse / 即梦分段生视频，FFmpeg 或剪映无缝拼接并配童趣旁白。"
    ],
    "pitfalls": [
      "镜头推太近毁构图：提示词写死「镜头几乎固定，只许轻微推近，保持原分镜构图」，忌只写「慢慢推近」。",
      "画面内嵌文字乱码消失：关键文字一律留剪映后期加字幕标注，不靠视频模型生字。",
      "台词念错：每段只放 1–2 句，哪段错只重抽哪一段；每段拿分镜图作首帧并逐字复用人物描述防漂移。"
    ],
    "monetization": [
      "橱窗带货精准面向家长：早教绘本、益智玩具、科普课程。",
      "跑通后做陪跑教学（980 / 1,980 元客单）。",
      "流量分成 + 玩具/童书品牌商单植入（单条 500–1,000 元）。",
      "线下切入幼儿园、绘本馆、图书馆与母婴店定制专属启蒙视频。"
    ]
  },
  {
    "track": "rebirth-commerce",
    "title": "34 个作品涨粉 4 万！AI 重生古代卖货（卖泡面/钢材/不粘锅）",
    "url": "https://x.com/toolkaer/status/2134137189747278190",
    "stats": "5.02 万浏览 · 291 赞 · 507 收藏",
    "pain_and_hook": "把现代单品带回古代制造强古今反差（如宫廷轻喜剧），按「痛点起兴 → 产品破局 → 喜剧反转 → 转化收尾」把卖点藏进笑点，换任何产品都能无限衍生剧情。",
    "workflow": [
      "Step 1 准备黑底真实产品图 + 设定角色反差（如傲娇贵妃 + 机灵宫女），批量生成多版 25 秒反转脚本选最优。",
      "Step 2 Gemini 依次出 3 套实拍图：角色 85mm 影棚三视图（中性灰底）+ 35mm 古装无人置景空镜（暖黄烛光）+ 4K 产品多角度实物图。",
      "Step 3 拆 6 镜合并为 3 段（每段 8–9 秒）进 Muse/即梦生成，后期剪映或 FFmpeg 合成配音。"
    ],
    "pitfalls": [
      "AI 塑料味：把镜头光影写具体（35mm 电影镜头、胶片微颗粒、暖黄烛光）+ 禁令「禁止动漫、3D、过度磨皮」。",
      "喜剧表情僵硬：禁止抽象情绪词（“很开心/很惊讶”），全部改写为物理微动作（撇嘴扶额、突然愣住、猛拍桌子）。"
    ],
    "monetization": [
      "为自有电商/实体产品剧情引流（挑最易视觉化的单点卖点编剧）。",
      "沉淀全流程做教程/资料包或带学员。",
      "对接线下摊主与实体店老板，发视频号吸引本地商家定制创意广告。"
    ]
  },
  {
    "track": "english",
    "title": "76 万粉 AI 英语启蒙号拆解（7 个月零基础单点单词动画）",
    "url": "https://x.com/toolkaer/status/2135586958533415061",
    "stats": "1.11 万浏览 · 99 赞 · 174 收藏",
    "pain_and_hook": "单条单词仅需 5 秒、词与词之间无需连续剧情，是零基础新手门槛最低的长青赛道；检验标准是“静音观看也能靠动作猜出单词含义”。",
    "workflow": [
      "Step 1 生成固定韵律单词脚本：6 个小学以下高频具象词 + 1 句总结句（`They are ...`），严格按「2、3、2、3、3、4」遍重复节奏编排。",
      "Step 2 生成 3D 皮克斯毛绒质感单角色（抽象主题如颜色/数字则拟物为毛绒小怪兽或带眼手脚玩偶），首图定型后全篇作参考图仅改动作。",
      "Step 3 固定机位生 5 秒单字动画（动作强绑定词义如 jump 跳起），放慢语速并在词间留 0.5 秒跟读气口。"
    ],
    "pitfalls": [
      "别用机器默认生硬配音：选温柔童趣吐字清晰女声/童声，词间留半秒给孩子张嘴跟读。",
      "避免选画面无法直演的抽象词：先挑动作和外形极易区分的具象蔬菜/水果/动物/动作词。"
    ],
    "monetization": [
      "橱窗挂英语绘本、单词卡、点读笔与早教机。",
      "做成零基础陪跑营（980 / 1,980 元）。",
      "承接少儿英语 App / 绘本品牌商单。",
      "线下向幼儿园、英语绘本馆与早教中心按条/包月交付教学及引流动画。"
    ]
  },
  {
    "track": "dialect-dogs",
    "title": "86 万粉！三只狗说河南话演喜剧（74 作品条条数万赞）",
    "url": "https://x.com/toolkaer/status/2138896755534041480",
    "stats": "8,192 浏览 · 89 赞 · 113 收藏",
    "pain_and_hook": "真实动物实拍反差萌 + 地道方言群口相声（大黄/四眼/二哈性格互补），搞笑又治愈，天然具备极强完播与转发属性。",
    "workflow": [
      "Step 1 为每只狗生成纯净浅灰底实拍三视图（FRONT/SIDE/BACK），并绑定唯一防漂移配饰（红编织绳挂小铜铃 / 打结粗麻绳 / 红黑项圈小铜牌）。",
      "Step 2 写 60 秒无旁白实拍动物喜剧剧本（开场冲突 → 危机报信 → 爆笑应对 → 温暖首尾呼应）。",
      "Step 3 拆为 7 段（每段 8–9 秒）或 2 个 30 秒大分镜，每段用「上一段尾帧当首帧」连拍，进剪映声画分离后期配地道河南/东北/四川话。"
    ],
    "pitfalls": [
      "方言与嘴型翻车：绝不让 AI 直接说方言或强行对口型！让 AI 只出纯动作+环境音，导进剪映配地道方言加分色字幕，省钱又自然。",
      "狗一转身就换品种：不能只传正面照，必须先出三视图 + 唯一颈部小配饰锁死身份。",
      "画成 3D 动画不像真拍：剧本别写人类动作（叉腰、挥手），全改写成真实狗动作（竖耳朵、伸爪拍一下、钻纸箱）。"
    ],
    "monetization": [
      "宠物主粮/零食/牵引绳剧情植入与橱窗带货。",
      "方言 IP 矩阵起号接品牌商单或卖全套角色/分镜模板资料包。"
    ]
  }
]


def _emit(data: Any, as_json: bool, fmt) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(fmt(data))


def cmd_env_check(args: argparse.Namespace) -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    video_info: dict[str, Any] | None = None
    cmds: list[str] = []

    if args.video:
        vp = Path(args.video).expanduser().resolve()
        if not vp.exists():
            raise SystemExit(f"Video not found: {vp}")
        video_info = {"path": str(vp), "size_mb": round(vp.stat().st_size / (1024 * 1024), 2)}
        if ffprobe_bin:
            proc = subprocess.run(
                [ffprobe_bin, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(vp)],
                capture_output=True, text=True, check=False,
            )
            if proc.returncode == 0:
                meta = json.loads(proc.stdout)
                streams = meta.get("streams") or []
                v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
                a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
                video_info["duration_sec"] = round(float((meta.get("format") or {}).get("duration") or 0), 2)
                video_info["has_video"] = bool(v_stream)
                video_info["has_audio"] = bool(a_stream)
                if v_stream:
                    video_info["resolution"] = f"{v_stream.get('width')}x{v_stream.get('height')}"
        stem = vp.stem
        cmds = [
            f"mkdir -p keyframes_{stem} && ffmpeg -y -i \"{vp}\" -vf fps=1 keyframes_{stem}/frame_%03d.jpg",
            f"ffmpeg -y -i \"{vp}\" -vn -acodec pcm_s16le -ar 16000 -ac 1 audio_{stem}.wav",
        ]

    payload = {
        "ffmpeg_installed": bool(ffmpeg_bin),
        "ffprobe_installed": bool(ffprobe_bin),
        "ffmpeg_path": ffmpeg_bin,
        "ffprobe_path": ffprobe_bin,
        "video_probe": video_info,
        "recommended_extract_commands": cmds,
        "fallback_policy": "若当前模型无法直读本地音视频：缺画面则用 ffmpeg 按 1fps 抽关键帧，缺声音则提音频转带时间戳字幕，或直接投喂 Gemini 产出的 01..05.md 拆解报告。",
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            "=== 本地音视频拆解环境体检（Step 01 Pre-Flight）===",
            f"- ffmpeg : {'可用 (' + str(d['ffmpeg_path']) + ')' if d['ffmpeg_installed'] else '未安装'}",
            f"- ffprobe: {'可用 (' + str(d['ffprobe_path']) + ')' if d['ffprobe_installed'] else '未安装'}",
            f"- 降级策略：{d['fallback_policy']}",
        ]
        if d["video_probe"]:
            vp = d["video_probe"]
            lines.append(f"\n【目标视频探测】{vp['path']} ({vp['size_mb']} MB)")
            if "duration_sec" in vp:
                lines.append(f"  时长：{vp['duration_sec']}s | 分辨率：{vp.get('resolution', '未知')} | 含音轨：{vp.get('has_audio')}")
            lines.append("【建议抽帧与提音轨命令】")
            for c in d["recommended_extract_commands"]:
                lines.append(f"  {c}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_init_workspace(args: argparse.Namespace) -> None:
    out = Path(args.out).expanduser().resolve()
    assets_dir = out / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    count = max(1, min(10, args.count))
    created: list[str] = []

    for i in range(1, count + 1):
        md_path = out / f"{i:02d}.md"
        md_path.write_text(
            f"# 对标视频 {i:02d} 全维度拆解（账号：{args.account}）\n\n"
            "> 规则：原片动作与对白标时间点；无法确认写「未确认」；观察事实与改编建议分开，不编造走红原因。\n\n"
            "## 一、核心爆款逻辑与叙事骨架\n- Logline：\n- 前 3 秒钩子（00:00–00:03）：\n- 中段推进结构：\n- 结尾视觉证据/互动钩子：\n\n"
            "## 二、角色设定、视觉锚点与创作禁区\n- 核心角色与防漂移配饰：\n- 场景与核心道具：\n- AI 实拍红线：\n\n"
            "## 三、逐镜分镜与节奏拆解表\n| 镜号 / 时间段 | 环节定位 | 景别 / 构图 / 运镜 | 画面内容 | 台词与关键音效 |\n|---|---|---|---|---|\n| 01 (00:00-00:03) | | | | |\n\n"
            "## 四、视听质感与 AI 制作工艺\n- 影调与镜头质感：\n- 声音模式（原生对白 / 声画分离）：\n- AI 与后期分工：\n\n"
            "## 五、AI 复刻改编点子与分段方案\n- 改编点子 1：\n- 改编点子 2：\n- 英文参考图清单：`char_1.jpg` / `scene.jpg` / `prop.jpg`\n",
            encoding="utf-8",
        )
        created.append(str(md_path))

    compare_path = out / "对照表.md"
    compare_path.write_text(
        f"# {args.account} · {count} 条对标视频横向对照表\n\n"
        "> 规则：标注出现次数、例外及回看时间点；仅在单集出现的特征记作「单集案例」，多条复用规律沉淀为长期 Skill。\n\n"
        "| 维度 | 高频共性规律 | 出现次数 | 例外集数与回看时间点 | 纳入 Skill 决策 |\n"
        "|---|---|---|---|---|\n"
        "| 开头（第 1 帧与第 1 句） | | /" + str(count) + " | | |\n"
        "| 演示与切镜节奏 | | /" + str(count) + " | | |\n"
        "| 揭晓/反转时间点 | | /" + str(count) + " | | |\n"
        "| 声音设计（原声/配音/BGM） | | /" + str(count) + " | | |\n"
        "| 收尾与互动钩子 | | /" + str(count) + " | | |\n\n"
        "## 待确认：改编点子候选（Gate 1 放行前请选定）\n1. 候选方向 A：\n2. 候选方向 B：\n",
        encoding="utf-8",
    )
    created.append(str(compare_path))

    readme_assets = assets_dir / "README_NAMING.txt"
    readme_assets.write_text(
        "英文参考图命名规范（防止即梦/Muse/可灵中文路径报错）：\n"
        "- char_1.jpg / char_2.jpg : 主角1/主角2 16:9 影棚实拍三视图（FRONT / SIDE / BACK）\n"
        "- scene.jpg               : 主场景无人空镜或三视图\n"
        "- prop.jpg                : 核心道具或产品实物图\n",
        encoding="utf-8",
    )
    created.append(str(readme_assets))

    payload = {"workspace": str(out), "account": args.account, "video_slots": count, "created_files": created}

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"已初始化标准拆解工作目录：{d['workspace']}（账号：{d['account']} · {d['video_slots']} 条对标模板）"]
        for f in d["created_files"]:
            lines.append(f"  - {f}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_stage(args: argparse.Namespace) -> None:
    meta = STAGE_MAP[args.step]
    ref_path = REFS_DIR / meta["file"]
    content = ref_path.read_text(encoding="utf-8")
    payload = {
        "step": args.step,
        "name": meta["name"],
        "reference_file": str(ref_path),
        "gate_before": meta["gate_before"],
        "gate_after": meta["gate_after"],
        "content": content,
    }

    def fmt(d: dict[str, Any]) -> str:
        if args.raw:
            return d["content"]
        return (
            f"=== 渐进式单步提示词加载：Step {d['step']} · {d['name']} ===\n"
            f"进入条件：{d['gate_before']}\n"
            f"放行门禁：{d['gate_after']}\n"
            + "-" * 60 + "\n" + d["content"]
        )

    _emit(payload, args.json, fmt)


def cmd_timing_check(args: argparse.Namespace) -> None:
    text = args.script.strip()
    # Count Chinese chars + English words
    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    en_words = len(re.findall(r"[A-Za-z0-9]+", text))
    # Approximate speech units: zh at cps chars/sec, English at ~2.5 words/sec
    est_speech_sec = round((zh_chars / args.cps) + (en_words / 2.5), 2)
    recommended_max_speech = round(args.target_sec * 0.82, 2)  # Leave ~18% buffer for visual action/pauses
    over_by = round(est_speech_sec - recommended_max_speech, 2)
    status = "OK" if est_speech_sec <= recommended_max_speech else "OVER_BUDGET"
    advice = (
        f"口播时长约 {est_speech_sec}s，已为画面动作与停顿预留约 {round(args.target_sec - est_speech_sec, 1)}s 呼吸空间，可直接进入 Step 03。"
        if status == "OK"
        else f"口播预计 {est_speech_sec}s，超出 {args.target_sec}s 成片的安全口播上限（{recommended_max_speech}s）约 {over_by}s！按卡尔经验：先精简开头寒暄或删去约 {math.ceil(over_by * args.cps)} 个汉字，给动作与停顿留出时间。"
    )
    payload = {
        "target_seconds": args.target_sec,
        "speaking_cps": args.cps,
        "chinese_chars": zh_chars,
        "english_words": en_words,
        "estimated_speech_seconds": est_speech_sec,
        "recommended_max_speech_seconds": recommended_max_speech,
        "status": status,
        "advice": advice,
    }

    def fmt(d: dict[str, Any]) -> str:
        return (
            f"=== Step 02 口播朗读时长自检（状态：{d['status']}）===\n"
            f"- 目标成片：{d['target_seconds']}s | 建议口播上限（留 18% 动作停顿）：{d['recommended_max_speech_seconds']}s\n"
            f"- 文本统计：{d['chinese_chars']} 汉字 + {d['english_words']} 英文词（按 {d['speaking_cps']} 字/秒估算）\n"
            f"- 预计朗读时长：{d['estimated_speech_seconds']}s\n"
            f"- 导演建议：{d['advice']}"
        )

    _emit(payload, args.json, fmt)


def cmd_segment_plan(args: argparse.Namespace) -> None:
    seg_len = 30 if args.mode == "long" else max(5, min(12, args.seg_sec))
    num_segs = max(1, math.ceil(args.duration / seg_len))
    segments = []
    cur = 0
    for idx in range(1, num_segs + 1):
        end = min(args.duration, cur + seg_len)
        actual_len = end - cur
        first_frame = "初始定版参考图（char_1.jpg + scene.jpg + prop.jpg）" if idx == 1 else f"上一段（Seg {idx - 1:02d}）尾帧高清截图（若跨场景硬切则换新场景分镜图）"
        segments.append({
            "segment": idx,
            "time_range": f"{cur:02d}s–{end:02d}s",
            "duration_sec": actual_len,
            "first_frame_rule": first_frame,
            "jianying_edit_note": "首段正常落轨" if idx == 1 else "导入剪映后裁掉衔接处 2–5 帧重复静止帧，动作中硬切优于交叉淡化",
        })
        cur = end

    sound_note = (
        "A. 原生对白+环境音同步（无 BGM，注意每段仅念 1–2 句，锁定声线防跨段变声）"
        if args.sound == "native"
        else "B. 声画分离（AI 仅出纯动作与环境音，严禁强对口型说方言；后期进剪映配地道方言/童趣旁白+分色字幕）"
    )
    payload = {
        "total_duration_sec": args.duration,
        "mode": args.mode,
        "segment_target_sec": seg_len,
        "segment_count": len(segments),
        "sound_mode": sound_note,
        "segments": segments,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== Step 04 分段跑片与尾帧衔接计划（总长 {d['total_duration_sec']}s · 共 {d['segment_count']} 段）===",
            f"声音策略：{d['sound_mode']}\n",
        ]
        for seg in d["segments"]:
            lines.append(f"[Seg {seg['segment']:02d}] {seg['time_range']} ({seg['duration_sec']}s)")
            lines.append(f"  首帧策略：{seg['first_frame_rule']}")
            lines.append(f"  剪映衔接：{seg['jianying_edit_note']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_cases(args: argparse.Namespace) -> None:
    selected = CASES if args.track == "all" else [c for c in CASES if c["track"] == args.track]
    payload = {"count": len(selected), "cases": selected}

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 卡尔 5 大抖音爆款 AI 视频号实案库（命中 {d['count']} 篇）===\n"]
        for c in d["cases"]:
            lines.append(f"[{c['track']}] {c['title']} ({c['stats']})")
            lines.append(f"  链接：{c['url']}")
            lines.append(f"  逻辑：{c['pain_and_hook']}")
            lines.append("  核心避坑：")
            for p in c["pitfalls"]:
                lines.append(f"    - {p}")
            lines.append("  变现路线：")
            for m in c["monetization"]:
                lines.append(f"    - {m}")
            lines.append("")
        return "\n".join(lines).rstrip()

    _emit(payload, args.json, fmt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="video_breakdown_cli.py",
        description="抖音爆款 AI 视频号 3 步拆解与 Skill 化复刻 CLI（纯 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p1 = sub.add_parser("env-check", help="检查本地 ffmpeg/ffprobe 环境并探测视频音画轨")
    p1.add_argument("--video", default="", help="可选：本地参考视频路径")
    p1.add_argument("--json", action="store_true")
    p1.set_defaults(func=cmd_env_check)

    p2 = sub.add_parser("init-workspace", help="初始化标准 01..05.md + 对照表.md + 英文资产命名目录")
    p2.add_argument("--out", required=True, help="目标工作目录路径")
    p2.add_argument("--account", default="对标抖音爆款号", help="对标账号名称")
    p2.add_argument("--count", type=int, default=5, help="对标视频数量（默认 5）")
    p2.add_argument("--json", action="store_true")
    p2.set_defaults(func=cmd_init_workspace)

    p3 = sub.add_parser("stage", help="按步渐进式读取 01/02/03/04 原版提示词与门禁说明")
    p3.add_argument("--step", required=True, choices=["01", "02", "03", "04"])
    p3.add_argument("--raw", action="store_true", help="仅输出 Markdown 原文")
    p3.add_argument("--json", action="store_true")
    p3.set_defaults(func=cmd_stage)

    p4 = sub.add_parser("timing-check", help="Step 02 口播朗读时长自检（预留 18%% 动作停顿缓冲）")
    p4.add_argument("--script", required=True, help="待测口播或对白文本")
    p4.add_argument("--target-sec", type=int, default=25, help="目标成片秒数")
    p4.add_argument("--cps", type=float, default=4.5, help="中文语速（字/秒，默认 4.5）")
    p4.add_argument("--json", action="store_true")
    p4.set_defaults(func=cmd_timing_check)

    p5 = sub.add_parser("segment-plan", help="Step 04 分段跑片排期与尾帧接首帧规划")
    p5.add_argument("--duration", type=int, default=60, help="目标成片总时长（秒）")
    p5.add_argument("--mode", choices=["short", "long"], default="short", help="short=6-9秒短段 / long=30秒大分镜")
    p5.add_argument("--seg-sec", type=int, default=8, help="short 模式单段秒数（默认 8）")
    p5.add_argument("--sound", choices=["native", "separated"], default="separated", help="声音模式")
    p5.add_argument("--json", action="store_true")
    p5.set_defaults(func=cmd_segment_plan)

    p6 = sub.add_parser("cases", help="检索卡尔 5 大爆款抖音号实案（含避坑与变现路线）")
    p6.add_argument("--track", choices=["all", "tanding", "kids-science", "rebirth-commerce", "english", "dialect-dogs"], default="all")
    p6.add_argument("--json", action="store_true")
    p6.set_defaults(func=cmd_cases)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
