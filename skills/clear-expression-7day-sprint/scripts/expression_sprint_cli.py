#!/usr/bin/env python3
"""
7 天清晰表达训练系统实战 CLI (clear-expression-7day-sprint)
Pure Python 3 stdlib · Zero third-party dependencies · Supports --json everywhere.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from typing import Any

SEVEN_DAY_PLAN: list[dict[str, Any]] = [
    {
        "day": 1,
        "title": "用语音输入代替打字，养成写日记的习惯",
        "duration_min": 30,
        "goal": "用语音转文字暴露无意识口头禅、冗长与逻辑混乱，并用 4 步精修+脱稿复述建立纠偏感知。",
        "steps": [
            "15 min：睡前打开手机备忘录，用语音输入自然记录当天所见所思（不求文笔与结构，几百字即可）。",
            "10 min：四步修改法——① 删多余口头禅（然后/就是/那个/怎么说呢）并练用短停顿替代；② 精简重复与铺垫；③ 梳理因果/递进/时间逻辑让外人秒懂；④ 把模糊情绪词替换为精准贴切词汇。",
            "5 min：对比原稿与精修稿，圈出最大顽疾，放下手机脱稿重述一遍。",
        ],
        "deliverable": "1 份原稿 vs 精修稿对照 + 个人高频口头禅清单",
    },
    {
        "day": 2,
        "title": "三轮递进复述所见所闻",
        "duration_min": 30,
        "goal": "打破“看懂了≠讲得清”的阅读幻觉，训练脱稿重构与 30 秒高密度提炼能力。",
        "steps": [
            "选 1 篇有思想深度的文章（或访谈/辩论片段）通读一遍。",
            "第 1 轮（完整复述）：脱离原文用自己的话尽量还原（允许卡顿与忘词）。",
            "第 2 轮（梳理逻辑）：重读抓作者观点→论证→结论骨架，仅记 3–5 个关键词再次完整讲述。",
            "第 3 轮（30 秒提炼）：限时 30 秒用最凝练语言概括全篇核心思想；摘抄 2 句精彩表达反复朗读。",
        ],
        "deliverable": "1 段 30 秒极简核心摘要 + 2 句可迁移精彩句式",
    },
    {
        "day": 3,
        "title": "运用费曼学习法，把复杂的事情讲简单",
        "duration_min": 30,
        "goal": "用“零黑话讲给外行听”反向暴露理解盲区，将死记的知识转化为自己的语言。",
        "steps": [
            "选 1 个专业知识、心理学概念、思维方式或擅长技能。",
            "假设听众零背景，禁绝行话，通俗讲清：含义、原理、作用与实际应用。",
            "标记讲解时思路中断、含糊或需查资料的盲区，定向补学直到贯通。",
            "删冗余、拆长句，用更简洁精准的表达完整重讲一遍。",
        ],
        "deliverable": "1 份零术语通俗讲解录音 + 盲区修补笔记",
    },
    {
        "day": 4,
        "title": "培养结构化表达能力（5 大模板 + 双场合切换）",
        "duration_min": 30,
        "goal": "彻底摆脱想到哪说到哪，按场合与目标选用最清晰的逻辑骨架。",
        "steps": [
            "复习 5 大结构：结论先行 / 总分总 / 时间顺序 / 因果分析 / 分类归纳。",
            "区分场合：正式场合（汇报/演讲/客户）重准确、逻辑、效率；非正式场合（亲友闲聊）重情绪价值与共情。",
            "挑最近发生的 3 件事，分别套用不同表达结构各录一段音频并回听对比。",
        ],
        "deliverable": "3 段不同结构对比录音 + 最顺手结构复盘",
    },
    {
        "day": 5,
        "title": "用 AI 当免费私人表达老师（含防依赖铁律）",
        "duration_min": 30,
        "goal": "通过 30 分钟语音裸聊获得即时五维诊断，学会 AI 组织语言的逻辑而非外包表达。",
        "steps": [
            "不写稿、不修饰，用语音与 AI 聊工作/生活/热点/读书心得，暴露真实习惯。",
            "依次使用 5 条原版指令（诊断 / 保真优化 / 逻辑追问 / 四风格改写 / 即兴抽题）。",
            "防依赖铁律：弄清 AI 调序、删句、换词的原因 → 关掉屏幕自己脱稿重讲一遍 → 保留对原意的独立判断。",
        ],
        "deliverable": "AI 五维体检报告 + 闭屏独立重述录音",
    },
    {
        "day": 6,
        "title": "克服表达心理障碍（5 阶脱敏训练）",
        "duration_min": 30,
        "goal": "降低对“自我表现焦虑”的注意力内耗，在公开与突发压力下保持断点重启力。",
        "steps": [
            "阶梯 1（对镜 5 分钟）：脱稿讲熟悉话题，观察眼神、表情、仪态与小动作。",
            "阶梯 2（对镜头不中断）：开手机录像即兴发言，忘词卡顿不重录，强迫现场续讲。",
            "阶梯 3（亲友前演练）：分享见闻，请对方随时打断提问、提反方意见。",
            "阶梯 4（模拟面试）：让朋友或 AI 深挖你的经历、成果、困难与解法。",
            "阶梯 5（公开场主动出手）：开会/讨论主动发言；允许停顿、允许思考、允许说错当场修正。",
        ],
        "deliverable": "1 条不断片即兴视频 + 1 次主动公开表达打卡",
    },
    {
        "day": 7,
        "title": "9 项体检复盘与长期习惯固化",
        "duration_min": 30,
        "goal": "建立正反馈闭环，按 9 项标准定位最紧迫短板，验收 7 天迁移效果。",
        "steps": [
            "汇总 Day 1–6 的全部音视频与文字记录，按 9 项表达体检清单逐项打分并排优先级。",
            "重新脱稿录制 Day 1 同题，并排对比 7 天前后的逻辑、用词、流畅与完整性。",
            "随机抽 1 个零准备陌生话题做 2 分钟即兴表达，验收方法迁移度，并启动长期 8 习惯。",
        ],
        "deliverable": "9 项体检评分表 + Day 1 vs Day 7 对比结论 + 下周专项处方",
    },
]

FILLER_WORDS = [
    "然后", "就是说", "就是", "那个", "怎么说呢", "其实", "的话", "对吧", "反正", "基本上", "嗯", "呃", "啊",
]

VAGUE_EMOTION_UPGRADES: dict[str, list[str]] = {
    "很烦": ["焦躁", "被消耗殆尽", "无所适从", "烦闷且失去掌控感"],
    "不爽": ["憋屈", "被冒犯", "心里发堵", "未被尊重"],
    "难受": ["委屈", "挫败", "窒息感", "隐隐失落", "无力"],
    "生气": ["愤懑", "恼火", "被触碰底线", "失望转怒"],
    "焦虑": ["紧绷", "悬而未决的不安", "对失控的担忧"],
    "挺好": ["踏实", "舒展", "超出预期", "利落清晰"],
    "开心": ["雀跃", "宽慰", "由衷笃定", "被理解的松弛"],
    "压力大": ["超负荷", "窒息般的紧迫感", "被多线撕扯"],
}

STRUCTURES: dict[str, dict[str, Any]] = {
    "conclusion-first": {
        "name": "结论先行（工作汇报/会议/商务沟通首选）",
        "slots": [
            "1. 一句话核心结论 / 明确诉求（30 秒内亮明底牌）",
            "2. 支撑理由 A（最硬事实或数据）",
            "3. 支撑理由 B（次关键收益或风险控制）",
            "4. 必要背景补充与下一步确认动作（需要对方拍板什么）",
        ],
    },
    "prep": {
        "name": "总分总结构（演讲/写作/知识分享/复杂陈述）",
        "slots": [
            "1. 总起：一句话框定主题与核心价值",
            "2. 分述一：第一维度展开 + 具体例证",
            "3. 分述二：第二维度展开 + 具体例证",
            "4. 分述三：第三维度展开 + 具体例证",
            "5. 总结：回扣核心观点并留下一句行动或思考锚点",
        ],
    },
    "chronological": {
        "name": "时间顺序法（项目复盘/讲清经过/避免插叙混乱）",
        "slots": [
            "1. 起点（何时、何背景、发生了什么）",
            "2. 发展（推进过程中的关键动作）",
            "3. 转折（出现什么变量或拐点——切忌来回穿插无关支线）",
            "4. 结果（当下状态与最终落点）",
        ],
    },
    "cause-effect": {
        "name": "因果分析法（问题排查/经验复盘/提出建议）",
        "slots": [
            "1. 现象（客观发生了什么，纯事实描述）",
            "2. 根因（拆出直接原因与深层原因，防因果倒置）",
            "3. 影响（波及范围与量化代价）",
            "4. 对策（短期止血动作 + 长期防复发机制）",
        ],
    },
    "categorical": {
        "name": "分类归纳法（整理海量零散信息）",
        "slots": [
            "1. 先声明分类维度（如：紧急度 / 涉及方 / 短期 vs 长期）",
            "2. 类别一：归并同类要点（2–3 条）",
            "3. 类别二：归并同类要点（2–3 条）",
            "4. 类别三与优先级收口：建议先做哪一类",
        ],
    },
}

AI_COACH_PROMPTS: dict[str, dict[str, str]] = {
    "diagnose": {
        "title": "1. 分析自己的表达能力（五维体检）",
        "prompt": "请从语言逻辑、用词准确性、表达流畅度、信息完整性、语言简洁性五个方面，分析我刚才的表达，指出具体存在的问题，并给出相应的改进建议。",
    },
    "polish": {
        "title": "2. 优化自己的表达方式（保真润色 + 逐句归因）",
        "prompt": "请在保留我的原意、个人说话风格和情感色彩的基础上，优化我刚才的表达，使其更加自然、准确、有条理。逐句对比修改前后的区别，并解释修改的原因。",
    },
    "logic": {
        "title": "3. 训练自己的逻辑思维（漏洞排查 + 提问引导）",
        "prompt": "请分析我刚才提出的观点，找出其中可能存在的逻辑漏洞、概念混淆、因果倒置以及缺乏依据的判断，并通过提问引导我完善自己的观点。",
    },
    "styles": {
        "title": "4. 提高自己的语言驾驭能力（四维风格改写对比）",
        "prompt": "请将我刚才表达的内容，分别用简洁、通俗、严谨、富有文采的语言重新表述，并分析这几种表达方式在用词、句式和语气上的区别。",
    },
    "impromptu": {
        "title": "5. 训练自己的临场表达能力（每日三题单题追问）",
        "prompt": "请每天给我提供三个不同类型的即兴表达话题，涵盖生活、工作、人际关系、心理学和个人成长。每次只提供一个话题，等我回答完以后，再根据我的回答进行追问和点评。",
    },
}

IMPROMPTU_TOPICS: list[dict[str, str]] = [
    {"category": "生活", "topic": "最近一年里，哪一个不起眼的小习惯真实改善了你的生活质量？"},
    {"category": "生活", "topic": "如果要向一位外地朋友在 60 秒内推荐你所在城市最被低估的一个角落，你会怎么讲？"},
    {"category": "生活", "topic": "“极简生活”是通往自由的方式，还是另一种消费主义叙事？"},
    {"category": "工作", "topic": "AI 工具普及后，你所在行业里最容易被淘汰的技能和最值钱的技能分别是什么？"},
    {"category": "工作", "topic": "用“结论先行”向老板汇报：一个已延期 3 天的关键任务该如何补救？"},
    {"category": "工作", "topic": "为什么很多会议开了两小时却没有真正做出决定？"},
    {"category": "人际关系", "topic": "面对亲近之人的越界关心，如何既守住边界又不伤感情？"},
    {"category": "人际关系", "topic": "为什么很多人在受委屈当下张不开嘴，事后才想到完美反驳？"},
    {"category": "人际关系", "topic": "真正的倾听与敷衍的点头，本质区别在哪里？"},
    {"category": "心理学", "topic": "人为什么常常明知某件事对自己有益，却依然本能地拖延？"},
    {"category": "心理学", "topic": "用通俗无黑话的语言，向外行解释什么是“沉没成本谬误”。"},
    {"category": "心理学", "topic": "公开场合大脑空白时，真正让你紧张的是观众，还是你脑中的评判者？"},
    {"category": "个人成长", "topic": "哪一次失败或尴尬的经历，反而在后来成了你最珍贵的拐点？"},
    {"category": "个人成长", "topic": "读了很多书却依然讲不出有见地的话，中间缺了哪一步转化？"},
    {"category": "个人成长", "topic": "如果你只能给 5 年前的自己留一句 30 秒以内的话，你会说什么？"},
]

AUDIT_ITEMS: list[dict[str, str]] = [
    {"id": "1", "name": "口头禅控制", "prescription": "回归 Day 1：每日语音日记后用 `clean-draft` 统计填充词，刻意用 1 秒静默停顿替代“然后/就是/那个”。"},
    {"id": "2", "name": "短时直击重点", "prescription": "强化 Day 2 第 3 轮（30 秒极简提炼）+ Day 4“结论先行”模板，逼自己在前 2 句话亮明核心观点。"},
    {"id": "3", "name": "无重复与自相矛盾", "prescription": "强化 Day 1 第 2–3 步精简删冗余 + Day 5 指令 3（逻辑漏洞与概念混淆追问）。"},
    {"id": "4", "name": "叙事条理与详略", "prescription": "强化 Day 4“时间顺序法 / 分类归纳法”录音对比，禁止主线中途随意插叙。"},
    {"id": "5", "name": "事实与理由支撑", "prescription": "强迫每次抛观点必配“1 个真实案例 + 1 组可核验事实/因果”，并用 Day 3 费曼法验证是否真懂。"},
    {"id": "6", "name": "情绪与需求精准表达", "prescription": "强化 Day 1 第 4 步情绪词替换 + 长期习惯 #5（每日积累 3–5 个细腻情绪/事物词汇）+ 精读文学/陀思妥耶夫斯基。"},
    {"id": "7", "name": "跨对象灵活切换", "prescription": "演练 Day 4 双场合切换：对领导/客户用结论+数据，对家人/朋友先接住情绪价值再谈事实。"},
    {"id": "8", "name": "临场抗压与重组", "prescription": "强化 Day 6 阶梯 2（不断片录像）+ 阶梯 3（亲友随时打断追问）+ 阶梯 5（允许停顿与当场纠错）。"},
    {"id": "9", "name": "深度倾听与准确解码", "prescription": "实践 NBER 33662 实证：少单向灌输，每轮对话先复述确认对方核心意思，再提 1–2 个高质量澄清问题。"},
]


def _emit(data: Any, as_json: bool, formatter) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(formatter(data))


def cmd_plan(args: argparse.Namespace) -> None:
    if args.day == "all":
        days = SEVEN_DAY_PLAN
    else:
        idx = int(args.day)
        days = [d for d in SEVEN_DAY_PLAN if d["day"] == idx]
        if not days:
            print("Error: --day must be 1..7 or 'all'", file=sys.stderr)
            sys.exit(2)
    payload = {"day": args.day, "count": len(days), "plan": days}

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 7 天清晰表达训练计划（范围：{d['day']} · 每日 30 分钟）===\n"]
        for item in d["plan"]:
            lines.append(f"【Day {item['day']}】{item['title']}（{item['duration_min']} min）")
            lines.append(f"  核心目标：{item['goal']}")
            for i, st in enumerate(item["steps"], 1):
                lines.append(f"  步骤 {i}：{st}")
            lines.append(f"  当日交付：{item['deliverable']}\n")
        return "\n".join(lines).rstrip()

    _emit(payload, args.json, fmt)


def cmd_clean_draft(args: argparse.Namespace) -> None:
    text = args.text.strip()
    if not text and args.file:
        with open(args.file, "r", encoding="utf-8") as fh:
            text = fh.read().strip()
    if not text:
        print("Error: provide --text or --file", file=sys.stderr)
        sys.exit(2)

    # 1. Filler word scan
    filler_hits: dict[str, int] = {}
    cleaned_preview = text
    for fw in FILLER_WORDS:
        cnt = len(re.findall(re.escape(fw), text))
        if cnt:
            filler_hits[fw] = cnt
    # Strip classic spoken fillers in preview
    for fw in ("怎么说呢", "就是说", "然后", "那个", "就是", "其实", "嗯", "呃"):
        cleaned_preview = re.sub(rf"{re.escape(fw)}[，,、]?", "", cleaned_preview)
    cleaned_preview = re.sub(r"[，,]{2,}", "，", cleaned_preview).strip("，, ")

    # 2. Long sentence check (>45 chars without punctuation break)
    clauses = [c.strip() for c in re.split(r"[。！？!?；;\n]+", text) if c.strip()]
    long_sentences = [c for c in clauses if len(c) > 45]

    # 3. Repeated 2-4 char phrase detection
    rep_hits = re.findall(r"([\u4e00-\u9fff]{2,4})\1", text)
    rep_counts = dict(Counter(rep_hits))

    # 4. Vague emotion upgrade suggestions
    vague_found = {k: v for k, v in VAGUE_EMOTION_UPGRADES.items() if k in text}

    total_fillers = sum(filler_hits.values())
    char_len = len(re.sub(r"\s+", "", text))
    filler_density = round((total_fillers / max(1, char_len)) * 100, 2)

    payload = {
        "char_count": char_len,
        "sentence_count": len(clauses),
        "step1_fillers": {
            "total_hits": total_fillers,
            "per_100_chars": filler_density,
            "breakdown": filler_hits,
        },
        "step2_long_sentences_over_45_chars": long_sentences,
        "step2_immediate_repetitions": rep_counts,
        "step4_vague_emotion_upgrades": vague_found,
        "auto_trimmed_preview": cleaned_preview,
        "next_action": "对照修改稿自行理顺因果/时间顺序（Step 3），替换模糊情绪词（Step 4），然后放下屏幕脱稿重述一遍。",
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== Day 1 语音稿四步初筛报告（共 {d['char_count']} 字 · {d['sentence_count']} 句）===",
            f"1) 口头禅命中：{d['step1_fillers']['total_hits']} 次（每百字 {d['step1_fillers']['per_100_chars']} 次） -> {d['step1_fillers']['breakdown'] or '无'}",
            f"2) 超 45 字过长句：{len(d['step2_long_sentences_over_45_chars'])} 句 | 相邻重复词：{d['step2_immediate_repetitions'] or '无'}",
        ]
        if d["step4_vague_emotion_upgrades"]:
            lines.append("4) 模糊情绪词精准升级建议：")
            for k, alts in d["step4_vague_emotion_upgrades"].items():
                lines.append(f"   - “{k}” → 可按真实体感细分为：{' / '.join(alts)}")
        else:
            lines.append("4) 模糊情绪词：未检出常见笼统情绪词。")
        lines.append(f"\n【去口头禅初稿预览】\n  {d['auto_trimmed_preview']}")
        lines.append(f"\n【下一步】{d['next_action']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_structure(args: argparse.Namespace) -> None:
    fw = STRUCTURES[args.framework]
    occasion_note = (
        "正式场合（汇报/演讲/培训/客户）：优先确保信息准确、逻辑严密与单位时间表达效率，开场前 2 句给清晰锚点。"
        if args.occasion == "formal"
        else "非正式场合（亲友闲聊/家庭沟通）：切忌照搬职场汇报腔！先给情绪价值与共情回应，再自然带出核心内容。"
    )
    payload = {
        "framework": args.framework,
        "framework_name": fw["name"],
        "occasion": args.occasion,
        "topic": args.topic,
        "occasion_guidance": occasion_note,
        "outline": fw["slots"],
        "nber_reminder": "NBER 33662 实证：说得多（词数）与带队效果无显著关联；在讲完核心骨架后预留 1–2 个开放式提问，把单向播报转为多轮交流。",
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== Day 4 结构化表达骨架：{d['framework_name']} ===",
            f"主题：{d['topic']}  |  场合：{d['occasion']}",
            f"场合策略：{d['occasion_guidance']}\n",
            "【推荐表达骨架】",
        ]
        lines.extend(f"  {s}" for s in d["outline"])
        lines.append(f"\n【NBER 33662 交互加成】{d['nber_reminder']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_ai_coach(args: argparse.Namespace) -> None:
    if args.mode == "all":
        selected = list(AI_COACH_PROMPTS.values())
    else:
        selected = [AI_COACH_PROMPTS[args.mode]]

    topics = []
    if args.draw_topics > 0:
        rng = random.Random(args.seed) if args.seed is not None else random.Random()
        k = min(args.draw_topics, len(IMPROMPTU_TOPICS))
        topics = rng.sample(IMPROMPTU_TOPICS, k)

    payload = {
        "mode": args.mode,
        "prompts": selected,
        "anti_dependency_protocol": [
            "1. 语音裸聊，不要提前写稿或刻意修饰，真实暴露问题。",
            "2. 细读 AI 的修改原因：为什么调句序？为什么删内容？为什么换词？",
            "3. 看完立刻关掉屏幕，凭自己的理解脱稿重新讲一遍。",
            "4. 保持独立判断：不盲从失真或丧失个人风格的改写。",
        ],
        "drawn_impromptu_topics": topics,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== Day 5 AI 免费表达教练指令集（模式：{d['mode']}）===\n"]
        for p in d["prompts"]:
            lines.append(f"【{p['title']}】")
            lines.append(f"  {p['prompt']}\n")
        if d["drawn_impromptu_topics"]:
            lines.append("【本次抽取的即兴演练话题（每次仅练 1 题，答完让 AI 追问点评）】")
            for idx, t in enumerate(d["drawn_impromptu_topics"], 1):
                lines.append(f"  {idx}. [{t['category']}] {t['topic']}")
            lines.append("")
        lines.append("【反依赖铁律】")
        lines.extend(f"  {r}" for r in d["anti_dependency_protocol"])
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_audit(args: argparse.Namespace) -> None:
    try:
        vals = [int(x.strip()) for x in args.scores.split(",") if x.strip()]
    except ValueError:
        print("Error: --scores must be 9 comma-separated integers (1-5)", file=sys.stderr)
        sys.exit(2)
    if len(vals) != 9 or any(v < 1 or v > 5 for v in vals):
        print("Error: --scores must contain exactly 9 integers between 1 and 5", file=sys.stderr)
        sys.exit(2)

    scored = []
    for item, score in zip(AUDIT_ITEMS, vals):
        scored.append({
            "id": item["id"],
            "name": item["name"],
            "score": score,
            "prescription": item["prescription"],
        })
    total = sum(vals)
    avg = round(total / 9.0, 2)
    top_weaknesses = sorted(scored, key=lambda x: (x["score"], int(x["id"])))[:3]

    payload = {
        "total_score_out_of_45": total,
        "average_out_of_5": avg,
        "items": scored,
        "priority_weaknesses": top_weaknesses,
        "next_week_validation": [
            "1. 重录 Day 1 同题并与首日录音并排对比（逻辑 / 用词 / 流畅 / 完整性）。",
            "2. 抽取 1 个零准备陌生话题做 2 分钟即兴表达，验证新习惯迁移。",
            "3. 启动长期 8 习惯：每日读 30m / 朗读 10m / 复述 1 篇 / 写日记 / 积精准词 / 脱稿表达 / 每周回听录音 / 跨界交流。",
        ],
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== Day 7 表达体检 9 项评分报告（总分：{d['total_score_out_of_45']} / 45 · 均分：{d['average_out_of_5']} / 5）===\n",
            "【9 项逐条得分】",
        ]
        for it in d["items"]:
            bar = "★" * it["score"] + "☆" * (5 - it["score"])
            lines.append(f"  {it['id']}. {it['name']:<12} {bar} ({it['score']}/5)")
        lines.append("\n【下周最优先攻坚 Top 3 短板与处方】")
        for idx, w in enumerate(d["priority_weaknesses"], 1):
            lines.append(f"  #{idx} [{w['name']} · {w['score']}/5] → {w['prescription']}")
        lines.append("\n【收官验证与长期习惯】")
        lines.extend(f"  {s}" for s in d["next_week_validation"])
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expression_sprint_cli.py",
        description="7 天清晰表达训练系统实战工具（@YsfPPoc · 纯 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="查看第 1–7 天（或全套）30 分钟训练计划")
    p_plan.add_argument("--day", default="all", help="1..7 或 all")
    p_plan.add_argument("--json", action="store_true")
    p_plan.set_defaults(func=cmd_plan)

    p_clean = sub.add_parser("clean-draft", help="Day 1 语音转写稿自动化体检（口头禅/过长句/重复词/模糊情绪升级）")
    p_clean.add_argument("--text", default="", help="直接传入语音转写中文文本")
    p_clean.add_argument("--file", default="", help="或传入文本文件路径")
    p_clean.add_argument("--json", action="store_true")
    p_clean.set_defaults(func=cmd_clean_draft)

    p_struct = sub.add_parser("structure", help="Day 4 按 5 大表达结构与正式/非正式场合生成即用表达骨架")
    p_struct.add_argument(
        "--framework",
        default="conclusion-first",
        choices=["conclusion-first", "prep", "chronological", "cause-effect", "categorical"],
    )
    p_struct.add_argument("--occasion", default="formal", choices=["formal", "informal"])
    p_struct.add_argument("--topic", default="我的核心表达主题", help="要讲述的主题")
    p_struct.add_argument("--json", action="store_true")
    p_struct.set_defaults(func=cmd_structure)

    p_ai = sub.add_parser("ai-coach", help="Day 5 导出原版 AI 表达教练 5 条指令并随机抽取即兴练习题")
    p_ai.add_argument("--mode", default="all", choices=["all", "diagnose", "polish", "logic", "styles", "impromptu"])
    p_ai.add_argument("--draw-topics", type=int, default=0, help="随机抽取 N 道即兴练习题（0-15）")
    p_ai.add_argument("--seed", type=int, default=None, help="可选随机种子（用于可复现抽题）")
    p_ai.add_argument("--json", action="store_true")
    p_ai.set_defaults(func=cmd_ai_coach)

    p_aud = sub.add_parser("audit", help="Day 7 九项表达体检打分并生成 Top 3 短板处方")
    p_aud.add_argument("--scores", required=True, help="9 个 1–5 整数（英文逗号分隔），对应体检第 1–9 项")
    p_aud.add_argument("--json", action="store_true")
    p_aud.set_defaults(func=cmd_audit)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
