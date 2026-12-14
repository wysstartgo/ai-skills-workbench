---
name: product-craft-spec
description: Use before implementing a feature or when requirements feel shallow, ambiguous, or misaligned—to deepen specifications with sharpen, verify mutual understanding via in-your-own-words, and evaluate product decisions using craft-69's 11 product judgment concepts (JTBD, TTV, pit of success, sensible defaults, escape hatch, friction log, Kano model, peak-end rule, dogfooding).
---

# 需求深化与产品判断（`product-craft-spec`）

> 核心理念（`@poteto`）：*“learn new words. you can only ask for what you can imagine.”* —— 写代码前先把需求做深、对齐意图，再用精确的产品判断词汇做取舍。

## 一、三大执行工作流

### 1. 复述对齐（`in-your-own-words`）
适用：大任务、跨模块需求、存在隐含前提时，**动手写任何代码之前**。
- 用自己的话复述：① 用户真正的最终目标、② 要解决的核心问题、③ 边界与不做什么。
- 发现理解偏差立刻在动工前修正，远比做完返工便宜。

### 2. 需求深化与提示词重写（`sharpen`）
适用：需求写得太浅（如“给登录页加一个记住我”），希望让任务**更深而不是更大**。
按顺序先回答 4 个专业问题，再给出重写后的高精度任务提示词：
1. **顶尖专业人士会多做什么？**（如安全边界、过期策略、设备解绑、默认态与体验细节）
2. **他们从什么原始材料开始？**（现有代码、真实日志、规范文档或用户走查记录）
3. **用什么方法和工具？**（原型对比、摩擦日志、自动化校验等）
4. **靠什么独立证明结果正确？**（可观测指标、端到端实测而非主观觉得行）
- **决策分工**：能用实验决定的工程选项直接交给 Agent 实测比较；涉及产品取舍与偏好的问题明确留给人类拍板。

### 3. 产品判断 11 词走查（结合 `principle-experience-first`）
当需要在“实现方便”和“用户体验”之间做权衡时，坚持**体验优先、少而精**，对照下表定位症状并选用对应概念：

| 常见产品症状 | 精确概念 | 核心抓手 |
| :--- | :--- | :--- |
| 只盯着功能列表，忘了用户真正想达成的结果 | `job to be done`（JTBD） | 围绕用户雇佣产品完成的真实结果设计流程 |
| 注册墙太厚、引导太长，用户没看到价值就流失 | `time to value / aha moment` | 缩短到达首次价值体验的路径（先用后注册/示例数据） |
| 用户总踩错配置或误用高级选项 | `pit of success` / `sensible defaults` | 让正确做法成为阻力最小路径，开箱即用无需填 10 个字段 |
| 简单界面拦住专家，或专业参数吓跑新手 | `low floor, high ceiling` / `escape hatch` | 图形界面秒上手 + 为专家保留原生 SQL/JSON/底层出口 |
| 没有大 Bug 但用着到处别扭、卡顿 | `paper cuts` / `friction log` | 端到端走查并记录每一处真实绊脚点，成批清剿微小割手体验 |
| 纠结做什么最能留住好口碑 | `Kano model` / `peak-end rule` / `dogfooding` | 区分必备/期望/惊喜项，打磨情绪峰值与收尾瞬间，自己每天真用 |

## 二、完整 11 词详解与标准提需求话术

查阅 [references/product-judgment-11-concepts.md](references/product-judgment-11-concepts.md) 获取全部 11 个概念（`t47`–`t57`）的底层直觉、设计杠杆与可直接复制的「提需求时的标准说法」。
