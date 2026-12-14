---
name: architecture-and-code-history
description: Use when investigating why existing code or thresholds exist via git/PR history (why), assessing diff blast radius with runnable proof (blast-radius), designing types and module boundaries before coding (architect), comparing multiple competing implementations (arena), or fanning out parallel coverage checks across workers (swarm).
---

# 架构决策与代码考古（`architecture-and-code-history`）

整合 `pstack` 的「理解改动（`why`、`blast-radius`）」与「架构决策及并行探索（`architect`、`arena`、`swarm`）」五大工作流，搭配架构类核心工程原则，解决**改前不懂历史、改中定错边界、改后漏看影响面**三大工程痛点。

## 一、五大核心模式与输出规范

### 1. 代码考古（`why` — 建议常驻自动触发）
适用：追问“为什么这样设计”、技术选型理由、历史回归原因、事故复盘或某个魔法阈值的来历（如“session 过期时间为什么是 7 天？”）。
- **硬规则**：必须从 **Git 提交记录、commit message、PR 讨论与关联 issue** 查证，**严禁只看当前代码瞎猜**。
- **输出要求**：直接引用提交号与作者原话；自己做的合理推断必须显式标注为「推断」；历史记录里查不到依据的部分必须如实说明「记录缺失」。

### 2. 改动影响面证明（`blast-radius` — 建议常驻自动触发）
适用：合并前对一个小 diff 不放心，或想弄清改一个公共函数/日期解析/状态字段会波及哪些模块。
- **固定输出 4 项**：
  1. **真实改动摘要**：包括 diff 字面没直说但实际触发的隐式行为变化；
  2. **安全核心事实与 5 级证明深度**：提炼“本次改动安全所依赖的那一个关键事实”，并明确标注当前证明到了哪一级——
     `① 仅口头声称` → `② 指出代码行` → `③ 推演排除` → `④ 跑脚本实证` → `⑤ 在真实应用中复现`（无法证明必须直标 **「未证明」**）；
  3. **风险清单**：每条风险注明触发方式、`file:line`、发生可能性与代价；
  4. **已排除风险 & 合并前最值得跑的检查**。

### 3. 写前双形状设计（`architect`）
适用：改动跨越函数或模块边界，直接写代码容易定错接口结构（如“给通知模块加短信渠道”）。
- **步骤**：先追踪全部受影响的系统，在写业务代码前画出 **2 种不同形状的设计草图**（聚焦核心类型、函数签名、状态归属与模块边界），再选出更优方案并说明理由。
- **3 条硬选型标准**：① 每份状态只有一个所有者；② 每件事只有一种标准做法；③ 调用方需要知道的细节最少。
- 若涉及高争议或影响深远的公共接口，自动升级至 `arena`。

### 4. 多方案竞优合成（`arena`）
适用：只做一版极易定错形状的关键产物（公共 API、核心数据结构、插件配置协议）。
- **步骤**：将同一份明确需求交给多个独立席位（默认 3 席并行）各自独立产出方案 → 按清晰评分标准逐条打分选出最优底版 → 手工移植其他版本的亮点并拒绝画蛇添足的部分 → 交叉评审并实跑验证。
- **关键信号**：若几版产出差异极大，通常说明**任务描述本身含糊不清**，应立刻重写需求描述重跑，**绝不能机械取折中平均**。
- **交付说明**：明确交代选了哪版做底、为什么、移植了什么、拒绝了什么、交叉评审结论与验证结果。

### 5. 并行切片与竞速汇总（`swarm`）
适用：大量相似文件的覆盖性审查（如“检查 `src/api` 下 12 个处理器是否都做了鉴权，每 3 个一组”）或同时验证多个候选思路。
- **交付结果表**：每个 worker 明确标为 **`PASS`、`ISSUES` 或 `BLOCKED`**，附问题摘要与覆盖缺口。
- **硬红线**：**任何未覆盖到的缺口都不能算 `PASS`**。

## 二、关联架构原则与参考手册

查阅 [references/architecture-principles-and-playbooks.md](references/architecture-principles-and-playbooks.md) 获取本领域适用的 9 条 `pstack` 架构原则与审查提示。
