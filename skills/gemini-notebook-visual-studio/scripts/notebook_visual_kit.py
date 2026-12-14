#!/usr/bin/env python3
"""Gemini Notebook 全模态视觉化辅助工具（Python 3 标准库）。

用途：
  list      列出全部 8 套核心提示词模板 + 2 套辅助模板（角色卡 / 单页 Revise）
  render    按用户主题、重点模块与章节数渲染可直接粘贴进 Gemini Notebook Studio 的完整提示词
  prepare   清洗长文 / X 原文复制文本为标准 Markdown（检查 50 万词与 200MB 上限，自动提取章节并生成 Step 0 大纲提炼指令）
"""
import argparse
import pathlib
import re
import sys

TEMPLATES = {
    "infographic-magazine": {
        "title": "模板 1｜杂志级高密度结构图解",
        "tool": "Studio -> 信息图（语言：中文简体，画风：自动选择）",
        "best_for": "几千字长文、英文深文、工作汇报压缩为一图秒懂",
        "template": (
            "请将选中来源提炼为一张高信息密度的编辑部级结构信息图，语言为简体中文。\n"
            "【视觉风格】现代极简瑞士网格排版，哑光暖白背景（#F6F5F0），主色深炭黑（#1A1D21），强调色使用克制的国际橙（#FF4D2D）与冷灰分割线。\n"
            "【版式结构】顶部为大字号加粗核心结论标题 + 一句话副标题；主体采用清晰的 3–4 个模块化卡片分区（痛点对比 / 核心机制 / 关键数据 / 执行清单），每个模块配极简扁平线条图标与高亮胶囊数字标签。\n"
            "【文字要求】所有中文标题与说明必须锐利清晰、短句化，单条要点不超过 18 字，严禁大段密密麻麻的文字堆砌，确保手机端竖屏滑屏也能一眼读完。"
        ),
        "focus_hint": "重点梳理：{focus}",
    },
    "flowchart-blueprint": {
        "title": "模板 2｜防踩坑实操流程图 / 架构图",
        "tool": "Studio -> 信息图（先勾梳理后的步骤笔记，语言：中文简体）",
        "best_for": "方法论协议、工具实操步骤、避坑对比清单",
        "template": (
            "请将选中来源的操作逻辑绘制为一张横向/纵向逻辑清晰的「分步流程图」，简体中文输出。\n"
            "【视觉风格】高级科技感白板/蓝图风，纯白微网格底纹，模块卡片带轻微阴影与清晰圆角边框；正常流向用深蓝实线箭头，关键分支与避坑警告节点用红色虚线框 + 感叹号图标单独标出。\n"
            "【结构要求】严格按照「输入准备 → 核心处理（拆分 3–5 个编号步骤）→ 分支判断（常见报错与解法）→ 最终产出」的顺序连接节点；每个步骤框内只保留「动词开头的步骤名 + 1 句核心参数/操作要点」，不遗漏原文中的关键避坑步骤。"
        ),
        "focus_hint": "主线重点与必标避坑雷区：{focus}",
    },
    "comic-rpg": {
        "title": "模板 3｜RPG 闯关 / 电影感奇幻冒险漫画",
        "tool": "Studio -> 漫画（中文简体 · 横向 · 时长选中/长 · 基础画风选「奇幻」）",
        "best_for": "个人成长、升级系统、宏大方法论、游戏化叙事",
        "template": (
            "请将选中来源按原文核心章节改编为【{pages} 页】电影感奇幻 RPG 风格知识漫画（每页对应 1 个章节），简体中文对白。\n"
            "【画面与光影】深靛蓝与暗金为主色调，赛璐璐厚涂质感搭配电影级体积光。将抽象概念视觉化为游戏世界：把「反愿景（彻底放弃后会落入的生活）」画成迷雾暗黑深渊；把 1 年目标画成发光的主线任务地图；把 1 个月项目画成带悬浮血条、掉落经验值与战利品的巨型 Boss 战；把每日行动杠杆画成日常任务清单。\n"
            "【分镜与镜头】每页 3–4 格，交替使用大远景建立世界观、俯视全景展示规则、大特写刻画人物顿悟瞬间，关键动作可轻微破格增强张力。\n"
            "【排版与文字】对话气泡简短有力（每气泡不超过 18 字），每页底部叠加半透明深色「游戏 HUD 提示条」，用 1 句金句总结该章核心，中文字迹锐利清晰。"
        ),
    },
    "comic-contrast": {
        "title": "模板 4｜高对比冷暖撞色 / 视觉反差漫画",
        "tool": "Studio -> 漫画（中文简体 · 横向 · 时长选中/长 · 基础画风选「默认」）",
        "best_for": "反常识观点、错误 vs 正确对比、实操避坑",
        "template": (
            "请将选中来源按原文核心步骤改编为【{pages} 页】高对比度视觉反差漫画，简体中文对白。\n"
            "【视觉与色彩】采用强冷暖撞色叙事——代表“传统误区 / 自动驾驶 / 踩坑现场”的画面统一用压抑冷灰与低饱和蓝调；代表“破局思维 / 正确实操 / 高阶结果”的画面切入国际橙（#FF4D2D）与干净暖白光晕。\n"
            "【构图与细节】高频使用左右镜像分屏、过肩视角和上帝俯视视角，直接对照“踩雷动作”与“正确改法”；在关键步骤旁嵌入荧光笔划重点、极简红色警告标签与指向箭头，严格保留原文顺序与关键避坑项。\n"
            "【排版要求】留白克制，气泡字号清晰，每页右上角保留极简编号徽章（01、02…），整体质感贴近欧美独立图像小说。"
        ),
    },
    "comic-watercolor": {
        "title": "模板 5｜无边框水彩专栏 / 杂志竖屏长卷漫画",
        "tool": "Studio -> 漫画（中文简体 · 纵向 · 时长选中/长 · 基础画风选「水彩」）",
        "best_for": "手机端竖屏滑读、读书笔记、深度思考与趋势解读",
        "template": (
            "请面向手机端竖屏阅读，将选中来源按核心脉络改编为【{pages} 页】手绘杂志专栏风科普漫画，简体中文对白。\n"
            "【画面与材质】手工棉浆水彩纸底纹，温润水彩晕染配细腻钢笔淡彩勾线；高级莫兰迪配色（雾蓝灰、焦糖赭石、奶油米白、克制砖红），通透有呼吸感。\n"
            "【版式与动线】打破死板四宫格，采用错落无边框构图，用飘动的纸页、光线轨迹或延伸道路作为视觉引导线，自然牵引读者往下滑读。每页打透 1 个核心隐喻。\n"
            "【留存设计】字号放大方便手机扫读，关键概念配手写体小注解；最后一页专门设计成一张**「独立可保存的视觉海报总结卡」**（大标题 + 核心行动清单 + 极简插画），方便读者存图转发。"
        ),
    },
    "video-vox": {
        "title": "模板 6（方案 A）｜Vox 编辑部剪纸拼贴动态视频",
        "tool": "Studio -> 视频概览（格式：说明视频，必开「检查制作者备注」，双框分填）",
        "best_for": "观点拆解、心理科普、深度长文解释性纪录片",
        "visual_style": (
            "解释性新闻纪录片（Vox 风格）美学，实体手工剪纸拼贴（Tactile Paper-cutout）与微阴影立体分层，复古杂志纸张纹理。"
            "哑光米白背景（#F4F4F0），高对比度三色体系：国际橘红（#FF3B30）、深海藏青（#1A202C）、芥末黄（#FFCC00）模拟荧光笔高亮。"
            "元素包含撕纸图文卡、虚线轨迹地图、分屏对比图表、手绘圈注与粗体无衬线中文字幕。"
        ),
        "content_focus": (
            "用冷静锐利的新闻解说口吻围绕「{topic}」展开，开篇直接抛核心矛盾问题，随后紧扣核心主线拆透：{focus}，略过空泛铺垫。"
        ),
    },
    "video-tech-dark": {
        "title": "模板 7（方案 B）｜科技极简暗黑 / 发布会级动态视频",
        "tool": "Studio -> 视频概览（格式：说明视频，必开「检查制作者备注」，双框分填）",
        "best_for": "AI 工具、技术架构、硬核投研、产品系统拆解",
        "visual_style": (
            "极简科技发布会暗黑模式美学。深空石墨黑底色（#0B0D12）配极细低透明度科技网格线；磨砂玻璃拟态卡片（Glassmorphism）带 1px 微发光描边；"
            "电光蓝（#3B82F6）与薄荷青（#10B981）描绘数据流向，风险节点用激光红高亮。"
            "运用 3D 等距视角（Isometric）模块拆解、节点发光连线与大号无衬线白字居中呈现，留白干净克制。"
        ),
        "content_focus": (
            "像顶级产品经理对「{topic}」做硬核系统拆解，节奏干脆利落、句句有信息量。"
            "把原文当成一套可执行的系统升级方案来拆，重点讲清：{focus}。"
        ),
    },
    "video-kurzgesagt": {
        "title": "模板 8（方案 C）｜高饱和几何隐喻科普视频（Kurzgesagt 感）",
        "tool": "Studio -> 视频概览（格式：说明视频，必开「检查制作者备注」，双框分填）",
        "best_for": "X/社媒静音自动播放抓人、零背景观众隐喻科普",
        "visual_style": (
            "高饱和扁平几何矢量插画融合柔顺霓虹光晕，构图极度纯净。午夜深紫（#1E1B4B）打底，"
            "搭配霓虹珊瑚粉（#FB7185）、星辰金（#FBBF24）与明亮青碧（#2DD4BF）高对比亮色。"
            "善用宏观视觉隐喻与圆润极简图标（如循环发光传送带、逐块重构的微缩城市鸟瞰画面），配醒目大字中文关键词。"
        ),
        "content_focus": (
            "用画面感极强的视觉隐喻把「{topic}」中的抽象机理讲透，适合完全没读过原文的观众。"
            "重点拆解：{focus}，结尾收束成 3 条今天就能动手做的具体动作。"
        ),
    },
    "character-card": {
        "title": "辅助模板 A｜200 字跨页角色与画风设定卡",
        "tool": "保存为 角色与画风设定.md 导入左栏，生成漫画时与目标文章一起勾选",
        "best_for": "稳定多页连载漫画中主角、向导与隐喻道具的外观一致性",
        "template": (
            "# 角色与画风设定卡\n\n"
            "- **主题归属**：{topic}\n"
            "- **主角形象**：请描述主角年龄、发型、面部神态与标志性服装配色（建议不超过 60 字）。\n"
            "- **对比/向导角色**：若含导师或反派，写明造型、长袍/西装特征与手中固定道具。\n"
            "- **核心视觉隐喻**：{focus}\n"
            "- **画风与色盘锁定**：锁定与目标漫画模板一致的画风和 2–3 个主色，禁止画风跨页突变。"
        ),
    },
    "comic-revise": {
        "title": "辅助模板 B｜漫画单页 Revise 精准局部修改模板",
        "tool": "停在有瑕疵的那一页点击 Revise（修改），避免整套重抽",
        "best_for": "修正局部中文错别字、对话框张冠李戴或道具错误",
        "template": (
            "【位置】第 X 页第 Y 格对话气泡 / 画面某角落道具；\n"
            "【原问题】{focus}；\n"
            "【修改为】改为清晰简体中文或正确道具：{topic}；\n"
            "【要求】其余画面、人物造型、配色与构图尽量保持不变。"
        ),
    },
}


def cmd_list(_args):
    print("=== Gemini Notebook 视觉模板清单（8 套核心 + 2 套辅助）===")
    for key, info in TEMPLATES.items():
        print(f"\n[{key}] {info['title']}")
        print(f"  入口：{info['tool']}")
        print(f"  适用：{info['best_for']}")


def cmd_render(args):
    info = TEMPLATES[args.template]
    topic = args.topic or "目标文章核心主题"
    focus = args.focus or "底层机制痛点对比、关键执行步骤与避坑清单"
    pages = args.pages

    print(f"=== {info['title']} ===")
    print(f"推荐入口：{info['tool']}\n")

    if "visual_style" in info:
        print("【① 填入 Custom 视觉风格框（点击「自定义」，纯画面描述）】")
        print("-" * 60)
        print(info["visual_style"])
        print("\n【② 填入「内容聚焦框」（自定义主题，管脚本与重点）】")
        print("-" * 60)
        print(info["content_focus"].format(topic=topic, focus=focus, pages=pages))
    else:
        body = info["template"].format(topic=topic, focus=focus, pages=pages)
        if args.focus and "focus_hint" in info:
            body = body + "\n" + info["focus_hint"].format(focus=focus)
        print("【直接复制粘贴到对应自定义框】")
        print("-" * 60)
        print(body)


def extract_chapters(text):
    chapters = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        if re.match(r"^#{1,3}\s+.+", s) or re.match(r"^(I|II|III|IV|V|VI|VII|VIII|IX|X)\s*[–—\-:\.]\s+.+", s) or re.match(r"^第[一二三四五六七八九十百0-9]+[章节部分步]\s*[:：、]?\s*.+", s):
            chapters.append(s.lstrip("#").strip())
    return chapters


def cmd_prepare(args):
    src = pathlib.Path(args.input)
    if not src.is_file():
        sys.exit(f"未找到输入文件：{src}")

    raw = src.read_text(encoding="utf-8", errors="replace")
    size_mb = src.stat().st_size / (1024 * 1024)
    # 估算词数（英文按空格词，中文按字）
    en_words = len(re.findall(r"[A-Za-z0-9_'-]+", raw))
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", raw))
    est_tokens = en_words + cjk_chars

    # 清洗连续多余空行与常见 X 抓取噪音行
    cleaned_lines = []
    noise = {"Log in", "Sign up", "Article", "Conversation", "Log inSign upArticle", "Log inSign upConversation"}
    for line in raw.splitlines():
        if line.strip() in noise:
            continue
        cleaned_lines.append(line.rstrip())
    cleaned = re.sub(r"\n{3,}", "\n\n", "\n".join(cleaned_lines)).strip() + "\n"

    chapters = extract_chapters(cleaned)

    if args.out:
        out_p = pathlib.Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(cleaned, encoding="utf-8")
        print(f"已输出清洗后 Markdown：{out_p}")

    print("=== 源文档合规体检 ===")
    print(f"  文件体积：{size_mb:.3f} MB / 200 MB 上限（{'通过' if size_mb <= 200 else '超限！'}）")
    print(f"  估算词数：{est_tokens:,} 词字（英文词 {en_words:,} + 中文 {cjk_chars:,}）/ 500,000 单源上限（{'通过' if est_tokens <= 500000 else '超限，建议拆分！'}）")
    print(f"  识别章节：{len(chapters)} 节")
    for idx, ch in enumerate(chapters[:15], 1):
        print(f"    {idx:02d}. {ch}")

    ch_count = len(chapters) if chapters else "5–7"
    print("\n=== Step 0 推荐粘贴指令 ===")
    print("1) 中栏先提炼骨架并点击「保存为笔记（Save to note）」：")
    print("   请用简体中文提炼选中来源的：1) 底层核心逻辑与常见误区；2) 可执行分步协议与关键避坑项；3) 核心框架要素对照。每条附原文引用编号便于核对。")
    print(f"\n2) 若需画漫画，先在中栏整理脚本（共 {ch_count} 页）：")
    print(f"   请严格按原文真实章节结构，整理成「1 页对应 1 节、共 {ch_count} 页」的简体中文分镜脚本，每页给出画面隐喻、对白（气泡 ≤18 字）和底部金句总结。")


def main():
    parser = argparse.ArgumentParser(
        description="Gemini Notebook 5 种高级视觉模板渲染与源文档预处理 CLI。"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="列出全部 8 套核心提示词模板与 2 套辅助模板")

    p_ren = sub.add_parser("render", help="渲染指定模板并拆分视频双框内容")
    p_ren.add_argument("--template", required=True, choices=list(TEMPLATES.keys()), help="模板 ID")
    p_ren.add_argument("--topic", default="", help="文章/笔记核心主题")
    p_ren.add_argument("--focus", default="", help="重点拆解模块、避坑点或修改说明")
    p_ren.add_argument("--pages", default="7", help="漫画页数（如 7 或 5–7，默认 7）")

    p_prep = sub.add_parser("prepare", help="清洗长文存为本地 .md、校验 50 万词上限并生成大纲指令")
    p_prep.add_argument("--input", required=True, help="原始文本或 Markdown 路径")
    p_prep.add_argument("--out", default="", help="可选：清洗后输出 .md 路径")

    args = parser.parse_args()
    {"list": cmd_list, "render": cmd_render, "prepare": cmd_prepare}[args.cmd](args)


if __name__ == "__main__":
    main()
