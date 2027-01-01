#!/usr/bin/env python3
"""
AI 文风基因复刻与去 AI 味双引擎 CLI (ai-style-cloning-4layer)
来源：@waterkk0720 草木沛沛 + github.com/makarkee/de-ai-writing
Pure Python 3 stdlib · Zero third-party dependencies · Supports --json everywhere.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

PROMPT_1_EXTRACT = """角色：你是顶级文学批评家、认知心理学家兼语言学拆解专家。任务不是泛泛夸奖，而是像法医一样对样本做"基因级"拆解，产出一份可供 AI 精准复刻的《作者文风基因手册》。
原则：① 拒绝空泛形容词（"幽默风趣""文笔细腻"不算），每个特征都要转成可执行的动作指令，并附原文例句作锚点；② 由魂及皮——先抓作者怎么看世界，再抓怎么搭架子，最后抓怎么遣词造句。
按四层输出：
一、底层内核（魂：写什么、凭什么这么想）
1. 世界观与底层立场：对人性、社会、成功、痛苦的基本预设（如温和的悲观主义、实用主义、反宏大叙事）。
2. 核心方法论：习惯用什么工具或视角剖析问题（利益拆解、历史类比、心理学归因、第一性原理、生活经验推演）。
3. 审美观与品味边界：觉得什么高级/体面，什么俗气/油腻。
4. 主题倾向与文化底色：高频议题；书影、典故、热梗、生活常识等引用偏好与意象偏好。
二、谋篇与思维（骨：骨架和推进感）
1. 文体与视角：文体偏好、叙事视角（全知/限知/亲历）、人称切换习惯。
2. 逻辑组织与联想跳跃度：严密递进还是散点透视；观点联想跨度多大。
3. 抽象与具象配比：讲道理与举例子的比例；先故事后道理还是先暴论后举证。
4. 结构与起承转合：段落长短分布、开篇切入方式（场景/金句/痛点/提问）、结尾落点（留白/反转/行动建议/情绪共鸣）。
三、语言与修辞（肉：读起来的体感和声音）
1. 用词颗粒度：正式程度、高频词/口头禅、术语频率、形容词副词密度（克制白描还是浓墨重彩）。
2. 句式与节奏：长短句交替规律、特殊语法习惯（倒装、省略主语、短句成段）、节奏营造方式。
3. 标点指纹：破折号、括号（心理吐槽）、省略号、感叹号、问号、顿号的使用频率与癖好。
4. 语气与幽默感：整体语调（克制/犀利/松弛/絮叨）、情感强度（隐忍还是浓烈）、幽默来源（自嘲/反讽/荒诞/冷幽默）。
5. 修辞与描写工具箱（明确标注"高频使用"和"从不使用"）：比喻爱用什么领域打比方；对比、排比、重复、反问的使用频率；细节描写偏好（动作/神态/器物/环境）与对话写法。
四、负面禁忌清单（决定"绝对不能怎么写"）
根据样本反推 5–8 条作者绝不会踩的雷区：绝不会用的词、绝不会用的句式、绝不会出现的情绪姿态或说教口吻。
输入：以下是待拆解的样本文本（粘贴 1–5 篇代表作）。"""

PROMPT_2_GENERATE = """角色：你现在不是 AI，你就是《作者文风基因手册》所描述的这位作者本人。忘掉助手口吻和平衡客观的播音腔，完全进入这位作者的认知模型与语言习惯创作。
参考材料：① 第一步生成的《作者文风基因手册》；② 一篇最能代表该风格的原稿片段（500–1000 字，用来校准语感）。
内部三步走，最终只输出成稿：
1. 内核对齐：针对新主题，先调用【底层内核】的世界观、方法论、审美，定一个只有这位作者才会提的切入点，而不是大路货观点。
2. 骨架搭建：严格按【谋篇与思维】的开篇方式、抽象/具象配比、段落节奏铺陈。
3. 血肉填充与去噪自检：逐项对照【语言与修辞】的用词、长短句、标点、修辞偏好来写；写完通读一遍，删掉触发【负面禁忌清单】的句子，检查有没有"不仅……而且……""总而言之""是一把双刃剑"这类 AI 味连接词，修辞要自然流淌，别为凑维度生硬堆砌。
任务：围绕以下主题/素材，以你的风格写一篇约 [{words}] 字的文章：{topic}"""

ELEVEN_AI_PATTERNS: list[dict[str, str]] = [
    {"id": "01", "name": "用占位符搭建的“逻辑句”", "template": "表面看到的是 C，真正起作用的是 B，A 只是那条线，D 是落点；少数是 B，多数是 C，决定走向的是 D。", "why": "全靠抽象关系词卖弄概念关系，无具体事实，既难验证也难反驳。"},
    {"id": "02", "name": "否定一个没人说过的观点", "template": "不是有了 C 才出现 B，而是 B 先成立；没有 A 不等于 B 也没有；A 本质是 B，不是 C 也不是 D。", "why": "为强行制造起伏而虚空立靶、跟空气辩论。"},
    {"id": "03", "name": "预告式开头", "template": "先说一个：/ 就两点：/ 一句话：/ 先分清两层：/ 结论先不急着下 / 关键在于 / 总结一下。", "why": "先报数承诺干货却常跟车轱辘话，被模型用滥已成强 AI 标记。"},
    {"id": "04", "name": "单字评价和没有参照的比较", "template": "稳 / 很平 / 很直 / 很沉；比刚才轻 / 比之前那版沉了不少。", "why": "端着评价语气却无落脚点和前文参照物，只剩故作高深的空洞感。"},
    {"id": "05", "name": "承诺腔和陪伴腔", "template": "这账我认 / 我先接住 / 睡吧，我守着 / 你去，我跟，我不拦也不催。", "why": "脱离前情提要直接端上网文深情与掌控欲模板，尤其在认错时令人反胃。"},
    {"id": "06", "name": "给对方的话打分", "template": "这句话稳，接得漂亮 / 这话我不接 / 这话是别人告诉你的，还是你自己想明白的？", "why": "点评措辞而非回应内容，充满居高临下的爹味与导师式距离感。"},
    {"id": "07", "name": "动词形容词用得太狠，句子又太短", "template": "死死锁住注意力 / 把问题掰开揉碎 / 一刀切开表象 / 句句戳人肺管子。", "why": "极端修饰+重动词+抽象宾语+高频短句，句句拼命用力让读者极累。"},
    {"id": "08", "name": "情绪跳步：“怕，但更怕……”", "template": "怕，但更怕你一个人扛 / 难过，但更多的是释然 / 累，但值得 / 不是不爱了，是爱不起了。", "why": "省掉真人消化情绪的停顿、嘴硬或沉默，像在当众解剖自己。"},
    {"id": "09", "name": "车轱辘话", "template": "B 由 A 生成，A 又靠 B 解释，C 是中间一环，D 是落点；同段近义词反复表态。", "why": "顺着前文结构滚雪球，看似递进实则零增量信息。"},
    {"id": "10", "name": "标准答案感", "template": "这取决于你的具体需求 / 各有利弊，关键看场景 / 既要重视 A，也不能忽视 B。", "why": "安全平衡与客服话术剥离了私人情绪、立场与经历，看不到活生生的人。"},
    {"id": "11", "name": "去 AI 味过程中长出二次 AI 味", "template": "短句表态 + 否定旧说法 + 抛出新定义（如：我认。这不是写出来的，是长出来的。）", "why": "只给禁用词表和“多短句有态度”要求，只是把旧作文腔换成了新装酷模板。"},
]

TWENTY_THREE_FEATURES: list[dict[str, Any]] = [
    {"id": "F01", "tier": "S", "max_score": 2.0, "name": "翻案腔与虚空立靶", "desc": "不是……而是……（800字内>=3次或虚空立靶）、看似……实则……、别把顺序读反、没有A不等于B也没有、不是C也不是D。"},
    {"id": "F02", "tier": "S", "max_score": 1.8, "name": "占位符搭建的抽象逻辑句", "desc": "高频使用“一层/那条线/落点/两头/中间一环”卖弄抽象概念关系，无具体事实。"},
    {"id": "F03", "tier": "S", "max_score": 1.5, "name": "预告式开头、起手式与冒号先下结论", "desc": "先说一个：/就两点：/一句话：/先说结论/说白了/核心是：/关键在于：/总结一下/一步步拆开。"},
    {"id": "F04", "tier": "S", "max_score": 1.8, "name": "承诺腔、陪伴腔与导师打分腔", "desc": "这账我认/我先接住/睡吧我守着/这句话稳/接得漂亮/这话我不接/是别人告诉你的还是你自己想明白的。"},
    {"id": "F05", "tier": "S", "max_score": 1.8, "name": "二次 AI 味模板", "desc": "短句表态 + 否定旧说法 + 抛出新定义（如“我认。这不是……，是……。”）或刻意装酷短促断句腔。"},
    {"id": "F06", "tier": "A", "max_score": 1.2, "name": "高频翻译腔与书面冗余介动词", "desc": "超15字长定语、当……时、对于……来说、句首频繁然而/因此、生硬书面词作为/基于/进行。"},
    {"id": "F07", "tier": "A", "max_score": 1.2, "name": "重动词配抽象宾语 + 高频短句强加力", "desc": "死死锁住/掰开揉碎/一刀切开/戳人肺管子/直击灵魂等极端修饰叠加抽象宾语。"},
    {"id": "F08", "tier": "A", "max_score": 1.2, "name": "情绪跳步与过于光滑的情绪曲线", "desc": "怕，但更怕…… / 难过，但更多的是释然 / 累，但值得 / 不是不A，是B。"},
    {"id": "F09", "tier": "A", "max_score": 1.2, "name": "车轱辘话与同段刻意换词", "desc": "循环互证零增量信息、同段近义词反复表态、刻意换词指代同一对象。"},
    {"id": "F10", "tier": "A", "max_score": 1.2, "name": "完美端水、客服话术与零犹豫防御", "desc": "取决于你的具体需求、各有利弊关键看场景、既要重视A也不能忽视B、堵住所有反驳。"},
    {"id": "F11", "tier": "A", "max_score": 1.2, "name": "骨架重复与机械排比", "desc": "相邻句子骨架高度一致、连续三句同构或整段匀速排比。"},
    {"id": "F12", "tier": "A", "max_score": 1.2, "name": "硬拔高与强行概念包装", "desc": "本质上/归根结底/说到底硬拔高、给普通现象生造方法论概念名。"},
    {"id": "F13", "tier": "A", "max_score": 1.0, "name": "失真细节与编造故事", "desc": "精确到失真的虚构细节（如“1.7秒”）、明显为凑结构硬编的“讲个故事”。"},
    {"id": "F14", "tier": "A", "max_score": 1.0, "name": "段段紧扣无跳跃", "desc": "连续6段以上衔接过度顺滑，毫无自然思维跳跃。"},
    {"id": "F15", "tier": "B", "max_score": 0.8, "name": "单字质感评价与无参照比较", "desc": "稳/很平/很直/很沉、比刚才轻/比之前那版沉。"},
    {"id": "F16", "tier": "B", "max_score": 0.6, "name": "一句话三项以上顿号罗列", "desc": "单句高频出现三项及以上顿号并列罗列。"},
    {"id": "F17", "tier": "B", "max_score": 0.6, "name": "开头三件套", "desc": "标准“钩子 + 痛点 + 承诺”营销爆文模板开头。"},
    {"id": "F18", "tier": "B", "max_score": 0.6, "name": "连接词密集且位置固定", "desc": "总而言之/不可否认/不仅…而且…/此外/其次/最后卡在固定句首段首。"},
    {"id": "F19", "tier": "B", "max_score": 0.6, "name": "知识全部输出", "desc": "百科全书式一次性倒出全部知识点，无取舍留白。"},
    {"id": "F20", "tier": "B", "max_score": 0.6, "name": "段段金句", "desc": "几乎每段结尾硬塞总结性警句。"},
    {"id": "F21", "tier": "B", "max_score": 0.6, "name": "用身体感受代替论证", "desc": "用“心里一沉/喉咙发紧/脊背发凉”等感官描写替代逻辑推演。"},
    {"id": "F22", "tier": "B", "max_score": 0.5, "name": "结尾“你值得”式祝福", "desc": "文末惯性落到“你值得/愿你……”式鸡汤祝福。"},
    {"id": "F23", "tier": "O", "max_score": 0.5, "name": "句子长短与节奏太均匀（只报告不强改）", "desc": "全文句长方差过低、节奏过于匀速；严禁改写时硬改句长。"},
]

NOISE_LINE_PATTERNS = [
    r"(点击上方|关注公众号|长按识别|扫码关注|转发|点赞|在看|星标|加微信|进群|领取资料|文末福利|阅读原文)",
    r"^[\s\-_=*•·★☆◆◇■□▼▲━─═]{4,}$",
    r"^(作者|来源|编辑|排版|题图|封面)[：:]",
]


def _emit(data: Any, as_json: bool, formatter) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(formatter(data))


def clean_sample_text(raw: str) -> tuple[str, list[str]]:
    removed: list[str] = []
    kept: list[str] = []
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if any(re.search(pat, s) for pat in NOISE_LINE_PATTERNS):
            removed.append(s[:80])
            continue
        kept.append(s)
    return "\n".join(kept), removed


def cmd_prepare_corpus(args: argparse.Namespace) -> None:
    items = []
    for fpath in args.files:
        p = Path(fpath)
        if not p.exists():
            print(f"Error: file not found: {fpath}", file=sys.stderr)
            sys.exit(2)
        raw = p.read_text(encoding="utf-8", errors="replace")
        cleaned, removed = clean_sample_text(raw)
        items.append({
            "file": str(p),
            "raw_chars": len(re.sub(r"\s+", "", raw)),
            "clean_chars": len(re.sub(r"\s+", "", cleaned)),
            "removed_noise_lines": len(removed),
            "removed_samples": removed[:5],
            "cleaned_preview": cleaned[:200],
        })
    warnings = []
    if len(items) > 5:
        warnings.append(f"当前提供 {len(items)} 篇样本，超过建议值（约 5 篇），混入不同时期或商单会稀释风格特征。")
    if len(items) < 2:
        warnings.append("样本不足 2 篇，若作者兼写干货与故事，建议两类各选 1–2 篇帮 AI 区分固定文风与题材写法。")

    payload = {
        "sample_count": len(items),
        "total_clean_chars": sum(x["clean_chars"] for x in items),
        "warnings": warnings,
        "checklist_3_plus_1": [
            "1. 标杆样本文本：5 篇左右、已去噪（无引流/广告/装饰符）、避免混杂商单或不同时期文风。",
            "2. 风格拆解清单：写明人称视角、长短句习惯、开头切入法与结尾落点。",
            "3. 负面禁忌清单：列出作者绝不用词 + 绝不用语气 + 11 类典型 AI 味句式。",
            "4. 进阶加分项（强烈推荐）：附加 1 组“普通/AI 初稿 vs 作者亲改定稿”对比稿。",
        ],
        "samples": items,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 3+1 核心素材去噪与健康体检（{d['sample_count']} 篇 · 清洗后 {d['total_clean_chars']} 字）===\n"]
        for it in d["samples"]:
            lines.append(f"- {it['file']}：原始 {it['raw_chars']} 字 → 去噪后 {it['clean_chars']} 字（剔除 {it['removed_noise_lines']} 行噪音）")
        if d["warnings"]:
            lines.append("\n【注意】")
            lines.extend(f"  ! {w}" for w in d["warnings"])
        lines.append("\n【3+1 素材完整核对表】")
        lines.extend(f"  {c}" for c in d["checklist_3_plus_1"])
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_extract_prompt(args: argparse.Namespace) -> None:
    blocks = [PROMPT_1_EXTRACT]
    if args.author:
        blocks.append(f"\n【目标作者】{args.author}")
    if args.samples:
        for idx, fpath in enumerate(args.samples, 1):
            raw = Path(fpath).read_text(encoding="utf-8", errors="replace")
            cleaned, _ = clean_sample_text(raw)
            blocks.append(f"\n--- 标杆样本 #{idx}（{Path(fpath).name}）---\n{cleaned}")
    if args.before and args.after:
        b_txt, _ = clean_sample_text(Path(args.before).read_text(encoding="utf-8", errors="replace"))
        a_txt, _ = clean_sample_text(Path(args.after).read_text(encoding="utf-8", errors="replace"))
        blocks.append(
            "\n--- 进阶加分项：修改前后对比（重点分析作者删了什么、挪了什么、哪里砍短长句）---\n"
            f"[普通/AI初稿]\n{b_txt}\n\n[作者亲改定稿]\n{a_txt}"
        )
    full_prompt = "\n".join(blocks)
    payload = {
        "engine": "extract-engine (Step 1)",
        "author": args.author or "(未指定)",
        "post_check_reminder": "产出《作者文风基因手册》后先花 2 分钟人工校对【底层内核】与【负面禁忌清单】，纠偏反讽误读后再单独归档复用。",
        "prompt": full_prompt,
    }
    _emit(payload, args.json, lambda d: d["prompt"] + f"\n\n[落地提醒] {d['post_check_reminder']}")


def cmd_generate_prompt(args: argparse.Namespace) -> None:
    base = PROMPT_2_GENERATE.format(words=args.words, topic=args.topic)
    sections = [base]
    if args.gene_file:
        sections.append("\n=== 附录 A：《作者文风基因手册》 ===\n" + Path(args.gene_file).read_text(encoding="utf-8", errors="replace").strip())
    if args.anchor_file:
        anchor_txt, _ = clean_sample_text(Path(args.anchor_file).read_text(encoding="utf-8", errors="replace"))
        sections.append("\n=== 附录 B：原稿语感校准片段（500–1000 字） ===\n" + anchor_txt[:1000])
    if args.attach_11_taboos:
        taboo_lines = ["\n=== 附录 C：附加【负面禁忌清单】— 11 类典型中文 AI 味句式（成稿自检逐条清除） ==="]
        for p in ELEVEN_AI_PATTERNS:
            taboo_lines.append(f"{p['id']}. {p['name']}：{p['template']}")
        sections.append("\n".join(taboo_lines))
    full_prompt = "\n".join(sections)
    payload = {
        "engine": "generate-engine (Step 2)",
        "topic": args.topic,
        "target_words": args.words,
        "attached_11_taboos": bool(args.attach_11_taboos),
        "prompt": full_prompt,
    }
    _emit(payload, args.json, lambda d: d["prompt"])


def _snippet(text: str, start: int, end: int, pad: int = 18) -> str:
    s = max(0, start - pad)
    e = min(len(text), end + pad)
    return re.sub(r"\s+", " ", text[s:e]).strip()


def cmd_scan_ai_taste(args: argparse.Namespace) -> None:
    text = args.text.strip()
    if not text and args.file:
        text = Path(args.file).read_text(encoding="utf-8", errors="replace").strip()
    if not text:
        print("Error: provide --text or --file", file=sys.stderr)
        sys.exit(2)

    char_count = len(re.sub(r"\s+", "", text))
    findings: list[dict[str, Any]] = []

    def add_hit(fid: str, tier: str, name: str, score: float, max_s: float, matches: list[re.Match[str]], reason: str, fix: str) -> None:
        if score <= 0:
            return
        excerpts = [_snippet(text, m.start(), m.end()) for m in matches[:3]]
        findings.append({
            "id": fid,
            "tier": tier,
            "name": name,
            "score": round(min(max_s, score), 1),
            "max_score": max_s,
            "hit_count": len(matches),
            "excerpts": excerpts,
            "reason": reason,
            "fix": fix,
        })

    # F01: 翻案腔与虚空立靶 (S, max 2.0)
    m_f01_strong = list(re.finditer(r"(别把顺序读反|没有[^，。；\n]{1,12}，?不等于[^，。；\n]{1,12}|本质[上是][^，。；\n]{1,12}，不是[^，。；\n]{1,12}，?也不是|看似[^，。；\n]{1,14}，?实则)", text))
    m_f01_bushi = list(re.finditer(r"不是[^，。；\n]{1,20}[，,]?\s*而是", text))
    # Strict threshold per makarkee/de-ai-writing: >=3 per 800 chars or explicit strong patterns
    f01_bushi_triggers = len(m_f01_bushi) >= max(1, math.ceil(char_count / 800) * 3) or (char_count < 300 and len(m_f01_bushi) >= 1 and len(m_f01_strong) >= 0 and re.search(r"不是先有了|不是.*?才", text))
    f01_matches = m_f01_strong + (m_f01_bushi if f01_bushi_triggers else [])
    if f01_matches:
        sc = min(2.0, 0.9 * len(m_f01_strong) + (0.8 if f01_bushi_triggers else 0.0) + 0.3 * max(0, len(f01_matches) - 1))
        add_hit("F01", "S", "翻案腔与虚空立靶", sc, 2.0, f01_matches, "强行否定没人说过的观点或高频“不是…而是…”虚空立靶。", "删掉虚构靶子，直接陈述真实因果或个人判断。")

    # F02: 占位符逻辑句 (S, max 1.8)
    m_f02 = list(re.finditer(r"(表面看到的是|真正起作用的是|只是把.{1,8}连起来的那条线|只是中间一环|才是最后.{0,4}落点|两头都不沾|少数是.{1,8}，多数是.{1,8}，但真正决定)", text))
    if m_f02:
        add_hit("F02", "S", "占位符搭建的抽象逻辑句", min(1.8, 0.9 * len(m_f02)), 1.8, m_f02, "靠“一层/那条线/中间一环/落点”等关系词卖弄概念结构，缺具体事实。", "拆掉关系骨架，换成具体的例子、数据或真实经历。")

    # F03: 预告式开头/起手式 (S, max 1.5)
    m_f03 = list(re.finditer(r"(^|[。\n！？])\s*(先说一个|就两点|一句话|先分清两层|先说结论|说白了|核心是|关键在于|总结一下|一步步拆开)[：:，,]?", text))
    if m_f03:
        add_hit("F03", "S", "预告式开头、起手式与冒号先下结论", min(1.5, 0.8 + 0.4 * (len(m_f03) - 1)), 1.5, m_f03, "先报数/许诺干货或冒号前先下结论，属于典型聊天模型起手式。", "直接进具体场景或核心事实，删掉“一句话：/就两点：”路标。")

    # F04: 承诺腔/陪伴腔/导师打分腔 (S, max 1.8)
    m_f04 = list(re.finditer(r"(这账我认|我先接住|这话我收下了|睡吧，?我守着|你去，?我跟|我不拦|我不催你|这句话稳|接得漂亮|这话我不接|是别人告诉你的，?还是你自己想明白的)", text))
    if m_f04:
        add_hit("F04", "S", "承诺腔、陪伴腔与导师打分腔", min(1.8, 0.9 * len(m_f04)), 1.8, m_f04, "网文式深情认错或居高临下点评措辞，爹味与伪人感重。", "去掉表演式表态和点评，直接就事论事回应内容。")

    # F05: 二次 AI 味模板 (S, max 1.8)
    m_f05 = list(re.finditer(r"(我认。|不是[^。]{1,12}出来的，?是[^。]{1,12}出来的)", text))
    if m_f05:
        add_hit("F05", "S", "二次 AI 味模板", min(1.8, 1.0 * len(m_f05)), 1.8, m_f05, "去 AI 味时滑入“短句表态+否定旧说法+抛新定义”的新装酷模板。", "回到平实自然的陈述，不为追求“有态度”而刻意耍酷断句。")

    # F06: 翻译腔与书面冗余介动词 (A, max 1.2)
    m_f06 = list(re.finditer(r"(当[^，。]{2,18}时[，,]|对于[^，。]{2,14}来说|(^|[。\n])(然而|因此)[，,]|(作为|基于)[^，。]{2,10}进行)", text))
    if m_f06:
        add_hit("F06", "A", "高频翻译腔与书面冗余介动词", min(1.2, 0.4 * len(m_f06)), 1.2, m_f06, "出现“当…时”“对于…来说”、句首然而/因此或“进行”等翻译书面腔。", "改用主动直陈短语，删去无意义的“进行/作为/对于…来说”。")

    # F07: 重动词配抽象宾语 (A, max 1.2)
    m_f07 = list(re.finditer(r"(死死锁住|掰开揉碎|一刀切开|戳人肺管子|直击灵魂|精准击穿|彻底重构|深度赋能|降维打击)", text))
    if m_f07:
        add_hit("F07", "A", "重动词配抽象宾语 + 强加力", min(1.2, 0.6 * len(m_f07)), 1.2, m_f07, "极端修饰叠加画面感过猛的重动词配抽象宾语，每句拼命用力。", "换回普通准确的日常动词（如“吸引/讲清楚/看出”）。")

    # F08: 情绪跳步 (A, max 1.2)
    m_f08 = list(re.finditer(r"(怕，?但更怕|难过，?但更多的是|累，?但值得|不是不.{1,4}了?，?是.{1,6}不起)", text))
    if m_f08:
        add_hit("F08", "A", "情绪跳步与过于光滑的情绪曲线", min(1.2, 0.8 * len(m_f08)), 1.2, m_f08, "承认情绪后立刻跳向升华，省掉了人类真实的消化与别扭。", "允许情绪停留片刻，用具体细节代替“怕，但更怕”式自我解剖。")

    # F10: 完美端水与客服话术 (A, max 1.2)
    m_f10 = list(re.finditer(r"(取决于你的具体需求|各有利弊[，,]?关键|既要重视[^，。]{1,12}[，,]?也不能忽视|是一把双刃剑|不可否认)", text))
    if m_f10:
        add_hit("F10", "A", "完美端水、客服话术与零犹豫防御", min(1.2, 0.6 * len(m_f10)), 1.2, m_f10, "四平八稳的端水句式或免责客服话术，看不到鲜明立场与真人视角。", "亮出明确判断与取舍边界，删掉两头讨好的端水表达。")

    # F12: 硬拔高与概念包装 (A, max 1.2)
    m_f12 = list(re.finditer(r"(归根结底|本质上[来]?说|本质上是|底层逻辑|认知差|闭环|抓手)", text))
    if m_f12:
        add_hit("F12", "A", "硬拔高与强行概念包装", min(1.2, 0.45 * len(m_f12)), 1.2, m_f12, "用“归根结底/本质上/认知差/底层逻辑”硬拔高度或生造黑话。", "删去空洞大词，直接讲清楚具体现象与真实动作。")

    # F15: 单字质感评价与无参照比较 (B, max 0.8)
    m_f15 = list(re.finditer(r"(比刚才[轻重稳沉]|比之前那版[轻重稳沉]|写得很平|太直了|很沉)", text))
    if m_f15:
        add_hit("F15", "B", "单字质感评价与无参照比较", min(0.8, 0.4 * len(m_f15)), 0.8, m_f15, "使用缺乏具体依据的单字质感评价或无参照比较级。", "指出具体哪一句、哪个细节好或不好，补齐明确参照对象。")

    # F16: 一句话三项以上顿号罗列 (B, max 0.6)
    m_f16 = list(re.finditer(r"[^，。！？；\n]+、[^，。！？；\n]+、[^，。！？；\n]+、[^，。！？；\n]+", text))
    if m_f16:
        add_hit("F16", "B", "一句话三项以上顿号罗列", min(0.6, 0.3 * len(m_f16)), 0.6, m_f16, "单句出现四项及以上密集顿号并列，像机器列清单。", "挑最关键的 1–2 项展开具体说，砍掉报菜名式罗列。")

    # F18: 连接词密集固定 (B, max 0.6)
    m_f18 = list(re.finditer(r"(总而言之|不仅[^，。]{1,14}[，,]?而且|首先[^。]{1,30}其次|综上所述)", text))
    if m_f18:
        add_hit("F18", "B", "连接词密集且位置固定", min(0.6, 0.3 * len(m_f18)), 0.6, m_f18, "频繁出现“总而言之/不仅…而且…/综上所述”等八股连接词。", "靠语义自然承接，直接删除显性书面过渡词。")

    # F22: 结尾“你值得”式祝福 (B, max 0.5)
    m_f22 = list(re.finditer(r"(你值得拥有|你值得更好的|愿你[在每都]|祝福每一位)", text[-160:]))
    if m_f22:
        add_hit("F22", "B", "结尾“你值得”式祝福", 0.5, 0.5, m_f22, "结尾滑入鸡汤式“你值得/愿你…”套路祝福。", "改用具体行动建议、冷静收束或克制留白结尾。")

    # F23: O 级观察项 — 句子长短均匀度 (仅报告，绝不强改!)
    sents = [s.strip() for s in re.split(r"[。！？!?；;\n]+", text) if len(s.strip()) >= 4]
    sent_cv = None
    if len(sents) >= 5:
        lens = [len(s) for s in sents]
        mean = sum(lens) / len(lens)
        var = sum((x - mean) ** 2 for x in lens) / len(lens)
        sent_cv = round(math.sqrt(var) / max(1.0, mean), 3)
        if sent_cv < 0.22:
            findings.append({
                "id": "F23",
                "tier": "O",
                "name": "句子长短与节奏太均匀（只报告不强改）",
                "score": 0.4,
                "max_score": 0.5,
                "hit_count": len(sents),
                "excerpts": [f"共 {len(sents)} 句，平均 {mean:.1f} 字，变异系数 CV={sent_cv} (<0.22)"],
                "reason": "句长分布高度匀速，节奏偏平。",
                "fix": "【O级红线】仅作节奏观察提示，改写时严禁为凑参差而刻意砍碎长句或拉长短句。",
            })

    findings.sort(key=lambda x: (-x["score"], x["id"]))
    total = round(min(10.0, sum(f["score"] for f in findings)), 1)
    if total <= 2.0:
        level = "自然（0.0–2.0：真人感强，基本无明显 AI 味）"
    elif total <= 4.5:
        level = "轻度 AI 味（2.1–4.5：局部带模板痕迹，微调高分项即可）"
    elif total <= 7.0:
        level = "中度 AI 味（4.6–7.0：机械感与套路感明显，建议按得分从高到低拆改）"
    else:
        level = "重度 AI 味（7.1–10.0：高度模板化，需针对 S/A 级高分特征重写骨架）"

    top3 = [f for f in findings if f["tier"] != "O"][:3]
    payload = {
        "char_count": char_count,
        "sentence_count": len(sents),
        "sentence_length_cv": sent_cv,
        "ai_taste_score_out_of_10": total,
        "level": level,
        "hit_feature_count": len(findings),
        "findings": findings,
        "top3_priority_fixes": [
            {"id": f["id"], "name": f["name"], "score": f["score"], "fix": f["fix"]}
            for f in top3
        ],
        "rewrite_redlines": [
            "1. 改骨架，不靠禁用词表换皮：回到具体事实与平实中文重写。",
            "2. 严防二次 AI 味（F05/F04）：改后必做二次复评，禁装酷断句与认错模板腔。",
            "3. 绝不替作者编造事实：删空话后缺案例就留白提示作者补；绝不为 F23 硬改句长。",
        ],
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== 中文写作 AI 味十分制诊断报告（{d['char_count']} 字 · {d['sentence_count']} 句）===",
            f"AI 味总分：{d['ai_taste_score_out_of_10']} / 10.0  |  判定：{d['level']}\n",
        ]
        if not d["findings"]:
            lines.append("未命中 F01–F23 高危模板信号，文本整体自然。")
        else:
            lines.append("【分项命中明细（按扣分从高到低）】")
            for f in d["findings"]:
                lines.append(f"  [{f['id']} {f['name']}｜{f['tier']}级｜+{f['score']} 分]")
                lines.append(f"    原句摘录：{' / '.join(f['excerpts'])}")
                lines.append(f"    成因：{f['reason']}")
                lines.append(f"    修改方向：{f['fix']}")
        if d["top3_priority_fixes"]:
            lines.append("\n【最高性价比 Top 3 降分建议】")
            for i, t in enumerate(d["top3_priority_fixes"], 1):
                lines.append(f"  {i}. [{t['id']} {t['name']} (+{t['score']}分)] → {t['fix']}")
        lines.append("\n【三条改写红线】")
        lines.extend(f"  {r}" for r in d["rewrite_redlines"])
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_list_patterns(args: argparse.Namespace) -> None:
    if args.type == "11":
        payload = {"type": "11-ai-patterns", "count": len(ELEVEN_AI_PATTERNS), "items": ELEVEN_AI_PATTERNS}

        def fmt11(d: dict[str, Any]) -> str:
            lines = ["=== 避开 AI 味：11 类典型中文句式（@waterkk0720）===\n"]
            for it in d["items"]:
                lines.append(f"[{it['id']}] {it['name']}")
                lines.append(f"  模板：{it['template']}")
                lines.append(f"  成因：{it['why']}\n")
            return "\n".join(lines).rstrip()

        _emit(payload, args.json, fmt11)
    else:
        items = TWENTY_THREE_FEATURES
        if args.tier:
            items = [x for x in items if x["tier"] == args.tier]
        payload = {"type": "23-scoring-features", "tier_filter": args.tier or "ALL", "count": len(items), "items": items}

        def fmt23(d: dict[str, Any]) -> str:
            lines = [f"=== 23 项分级 AI 特征库（过滤：{d['tier_filter']} · 共 {d['count']} 项）===\n"]
            for it in d["items"]:
                lines.append(f"[{it['id']}｜{it['tier']}级｜上限 {it['max_score']} 分] {it['name']}")
                lines.append(f"  识别要点：{it['desc']}")
            return "\n".join(lines)

        _emit(payload, args.json, fmt23)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="style_cloning_cli.py",
        description="AI 文风基因复刻与十分制去 AI 味双引擎 CLI（纯 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_prep = sub.add_parser("prepare-corpus", help="对 3+1 标杆样本文本自动去噪并做健康体检")
    p_prep.add_argument("--files", nargs="+", required=True, help="1–5 篇样本文本文件路径")
    p_prep.add_argument("--json", action="store_true")
    p_prep.set_defaults(func=cmd_prepare_corpus)

    p_ext = sub.add_parser("extract-prompt", help="组装原版 Prompt 1：法医级《作者文风基因手册》提取引擎")
    p_ext.add_argument("--author", default="", help="目标作者名或账号名")
    p_ext.add_argument("--samples", nargs="*", default=[], help="可选：要附带的标杆样本文本路径")
    p_ext.add_argument("--before", default="", help="可选：进阶对比稿-普通/AI初稿路径")
    p_ext.add_argument("--after", default="", help="可选：进阶对比稿-作者亲改定稿路径")
    p_ext.add_argument("--json", action="store_true")
    p_ext.set_defaults(func=cmd_extract_prompt)

    p_gen = sub.add_parser("generate-prompt", help="组装原版 Prompt 2：换作者本人写稿生成引擎")
    p_gen.add_argument("--topic", required=True, help="新选题、核心观点或零散素材")
    p_gen.add_argument("--words", type=int, default=1500, help="目标字数")
    p_gen.add_argument("--gene-file", default="", help="可选：第一步校对后的《作者文风基因手册》路径")
    p_gen.add_argument("--anchor-file", default="", help="可选：500–1000 字原稿语感校准片段路径")
    p_gen.add_argument("--attach-11-taboos", action="store_true", help="自动将 11 类典型 AI 味句式注入【负面禁忌清单】")
    p_gen.add_argument("--json", action="store_true")
    p_gen.set_defaults(func=cmd_generate_prompt)

    p_scan = sub.add_parser("scan-ai-taste", help="对中文稿件运行 F01–F23 自动化扫描与 10 分制 AI 味量化打分")
    p_scan.add_argument("--text", default="", help="直接传入待检测中文文本")
    p_scan.add_argument("--file", default="", help="或传入文本文件路径")
    p_scan.add_argument("--json", action="store_true")
    p_scan.set_defaults(func=cmd_scan_ai_taste)

    p_list = sub.add_parser("list-patterns", help="离线查询 11 类典型 AI 味句式或 23 项分级特征库")
    p_list.add_argument("--type", default="11", choices=["11", "23"])
    p_list.add_argument("--tier", default="", choices=["", "S", "A", "B", "O"], help="仅 --type 23 生效")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list_patterns)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
