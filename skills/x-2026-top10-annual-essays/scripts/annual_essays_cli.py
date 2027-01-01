#!/usr/bin/env python3
"""
2026 年度 X 十大爆款长文实战 CLI (x-2026-top10-annual-essays)
Pure Python 3 stdlib · Zero third-party dependencies · Supports --json everywhere.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
REFS_DIR = SKILL_ROOT / "references"
ORIGINALS_DIR = REFS_DIR / "originals"

ARTICLES: list[dict[str, Any]] = [
    {
        "num": "01",
        "pillar": "pillar-1",
        "author": "Dan Koe (@thedankoe)",
        "title_zh": "如何在一天内重启你的人生",
        "title_en": "How to fix your entire life in 1 day",
        "date": "2026-01-12",
        "views": "5.44 亿",
        "bookmarks": "148.5 万",
        "url": "https://x.com/thedankoe/status/2010751592346030461",
        "core": "放弃意志力硬扛（二阶改变），先重塑身份认同（一阶改变），通过反愿景+一天重启协议+人生游戏化6组件切断潜意识自我保护循环。",
        "goals": ["life-reset", "habits", "clarity"],
        "first_30m": "拿出纸笔，完成 Dan Koe 清晨挖掘中的 4 个痛点问 + 写下你 5 年后最窒息的“普通周二”（反愿景），并在手机设好今日 6 个整点打断闹钟。",
        "original_file": "01_dan_koe_fix_life_1_day.md",
    },
    {
        "num": "02",
        "pillar": "pillar-1",
        "author": "The Fisherman (@Thefishermanm)",
        "title_zh": "现实的 7 个层级",
        "title_en": "Os 7 Níveis da Realidade",
        "date": "2026-12-10",
        "views": "9,242 万",
        "bookmarks": "3.58 万",
        "url": "https://x.com/Thefishermanm/status/2131059947295162769",
        "core": "把清醒度拆为剧本→裂缝→质疑者→系统架构→镜子→滤镜→孩子 7 层；核心警句：每一层最危险的陷阱看起来都像进步。",
        "goals": ["clarity", "life-reset"],
        "first_30m": "针对今天最困扰你的一件事，填写“纯事实 / 大脑编的故事 / 替代解释”三栏表，并检查自己是否掉进了麻醉、甩锅或毒鸡汤陷阱。",
        "original_file": "02_fisherman_7_levels_reality.md",
    },
    {
        "num": "03",
        "pillar": "pillar-1",
        "author": "Alexei (@alexeixbt)",
        "title_zh": "神经可塑性：重复如何悄然决定你成为谁",
        "title_en": "Neuroplasticity: How Repetition Quietly Decides Who You Become",
        "date": "2026-08-08",
        "views": "9,723 万",
        "bookmarks": "11.30 万",
        "url": "https://x.com/alexeixbt/status/2086051211271196886",
        "core": "赫布定律+aMCC 刻意摩擦（难受本身就是意志力生长机制）+ 运动释放乙酰胆碱开启可塑性窗口 + 睡眠固化突触。",
        "goals": ["habits", "life-reset"],
        "first_30m": "选定 1 件每天仅需 5 分钟、但你内心抗拒的高价值刻意摩擦动作；深度练习前先做 5 分钟高心率活动，今晚死守 7.5 小时睡眠固化。",
        "original_file": "03_alexei_neuroplasticity_rewire_brain.md",
    },
    {
        "num": "04",
        "pillar": "pillar-2",
        "author": "Matt Shumer (@mattshumer_)",
        "title_zh": "大事正在发生",
        "title_en": "Something Big Is Happening",
        "date": "2026-02-10",
        "views": "8,843 万",
        "bookmarks": "17.84 万",
        "url": "https://x.com/mattshumer_/status/2021256989876109403",
        "core": "把 2026 年 2 月 AI 拐点比作 2020 年 2 月疫情前夜；METR 自主任务时长每 4-7 个月翻倍，倡议立刻用付费旗舰模型切入核心工作、每天 1 小时主动构建。",
        "goals": ["ai-career", "2027-strategy"],
        "first_30m": "切到最新旗舰推理模型，把你本周最核心的一份真实文档/报表/代码任务交给它端到端跑一遍，并安排固定每日 1 小时 AI 构建时段。",
        "original_file": "04_matt_shumer_something_big.md",
    },
    {
        "num": "05",
        "pillar": "pillar-2",
        "author": "Citrini Research (@citrini)",
        "title_zh": "2028 全球智能危机",
        "title_en": "The 2028 Global Intelligence Crisis",
        "date": "2026-02-22",
        "views": "1,091 万",
        "bookmarks": "2.01 万",
        "url": "https://x.com/citrini/status/2025668400396349476",
        "core": "2028 左尾情景压力测试：幽灵 GDP、智能替代螺旋、零摩擦代理消灭中介/按席位 SaaS、$2.5T 私募债与 $13T 优质房贷传导链。",
        "goals": ["macro-risk", "ai-career", "2027-strategy"],
        "first_30m": "运行 `ai-stress-test` 审计你的岗位和持仓：标出所有依赖“按席位收费”或“人类懒惰摩擦租金”的收入来源，核查 6-12 个月现金流安全垫。",
        "original_file": "05_citrini_2028_intelligence_crisis_full.md",
    },
    {
        "num": "06",
        "pillar": "pillar-2",
        "author": "BeaverD (@beaverd)",
        "title_zh": "德勤：蔓延全美的 740 亿美元毒瘤",
        "title_en": "Deloitte, a $74 billion cancer metastasized across America",
        "date": "2026-01-19",
        "views": "4,900 万",
        "bookmarks": "2.15 万",
        "url": "https://x.com/beaverd/status/2013366996180574446",
        "core": "X 百万美元长文大赛总冠军：自建 6 亿行公开政府发票库起底德勤 $40B 合同 + $34B 损失与“合法旋转门”，示范独立数据调查范式。",
        "goals": ["data-investigation", "macro-risk"],
        "first_30m": "锁定一个行业黑箱，找到可合法下载的公开招标/财报/裁判 CSV 数据集，用脚本做实体聚合 + 关键人履历时间线交叉印证。",
        "original_file": "06_beaverd_deloitte_74b_cancer.md",
    },
    {
        "num": "07",
        "pillar": "pillar-2",
        "author": "Mustafa Suleyman (@mustafasuleyman)",
        "title_zh": "2027 年 AI 的 15 条预测",
        "title_en": "15 Predictions for AI in 2027",
        "date": "2026-12-29",
        "views": "1,781 万",
        "bookmarks": "5.72 万",
        "url": "https://x.com/mustafasuleyman/status/2137942334503370810",
        "core": "微软 AI CEO 逐条拆解 2027：100x 算力鸿沟、RSI、KYC 准入、AI 诊断 80% vs 47%、10 万+ 人形机器人、SSA 失控风险、2027.8 知识任务自动化与 Token 税。",
        "goals": ["2027-strategy", "ai-career", "macro-risk"],
        "first_30m": "对照 15 条预测画出你的“2027 变廉价 vs 更稀缺”双栏表：砍掉在变廉价区的长期投入，重仓稀缺验证权/物理资产/跨界整合。",
        "original_file": "07_mustafa_suleyman_15_predictions_2027.md",
    },
    {
        "num": "08",
        "pillar": "pillar-2",
        "author": "Satya Nadella (@satyanadella)",
        "title_zh": "生者的黄金时代",
        "title_en": "A Golden Age for the Living",
        "date": "2026-12-27",
        "views": "763 万",
        "bookmarks": "3.50 万",
        "url": "https://x.com/satyanadella/status/2137211713187713495",
        "core": "以文艺复兴史对照 AI 时代，提出 5 大准则：缩短滞后（双前沿）、以真实结果而非跑分衡量、把 Agent 视作内部人风险并保留人类权威与急停闸、打造能学习的制度、跨国底线外交。",
        "goals": ["2027-strategy", "ai-career", "clarity"],
        "first_30m": "检查你工作流中的每一个 AI Agent：它是否具备最小权限、人类可读审计日志与一键急停闸？把你的工作重心从“看跑分”切到“重构真实业务交付物”。",
        "original_file": "08_satya_nadella_golden_age_living.md",
    },
    {
        "num": "09",
        "pillar": "pillar-3",
        "author": "Addy Osmani (@addyosmani)",
        "title_zh": "如何把大工程交给 Claude Code",
        "title_en": "How to hand Claude Code bigger work",
        "date": "2026-12-26",
        "views": "163 万",
        "bookmarks": "1.44 万",
        "url": "https://x.com/addyosmani/status/2136723307953262903",
        "core": "12 招大工程实战指南：/run-skill-generator 自验证、给大问题与量化数字、先反向面试、双 Subagent 证伪、Stop Hook、CLAUDE.md <200行、autoMode+硬权限、云端/定时杂活、/ship、最难回滚清单。",
        "goals": ["claude-code"],
        "first_30m": "在当前仓库跑一次 `/run-skill-generator` 固化启动与 `/verify` 流程，并把测试命令接入 `.claude/settings.json` 的 `Stop` Hook。",
        "original_file": "09_addy_osmani_large_projects_claude_code.md",
    },
    {
        "num": "10",
        "pillar": "pillar-3",
        "author": "Boris Cherny (@bcherny)",
        "title_zh": "Claude Code 创始人 2026 年终工作流",
        "title_en": "How the Claude Code Creator Uses Claude Code Today (Dec 2026)",
        "date": "2026-12-23",
        "views": "1,331 万",
        "bookmarks": "17.26 万",
        "url": "https://x.com/bcherny/status/2135821781680509089",
        "core": "从本地多 worktree 进化到 95% 云端 Claude Projects + Auto Mode + 定时 Routines（388 PR / 180 合并）+ PRODUCT/DESIGN/SECURITY.md 工程宪章 + 量化目标与 Walkthrough 解释产物。",
        "goals": ["claude-code"],
        "first_30m": "在仓库补齐 `PRODUCT.md` / `DESIGN.md` / `SECURITY.md` 原则骨架，把 1 项反复出现的枯燥杂活配置为云端定时任务。",
        "original_file": "10_boris_cherny_claude_code_workflow.md",
    },
]


def _emit(data: Any, as_json: bool, formatter) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(formatter(data))


def cmd_recommend(args: argparse.Namespace) -> None:
    goal = args.goal
    if goal == "all":
        matched = ARTICLES
    else:
        matched = [a for a in ARTICLES if goal in a["goals"]]
    payload = {
        "goal": goal,
        "count": len(matched),
        "recommended": [
            {
                "num": a["num"],
                "author": a["author"],
                "title_zh": a["title_zh"],
                "views": a["views"],
                "core": a["core"],
                "first_30m": a["first_30m"],
                "url": a["url"],
            }
            for a in matched
        ],
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 2026 年度长文路由推荐（目标：{d['goal']} · 命中 {d['count']} 篇）===\n"]
        for item in d["recommended"]:
            lines.append(f"[#{item['num']}] {item['title_zh']} — {item['author']}（{item['views']} 浏览）")
            lines.append(f"  核心框架：{item['core']}")
            lines.append(f"  今日 30 分钟起步：{item['first_30m']}")
            lines.append(f"  原文链接：{item['url']}\n")
        return "\n".join(lines).rstrip()

    _emit(payload, args.json, fmt)


def cmd_life_reset(args: argparse.Namespace) -> None:
    mode = args.mode
    if mode == "1-day":
        payload = {
            "mode": "1-day",
            "source": "#01 Dan Koe — How to fix your entire life in 1 day",
            "phases": {
                "morning_14_questions": [
                    "1. 我已经学会容忍的、沉闷而持续的不满是什么？",
                    "2. 过去一年我反复抱怨却从未真正改变的 3 件事是什么？",
                    "3. 针对每个抱怨：外人只看我行动不听我说话，会推断我真想要什么？",
                    "4. 关于当下生活，有什么真相是我绝不敢向我敬重的人坦白的？",
                    "5. [反愿景] 若 5 年一切不变，详细写出一个普通周二（醒来→睡前）？",
                    "6. [反愿景] 若 10 年仍不变，错过了什么、关上了哪些门？",
                    "7. [反愿景] 走完“安全版人生”到生命尽头，最大代价是什么？",
                    "8. [反愿景] 现实中谁已活成这个让你窒息的未来？想到变成他有何生理反应？",
                    "9. [反愿景] 要改变必须放弃哪种旧身份？社交代价是什么？",
                    "10. [反愿景] 停留在原地最令人尴尬的真实借口是什么？",
                    "11. [反愿景] 如果现状是一种自我保护，我在保护什么？代价是什么？",
                    "12. [愿景MVP] 暂忘是否现实：3 年后理想生活的一个普通周二是怎样的？",
                    "13. [愿景MVP] 写出新身份声明：I am the type of person who...",
                    "14. [愿景MVP] 如果我已是那个人，本周立刻会做哪一件具体行动？",
                ],
                "daytime_6_alarms": [
                    {"time": "11:00", "question": "我现在做这件事，真正是在逃避什么？"},
                    {"time": "13:30", "question": "如果过去 2 小时拍成纪录片，观众会认为我最想要什么？"},
                    {"time": "15:15", "question": "我此刻在走向我讨厌的人生，还是我想要的人生？"},
                    {"time": "17:00", "question": "我此刻正在假装不重要的那件最重要的事是什么？"},
                    {"time": "19:30", "question": "今天哪件事是为了保护旧身份，而非真心想做？"},
                    {"time": "21:00", "question": "今天什么时候感觉最鲜活？什么时候感觉最行尸走肉？"},
                ],
                "evening_7_synthesis": [
                    "1. 困在原地的最真实根因是什么？",
                    "2. 准确命名你内在真正的敌人（非外部借口）。",
                    "3. 一句话压缩反愿景（读完需有生理厌恶感）。",
                    "4. 一句话压缩愿景 MVP。",
                    "5. 1 年主线目标（1 年后必须为真的一件事）。",
                    "6. 1 个月 Boss 战（未来 30 天必须交付的一件事）。",
                    "7. 明日 2–3 个锁定时段推进动作（Daily Levers）。",
                ],
                "video_game_6_components": {
                    "Vision": "How you win（正向引力）",
                    "Anti-Vision": "What's at stake（赌注与底线）",
                    "1-Year Goal": "The Mission（年度唯一主线）",
                    "1-Month Project": "The Boss Fight（30 天硬交付）",
                    "Daily Levers": "The Quests（每日 2–3 关键动作）",
                    "Constraints": "The Rules（不可逾越的规则边界）",
                },
            },
        }
    elif mode == "7-day":
        payload = {
            "mode": "7-day",
            "source": "#02 The Fisherman — Os 7 Níveis da Realidade",
            "days": [
                {"day": 1, "level": "L1 剧本 (O Roteiro)", "trap": "正常感/从众", "task": "识别 5 个继承来的习惯，今天刻意改动其中 1 个并观察不适感。"},
                {"day": 2, "level": "L2 裂缝 (A Fresta)", "trap": "用噪音/刷手机麻醉", "task": "感到空虚想拿手机时，强制静坐 10 分钟；自问：我想做，还是需要噪音？"},
                {"day": 3, "level": "L3 质疑者 (O Questionador)", "trap": "换一种新盲从", "task": "对今天最笃信的 1 个观点做诚实 3 问：谁获利？我能亲证什么？何事能证伪我？"},
                {"day": 4, "level": "L4 系统架构 (A Arquitetura)", "trap": "永远甩锅系统", "task": "做 24 小时输入审计：记录食物、音乐/噪音、屏幕时长、新闻与其后的情绪波动。"},
                {"day": 5, "level": "L5 镜子 (O Espelho)", "trap": "退回 L4 逃避责任", "task": "在模式本拆解 1 个反复踩坑的关系/工作困境（责任 ≠ 自责）。"},
                {"day": 6, "level": "L6 滤镜 (O Filtro)", "trap": "全能控制/有毒正能量", "task": "对今天 1 件烦心事写三栏表：纯事实 | 大脑编的故事 | 至少 2 个替代故事。"},
                {"day": 7, "level": "L7 孩子 (A Criança)", "trap": "灵性逃避包装成超然", "task": "20 分钟无目的、不拍照、不打卡、不带优化意识的纯粹在场体验。"},
            ],
        }
    else:
        payload = {
            "mode": "neuroplasticity",
            "source": "#03 Alexei — Neuroplasticity: How Repetition Quietly Decides Who You Become",
            "daily_protocol": [
                {"step": "1. 激活化学开关（乙酰胆碱）", "action": "深度思考或核心技能练习前，先做 5–10 分钟中高强度身体活动，激活基底核释放乙酰胆碱与去甲肾上腺素。"},
                {"step": "2. 喂养 aMCC（刻意摩擦）", "action": "每天安排 1 件你真心不想做但有益的高摩擦动作（仅 5–15 分钟）；牢记“难受本身就是生长机制”。"},
                {"step": "3. 进入挣扎区（Lara Boyd）", "action": "刻意把训练难度调至略高于舒适区（出错率 15–25%），舒适重复不改写突触结构。"},
                {"step": "4. 频率胜过时长", "action": "每天 5 分钟高频触发，彻底取代周末 3 小时突击。"},
                {"step": "5. 瞬间截断反刍", "action": "察觉自己在循环焦虑/抱怨时立即物理起身换场景，防止赫布定律加粗负向回路。"},
                {"step": "6. 睡眠批量保存", "action": "死守 7–8 小时高质量睡眠——突触重连在睡眠中固化，熬夜等于白练。"},
            ],
        }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 实操协议：{d['mode']}（来源：{d['source']}）===\n"]
        if d["mode"] == "1-day":
            p = d["phases"]
            lines.append("【Part 1 · 清晨心理挖掘 14 问】")
            lines.extend(f"  {q}" for q in p["morning_14_questions"])
            lines.append("\n【Part 2 · 白天 6 个模式打断闹钟】")
            lines.extend(f"  - {a['time']}：{a['question']}" for a in p["daytime_6_alarms"])
            lines.append("\n【Part 3 · 夜晚 7 项整合】")
            lines.extend(f"  {q}" for q in p["evening_7_synthesis"])
            lines.append("\n【人生游戏化 6 组件】")
            lines.extend(f"  - {k}: {v}" for k, v in p["video_game_6_components"].items())
        elif d["mode"] == "7-day":
            for item in d["days"]:
                lines.append(f"Day {item['day']} · {item['level']}（防陷阱：{item['trap']}）")
                lines.append(f"  练习：{item['task']}\n")
        else:
            for item in d["daily_protocol"]:
                lines.append(f"{item['step']}")
                lines.append(f"  执行：{item['action']}\n")
        return "\n".join(lines).rstrip()

    _emit(payload, args.json, fmt)


def cmd_ai_stress_test(args: argparse.Namespace) -> None:
    friction = max(1, min(5, args.friction_rent))
    moat = max(1, min(5, args.accountability_moat))
    runway = max(0, args.runway_months)
    ai_hours = max(0.0, args.daily_ai_hours)

    # Risk score (0-100, higher = more exposed to 2027-2028 displacement spiral)
    friction_pts = friction * 10           # max 50
    moat_gap_pts = (6 - moat) * 6          # 6..30
    runway_gap_pts = 12 if runway < 6 else (6 if runway < 12 else 0)
    ai_gap_pts = 8 if ai_hours < 0.5 else (4 if ai_hours < 1.0 else 0)
    risk_score = min(100, friction_pts + moat_gap_pts + runway_gap_pts + ai_gap_pts)

    if risk_score >= 70:
        tier = "HIGH（高敞口：强依赖人类摩擦租金/单一席位，需立即启动转型）"
    elif risk_score >= 45:
        tier = "MEDIUM（中敞口：18 个月能力拐点内有结构性挤压，需加速向第二前沿迁移）"
    else:
        tier = "RESILIENT（较强韧性：已具备问责护城河/AI 构建习惯/现金流垫）"

    actions = []
    if friction >= 4:
        actions.append("[#05 Citrini] 拆解你当前收入中依赖“按席位/信息差/中介摩擦”的部分，90 天内切向“按业务结果交付”或“自有数据/流程资产”。")
    if moat <= 2:
        actions.append("[#08 Nadella & #07 Suleyman] 补建不可外包的权威护城河：客户最终问责、复杂跨方信任、线下物理/合规闭环，或对 AI Agent 的外部审计与控制权。")
    if runway < 12:
        actions.append(f"[#04 Shumer & #05 Citrini] 当前流动性安全垫 {runway} 个月低于 12 个月建议线：暂停高杠杆固定债务扩张，逐步补足 6–12 个月刚性储备。")
    if ai_hours < 1.0:
        actions.append(f"[#04 Shumer] 当前日均 AI 主动构建 {ai_hours}h < 1.0h：立刻切付费旗舰模型，每天留 1 小时用真实业务交付倒逼工作流重构（Nadella 第二前沿）。")
    if not actions:
        actions.append("[#07 Suleyman & #08 Nadella] 保持每日 1h+ 深度构建，向“AI 调度者 + 结果问责人”持续复利，同时追踪 2027 算力/合规/实体赛道稀缺机会。")

    payload = {
        "role": args.role,
        "inputs": {
            "friction_rent_1_to_5": friction,
            "accountability_moat_1_to_5": moat,
            "runway_months": runway,
            "daily_ai_hours": ai_hours,
        },
        "risk_score_0_to_100": risk_score,
        "tier": tier,
        "timeline_calibration": {
            "task_automation_horizon": "2027 年 8 月左右覆盖多数纯电脑知识任务（Suleyman #07）",
            "job_displacement_horizon": "完整岗位出清拉长至 5 年+（Suleyman #07），但白领消费与金融传导风险需提前演练（Citrini #05）",
            "capability_doubling": "METR 自主任务时长每 4–7 个月翻倍（Shumer #04）",
        },
        "priority_actions": actions,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== 2027–2028 AI 抗冲击压力测试（角色：{d['role']}）===",
            f"综合风险分：{d['risk_score_0_to_100']} / 100  |  评级：{d['tier']}",
            f"输入维度：摩擦租金依赖={friction}/5 · 权威/问责护城河={moat}/5 · 现金垫={runway}个月 · 日均AI构建={ai_hours}h\n",
            "【时间轴校准（#04 / #05 / #07）】",
            f"  - 任务级自动化：{d['timeline_calibration']['task_automation_horizon']}",
            f"  - 岗位级演化：{d['timeline_calibration']['job_displacement_horizon']}",
            f"  - 能力斜率：{d['timeline_calibration']['capability_doubling']}\n",
            "【优先动作清单】",
        ]
        lines.extend(f"  {i}. {a}" for i, a in enumerate(d["priority_actions"], 1))
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_big_work_plan(args: argparse.Namespace) -> None:
    project = args.project
    metric = args.metric or "全部测试与真实应用启动均通过，且关键性能/功能指标可量化对照"
    risk = args.risk
    mode = args.mode

    interview_prompt = (
        f"我要在当前仓库完成【{project}】，目标验收指标为：{metric}。"
        "在写任何计划或代码前，先通读相关代码并做一次 Blind Spot Pass（指出我不知道自己不知道的盲区），"
        "然后逐个向我反向提问——每次只问 1 个会实质改变设计的问题，并附带你的最佳猜测。无关紧要的细节不要问，问完后汇总我们的决策。"
    )
    execution_prompt = (
        f"目标：{project}。硬验收标准：{metric}。实现路径由你自主决定，请输出优化/改动前后的实测对照数据。"
        "过程中持续维护一份 implementation-notes.md：如果被迫偏离原定方案，选择更安全选项并写明改动内容与原因后继续推进。"
    )
    adversarial_prompt = (
        "请启动两个隔离 Subagent：Subagent A 列出本次改动所有潜在缺陷与边界崩溃风险；"
        "Subagent B 在全新上下文中亲自运行代码尝试逐条证伪 A 的结论，最后只向我汇报经实跑存活的问题及复现命令。"
    )
    prereview_prompt = (
        "在我读代码之前，请先回答：1) 哪几处改动如果错了最难回滚？2) 每一项改动你跑了什么命令来验证？"
        "3) 有哪些内容你没有验证？4) 你在实现中做了哪些需要我知晓的自主决策？"
    )
    stop_hook_json = {
        "hooks": {
            "Stop": [
                {
                    "hooks": [
                        {
                            "type": "command",
                            "command": "npm test >&2 || { echo 'Tests failed'; exit 2; }",
                        }
                    ]
                }
            ]
        }
    }
    auto_mode_json = {
        "autoMode": {
            "soft_deny": [
                "$defaults",
                "Deleting production data, migrations, or billing/auth secrets",
            ],
            "allow": [
                "$defaults",
                "Running local test suite, linter, and dev server health checks",
            ],
        }
    }

    guardrails = [
        "【#09 Tip 1】首次运行 `/run-skill-generator` 固化启动与 `/verify` 流程，人工审阅后入库。",
        "【#09 Tip 6】将核心快速测试接入仓库 `.claude/settings.json` 的 `Stop` Hook（防连续 8 次拦截死循环）。",
        "【#09 Tip 7 & #10】保持 `CLAUDE.md` < 200 行（定期 `/doctor prompt-audit CLAUDE.md`），并维护 `PRODUCT.md` / `DESIGN.md` / `SECURITY.md`。",
        "【#09 Tip 8】`autoMode` 写入 `~/.claude/settings.json` 并保留 `$defaults`；绝不可改目录在仓库 `.claude/settings.json` 叠加 `Edit(<path>/**)` 硬拒绝。",
    ]
    if risk == "high":
        guardrails.append("【高风险加码】开启双 Subagent 对抗证伪（并发/竞态问题先 TLA+ 建模）；严禁开启 GitHub Auto-Merge，人工重点审鉴权/计费/删数据/迁移。")
    if mode == "cloud":
        guardrails.append("【#09 Tip 9–11 & #10 云端模式】将自然语言红线同步写入根 `CLAUDE.md`；使用 Claude Projects 调度云端会话；建 PR 后开启 Auto-Fix，并把高频清理设为 Scheduled Cloud Routine。")
    else:
        guardrails.append("【#09 Tip 9–11 本地模式】先跑 `git status` 检查临时文件与密钥后再执行 `/ship`；离开桌面可用 `/rc` 手机监控或 `Continue in cloud` 无缝迁移云端。")

    payload = {
        "project": project,
        "metric": metric,
        "risk": risk,
        "mode": mode,
        "prompts": {
            "1_interview_and_blind_spot": interview_prompt,
            "2_outcome_driven_execution": execution_prompt,
            "3_adversarial_falsification": adversarial_prompt,
            "4_pre_review_hardest_to_undo": prereview_prompt,
        },
        "configs": {
            "repo_stop_hook": stop_hook_json,
            "user_auto_mode": auto_mode_json,
        },
        "guardrails": guardrails,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== Claude Code 大工程交付包：{d['project']}（risk={d['risk']} | mode={d['mode']}）===",
            f"量化验收指标：{d['metric']}\n",
            "【Prompt 1 · 开工前反向面试 + 盲区扫描（#09 Tip 4）】",
            d["prompts"]["1_interview_and_blind_spot"],
            "\n【Prompt 2 · 结果导向大任务 + implementation-notes.md（#09 Tip 2–4 & #10）】",
            d["prompts"]["2_outcome_driven_execution"],
            "\n【Prompt 3 · 双 Subagent 对抗证伪（#09 Tip 5）】",
            d["prompts"]["3_adversarial_falsification"],
            "\n【Prompt 4 · 审代码前必问“最难回滚清单”（#09 Tip 12）】",
            d["prompts"]["4_pre_review_hardest_to_undo"],
            "\n【工程护栏与落地清单】",
        ]
        lines.extend(f"  - {g}" for g in d["guardrails"])
        lines.append("\n【Stop Hook 示例（.claude/settings.json）】")
        lines.append(json.dumps(d["configs"]["repo_stop_hook"], ensure_ascii=False, indent=2))
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_lookup(args: argparse.Namespace) -> None:
    query = args.query.strip()
    if not query:
        print("Error: --query cannot be empty", file=sys.stderr)
        sys.exit(2)
    q_low = query.lower()
    art_filter = args.article.zfill(2) if args.article else None

    hits: list[dict[str, Any]] = []
    # 1. Search processed pillar docs + originals
    scan_files: list[Path] = []
    if not art_filter:
        for p in sorted(REFS_DIR.glob("*.md")):
            scan_files.append(p)
    if ORIGINALS_DIR.exists():
        for p in sorted(ORIGINALS_DIR.glob("*.md")):
            if art_filter and not p.name.startswith(f"{art_filter}_"):
                continue
            scan_files.append(p)

    for path in scan_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for idx, line in enumerate(text.splitlines(), 1):
            if q_low in line.lower():
                rel = path.relative_to(SKILL_ROOT).as_posix()
                hits.append({
                    "file": rel,
                    "line": idx,
                    "snippet": re.sub(r"\s+", " ", line).strip()[:220],
                })
                if len(hits) >= args.limit:
                    break
        if len(hits) >= args.limit:
            break

    payload = {
        "query": query,
        "article_filter": art_filter,
        "hit_count": len(hits),
        "hits": hits,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 离线全文检索：{d['query']}（过滤={d['article_filter'] or '全部'} · 命中 {d['hit_count']} 条）===\n"]
        if not d["hits"]:
            lines.append("未找到精确匹配，请尝试英文关键词或更短词根。")
        for h in d["hits"]:
            lines.append(f"- {h['file']}:L{h['line']}")
            lines.append(f"  {h['snippet']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="annual_essays_cli.py",
        description="2026 年度 X 十大爆款长文实战工具（零依赖 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_rec = sub.add_parser("recommend", help="按当前痛点路由到对应年度长文与 30 分钟起步动作")
    p_rec.add_argument(
        "--goal",
        default="all",
        choices=["all", "life-reset", "clarity", "habits", "ai-career", "macro-risk", "data-investigation", "2027-strategy", "claude-code"],
        help="目标场景",
    )
    p_rec.add_argument("--json", action="store_true", help="输出 JSON")
    p_rec.set_defaults(func=cmd_recommend)

    p_lr = sub.add_parser("life-reset", help="导出 Dan Koe 1 天重启 / Fisherman 7 天实验 / Alexei 神经重塑协议")
    p_lr.add_argument("--mode", default="1-day", choices=["1-day", "7-day", "neuroplasticity"])
    p_lr.add_argument("--json", action="store_true")
    p_lr.set_defaults(func=cmd_life_reset)

    p_st = sub.add_parser("ai-stress-test", help="综合 #04/#05/#07/#08 对岗位或商业模式做 2027–2028 AI 压力测试")
    p_st.add_argument("--role", default="knowledge-worker", help="职业或业务角色名称")
    p_st.add_argument("--friction-rent", type=int, default=3, help="收入对按席位/信息差/人类摩擦租金的依赖度 (1-5)")
    p_st.add_argument("--accountability-moat", type=int, default=3, help="客户最终问责/物理/信任/权威护城河强度 (1-5)")
    p_st.add_argument("--runway-months", type=int, default=6, help="高流动性现金流安全垫月数")
    p_st.add_argument("--daily-ai-hours", type=float, default=0.5, help="当前日均主动 AI 构建小时数")
    p_st.add_argument("--json", action="store_true")
    p_st.set_defaults(func=cmd_ai_stress_test)

    p_bw = sub.add_parser("big-work-plan", help="综合 #09 Addy Osmani + #10 Boris Cherny 生成 Claude Code 大工程执行规约包")
    p_bw.add_argument("--project", required=True, help="大工程任务名称")
    p_bw.add_argument("--metric", default="", help="量化验收指标（如：20,000 行导出 < 100ms）")
    p_bw.add_argument("--risk", default="medium", choices=["low", "medium", "high"])
    p_bw.add_argument("--mode", default="cloud", choices=["local", "cloud"])
    p_bw.add_argument("--json", action="store_true")
    p_bw.set_defaults(func=cmd_big_work_plan)

    p_lk = sub.add_parser("lookup", help="在 10 篇深加工文档与 36,294+ 词原始语料库中离线检索关键词")
    p_lk.add_argument("--query", required=True, help="检索关键词（中/英均可）")
    p_lk.add_argument("--article", default="", help="可选：限定文章编号 01..10")
    p_lk.add_argument("--limit", type=int, default=12, help="最大返回条数")
    p_lk.add_argument("--json", action="store_true")
    p_lk.set_defaults(func=cmd_lookup)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
