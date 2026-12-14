# 系统底层与形式化正确性 10 个核心概念详解

完整收录 `craft-69` 分类 08（Systems, Concurrency & Formal Logic）全部 10 个底层系统概念（含 @poteto 独有的活性、无死锁性、线性一致性、空真 4 词与 @chenchengpro 6 词），与形式化验证及对抗压测配合使用。

## 08 系统底层与形式化正确性（Systems, Concurrency & Formal Logic · 10 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `t58` | **race condition / last-write-wins** | 竞态与最后写入胜出 | 乱序 / 覆盖 / 搜索框 | Prevent slow old responses from overwriting new ones |
| `t59` | **debounce / throttle** | 防抖与节流 | 输入 / 滚动 / 频率 | Shape noisy event bursts into calm work |
| `t60` | **tail latency (p99)** | 尾延迟 (P99) | 慢请求 / 长尾 / 并发 | Fan-out requests amplify rare p99 spikes fast |
| `t61` | **cold start** | 冷启动 | 首屏 / 启动慢 / serverless | First-hit boot penalty before a path warms up |
| `t62` | **backpressure** | 背压 | 爆内存 / 卡死 / 日志流 | Pace producers to match what consumers can drain |
| `t63` | **eventual consistency** | 最终一致性 | 主从 / 延迟 / 旧头像 | Replicas diverge briefly before converging |
| `c9` | **liveness** | 活性 | 卡死 / 永动转圈 / loading | Good things eventually happen—never lock forever |
| `c10` | **deadlock freedom** | 无死锁性 | 死锁 / 活锁 / 弹窗 | Eliminate circular waits and focus-trap lockups |
| `c11` | **linearizability** | 线性一致性 | 时光倒流 / 闪回旧值 / 强一致 | Once a write finishes, no later read sees old data |
| `c12` | **vacuously true** | 空真 | 空数组 / every / 假绿灯 | Array.every() returns true on empty lists |

### `t58` race condition / last-write-wins（竞态与最后写入胜出）

- **来源**：@chenchengpro ｜ **症状触发词**：`乱序 覆盖 搜索框 abortcontroller stale response overwrite`
- **核心直觉**：网络响应不会按发出顺序回来。谁后到就覆盖界面（**Last-Write-Wins**），会导致输入框明明写着 `"react"`，下面列表却突然跳成 `"r"` 的结果。
- **前端标准解法**：发新请求前用 `AbortController` 取消旧请求，或用单调递增 `requestId` 丢弃过时响应。
- **提需求时的标准说法**：
  ```text
  修复搜索联想与标签切换的 race condition：用 AbortController 或递增请求序号丢弃迟到的旧响应，避免 last-write-wins 误覆盖。
  ```

### `t59` debounce / throttle（防抖与节流）

- **来源**：@chenchengpro ｜ **症状触发词**：`输入 滚动 频率 限流 input scroll rate limit batch`
- **核心直觉**：**Debounce（防抖）**是“等你停手 300ms 后再合并发最后一次”（如搜索框联想、自动保存）；**Throttle（节流）**是“不管按多快，每 200ms 最多放行一次”（如滚动监听、窗口缩放）。
- **别混用**：滚动加载用防抖会滚到底才动显得极卡；搜索框用节流会在打字中途多发一堆无用请求。
- **提需求时的标准说法**：
  ```text
  给搜索输入加 250ms debounce（防抖），给滚动/窗口 resize 回调加 throttle（节流），避免把接口和主线程打爆。
  ```

### `t60` tail latency (p99)（尾延迟 (P99)）

- **来源**：@chenchengpro ｜ **症状触发词**：`慢请求 长尾 并发 概率 slow outlier fanout percentile`
- **核心直觉**：平均值（Avg）和 P50 会掩盖最痛的那 1% 慢请求；**一旦一个页面并发调 20 个接口，踩中 P99 的概率立刻飙到 18%（每 5 次打开就卡一次）**。
- **经典论文**：Jeff Dean《*The Tail at Scale*》。前端应减少瀑布流串行请求、独立渲染局部卡片，别让最慢的 1 个接口卡死整屏。
- **提需求时的标准说法**：
  ```text
  不要只看平均 RT，请盯住 tail latency (p99) 并拆分页面并发依赖，防止单个长尾慢请求拖垮整个首屏。
  ```

### `t61` cold start（冷启动）

- **来源**：@chenchengpro ｜ **症状触发词**：`首屏 启动慢 serverless 预热 boot warmup latency`
- **核心直觉**：Serverless 函数、边缘 Worker、大型客户端从零拉起的那第一下往往耗时 1–3 秒，而这**偏偏是新用户对你的第一印象**。
- **优化手段**：最小化启动依赖包、按需懒加载、热实例池预热、给冷启动阶段配专属的骨架或预取。
- **提需求时的标准说法**：
  ```text
  排查首屏和 Serverless API 的 cold start 瓶颈：拆减初始化大依赖，或在用户登录前预热热实例池。
  ```

### `t62` backpressure（背压）

- **来源**：@chenchengpro ｜ **症状触发词**：`爆内存 卡死 日志流 合批 队列 queue overflow oom stream`
- **核心直觉**：上游生产速度远超下游消费能力（比如 WebSocket 每秒推 500 条终端日志或行情），**下游必须反向告知上游“慢点发”，或者合批/丢弃旧帧，否则队列撑爆、页面瞬间卡死**。
- **终端 / 实时看板必修课**：用 `requestAnimationFrame` 合批渲染 + 环形缓冲区（Ring Buffer）封顶内存，不要来一条消息就 `setState` 一次。
- **提需求时的标准说法**：
  ```text
  给这个实时流订阅加上 backpressure：使用有界缓冲区并按 rAF 帧率合批渲染，防止高频推送把主线程和内存打爆。
  ```

### `t63` eventual consistency（最终一致性）

- **来源**：@chenchengpro ｜ **症状触发词**：`主从 延迟 旧头像 同步 replica lag converge async`
- **核心直觉**：分布式多副本不要求全球同毫秒一致，只保证**只要不再有新写入，几百毫秒后所有节点最终会收敛成同一份数据**。
- **UI 层如何兜底**：如果用户刚改完头像立刻读从库看到旧图，会怀疑保存失败。通常在前端叠加 **Read-Your-Writes（读己之写）** 或本地乐观缓存，替用户藏住复制延迟。
- **提需求时的标准说法**：
  ```text
  后端采用 eventual consistency 导致用户改完立刻刷新看到旧值，请在前端补一层 read-your-writes 缓存或短时间读主库策略。
  ```

### `c9` liveness（活性）

- **来源**：@poteto 独有 ｜ **症状触发词**：`卡死 永动转圈 loading 不推进 safety stuck spinner finally`
- **核心直觉**：**Safety** 保证“坏事永不发生”，**Liveness** 保证“好事最终一定会发生”，只追求前者，一个彻底卡死的程序就能拿满分。
- **深刻洞察**：Safety 违规可由**有限步骤反例**当场抓获；Liveness 违规只在**无限执行**中暴露（很难区分“永远卡死”还是“特别慢”）。
- **依赖前提**：活性离不开调度器或网络的**公平性假设（Fairness）**。
- **提需求时的标准说法**：
  ```text
  除了防重复提交（safety），请审查这个表单和弹窗状态机的 liveness：任何异常、超时或取消路径都必须保证 loading 遮罩最终解除。
  ```

### `c10` deadlock freedom（无死锁性）

- **来源**：@poteto 独有 ｜ **症状触发词**：`死锁 活锁 弹窗 焦点 滚动条 抖动 lock cycle modal thrash`
- **核心直觉**：系统不要会陷入相互持锁等待的永久僵局；打破 Coffman 四条件之一（最常用**全局固定加锁顺序**）即可根治循环等待。
- **进度保证阶梯**：`Deadlock-free` < `Starvation-free` < `Lock-free` < `Wait-free`。
- **别忘 Livelock（活锁）**：双方都在疯狂动作但毫无实际进展。
- **提需求时的标准说法**：
  ```text
  请把多个全局弹窗收拢进单一优先队列以保证 UI deadlock freedom，并检查 ResizeObserver 回调是否存在滚动条临界点引发的 layout livelock。
  ```

### `c11` linearizability（线性一致性）

- **来源**：@poteto 独有 ｜ **症状触发词**：`时光倒流 闪回旧值 强一致 缓存 stale read flashback`
- **核心直觉**：尽管读写有耗时且并发重叠，每个操作看起来都在发起与返回之间的**某一瞬间点原子生效**，写一旦返回，此后任何人都不可能再读到旧值。
- **高频混淆辨析**：`Linearizability`（单对象 + 实时顺序） vs `Serializability`（多对象事务隔离）；合体即为 `Strict Serializability`。
- **代价值得权衡**：跨节点共识需付 RTT 与可用性代价（CAP/PACELC）。
- **提需求时的标准说法**：
  ```text
  修复切页后状态短暂闪回旧值的问题：在前端请求层加上版本号 / AbortController，确保已完成的写入不会被迟到的旧查询响应覆盖（满足 client-side linearizability）。
  ```

### `c12` vacuously true（空真）

- **来源**：@poteto 独有 ｜ **症状触发词**：`空数组 every 假绿灯 表单 误亮 empty array every bug guard`
- **核心直觉**：全称命题“集合中所有元素都满足 P”在**集合为空**时在逻辑上严格为真（找不到反例），这是代码与 AI 写测试中最阴险的“假绿灯”陷阱。
- **语言级暗礁**：JS `[].every(fn) === true`、Python `all([]) === True`；权限门禁拿到空审批列表会直接 **Fail-Open**。
- **测试坑**：`for (const x of list) expect(...)` 在空列表时 0 断言却绿灯。
- **提需求时的标准说法**：
  ```text
  审计这个表单的提交禁用逻辑、权限 .every() 校验和 E2E 断言，确认没有任何一条在空列表时是 vacuously true（必须补非空守卫）。
  ```
