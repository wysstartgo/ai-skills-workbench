---
name: copy-and-tech-writing
description: Use when writing, editing, or reviewing human-facing prose, documentation, RFCs, READMEs, PR descriptions, commit messages, or UI microcopy—applying unslop de-AI prose rules, Diataxis + Google technical writing standards, plain-language rewrites (bro), and craft-69's 5 UI copy concepts.
---

# 界面微文案与技术写作去 AI 味（`copy-and-tech-writing`）

整合 `pstack` 的三大写作工作流（`unslop`、`technical-writing`、`bro`）与 `craft-69` 分类 06（界面文案与微文案 5 词），确保所有给人类阅读的文档、PR 说明、对话回复和界面按钮文案**清晰、克制、零 AI 腔、一眼看懂下一步**。

## 一、四大核心工作模式

### 1. 去 AI 腔改写（`unslop`）
适用：任何给人看的文字（说明、文档、回复、文章）；总控模式下应对外发结论自动执行。
- **保留原意，逐条清理典型 AI 痕迹**：
  - 删除满篇破折号连接与三段排比假大空句式；
  - 禁用“至关重要、赋能、抓手、显著提升、值得注意的是、总而言之、不仅是 X 更是 Y”等空洞套话；
  - **被动语态改主动语态**，明确谁执行了什么动作；
  - 砍掉客套开场（“很高兴为您解答”“废话不多说”）与强行拔高的总结收尾；
  - 把“大幅优化、明显更快”等模糊形容词替换为**带单位的具体数字与事实**。

### 2. 分层技术写作（`technical-writing`）
适用：编写或审查技术文档、RFC、README、部署指南、PR 描述与 Git 提交信息。
- **第一步 — 按 Diátaxis 锁定唯一文档类型**（一篇文档绝不混写多种类型）：
  - **教程（Tutorial）**：面向初学者，带练走通完整体验；
  - **操作指南（How-to Guide）**：面向已有目标，直接给完成任务的步骤；
  - **参考手册（Reference）**：客观、完整、可查的 API/参数规格；
  - **原理解释（Explanation）**：讲清“为什么这样设计”与权衡背景。
- **第二步 — 句法与步骤纪律**：
  - 按 **Google 开发者文档风格**组织清晰短句；
  - 按 **STE（简化技术英语）**写操作步骤：**一句只写一个动作，前置条件写在动作之前**（如“若端口 8080 被占用，先修改 `.env` 中的 `PORT`”）；
  - 按 **Global English** 消除歧义俚语与模糊代词。

### 3. 大白话重述（`bro`）
适用：上一条技术回复太绕、术语堆砌或篇幅过长。
- 剥掉不必要的术语与包装，把同样的核心意思用更短、像一个真人在跟另一个人面对面说话的方式重说一遍。

### 4. 界面文案与微文案 5 词走查（`craft-69` 分类 06）
审查前端页面、表单、弹窗、通知与按钮文案时逐条过检：

| 常见界面文案毛病 | 精确概念 | 标准改法 |
| :--- | :--- | :--- |
| 扣费、授权、删除旁边空白，用户犹豫不敢点 | `microcopy`（微文案） | 在犹豫点紧邻处给一句消除焦虑的定心说明（如“7 天内随时可退，现在不扣费”） |
| 弹窗按钮只写模糊的「确定 / 取消」 | `verb-first labels`（动词前置） | 按钮直接命名具体动作（如「永久删除项目」vs「保留项目」） |
| 同一功能在这页叫“移除”、那页叫“删除”或“归档” | `one verb per action`（一动一词） | 全产品建立操作动词词典，同操作只用一个词 |
| 塞一大段文字解释排布规则，没人看 | `let the layout explain`（用布局自解释） | 用缩略示意图、即时预览或直观排版替代大段文字说明书 |
| 通知、标题把最关键的词藏在后半句 | `front-loading`（核心信息前置） | 把决定用户要不要点的核心词放在最前面 3–5 个字 |

## 二、参考文档

- [界面文案与微文案 5 个核心概念详解](references/ui-microcopy-5-concepts.md) — 完整收录 `t42`–`t46` 的症状触发词、设计要点与「提需求时的标准说法」。
- [技术写作与去 AI 味检查清单](references/writing-rules-and-diataxis.md) — Diátaxis 四象限选型表、PR/Commit 写作模板与高频 AI 腔替换对照。
