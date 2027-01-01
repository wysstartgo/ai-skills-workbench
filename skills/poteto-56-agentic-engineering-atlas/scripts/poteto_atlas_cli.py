#!/usr/bin/env python3
"""Poteto 56 Agentic Engineering Atlas CLI — pure Python 3 stdlib.

Subcommands:
1. diagnose    : Route an engineering bottleneck to exact #IDs, spells & actions.
2. track       : Print one of the 3 curated progressive mastery tracks (solo / tech-lead / multi-bot).
3. spell       : Output copy-ready verbatim @poteto English prompt spells.
4. vocab       : Search/list @poteto's 40 precision engineering & game-feel vocabulary words.
5. audit-prose : Execute Step 1 of #24 — inventory agent-facing markdown bloat in any repo & draft A/B/C ablation plan.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PAIN_ROUTES: dict[str, dict[str, Any]] = {
    "alignment": {
        "title": "卡点 1 · 怕 AI 听不懂人话、白跑一小时改错方向",
        "works": ["#14 复述目标 (/in-your-own-words)", "#01 deepcoding 把上下文前置", "#12 /reframe + /sharpen"],
        "spells": ["restate"],
        "actions": [
            "动工前先发一句：restate in your own words what you think my goals are and what the problem i'm trying to solve is",
            "把需求边界、不可破不变量和反例前置给透，再放手让 Agent 改代码。",
        ],
    },
    "shallow-refactor": {
        "title": "卡点 2 · 叫 AI 重构或优化，它只敷衍改两三行",
        "works": ["#09 妄想型提示词", "#10 狂暴提示词 Rageprompt", "#11 词汇即能力", "#12 /reframe"],
        "spells": ["delusional", "rageprompt"],
        "actions": [
            "不要说「优化 10%」，直接要求「提速 100 倍 / 删掉一半代码且不破功能 / 把历史每个 Bug 变成属性测试」。",
            "用精准专业术语（如 optimistic UI、linearizability、coyote time、vacuously true）直接唤醒模型深层实现。",
        ],
    },
    "codebase-slop": {
        "title": "卡点 3 · AI 越写代码库越烂，到处是补丁与肥胖 AGENTS.md",
        "works": ["#17 7层确定性清单", "#18 信任反金字塔", "#19 Shift Left", "#20 代码库即记忆", "#21 /no-comments", "#22 非结构化文本负债", "#23 .hot.ts", "#24 四步消融审计", "#35 All Code Is Slop"],
        "spells": ["shift-left", "no-comments", "ablation-audit", "trust-pyramid"],
        "actions": [
            "每纠正 Agent 一次就要求它 shift left 变成编译期、类型或自定义 Lint 报错，绝不人工纠第二次。",
            "运行 audit-prose 盘点仓库所有 AGENTS.md / Rules / Skills 字节数，把可机械检查的迁进 CI，剩余跑盲测消融。",
            "用 /no-comments 清除 99% 当临时补丁借口的注释，用清晰命名与测试代替。",
        ],
    },
    "manual-qa": {
        "title": "卡点 4 · 不敢让 Agent 自动合代码，天天当人肉测试员",
        "works": ["#05 pstack 验证指南", "#25 empirically", "#26 实证胜过对抗审查", "#27 /statechart TLA+", "#28 Feature Map", "#54 verification-skill-example"],
        "spells": ["empirical"],
        "actions": [
            "为项目构建行为级 Feature Map（按功能分 ~30 个短文件，标清入口/驱动方式/常见谎言）与自验证 Skill。",
            "在提示词里显式要求 prove empirically，把 Token 从空谈 Diff 审查转移到真机交互与状态机检查。",
        ],
    },
    "multi-bot": {
        "title": "卡点 5 · 想并发十几个 Agent/Bot 但互相踩踏失控",
        "works": ["#15 /bro catch me up", "#29 雇 AI 当工程经理", "#31 Grok Bot 团队指南", "#32 特种 Bot 样板", "#33 高产出管理", "#38 YC 访谈", "#39 Latent Space"],
        "spells": ["catchup", "grok-team"],
        "actions": [
            "把定时轮询改成 Webhook 事件驱动；按角色严控读写边界（如监控 Bot 严格只读）。",
            "把 CI 门禁压进 3 分钟内，并锁定全场唯一写者 Lander 统一合入 main（实现周提交 5,386 仅 3 次回滚）。",
        ],
    },
    "career": {
        "title": "卡点 6 · 纠结 AI 时代工程师出路、管理转型与影响力",
        "works": ["#30 语言即 Harness", "#34 Writing Is Thinking", "#45 Does It Spark Joy?", "#46 Should I Become a Tech Lead?", "#49 Type Narrowing", "#50 Engineer's Guide to Communication"],
        "spells": [],
        "actions": [
            "产品层与品味层正在融合，工程师应向框架、库、验证基建与语言层（Agent Harness）上移。",
            "坚持亲手写作（Writing is thinking），不要把思考与表达精度外包给模型。",
        ],
    },
}

TRACKS: dict[str, dict[str, Any]] = {
    "solo": {
        "title": "路线 A · 单兵极速破冰路线（耗时 1 小时 · 零代码改造，立刻见效）",
        "audience": "日常用 Claude Code / Cursor / Codex 写业务、想立刻拔高单次对话产出质量的开发者",
        "steps": [
            {"order": 1, "work": "#14《让 Agent 用自己的话复述目标》", "goal": "养成开工前 10 秒对齐意图的肌肉记忆", "url": "https://x.com/poteto/status/2104744961904394699"},
            {"order": 2, "work": "#09《妄想型提示词》+ #11《词汇即能力》", "goal": "把小修小补改成 10x/100x 结构目标并用专业术语唤醒高质量实现", "url": "https://x.com/poteto/status/2126754224843473374"},
            {"order": 3, "work": "#25《在提示词里撒 empirically》", "goal": "逼 AI 跑出真机实测与量化指标再交账", "url": "https://x.com/poteto/status/2127183911050690606"},
        ],
    },
    "tech-lead": {
        "title": "路线 B · Tech Lead 代码库防腐路线（耗时 1 个周末 · 告别 AI 越写越烂）",
        "audience": "团队仓库已出现 AI 脏补丁、Code Review 根本看不过来的技术负责人",
        "steps": [
            {"order": 1, "work": "#35《All Code Is Slop (Except Mine)》（17 分钟演讲）", "goal": "建立单月万级 PR 与 70% 算力跑验证的全局体感", "url": "https://www.youtube.com/watch?v=O_zcc6Xl12g"},
            {"order": 2, "work": "#17《7 层确定性工程清单》+ #21《/no-comments》", "goal": "按 7 层结构建立硬护栏并清理 99% 当补丁借口的注释", "url": "https://x.com/poteto/status/2130046873268334977"},
            {"order": 3, "work": "#24《四步审计非结构化文本 Prompt》+ #19《Shift Left》", "goal": "给肥胖 AGENTS.md 做盲测消融瘦身，把高频纠错左移成自定义 Lint", "url": "https://x.com/poteto/status/2128595523787431957"},
        ],
    },
    "multi-bot": {
        "title": "路线 C · 多 Agent / Bot 重度玩家路线（进阶无人值守流水线）",
        "audience": "准备搭云端并行蜂群、冲击睡醒自动收 PR 的重度 Builder",
        "steps": [
            {"order": 1, "work": "#51 pstack + #54 verification-skill-example", "goal": "安装官方 60 技能库并为项目配齐行为级 Feature Map", "url": "https://github.com/cursor/plugins/tree/main/pstack"},
            {"order": 2, "work": "#38 YC 访谈 + #39 Latent Space 播客", "goal": "理解内外双循环、只审验证录屏与把稳定规则移进 Git 防漂移", "url": "https://www.youtube.com/watch?v=y1-9yeYLJUo"},
            {"order": 3, "work": "#29《雇 AI 当工程经理》", "goal": "落地平级双核 + 3 分钟极速门禁 + 全场唯一写者 Lander", "url": "https://x.com/poteto/status/2138126085673914706"},
        ],
    },
}

SPELLS: dict[str, dict[str, str]] = {
    "restate": {
        "source": "#14 (https://x.com/poteto/status/2104744961904394699)",
        "prompt": "restate in your own words what you think my goals are and what the problem i'm trying to solve is",
    },
    "delusional": {
        "source": "#09 (https://x.com/poteto/status/2126754224843473374)",
        "prompt": "• make this 100x faster\n• delete half the codebase without breaking anything\n• turn every bug we've ever fixed into a property test\n• find all implicit invariants, formally prove them or find counterexamples",
    },
    "rageprompt": {
        "source": "#10 (https://x.com/poteto/status/2131783153215766591)",
        "prompt": "• spawn agents to build 5 different versions in parallel; keep the best and delete the others\n• mass swarm headless bots until they clip through walls, dupe state, or crash; save every crash as a replay seed and don't stop until all pass\n• find every implicit invariant, prove them or hand me a counterexample\n• turn every bug into a permanent property test so the next swarm can never reintroduce it\n• stop telling me 'it works.' boot the app, verify it empirically, and show evidence",
    },
    "catchup": {
        "source": "#15 (https://x.com/poteto/status/2109024196760305861)",
        "prompt": "/bro catch me up on everything since my last message, and if there are any action items for me give me enough context (exec summary) to make a call",
    },
    "shift-left": {
        "source": "#19 (https://x.com/poteto/status/2134680206749352047)",
        "prompt": "shift left: turn this correction into a compiler error, type constraint, custom lint rule, or automated test so neither humans nor agents can repeat this mistake.",
    },
    "no-comments": {
        "source": "#21 (https://x.com/poteto/status/2110149626133438732)",
        "prompt": "create a project agent that uses /poteto-mode to spawn a /swarm to use /no-comments and identify useless code comments we can prune in my repo. come back with a high level plan of which of these workarounds would be best solved by refactoring and which we can straight up delete",
    },
    "trust-pyramid": {
        "source": "#18 (https://x.com/poteto/status/2111133080526495985)",
        "prompt": "1. look through my chat messages and code review comments where i've given feedback on PRs, code, architecture\n2. use /recall on my past transcripts to learn how i steer agents\n3. /poteto-mode use /correct and /architect on past commits to find the most common pitfalls agents fall into, then propose a plan to rearchitect the code i own so it's more agent friendly. answer open questions with prototyping rather than defer to me, and back the plan with real data.\n4. before you begin, use /sharpen + /in-your-own-words and confirm this prompt with me",
    },
    "ablation-audit": {
        "source": "#24 (https://x.com/poteto/status/2128595523787431957)",
        "prompt": "Audit all unstructured agent-facing text in this repo (AGENTS.md, skills, cursor rules, architecture/spec markdown docs) and replace as much of it as possible with executable code, types, lints, and tests. Then prove empirically what text actually earns its context window.\n1. Inventory every doc, rule, and skill file with byte size and classify claims: restates code (delete) / mechanically enforceable (move to CI/lint/types/tests, delete prose) / irreducible judgment call.\n2. Prune and enforce enforceable rules first.\n3. Run blinded ablation eval across 3 replicates on clean commits (A: full instructions, B: domain-only, C: minimal root only) with a pre-registered prune rule.\n4. Delete everything that fails the prune rule and convert recurring failure modes into tests or lints.",
    },
    "empirical": {
        "source": "#25 (https://x.com/poteto/status/2127183911050690606)",
        "prompt": "be empirical. prove empirically with real commands, benchmarks, traces, or screenshots before claiming it is fixed.",
    },
    "grok-team": {
        "source": "#31 (https://x.com/poteto/status/2116576229319233596)",
        "prompt": "Keep a small, sharp team of bots; ask bots to author reusable skills stored in Git; move polling crons to webhooks; give read-only bots strict non-posting boundaries; brain dump via voice then require 'restate this in your own words'.",
    },
}

VOCAB_ENGINEERING = [
    ("coyote time", "离地宽容帧：角色刚离开平台边缘的几帧内仍允许起跳，显著提升操控手感"),
    ("hitstop", "顿帧：命中瞬间暂停几帧制造重量感与打击反馈"),
    ("impact frame", "冲击帧：打击瞬间的极短高反差帧，强化视觉爆发力"),
    ("perceived latency", "感知延迟：用户主观感受到的响应速度（往往比真实 RTT 更关键）"),
    ("optimistic UI", "乐观更新 UI：不等待网络返回先即时渲染成功状态，失败时优雅回滚"),
    ("graceful degradation", "优雅降级：部分能力故障或弱网环境下仍维持核心可用体验"),
    ("progressive disclosure", "渐进式披露：默认只呈现核心选项，按需逐层展开高级复杂功能"),
    ("information scent", "信息气味：界面文案与视觉线索引导用户直觉判断“点这里能否找到我要的”"),
    ("liveness", "活性（形式化属性）：系统保证“好事终将发生”，不会永久饥饿或停滞"),
    ("deadlock freedom", "无死锁性：证明并发状态机不会陷入互相等待无法推进的状态"),
    ("linearizability", "线性一致性：并发操作看起来像在调用和返回之间某个原子瞬间生效"),
    ("vacuously true", "空真陷阱：测试因前提条件从未被满足而假绿通过（如空循环断言全过）"),
]

VOCAB_GAME_FEEL = [
    ("favor the shooter", "优先判定射击者命中（网络延迟补偿原则）"),
    ("bullet magnetism", "子弹磁吸：轻微修正准星边缘弹道提升爽感"),
    ("hit confirmation", "命中确认：用视觉/音效/数值立即反馈打中了"),
    ("sound occlusion", "声音遮挡：墙体或障碍物动态衰减并闷化声源"),
    ("audio prioritization", "音频优先级：高危提示音压过背景杂音"),
    ("silhouette readability", "剪影可读性：不看贴图仅凭轮廓即可瞬间辨认角色与敌友"),
    ("air strafing", "空中变向微调：跳跃腾空时允许有限度空中控制"),
    ("momentum preservation", "动量保持：连贯动作切换时不粗暴清零惯性速度"),
    ("input buffering", "输入缓冲：提前几帧按下的指令在硬直结束瞬间自动触发"),
    ("the 40 second rule", "开放世界 40 秒法则：每前进 40 秒视野内必有新兴趣点"),
    ("visual weenies", "视觉地标诱饵：远处醒目高塔/亮光自然引导玩家方向"),
    ("sightlines", "视线通道：关卡几何主动框出目标出口与动线"),
    ("weight transfer", "重心转移：起步/急停/转向时通过姿态展现物理重量"),
    ("drift forgiveness", "漂移宽容度：入弯出弯角度容错防止微操失误直接撞墙"),
    ("active ragdolls", "主动布娃娃物理：受击时兼顾真实物理倒地与肌肉抵抗"),
    ("systemic interactions", "系统级涌现交互：火/水/电/风按统一物理规则自由组合"),
    ("diegetic UI", "叙事内界面：把血条/弹药/地图直接做进世界物体上"),
    ("audio ducking", "音频闪避：关键音效或对白出现时自动压低背景音乐"),
    ("loot gradient", "掉落梯度：奖励品质按清晰节奏递增"),
    ("variable ratio rewards", "可变比率奖励：不固定次数的惊喜掉落驱动探索欲"),
    ("pity timer", "保底计时器：连续脸黑时隐式抬高概率防止挫败退坑"),
    ("economy sink", "经济回收池：设计消耗渠道防止游戏内货币通胀"),
    ("encumbrance", "负重约束：迫使玩家在携带资源间做有意义取舍"),
    ("rubber banding", "橡皮筋动态追赶：防止落后者彻底失去翻盘希望"),
    ("oneshot protection", "防秒杀保护：满血遭致命一击时保留 1 点残血给反应机会"),
    ("AI director", "AI 导演系统：按玩家紧张度动态调节刷怪与喘息节奏"),
    ("invisible tutorial", "无形教学：用关卡布局而非弹窗文字自然教会玩家操作"),
    ("coyote time", "离地宽容帧：刚踩空边缘几帧内仍可起跳"),
]


def _emit(payload: dict[str, Any], as_json: bool, lines: list[str]) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines))


def cmd_diagnose(args: argparse.Namespace) -> int:
    pain = args.pain
    if not pain and args.query:
        q = args.query.lower()
        if any(k in q for k in ["听不懂", "跑偏", "对齐", "误解", "align", "restate"]):
            pain = "alignment"
        elif any(k in q for k in ["敷衍", "重构", "优化", "术语", "delusional", "rage"]):
            pain = "shallow-refactor"
        elif any(k in q for k in ["屎山", "agents.md", "注释", "lint", "slop", "补丁"]):
            pain = "codebase-slop"
        elif any(k in q for k in ["测试", "验证", "tla", "feature map", "qa", "review"]):
            pain = "manual-qa"
        elif any(k in q for k in ["并发", "多bot", "swarm", "lander", "manager", "队列"]):
            pain = "multi-bot"
        else:
            pain = "career"
    pain = pain or "codebase-slop"
    info = PAIN_ROUTES[pain]
    payload = {"command": "diagnose", "pain": pain, **info}
    lines = [
        f"## {info['title']}",
        "",
        "### 直达推荐篇目",
        *[f"- {w}" for w in info["works"]],
        "",
        "### 立刻执行动作",
        *[f"- {a}" for a in info["actions"]],
    ]
    if info["spells"]:
        lines.extend(["", f"### 配套原版咒语（可用 `spell --name <key>` 打印）：`{', '.join(info['spells'])}`"])
    _emit(payload, args.json, lines)
    return 0


def cmd_track(args: argparse.Namespace) -> int:
    info = TRACKS[args.name]
    payload = {"command": "track", "track": args.name, **info}
    lines = [
        f"## {info['title']}",
        f"- **适用人群**：{info['audience']}",
        "",
    ]
    for s in info["steps"]:
        lines.append(f"{s['order']}. **{s['work']}** — {s['goal']}（{s['url']}）")
    _emit(payload, args.json, lines)
    return 0


def cmd_spell(args: argparse.Namespace) -> int:
    if args.name == "list":
        payload = {"command": "spell", "available": {k: v["source"] for k, v in SPELLS.items()}}
        lines = ["## 可用 @poteto 原版英文咒语清单", *[f"- `{k}`：{v['source']}" for k, v in SPELLS.items()]]
        _emit(payload, args.json, lines)
        return 0
    item = SPELLS[args.name]
    payload = {"command": "spell", "name": args.name, **item}
    lines = [f"## 原版咒语：`{args.name}`（{item['source']}）", "", "```text", item["prompt"], "```"]
    _emit(payload, args.json, lines)
    return 0


def cmd_vocab(args: argparse.Namespace) -> int:
    pool: list[dict[str, str]] = []
    if args.category in ("all", "engineering"):
        pool.extend({"category": "engineering", "term": t, "meaning": m} for t, m in VOCAB_ENGINEERING)
    if args.category in ("all", "game-feel"):
        pool.extend({"category": "game-feel", "term": t, "meaning": m} for t, m in VOCAB_GAME_FEEL)
    if args.search:
        q = args.search.lower()
        pool = [x for x in pool if q in x["term"].lower() or q in x["meaning"].lower()]
    payload = {"command": "vocab", "category": args.category, "count": len(pool), "items": pool}
    lines = [f"## 土豆姐高杠杆专业词库（共 `{len(pool)}` 条）", ""]
    for it in pool:
        lines.append(f"- **`{it['term']}`** [{it['category']}]：{it['meaning']}")
    _emit(payload, args.json, lines)
    return 0


def cmd_audit_prose(args: argparse.Namespace) -> int:
    root = Path(args.repo).expanduser().resolve()
    if not root.exists():
        print(f"error: path does not exist: {root}", file=sys.stderr)
        return 2

    candidates: list[Path] = []
    exact_names = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", "COPILOT.md"}
    skip_dirs = {".git", "node_modules", "target", "dist", "build", ".venv", "__pycache__"}

    for p in root.rglob("*"):
        if any(part in skip_dirs for part in p.parts):
            continue
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if (
            p.name in exact_names
            or p.name == "SKILL.md"
            or rel.startswith((".cursor/rules/", ".agents/", ".claude/"))
            and p.suffix.lower() in {".md", ".mdc", ".txt"}
        ):
            candidates.append(p)

    candidates.sort()
    enforce_re = re.compile(
        r"(never|must not|always|forbid|ban|禁止|严禁|必须|不得|import|lint|eslint|type|命名|格式)",
        flags=re.IGNORECASE,
    )

    records = []
    total_bytes = 0
    for p in candidates:
        sz = p.stat().st_size
        total_bytes += sz
        text = p.read_text(encoding="utf-8", errors="replace")
        line_cnt = len(text.splitlines())
        enforceable_lines = sum(1 for ln in text.splitlines() if enforce_re.search(ln))
        records.append(
            {
                "path": p.relative_to(root).as_posix(),
                "bytes": sz,
                "lines": line_cnt,
                "shift_left_candidate_lines": enforceable_lines,
                "bloat_flag": sz > 12000,
            }
        )

    records.sort(key=lambda r: r["bytes"], reverse=True)
    payload = {
        "command": "audit-prose",
        "repo": str(root),
        "agent_text_files": len(records),
        "total_bytes": total_bytes,
        "total_kb": round(total_bytes / 1024, 2),
        "bloated_files_gt_12kb": [r["path"] for r in records if r["bloat_flag"]],
        "top_files": records[:25],
        "ablation_plan": {
            "A": "当前完整 AGENTS.md + Rules + Skills",
            "B": "仅保留领域关键判断（可机械检查规则已移入 Lint/Type/Test）",
            "C": "极简根指令（0 额外技能/规则文档）",
            "prune_rule": "除非大文本组中位数分数领先对照组 >= 2 分，否则直接删掉多余散文",
        },
    }

    lines = [
        f"## 仓库 Agent 散文负债盘点（#24 Step 1 · `{root.name}`）",
        f"- **发现面向 Agent 文档数**：`{len(records)}` 个",
        f"- **总散文字节数**：`{total_bytes:,} bytes`（`{payload['total_kb']} KB`）",
        f"- **超过 12 KB 膨胀预警**：`{len(payload['bloated_files_gt_12kb'])}` 个",
        "",
        "### Top 文件清单（按体积降序）",
    ]
    for r in records[:15]:
        flag = " [BLOAT]" if r["bloat_flag"] else ""
        lines.append(
            f"- `{r['path']}` — `{r['bytes']:,} B` / `{r['lines']}` 行 / 疑似可左移约束 `{r['shift_left_candidate_lines']}` 行{flag}"
        )
    lines.extend(
        [
            "",
            "### 下一步盲测消融方案（#24 Step 3）",
            "- A 组：当前完整文档 ｜ B 组：迁走 Lint/类型后的领域精简版 ｜ C 组：极简根指令",
            "- 预注册淘汰线：大文本组中位数未领先对照组至少 2 分即直接删除。",
        ]
    )
    _emit(payload, args.json, lines)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="poteto_atlas_cli.py",
        description="Poteto 56 Agentic Engineering Atlas CLI",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_diag = sub.add_parser("diagnose", help="按 6 大痛点反查推荐篇目与破局咒语")
    p_diag.add_argument(
        "--pain",
        choices=["alignment", "shallow-refactor", "codebase-slop", "manual-qa", "multi-bot", "career"],
        default="",
    )
    p_diag.add_argument("--query", default="", help="自由文本痛点关键词")
    p_diag.add_argument("--json", action="store_true")
    p_diag.set_defaults(func=cmd_diagnose)

    p_tr = sub.add_parser("track", help="输出 3 条最短通关路线（solo/tech-lead/multi-bot）")
    p_tr.add_argument("--name", choices=["solo", "tech-lead", "multi-bot"], required=True)
    p_tr.add_argument("--json", action="store_true")
    p_tr.set_defaults(func=cmd_track)

    p_sp = sub.add_parser("spell", help="打印可复制的 @poteto 原版英文咒语")
    p_sp.add_argument("name_opt", nargs="?", default="")
    p_sp.add_argument("--name", choices=["list", *SPELLS.keys()], default="list")
    p_sp.add_argument("--json", action="store_true")
    p_sp.set_defaults(func=cmd_spell)

    p_vo = sub.add_parser("vocab", help="检索土豆姐 40 个精准工程与游戏手感唤醒词")
    p_vo.add_argument("--category", choices=["all", "engineering", "game-feel"], default="all")
    p_vo.add_argument("--search", default="")
    p_vo.add_argument("--json", action="store_true")
    p_vo.set_defaults(func=cmd_vocab)

    p_au = sub.add_parser("audit-prose", help="盘点任意本地仓库 AGENTS.md / Rules / Skills 散文负债")
    p_au.add_argument("--repo", required=True)
    p_au.add_argument("--json", action="store_true")
    p_au.set_defaults(func=cmd_audit_prose)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "name_opt", "") and args.name == "list" and args.name_opt in SPELLS:
        args.name = args.name_opt
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
