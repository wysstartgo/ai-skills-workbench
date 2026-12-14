---
name: ui-ia-visual-trust
description: Use when auditing or designing UI information architecture, navigation ergonomics, error tolerance, offline/resilience guarantees, visual hierarchy, layout stability (CLS), design tokens, or pixel-level polish using craft-69's 26 IA, trust, and visual consistency concepts.
---

# 信息架构、容错信任与视觉稳定（`ui-ia-visual-trust`）

覆盖 UI 从「找得到、点得准」到「不怕误操作、断网不丢稿」再到「像素级稳定耐看」三大核心维度，整合 `craft-69` 分类 03（信息导航 10 词）、分类 04（容错信任 8 词）与分类 05（视觉稳定 8 词），共 26 个高价值概念。

## 一、三大维度审查清单

### 1. 信息架构与导航（10 词）
- **控认知负荷**：高级参数默认收起按需展开（`progressive disclosure`）；减少并列选项缩短决策耗时（`Hick's law`）；展示可识别选项/自动补全而非让人凭空回忆（`recognition over recall`）。
- **清晰可预期**：链接与入口文案准确预告点击后的去处（`information scent`）；可点击元素提供清晰视觉意符（`affordance / signifier`）；用用户心智模型而非数据库表结构命名概念（`mental model`）；沿用行业成熟导航惯例（`Jakob's law`）。
- **操作效率与零态**：高频/移动端主目标做大做近，保证热区尺寸（`Fitts's law`）；空页绝不只写“暂无数据”，必须提供可执行下一步或模板（`empty state`）；为高频用户提供 `⌘K` 命令面板与快捷键直达（`keyboard-first / command palette`）。

### 2. 容错性与用户信任（8 词）
- **无痛纠错**：可逆删除用即时生效 + Toast 撤销替代烦人确认弹窗（`undo over confirm`）；高危不可逆操作通过约束与防呆前置拦截（`poka-yoke`）；校验出错时绝不清空用户已填表单并给明确恢复动作（`error prevention / recovery`）。
- **全态与韧性**：每个组件/页面必须完整设计「空态、加载态、异常态、超长截断/溢出态」（`complete state coverage`）；依赖挂掉或弱网时保持核心价值可用，绝不白屏 500（`graceful degradation`）。
- **数据安全底线**：支付/提交等写操作自带幂等键防重试重复执行（`idempotency`，与 `principle-make-operations-idempotent` 对齐）；编辑草稿持续本地保存确保崩溃刷新零丢稿（`autosave / no lost work`）；需要 0ms 写入与离线可用时采用本地优先同步架构（`local-first`）。

### 3. 视觉一致性与稳定性（8 词）
- **零抖动与状态准确**：图片、异步模块提前预留尺寸杜绝加载顶跳误触（`layout shift / CLS`）；动态列表严禁拿数组 `index` 当 key，必须绑定稳定业务 ID（`stable identity`）；实时计时器与表格数字启用 `font-variant-numeric: tabular-nums` 防止左右抖动（`tabular numerals`）。
- **细节与系统化**：用字号、对比度与留白建立扫读层级（`visual hierarchy`）；颜色/间距/圆角全部抽成语义化变量支持深浅色（`design tokens`）；三角形播放键等几何不对称图标按视觉重心微调而非机械居中（`optical alignment`）；嵌套卡片满足 `内圆角 = 外圆角 - 内边距`（`concentric radius`）；高频专业工作台提高有效信息密度而非盲目堆留白（`information density`）。

## 二、完整 26 词详解与标准提需求话术

查阅 [references/ia-trust-visual-26-concepts.md](references/ia-trust-visual-26-concepts.md) 获取全部 26 个概念（`t16`–`t41`）的症状关键词、正反要点与「提需求时的标准说法」。
