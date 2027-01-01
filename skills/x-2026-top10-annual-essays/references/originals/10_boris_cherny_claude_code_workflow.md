# Boris Cherny — Claude Code 创始人 2026 年终工作流（12 条云端演进归档）

- **作者**：Boris Cherny (`@bcherny`，Claude Code 创始人)
- **原始推文**：https://x.com/bcherny/status/2135821781680509089
- **发布时间**：2026-12-23
- **互动数据**：13,313,706 浏览 / 83,996 点赞 / 172,570 收藏
- **说明**：原帖为多条串推（Thread），首条正文如下；其完整 12 条 2026 年底云端工作流要点已结合原帖卡片（`card_10_boris_cherny_workflow.jpg`）、Addy Osmani 同周引述（388 个定时杂活 PR / 180 个合并）与公开实录整理归档于下文。

---

## 原帖首条正文（Verbatim Opening Post）

> I created Claude Code in 2024. Since then, the team has shipped so many new features, and the model has become way more capable.
>
> A lot has changed since the last time I shared how I use Claude Code. The way I use it now is different than how I used it a year ago.
>
> So here goes. This is how I use Claude Code today.

---

## 2026 年初经典本地模式 vs 2026 年 12 月 12 条云端原生工作流

### 一、2026 年初核心基础（已演进但底层原则沿用）
- 本地并行跑 **3–5 个独立 `git worktree`**，每个 Claude 各自独立分支零冲突；
- 复杂任务先用 `Shift+Tab` 进入 **Plan Mode** 审定计划再落代码；
- **双 Claude 交叉审查**：开第二个 Claude 扮演 Staff Engineer 严苛挑刺；
- **活文档 `CLAUDE.md`**：每次 Claude 犯错，要求它自己把防复发规则写进 `CLAUDE.md`；
- 自定义斜杠命令（如 `/techdebt`）把高频清理流程自动化。

### 二、2026 年 12 月最新 12 条云端自治工作流
1. **95% 的工作迁移至云端 Claude Projects**：不再在本地终端反复切标签页，由 Project 统一承接目标并并发调度子会话。
2. **跨设备异步执行**：电脑、网页、手机无缝接续，合上笔记本任务照常推进。
3. **始终赋予 Claude 明确的验证手段**：跑单测、启真实应用/浏览器核验 UI、查日志——验证闭环是高质量输出的第一前提。
4. **默认开启 Auto Mode**：减少机械点击确认，仅对生产环境推送等高风险动作保留人工闸口。
5. **用定时 Routines 自动化工程杂活**：每日/每周自动清理死代码、跑模糊测试（Fuzzing）、修不稳定测试、优化 CI（数周实测自动创建 **388 个 PR**，经人工审阅合并 **180 个**）。
6. **描述目标结果，而不是微管理步骤**：把实现路径留给模型探索更优解。
7. **全面接入 MCP Connectors**：直连 GitHub、Slack、内部文档系统，消除人工搬运上下文。
8. **用结构化工程宪章编码团队原则**：除 `CLAUDE.md` 外，在仓库维护 **`PRODUCT.md`**、**`DESIGN.md`** 与 **`SECURITY.md`（含威胁模型）**。
9. **自动化 `/code-review` 与 CI 闭环**：让 Agent 承担首轮代码评审并自动响应检查失败。
10. **设定可量化的优化靶标**：例如“把 CI P90 耗时压到 5 分钟以内”，让 Agent 依据基准指标自主迭代。
11. **索要解释性文档与 Walkthrough 演示视频**：让 Agent 生成可读架构图解与录屏，大幅缩短人类理解复杂改动与团队 Onboarding 时间。
12. **敢于把过去觉得“太难”的系统级工程交给 AI**：不要凭过时认知提前阉割需求，直接交出全量难题测试前沿能力上限。
