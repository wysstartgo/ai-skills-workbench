---
name: pstack-craft-suite
description: Use when orchestrating complex multi-step software engineering tasks, managing long-running or unattended agent sessions, applying pstack's 24 engineering principles, auditing progress or decision logs, or routing work across product craft specification, frontend speed/motion/UI polish, architecture archaeology, formal verification, repository hygiene, and technical writing.
---

# 工程纪律与产品打磨技能套装（`pstack-craft-suite` 总控）

本套装整合 Lauren Tan（`@poteto`）的 **pstack 工程协作体系**（47 项：总控 + 22 工作流 + 24 条工程原则，Mike Claude Code 精选版）与 **craft-69 产品及工程词汇库**（`@poteto` 12 词 + `@chenchengpro` 63 词去重合并的 69 个精确概念），重构为 **1 个总控 Skill + 7 个完全独立、可单独拷贝安装的专项子 Skill**。

## 一、8 个 Skill 全景与路由表

| # | Skill ID | 核心定位 | 整合来源 | 何时加载 | 入口 |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | `pstack-craft-suite`（本文件） | **研发总控、长任务调度与 24 条原则** | `poteto-mode`、`figure-it-out`、`ketchup`、`show-me-your-work` + 24 条 `principle-*` | 多步任务从头做到开 PR、无现成流程的大型迁移、离开后追进度、留 TSV 决策日志、按需路由子技能 | 本文件 |
| **2** | `product-craft-spec` | **需求深化与产品判断** | `sharpen`、`in-your-own-words` + craft-69 07 产品判断（11 词） | 需求写得浅、大任务动手前复述对齐、用 JTBD/TTV/成功之坑/摩擦日志/卡诺模型审产品 | [SKILL.md](skills/product-craft-spec/SKILL.md) |
| **3** | `ui-speed-motion-craft` | **响应速度与动效手感** | craft-69 01 响应速度（8 词）+ 02 动效手感（9 词） | 页面显得慢/卡顿/生硬、需要设计乐观 UI/骨架屏/SWR/400ms 心流/土狼时间/可打断弹簧动画/无障碍减动效 | [SKILL.md](skills/ui-speed-motion-craft/SKILL.md) |
| **4** | `ui-ia-visual-trust` | **信息架构、容错与视觉稳定** | craft-69 03 信息导航（10 词）+ 04 容错信任（8 词）+ 05 视觉稳定（8 词） | 导航迷路、弹窗烦人、误删风险、弱网白屏、列表重排串行、布局抖动 CLS、视觉对齐/同心圆角/等宽数字打磨 | [SKILL.md](skills/ui-ia-visual-trust/SKILL.md) |
| **5** | `architecture-and-code-history` | **架构决策与代码考古** | `why`、`blast-radius`、`architect`、`arena`、`swarm` + 架构类原则 | 查代码历史原因、合并前评估改动爆炸半径、写代码前画两套接口形状、多模型竞优、批量切片审查 | [SKILL.md](skills/architecture-and-code-history/SKILL.md) |
| **6** | `verification-and-systems-rigor` | **系统并发、压测与形式化验证** | `tdd`、`interrogate`、`benchmark-checklist`、`statechart`、形式化验证（2）+ craft-69 08 系统与逻辑（10 词） | 修 Bug 先写红灯测试、对抗式攻破改动、核验性能数字、TLA+ 状态机/并发证明、排查竞态/P99/背压/活性/无死锁/线性一致性/空真 | [SKILL.md](skills/verification-and-systems-rigor/SKILL.md) |
| **7** | `code-hygiene-and-governance` | **代码清理与仓库防复发治理** | `no-comments`、`correct`、`typescript-best-practices` + 治理类原则 | 提 PR 前清废话注释、把 Agent 反复犯的错固化到架构/类型/lint、TypeScript 类型纪律审查 | [SKILL.md](skills/code-hygiene-and-governance/SKILL.md) |
| **8** | `copy-and-tech-writing` | **界面微文案与技术写作去 AI 味** | `unslop`、`technical-writing`、`bro` + craft-69 06 界面文案（5 词） | 去 AI 腔、写 Diátaxis 技术文档/RFC/PR 描述、大白话重述、打磨按钮动词与微文案 | [SKILL.md](skills/copy-and-tech-writing/SKILL.md) |

---

## 二、总控核心工作流（4 种模式）

### 1. 多步任务总控模式（`poteto-mode`）
适用：多步任务、需要派子代理的任务、准备开 PR 的改动。**一句话能回答的问题不要启用本总控，直接调用单个专项 Skill 省上下文。**
- **开头对齐**：先复述任务目标与能解决问题的最小改动（结合 `principle-laziness-protocol`）。
- **按步骤执行**：按场景路由到对应专项流程（修 Bug：先复现 → 二分定位根因 → 失败测试排在修复前 → 原场景实证验证；做功能/重构/性能/开 PR 各按对应专项执行）。
- **可逆边界规则（`principle-never-block-on-the-human`）**：可逆的本地操作直接执行并展示结果；**部署、删数据、向共享分支 `force-push`、给外部/客户发消息**之前必须暂停请求确认。
- **交付附证（`principle-prove-it-works`）**：回复中显式列出本次调用了哪些原则、各自改变了哪个决定，并附上真实运行命令、输出与 diff 证据（“能编译”不算验证）。最终对输出应用 `copy-and-tech-writing` 的去 AI 味规则。

### 2. 无现成流程的大型任务模式（`figure-it-out`）
适用：大型迁移（如 120 个组件迁 CSS Modules）、跨多模块改造、需要离开后回来验收的长任务。
1. 先写出**可验证的完成标准**，并优先搭建自动化验证工具/脚本（`principle-build-the-lever`）；
2. 设计分阶段流程、选定严谨等级并说明理由；
3. 按**风险从高到低**逐单元推进，每个单元视作一次实验：**有可测改进就保留，没有就立刻回退**；
4. 全程维护可审计决策日志，交付时清晰列出已完成验证项与剩余项。

### 3. 可审计决策日志（`show-me-your-work`）
适用：长耗时或无人值守任务，方便人类回来判断结果是否可信。
- 维护一份仅追加（append-only）的 `decisions.tsv`（默认不提交到 git），包含 6 列：
  `时间 | 阶段 | 决策 | 原因 | 证据 | 结果`
- **证据只放指针**（如 commit SHA、命令输出路径或 `file:line`），写错不改历史行而是追加更正行；
- 任务结束时对照会话记录交叉审查日志，并在回复末尾增加 **`Attention`** 段落高亮最需人类复核的风险点。

### 4. 只读进度简报（`ketchup`）
适用：人类离开一阵后回来快速接管上下文。
- **铁律**：严格**只读**——不改代码、不启动任务、不对外发送任何内容。
- **固定输出格式**：
  1. **第一句直击阻塞**：明确说明现在有什么在等你拍板；
  2. **发生了什么**：优先用简明列表、截图或图表还原进展；
  3. **待决事项清单**：每条必须附带「推荐选项 + 事实证据 + 风险评估」，让读者只看这一条回复就能做决定。

---

## 三、省上下文与 Token 成本控制指南

- **轻任务单调专项 Skill**：问历史原因、看影响面、写单测、润色文案或查产品词时，直接只加载对应的 1 个专项 Skill（几百到几千字符），切忌每次都开总控。
- **重任务再启用总控**：多步修改、跨文件重构、要派子代理或开 PR 时，才启用本总控并按需读取 [references/24-engineering-principles.md](references/24-engineering-principles.md)。
- **高并发操作显式评估成本**：`arena`（默认 3 席位并行）、`swarm`（多 worker 切片/竞速）、`interrogate`（多对手压测）虽不占主会话上下文，但总 token 消耗高，仅在公共接口定型、批量覆盖审计或高风险合并前启用。

## 四、总控参考文档

- [24 条核心工程原则速查与适用时机](references/24-engineering-principles.md) — 完整收录全部 24 条 `principle-*` 原则及审查清单。
- [完整端到端串联示例：修复支付网关重复退款](references/refund-bug-walkthrough.md) — 示范如何在一个真实并发 Bug 中串联考古、复述对齐、根因修复、爆炸半径证明、TLA+ 形式化验证与只读进度汇报。
