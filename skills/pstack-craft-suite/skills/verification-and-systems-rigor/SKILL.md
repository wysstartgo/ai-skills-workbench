---
name: verification-and-systems-rigor
description: Use when fixing bugs with TDD, stress-testing high-risk diffs adversarially (interrogate), auditing benchmark claims (benchmark-checklist), modeling state transitions or concurrency formally with TLA+/statechart, or diagnosing race conditions, tail latency, backpressure, eventual consistency, liveness, deadlocks, linearizability, and vacuously-true bugs.
---

# 系统并发、压测与形式化验证（`verification-and-systems-rigor`）

整合 `pstack` 全部 6 个验证与测试工作流（`tdd`、`interrogate`、`benchmark-checklist`、`statechart`、`create-formal-verification-skill`、`maintain-formal-verification-skill`）、验证类工程原则，以及 `craft-69` 分类 08（系统底层与形式化正确性 10 词），专门守住**并发、状态机、性能口径与边界正确性**底线。

## 一、六大工程验证工作流

### 1. 红绿灯测试驱动修复（`tdd`）
适用：存在便宜、快捷的本地测试入口（如“金额为 0 时折扣计算返回 `NaN`”）。
- **步骤**：先写一个会失败的测试 → 运行并确认它**确实因为目标 Bug 失败** → 编写修复 → 重新运行确认通过（修复前失败测试应排在修复 commit 之前）。
- **务实降级**：若强行写单测需要海量 Mock、缓慢 E2E 或生产数据，改用最贴近真实行为的可执行检查，并在交付中说明原因与替代证明。
- **核心原则**：`principle-test-behavior-not-implementation`（测外部可观察行为，不锁死内部实现）、`principle-fix-root-causes`（追到系统第一次出错处修复）、`principle-attack-the-premise`（同前提连修两次失败就立刻验证前提本身）。

### 2. 对抗式压力测试（`interrogate`）
适用：设计有争议或改动风险高，合并前希望被“全力攻破”。默认审查当前分支相对基线分支的全部改动（含未提交更改）。
- **铁律**：派多个视角扮演对手寻找漏洞；**只有能用实际运行命令证明的问题才保留**；**只报告、不擅自修复**。
- **固定输出**：① 复述改动意图；② 每个已验证问题附「复现命令 + 真实输出 + 如何违背意图」；③ 被丢弃的猜想按对手计数并说明淘汰原因。

### 3. 性能数字 7 问核查（`benchmark-checklist`）
适用：PR 宣称提速/退化（如“改 JSON 序列化快了 30%”）或在库/配置间凭跑分选型，落实 `principle-explain-the-number`。
- **先给明确结论**：`更快` / `更慢` / `没有可测差异` / `无法判断`，再附带单位的数字、运行次数、波动范围与瓶颈定位。
- **必须逐条过检的 7 个问题**：
  1. 真正的瓶颈在哪里？
  2. 对比双方是否都按生产模式充分调优与热身？
  3. 测出的结果是否违背或超过硬件物理上限？
  4. 基准运行期间有没有静默报错或跳过？
  5. 多次运行结果是否可稳定重复？
  6. 该优化对用户等待的**整条端到端路径**是否有实际意义？
  7. 被测的工作是否真的执行了（排除编译器死代码消除或命中异常缓存）？

### 4. 状态机模型检查与绘图（`statechart`）
适用：验证订单、支付、协议或服务状态流转（如“已退款订单不能再发货”），或把复杂 Bug 具象化为状态路径。
- 使用 **TLC（TLA+ 模型检查器）** 校验状态模型，并用业务术语输出 **Mermaid 状态图**；若违反不变式，给出到达违规状态的**最短步骤序列**。
- **本机前提**：需安装 `~/.local/share/tlaplus/tla2tools.jar`（TLC v1.7.4）与 Java 21；缺失时应明确停下提示下载。

### 5. 创建与维护形式化验证（`create-formal-verification-skill` / `maintain-formal-verification-skill`）
适用：并发、重试、状态机、解析器等“常规单测只能测到想到的情况，必须穷举所有顺序/输入”的高代价代码。
- **创建规则**：
  - 事件顺序/并发类问题默认用 **TLA+**；代码对全量输入正确性用直接运行在代码上的验证器；
  - **变异校验铁律**：每条性质必须在**故意改坏代码/去掉检查**时失败一次，以证明验证本身有效而非假绿灯；
  - 发现当前代码违反性质时如实报告——**绝不削弱模型去迁就 Bug，也不擅自修改产品代码**；
  - 交付报告含验证目标、选型理由、验证上限、发现问题、运行命令与未覆盖边界，并沉淀为项目内可重跑的 `verify` 技能。
- **维护对齐**：代码经重构/合并后重跑对齐，每条检查给出明确状态：`一致（in sync）` / `已更新（updated）` / `发现 bug（bug，指出引入提交与代码术语反例步骤）` / `受阻（blocked）`。

---

## 二、系统底层与形式化正确性 10 词速查

排查线上诡异并发、卡死、闪回旧值或假绿灯问题时，直接对照下表定位：

| 常见故障症状 | 精确概念 | 核心防范手段 |
| :--- | :--- | :--- |
| 搜索框后发先至、旧响应覆盖新结果 | `race condition / last-write-wins` | `AbortController` 取消过时请求或比对递增请求序号 |
| 高频输入/滚动触发接口雪崩 | `debounce / throttle` | 停手才发用防抖，匀速限流用节流 |
| 单接口 P99 看着还行，一并发扇出全页变慢 | `tail latency (p99)` | 严控扇出放大效应，设超时、对冲请求或降级缓存 |
| Serverless/首屏冷启动明显卡顿 | `cold start` | 关键路径预热、缩减初始化体积与懒加载 |
| 生产速度远超消费速度导致 OOM/卡死 | `backpressure`（背压） | 有界队列、合批、限速或丢弃策略传导压力 |
| 刚改完头像/状态刷新又短暂看到旧值 | `eventual consistency` | 识别主从复制延迟，必要时做读己之写或前端短时覆盖 |
| 加载转圈永不结束、状态卡死不再推进 | `liveness`（活性） | 保证所有路径（含异常/超时）必有 `finally` 终态推进 |
| 弹窗焦点陷阱循环抢占、互斥锁互等卡死 | `deadlock freedom`（无死锁性） | 消除循环等待与焦点/滚动条反复抖动（活锁） |
| 写入成功后后续读取仍“时光倒流”闪回旧值 | `linearizability`（线性一致性） | 写后读强一致保证或版本号单调递增防回退 |
| 空数组 `every()` 返回 `true` 导致校验误放行 | `vacuously true`（空真） | 在全称量化判断前显式校验 `length > 0` |

完整 10 词直觉拆解与标准「提需求时的说法」见 [references/systems-and-formal-10-concepts.md](references/systems-and-formal-10-concepts.md)。
