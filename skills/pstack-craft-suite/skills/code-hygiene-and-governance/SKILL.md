---
name: code-hygiene-and-governance
description: Use before code review or when cleaning up redundant comments (no-comments), permanently preventing recurring agent/developer mistakes via structural guardrails (correct), or writing and auditing TypeScript types strictly without unsafe assertions (typescript-best-practices).
---

# 代码清理与仓库防复发治理（`code-hygiene-and-governance`）

整合 `pstack` 的「代码清理与仓库治理」三大工作流（`no-comments`、`correct`、`typescript-best-practices`）及 5 条治理类工程原则，把**一次性人工提醒**升级为**编译期与工具链自动拦截的永久护栏**。

## 一、三大核心治理工作流

### 1. 注释清理与约束代码化（`no-comments`）
适用：提 PR 或代码审查前清理 diff（不指定范围时，默认审查当前分支相对主分支的全部改动，含未提交部分）。
- **三步清理动作**：
  1. **删除复述代码的废话注释**（只重复函数名或下一行字面意思的注释）；
  2. **修掉注释所掩盖的变通写法**（别用 `// HACK: 临时绕过...` 掩盖坏代码，直接修根因）；
  3. **把注释里的隐式约束升级成代码检查**（如“调用前必须先初始化” → 改为类型约束、断言或 Lint 规则；**编码约束前先向人类确认**）。
- **固定汇报**：删除注释数量、保留/恢复的必要注释、顺手完成的根因修复，以及建议升级为类型/测试/Lint 的约束清单。

### 2. 彻底消灭 Agent 重复犯错（`correct`）
适用：当你发现自己**已经第二次纠正 Agent（或团队成员）犯同一类错误**时（如“总在组件里直接调 `fetch` 而不是用 `apiClient`”），践行 `principle-encode-lessons-in-structure`。
- **5 层修复优先级（从高到低，严禁偷懒只写文档）**：
  1. **架构层**：通过模块隔离/封装让错误调用方式在结构上不存在；
  2. **类型层**：让非法用法无法通过编译；
  3. **自带修法的 Lint 规则**：报错信息直接告诉 Agent 应该怎么改（如“请改用 `apiClient.request`”）；
  4. **自动化测试 / 守卫测试**；
  5. **文档 / 规则说明**（仅在前 4 层确实不可行时放最后）。
- **交付硬标准**：列出每类错误的真实证据、选定的修复层级及为何更高层级行不通；**每类修复单独提交一个 commit，并证明新检查确实会在真实历史错误样本上失败**。

### 3. TypeScript 严格类型审查（`typescript-best-practices`）
适用：编写或审查任意 `.ts` / `.tsx` 文件（优先应用 `principle-type-system-discipline`）：
- 用 **可辨识联合（Discriminated Unions）** 表示多态变体，绝不用一堆可选布尔字段拼装非法组合；
- 给易混淆的基础类型（如 `UserId`、`OrderId`、`Cents`、`Ms`）加 **品牌类型（Branded Primitives）** 防传参串位；
- 所有外部输入（API 响应、JSON、URL 参数）一律先标为 **`unknown`**，在系统边界解析校验后再进入核心逻辑；
- **禁止使用不安全的 `as` 强转**；需要保留字面量推断同时校验结构时用 **`satisfies`** 替代 `as`；
- 在联合类型分支末端用 **`never` 做穷尽检查（Exhaustiveness Check）**，确保新增枚举成员时编译器强制暴露遗漏分支。

## 二、治理原则与详细检查表

查阅 [references/governance-rules-and-ts-checklist.md](references/governance-rules-and-ts-checklist.md) 获取 5 条治理原则对照与 TypeScript 逐条审查模板。
