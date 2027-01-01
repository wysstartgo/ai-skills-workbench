---
name: poteto-56-agentic-engineering-atlas
description: 土豆姐（Lauren Tan，@poteto）12 年全网 56 篇 Agent 工程与软件架构封神合集（基于 @LanGeNiu 长文总目录 + 35 条内嵌 @poteto 原帖原版咒语 + 5 大 GitHub 开源库实录 + 16 张高清信息图与原片封面）。覆盖 6 大日常踩坑痛点反查、3 条阶梯通关路线、7 层确定性工程清单、4 层反金字塔信任模型、AGENTS.md 盲测消融审计提示词、40 个专业唤醒词及纯 Python 路由与仓库散文审计 CLI。
---

# 土豆姐（`@poteto`）12 年 56 篇 Agent 工程封神图谱与原版咒语库

![土豆姐 56 篇合集封面](assets/images/00_cover.jpg)

> **核心定位**：将 **Lauren Tan（土豆姐，`@poteto`）** 横跨 12 年（从新加坡设计职校自学、Netflix EM → Meta React Compiler → Cursor → SpaceXSI 单月 11,000 PR / 圣诞周 5,386 提交仅 3 次回滚的 Grok Bot）散落在 **5 大平台** 的 **56 篇代表作**，浓缩为一套**可直接按痛点反查、直接复制原版英文咒语、并附仓库散文审计 CLI** 的案头工程技能。

## 来源与溯源清单

| 来源模块 | 作者 / 整理者 | 链接 | 内容摘要 |
| --- | --- | --- | --- |
| 中文全景总目录长文 | LanGe (`@LanGeNiu`) | https://x.com/LanGeNiu/status/2138619869272973429 | 2026-12-31 发布；《土豆姐 12 年全网 56 篇封神干货合集（分平台×场景×带解读）》（X Article `2138580793262010368`，16 张配图、35 条内嵌原帖、40 条跨平台直达链接） |
| 源作者主页 | Lauren Tan (`@poteto`) | https://x.com/poteto | 8 篇 X 深度长文 + 26 条高赞咒语与架构帖（本技能已抓取并归档全部 35 条内嵌原帖完整英文原文） |
| 社区早期整理站 | `poteto.fyi` | https://poteto.fyi | 社区早期归档致敬来源 |
| 个人独立博客 | `no.lol` | https://www.no.lol/ | 2014–2020 年工程管理、TypeScript 编译器与沟通底座长文（精选 6 篇） |
| 开源核心仓库 | GitHub (`poteto` / `cursor`) | [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) · [`noodle`](https://github.com/poteto/noodle) · [`how`](https://github.com/poteto/how) · [`brainmaxxing`](https://github.com/poteto/brainmaxxing) · [`verification-skill-example`](https://github.com/poteto/verification-skill-example) · [`hiring-without-whiteboards`](https://github.com/poteto/hiring-without-whiteboards) | 60 技能 + 24 原则官方插件库、Go 多 Agent 编排器、持久记忆库与 Feature Map 样板间（另可配合工作台内 `pstack-craft-suite` 食用） |
| 线上实机游乐场 | `tibo.dog` | https://tibo.dog/ | 4 天 1,150 个 PR 打造、124 KB gzipped、`.hot.ts` 零内存分配与 TLA+ 验证的在线像素幸存者游戏 |

---

## 一、遇到什么卡点？按 6 大痛点直接翻牌子

| 痛点场景 | 推荐立刻查阅的编号 | 一句话核心破局动作 |
| --- | --- | --- |
| **卡点 1 · 怕 AI 听不懂人话、白跑一小时改错方向** | `#14 复述目标` + `#01 深度编码` | 动工前花 10 秒运行 `/in-your-own-words`：`restate in your own words what you think my goals are...` |
| **卡点 2 · 叫 AI 重构/优化，它只敷衍改两三行** | `#09 妄想提示词` + `#10 狂暴提示词` + `#11 词汇即能力` + `#12 /reframe` | 用 100x / 删半数代码不破功能逼模型跳出局部最优，并用精准专业术语直接唤醒教科书级实现 |
| **卡点 3 · AI 越写代码库越烂、AGENTS.md 越堆越厚** | `#17 7层确定性清单` + `#18 信任反金字塔` + `#19 Shift Left` + `#20 代码库即记忆` + `#21 /no-comments` + `#22 非结构化文本负债` + `#23 .hot.ts` + `#35 All Code Is Slop` | 99% 注释清零；每次纠错喊 `"shift left"` 焊进类型/Lint/CI；对散文规则做盲测消融删光无效文本 |
| **卡点 4 · 不敢让 Agent 自动合代码，天天人肉点测试** | `#05 pstack 验证指南` + `#24 消融审计` + `#25 empirically` + `#26 实证胜过对抗审查` + `#27 /statechart` + `#28 Feature Map` + `#54 官方样板` | 给项目建 30 文件级行为 Feature Map + 自验证 Skill，提示词撒 `prove empirically`，把 Token 花在实证与 TLA+ 而非口水 Diff 审查 |
| **卡点 5 · 想并发十几个 Agent/Bot 但互相踩踏失控** | `#29 雇 AI 当工程经理` + `#31 Grok Bot 团队` + `#32 特种 Bot 样板` + `#33 高产出管理` + `#38 YC` + `#39 Latent Space` | 权限隔离 + 定时轮询改 Webhook 事件驱动 + 3 分钟内极速门禁 + 全场唯一写者 **Lander** 合入 `main` |
| **卡点 6 · 纠结 AI 时代程序员出路与管理选择** | `#30 语言即 Harness` + `#34 写作即思考` + `#45–#50 no.lol 博客` | 往框架、库、验证基建与语言层上移；**永远亲手写作保持思考精度**；在管理与手艺间主动选择杠杆 |

---

## 二、7 层确定性工程清单与 3 条最短通关路线

![三步闭环：先让AI复述 → 妄想目标放大 → 废话焊成Lint](assets/images/fig_02_three_step_prompt_loop.jpg)

### 土豆姐「7 层确定性工程清单」（`#17`，310 万浏览）
把 Agent 判断尽可能往前推成**机器确定的硬约束**，前 6 层全部由机器把关，Rules/Skills/Prompts 仅排第 7 层兜底：
1. **Codebase Shape（代码库形态）**：强类型、让非法状态不可表示、深模块与清晰边界、AST Codemod、删死代码。
2. **Static Analysis（静态分析）**：类型检查、自定义 Lint（如 `.hot.ts` 禁分配、禁注释）、导入边界与无用导出检测。
3. **Testing（分层测试）**：重集成与 E2E、快照/黄金测试、属性测试与模糊测试、差分/契约/变异测试。
4. **Formal Methods（形式化方法）**：TLA+ 状态机模型检查、Lean/Coq 证明、Z3 SMT 求解。
5. **Runtime（运行时验证）**：运行时断言与不变量、确定性模拟与录制回放、可观测性与灰度。
6. **Feedback Loop（极速反馈闭环）**：CI 门禁（压到 2–3 分钟级）、可复现沙盒构建、盲测 Eval。
7. **Agent Judgment（兜底散文判断）**：仅把上面 6 层工具都决定不了的少量判断留给 Rules / Skills / Prompts，且必须跑消融实验证明其提分。

### 三条最短通关路线（别一次啃 56 篇！）

![三条最短通关路线](assets/images/fig_15_three_mastery_tracks.jpg)

- **路线 A · 单兵极速破冰（1 小时 · 零代码改造）**：`#14 复述目标` → `#09 妄想提示词` + `#11 词汇即能力` → `#25 empirically`。
- **路线 B · Tech Lead 代码库防腐（1 个周末 · 告别 AI 屎山）**：17 分钟看 `#35 All Code Is Slop` → `#17 7 层清单` + `#21 /no-comments` → 跑 `#24 四步消融审计 Prompt` + `#19 Shift Left` 焊成自定义 Lint。
- **路线 C · 多 Bot 无人值守流水线（进阶）**：装 `#51 pstack` + 仿 `#54 verification-skill-example` 写 Feature Map → 听 `#38 YC` & `#39 Latent Space` → 对照 `#29 雇 AI 当工程经理` 落地唯一写者 Lander 与极速门禁。

---

## 三、配套 CLI 工具（纯 Python 3 标准库，零外部依赖）

本技能内置 [`scripts/poteto_atlas_cli.py`](scripts/poteto_atlas_cli.py)，全部命令支持 `--json` 输出：

```bash
# 1) 按日常踩坑场景或关键词诊断，直达对应编号、原版咒语与破局动作
python3 scripts/poteto_atlas_cli.py diagnose --pain codebase-slop

# 2) 按当前阶段输出 3 条阶梯通关路线之一（solo / tech-lead / multi-bot）
python3 scripts/poteto_atlas_cli.py track --name tech-lead

# 3) 直接打印可直接复制的 @poteto 原版英文咒语（支持 list 查看全部 10 条）
python3 scripts/poteto_atlas_cli.py spell --name ablation-audit

# 4) 检索土豆姐 40 个精准唤醒词（12 工程/UX 词 + 28 游戏手感词）
python3 scripts/poteto_atlas_cli.py vocab --category engineering

# 5) 落地 #24 第一步：扫描任意本地仓库面向 Agent 的散文字节数、膨胀预警与 A/B/C 消融模板
python3 scripts/poteto_atlas_cli.py audit-prose --repo /path/to/your/repo
```

---

## 四、参考文档导航

- [`references/56-works-complete-directory.md`](references/56-works-complete-directory.md)：5 大平台 × 56 篇完整总目录（保留 `@LanGeNiu` 完整解读、全部链接与 15 张原片封面/手绘信息图）。
- [`references/verbatim-prompts-and-vocabulary.md`](references/verbatim-prompts-and-vocabulary.md)：从 35 条 `@poteto` 原帖提取的完整英文原版咒语大全（妄想/狂暴/复述/追赶/信任反金字塔/禁注释/4 步盲测消融/实证/音频规格/Grok Bot 建队指南）+ 40 个高杠杆唤醒词表。
- [`references/github-ecosystem-and-blueprints.md`](references/github-ecosystem-and-blueprints.md)：6 大开源仓库与 `tibo.dog` 实战底座拆解（`pstack`、`noodle`、`how`、`brainmaxxing`、`verification-skill-example`、`hiring-without-whiteboards`）。
