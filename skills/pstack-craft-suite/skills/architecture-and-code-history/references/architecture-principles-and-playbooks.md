# 架构决策与代码考古：9 条核心工程原则速查

在进行 `architect`、`arena`、`why` 或 `blast-radius` 时，优先对照以下 9 条 `pstack` 架构与建模原则做取舍：

| 原则 ID | 触发时机 | 审查提问与执行准则 |
| :--- | :--- | :--- |
| `principle-laziness-protocol` | 评估 diff 大小或准备新增抽象层 | 能不能通过“删代码”而不是“加抽象”解决问题？只做满足目标的最小改动。 |
| `principle-foundational-thinking` | 动笔写任何核心业务逻辑之前 | 先把核心类型、数据结构与状态所有权定准；数据形状对，流程自然直。 |
| `principle-redesign-from-first-principles` | 往老模块叠加新需求时 | 如果这个需求从第一天就存在，系统应该长什么样？避免层层打补丁。 |
| `principle-minimize-reader-load` | 读代码要跳四五层文件才能找到真相 | 数一数从问题到答案隔了几层，合并只有一个调用方的透传包装函数。 |
| `principle-exhaust-the-design-space` | 没有先例的交互或关键架构选型 | 先做 2–3 个原型并排对比（对应 `architect` / `arena`），别赌第一直觉。 |
| `principle-model-the-domain` | 逻辑有状态流转，或 `if/else` 散落各处 | 用状态机、可辨识联合、查找表集中建模，消灭隐式状态组合。 |
| `principle-boundary-discipline` | 处理参数校验、错误处理、第三方适配 | 只在系统入口边界做解析和校验，内部完全信任类型、业务逻辑保持纯函数。 |
| `principle-type-system-discipline` | 设计函数签名与对外接口 | 让非法状态在编译期就无法表示；外部数据先作为 `unknown` 在边界解析。 |
| `principle-separate-before-serializing-shared-state` | 多执行者可能并发写同一文件、分支或 Key | 先消除共享（隔离/分片/独立副本），确实无法消除时再加锁串行化。 |

## `blast-radius` 5 级证明梯子参考

汇报改动安全性时，必须显式标出关键安全事实实际达到的最高证明层级（绝不把口头推演包装成实证）：

1. **仅声称（Claimed）**：只凭经验判断，尚未核对代码；
2. **指出代码行（Code Pointer）**：找到了对应逻辑的 `file:line`，但未覆盖所有调用路径；
3. **推演排除（Reasoned）**：通过静态调用链分析排除了冲突路径；
4. **跑脚本证明（Scripted Proof）**：编写并运行了最小复现/断言脚本，给出真实命令与输出；
5. **应用内复现（In-App Proof）**：在真实运行的应用或集成环境中端到端验证通过。
   > 若以上都做不到，必须诚实标注 **「未证明」** 并列出合并前最值得补跑的检查项。
