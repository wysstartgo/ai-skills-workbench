# 24 条核心工程原则（`principle-*` 完整清单）

本清单完整收录 `pstack` 体系的全部 **24 条工程原则**。在总控模式下按任务阶段按需读取；也可以单独点名某条原则审查当前代码或方案。

## 一、设计与减法原则（7 条）

| # | 原则 ID | 什么时候用 | 核心行动准则 |
| :-: | :--- | :--- | :--- |
| 1 | `principle-laziness-protocol` | 重构、评估 diff 大小，或想新增抽象层时 | 倾向删除，只做能解决问题的最小改动，不引入无收益抽象。 |
| 2 | `principle-foundational-thinking` | 动笔写业务逻辑之前 | 先定核心类型与数据结构；底层形状定对，上层代码自然清晰。 |
| 3 | `principle-redesign-from-first-principles` | 往现有设计里叠加新需求时 | 别打补丁，按「这个需求一开始就存在」从第一性原理重新审视设计。 |
| 4 | `principle-subtract-before-you-add` | 安排新增、重构或重写顺序时 | 先删掉死代码和多余校验，把地基清干净再往上盖。 |
| 5 | `principle-minimize-reader-load` | 代码难以追踪跳转时 | 数一数从问题到答案隔了几层，合并只有一个调用方的无意义包装函数。 |
| 6 | `principle-experience-first` | 做产品、体验或功能范围取舍时 | 用户体验优先于实现方便，宁可少而精。 |
| 7 | `principle-exhaust-the-design-space` | 面对无先例的交互或架构决定时 | 不要赌第一稿，先做两三个原型并排比较再定型。 |

## 二、领域建模、类型与系统边界原则（7 条）

| # | 原则 ID | 什么时候用 | 核心行动准则 |
| :-: | :--- | :--- | :--- |
| 8 | `principle-model-the-domain` | 写有状态逻辑，或 `if/else` 分支散落很多时 | 用状态机、类型模型、查找表代替散落的条件判断。 |
| 9 | `principle-boundary-discipline` | 处理入参校验、错误处理或框架适配时 | 只在系统边界做校验与适配，内部完全信任类型，核心业务逻辑写成纯函数。 |
| 10 | `principle-type-system-discipline` | 设计类型或函数签名时 | 让非法状态在类型层面无法表示；外部数据在边界解析校验，内部不用不安全断言。 |
| 11 | `principle-make-operations-idempotent` | 设计会遭遇崩溃、重启或网络重试的命令/回调/循环时 | 无论之前跑到哪一步中断重跑，最终结果完全一致（不重复扣款、不产生脏副本）。 |
| 12 | `principle-separate-before-serializing-shared-state` | 多个执行者可能同时写同一文件、分支或键时 | 先通过隔离/分片消除共享状态，确实避不开共享时再加锁排队。 |
| 13 | `principle-outcome-oriented-execution` | 做分阶段重写或架构迁移时 | 直接向目标架构收敛，不为过渡的中间状态编写临时兼容代码。 |
| 14 | `principle-migrate-callers-then-delete-legacy-apis` | 新内部 API 已上线但旧调用方仍在时 | 在同一轮变更内迁完所有调用方并彻底删除旧 API，不留历史双轨债。 |

## 三、调试、验证与数据严谨性原则（6 条）

| # | 原则 ID | 什么时候用 | 核心行动准则 |
| :-: | :--- | :--- | :--- |
| 15 | `principle-prove-it-works` | 宣布任何任务完成之前 | 检查真实产物：实际运行功能、读取真实返回值、通读 diff——**“能编译”不算证明**。 |
| 16 | `principle-fix-root-causes` | 排查与修复 Bug 时 | 追到系统第一次出错的源头去修；只有当被处理的状态本身合理时，加防御代码才算修复。 |
| 17 | `principle-attack-the-premise` | 基于同一个前提做的两个修复都失败时 | 立刻停下猜补丁，把隐含前提写下来并直接设计实验验证它本身是否成立。 |
| 18 | `principle-sequence-verifiable-units` | 安排多步开发与提交顺序时 | 拆成每一步都能独立验证的小单元，验证通过一个再推进下一个。 |
| 19 | `principle-test-behavior-not-implementation` | 编写、修改或审视测试用例时 | 断言外部可观察的行为而非内部实现细节；内部重构时好测试不该误挂。 |
| 20 | `principle-explain-the-number` | 测量性能之前，以及相信或汇报任何性能数字之前 | 找出真正的瓶颈与限制因素，排除测错对象、未热身或死代码消除等假象。 |

## 四、杠杆、防复发与协作效率原则（4 条）

| # | 原则 ID | 什么时候用 | 核心行动准则 |
| :-: | :--- | :--- | :--- |
| 21 | `principle-build-the-lever` | 面对任何重复、繁琐或不简单的工作时 | 写脚本、codemod 或生成器去批量完成或自动证明，绝不纯手工硬扛。 |
| 22 | `principle-encode-lessons-in-structure` | 同一条规则或纠正已经对 Agent 说第二遍时 | 别再只写文档提醒，按「架构 > 类型 > 自带修法的 Lint > 测试 > 文档」固化进代码结构。 |
| 23 | `principle-guard-the-context-window` | 会话上下文渐满或面对海量日志/文件扫描时 | 把大体积输出交给子代理过滤，主对话线程只保留高信噪比摘要。 |
| 24 | `principle-never-block-on-the-human` | 想停下来问「要不要做 X」而 X 可撤销时 | 可逆操作先干完再展示结果让人类纠正；仅对不可逆高风险操作暂停确认。 |
