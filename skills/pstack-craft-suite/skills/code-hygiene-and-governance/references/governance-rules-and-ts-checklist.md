# 仓库治理 5 原则与 TypeScript 审查清单

## 一、配套工程治理原则（5 条）

| 原则 ID | 什么时候用 | 执行要点 |
| :--- | :--- | :--- |
| `principle-encode-lessons-in-structure` | 同一条规则已经口头/文档强调第二遍 | 立即升级为架构约束、类型、自带修法的 Lint 规则、守卫测试或脚本。 |
| `principle-subtract-before-you-add` | 准备新增功能、重构或重写 | 先删掉死代码、废弃开关与多余校验，再在干净地基上做加法。 |
| `principle-outcome-oriented-execution` | 分阶段重构或架构迁移 | 直接向最终目标架构收敛，不为过渡的中间态写临时双轨兼容胶水。 |
| `principle-migrate-callers-then-delete-legacy-apis` | 新内部 API 上线但旧调用方未清完 | 在同一轮任务中迁完所有调用方并立即删除旧 API，杜绝新旧并存。 |
| `principle-build-the-lever` | 批量清理或重复改造 | 写脚本、AST codemod 或规则检查器批量完成并自证，不纯手工逐个改。 |

## 二、TypeScript 严格类型逐条审查清单

审查 `.ts` / `.tsx` 变更时逐条核对并给出 `file:line` 修改建议：

1. **状态建模（Discriminated Unions）**：是否存在 `{ loading?: boolean; error?: Error; data?: T }` 这种允许同时 `loading=true` 又带 `error` 的松散结构？改为 `status: 'idle' | 'loading' | 'success' | 'error'` 可辨识联合。
2. **基础类型防混淆（Branded Types）**：函数参数中连续出现多个 `string` 或 `number`（如 `(userId: string, tenantId: string)` 或 `(amount: number, timeout: number)`）时，是否用品牌类型防止顺序传反？
3. **外部边界输入（`unknown` over `any`）**：网络响应、`JSON.parse`、`localStorage`、第三方回调参数是否以 `unknown` 接入并经类型守卫/Schema 解析？
4. **消灭不安全 `as`**：是否存在用 `as Foo` 掩盖真实类型不匹配的代码？能校验改类型守卫，只做结构约束检查改 `satisfies`。
5. **穷尽检查（`never`）**：`switch` 或条件链处理联合类型时，是否在 `default` 分支使用 `const _exhaustive: never = value;` 确保未来新增变体必报编译错？
6. **避免空真（关联 `craft-69` `c12`）**：对集合做 `arr.every(...)` 断言前，是否明确处理了空数组边界？

## 三、`correct` 5 层防复发决策模板

每次排查重复错误按此表自顶向下选定最高可行层：

```text
Layer 1: 架构隔离（让错误 API 在当前模块不可见/不可导入）
   ↓ 不可行时说明原因
Layer 2: 类型系统（让错误调用直接编译失败）
   ↓ 不可行时说明原因
Layer 3: 带修复指引的 Lint（报错里直接写清正确替代写法）
   ↓ 不可行时说明原因
Layer 4: 守卫测试 / 架构单测（对真实历史错误样本红灯验证）
   ↓ 不可行时说明原因
Layer 5: 文档 / AGENTS.md（最后兜底，且保持极简）
```
