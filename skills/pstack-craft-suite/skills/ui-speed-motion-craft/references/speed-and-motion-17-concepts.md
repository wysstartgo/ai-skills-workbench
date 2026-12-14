# 响应速度与动效手感 17 个核心概念详解

完整收录 `craft-69` 分类 01（响应速度与感知快感，8 词）与分类 02（动效、手感与微交互，9 词），共 17 个高频前端体感概念与标准提示词。

## 01 响应速度与感知快感（Responsiveness & Perceived Speed · 8 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `t1` | **perceived latency** | 感知延迟 | 慢 / 卡顿 / 等待 | Feels fast even over slow networks |
| `t2` | **response time limits** | 响应时间三阈值 | nielsen / 0.1s / 1s | 0.1s / 1s / 10s human attention limits |
| `t3` | **Doherty threshold** | 多尔蒂阈值 (400ms) | 400ms / 心流 / 响应速度 | Sub-400ms loop that keeps users in flow |
| `t4` | **optimistic UI** | 乐观 UI | 点赞 / 秒反馈 / 回滚 | Reflect success instantly, rollback on failure |
| `t5` | **skeleton screen** | 骨架屏 | 加载 / 占位 / 闪屏 | Match final layout to erase blank waits |
| `t6` | **stale-while-revalidate** | 过期先用・后台刷新 | swr / 缓存 / 刷新 | Serve cached data at 0ms, refresh silently |
| `t7` | **prefetch on intent** | 意图预取 | hover / 悬停 / 预加载 | Fetch before the click lands |
| `t8` | **animate the result, not the wait** | 动画化结果而非等待 | loading / 转圈 / 入场 | Spend motion budget on the arrival, not the spinner |

### `t1` perceived latency（感知延迟）

- **来源**：@poteto & @chenchengpro 共有 ｜ **症状触发词**：`慢 卡顿 等待 焦虑 体感 slow lag wait anxious streaming feel`
- **核心直觉**：用户感受到的“慢”往往不是因为绝对毫秒数，而是**盯着空白死等、没有即时回响的焦虑感**。
- **核心杠杆**：按下瞬间反馈（<16ms）、骨架屏、流式渲染、预取、乐观更新，能把同样 1.6s 的等待压缩成“秒开体感”。
- **心理学原理**：有进度/有内容可扫视的等待，主观体感通常只有空白等待的一半。
- **提需求时的标准说法**：
  ```text
  接口耗时暂时压不下去，请通过首帧骨架屏、流式输出和即时按压反馈来降低 perceived latency。
  ```

### `t2` response time limits（响应时间三阈值）

- **来源**：@chenchengpro ｜ **症状触发词**：`nielsen 0.1s 1s 10s 加载 进度条 threshold spinner progress`
- **核心直觉**：Jakob Nielsen 提出的三大人类感知红线：**0.1 秒（瞬时）、1 秒（保流）、10 秒（失焦）**，决定了你该用什么反馈组件。
- **反模式**：给一个 60ms 就能完成的请求挂全屏转圈，反而制造闪屏焦虑（延迟出现 spinner 至少推迟 200–300ms）。
- **长任务法则**：超过 2–3s 给出确定进度条或预计剩余时间，超过 10s 允许后台执行与通知。
- **提需求时的标准说法**：
  ```text
  按 response time limits 设计加载反馈：100ms 内静默完成，超过 300ms 才淡入骨架/微状态，超过 3s 提供可取消的进度指示。
  ```

### `t3` Doherty threshold（多尔蒂阈值 (400ms)）

- **来源**：@chenchengpro ｜ **症状触发词**：`400ms 心流 响应速度 linear flow productivity snappy`
- **核心直觉**：1982 年 IBM 研究发现：当系统响应低于 **400ms** 时，用户与电脑的交互节奏形成正向共振，生产率会非线性跃升。
- **产品启示**：像 Linear、Superhuman、Raycast 之所以让人“上瘾”，核心就是把 95% 的核心交互硬压在 400ms（甚至 50ms）以内。
- **工程做法**：本地索引搜索、内存缓存、乐观更新、键盘直达。
- **提需求时的标准说法**：
  ```text
  把这个列表筛选和切换交互的端到端响应压进 Doherty threshold（<400ms），必要时用本地内存过滤 + 后台增量同步。
  ```

### `t4` optimistic UI（乐观 UI）

- **来源**：@poteto & @chenchengpro 共有 ｜ **症状触发词**：`点赞 秒反馈 回滚 网络延迟 like instant rollback latency`
- **核心直觉**：赌 99% 的写操作都会成功：**先立刻更新界面，再静默发请求；1% 失败时精准回滚并告知原因**。
- **工程三关**：临时 ID 对账、快速连点乱序竞态（版本号/队列）、失败回滚不覆盖后续成功改动。
- **禁区**：扣款、不可逆删除、高失败率操作不可假装成功。
- **提需求时的标准说法**：
  ```text
  点赞/收藏/勾选改用 optimistic UI，并处理快速连点竞态与失败后的无损回滚。
  ```

### `t5` skeleton screen（骨架屏）

- **来源**：@chenchengpro ｜ **症状触发词**：`加载 占位 闪屏 白屏 转圈 loading placeholder flash blank`
- **核心直觉**：提前画出与真实内容**几何尺寸一致的灰色占位轮廓**，既降低等待焦虑，又消灭内容到达瞬间的布局跳动（CLS）。
- **关键细节**：骨架尺寸必须尽量匹配真实内容高度；闪动速度要舒缓（慢波浪给人“快”的错觉，狂闪反而显焦虑）。
- **反模式**：内容本身只需 80ms 就到，强行闪一下骨架屏反而变成“视觉频闪”。
- **提需求时的标准说法**：
  ```text
  把加载转圈替换为尺寸与真实卡片 1:1 匹配的 skeleton screen，避免数据到达时出现布局跳动。
  ```

### `t6` stale-while-revalidate（过期先用・后台刷新）

- **来源**：@chenchengpro ｜ **症状触发词**：`swr 缓存 刷新 秒开 cache refresh stale background`
- **核心直觉**：打开页面瞬间**0ms 立刻渲染上次的缓存数据**，同时在后台悄悄发请求拉最新值，拉回来后再无声更新。
- **出处**：最初是 HTTP `Cache-Control` 策略（RFC 5861），如今被 TanStack Query / Vercel SWR 变成前端数据层标配。
- **注意边界**：适合看板、信息流、列表；**不适合**展示强时效余额或抢票库存（避免误导用户以为还有票）。
- **提需求时的标准说法**：
  ```text
  这个高频切回的列表页请采用 stale-while-revalidate 策略：0ms 渲染本地缓存，后台静默拉新并平滑合并差异。
  ```

### `t7` prefetch on intent（意图预取）

- **来源**：@chenchengpro ｜ **症状触发词**：`hover 悬停 预加载 秒开 preload pointer intent`
- **核心直觉**：人类从“鼠标移到按钮上”到“手指真正按下抬起”之间有 **150–400ms 的黄金空档**，趁这瞬间提前发请求，点击时数据早已就位。
- **常见意图信号**：桌面端 `mouseenter` / `pointerdown`、移动端进入视口（IntersectionObserver）、搜索框停顿预测。
- **节制原则**：只预取幂等、轻量的 GET 数据，弱网（`saveData`）下自动关闭以免浪费流量。
- **提需求时的标准说法**：
  ```text
  给详情入口加上 prefetch on intent（hover 延迟 80ms 或 pointerdown 时预取数据与分包），让用户点击时接近 0ms 打开。
  ```

### `t8` animate the result, not the wait（动画化结果而非等待）

- **来源**：@chenchengpro ｜ **症状触发词**：`loading 转圈 入场 spinner reveal transition`
- **核心直觉**：过度花哨的加载动画会把用户注意力死死钉在“我在等”这件事上；**把动画留给结果优雅入场的那 250ms**，用户记住的是轻盈和愉悦。
- **反模式**：写一个炫技的 3D 旋转 Logo 转圈动画，等完后内容“啪”地一下生硬蹦出来。
- **正向做法**：等待期极度克制（微弱呼吸/静态骨架），结果到来时用轻柔的位移 + 淡入交错登场（staggered reveal）。
- **提需求时的标准说法**：
  ```text
  遵循 animate the result, not the wait：删掉夸张的加载动效，改成克制的加载态 + 结果卡片到达后的轻盈交错入场动画。
  ```

## 02 动效、手感与微交互（Motion, Game Feel & Tactile Craft · 9 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `c1` | **coyote time** | 土狼时间 | 吞键 / 宽限期 / 安全三角 | Grace window after leaving an edge or menu |
| `c3` | **impact frame** | 冲击帧 / 闪帧 | 闪光 / 快门 / 爆发 | 1-2 high-contrast frames that sell impact |
| `t15` | **hitstop / juice** | 顿帧与交互果汁感 | 打击感 / 重量感 / 触觉 | Micro-pause and feedback that give clicks weight |
| `t9` | **frequency-gated motion** | 频次门控动效 | 连点 / 高频 / 动画太慢 | Skip slow transitions during rapid repeated inputs |
| `t10` | **ease-out vs ease-in** | 缓出 vs 缓入曲线 | 贝塞尔 / bezier / 曲线 | Fast entry with ease-out, crisp exit with ease-in |
| `t11` | **interruptible animation** | 可打断动画 | 弹簧 / spring / 中途 | Redirect mid-flight preserving velocity |
| `t12` | **spatial continuity / transform-origin** | 空间连续性与变换原点 | 弹窗 / 原点 / 缩放 | Animate from the element that triggered it |
| `t13` | **rubber-banding** | 橡皮筋阻尼回弹 | 越界 / 滚动 / 阻尼 | Damped resistance at scroll boundaries |
| `t14` | **reduced motion** | 减少动态效果 | a11y / 无障碍 / 晕动 | Respect prefers-reduced-motion with calm fades |

### `c1` coyote time（土狼时间）

- **来源**：@poteto 独有 ｜ **症状触发词**：`吞键 宽限期 安全三角 悬停 菜单 容错 热区 grace period menu hover safe triangle`
- **核心直觉**：离开平台边缘、脚下悬空后的 **80–150ms** 内按下跳跃依然有效，用一点“物理作弊”换取极度跟手的主观体验。
- **词源**：动画《乐一通》威利狼冲出悬崖后在空中悬停一拍才坠落。
- **为什么必须有**：绝对严格的物理判定会被人类感知为“吞键 Bug”。常与 `Jump Buffering`（落地前预输入缓冲）成对出现。
- **提需求时的标准说法**：
  ```text
  给这个悬停子菜单 / 拖拽手势加上 150ms 的 coyote time（宽限期）和安全三角，避免用户稍微偏出边界就立刻关闭。
  ```

### `c3` impact frame（冲击帧 / 闪帧）

- **来源**：@poteto 独有 ｜ **症状触发词**：`闪光 快门 爆发 支付 对比度 flash shutter punch contrast`
- **核心直觉**：在能量爆发最高点插入 **1–3 帧极端高对比度的黑白剪影/反色抽象帧**，快到看不清细节，却直击视皮层传达“耀眼与爆发”。
- **与 Hitstop 的区别**：`Hitstop` 操纵**时间**（冻结制造重量），`Impact Frame` 操纵**对比度与构图**（强反差制造能量）；两者常联手出击。
- **无障碍底线**：务必尊重 `prefers-reduced-motion`，避免高频闪烁引发不适。
- **提需求时的标准说法**：
  ```text
  在支付成功 / 截屏确认的高潮瞬间加 1–2 帧克制的 impact frame 高对比闪光，并确保 prefers-reduced-motion 下优雅降级为淡入。
  ```

### `t15` hitstop / juice（顿帧与交互果汁感）

- **来源**：@poteto & @chenchengpro 共有 ｜ **症状触发词**：`打击感 重量感 触觉 震动 粒子 tactile punch micro-pause particles`
- **核心直觉**：**Juice（果汁感）**是指在不改变核心逻辑的前提下，通过按压微缩、极短顿帧、弹簧回弹、粒子与音效/震动叠加出的“干脆利落的微交互反馈”。
- **克制使用**：把 Juice 留给**值得庆祝的里程碑动作**（完成清单、发版成功、通关连胜），切忌每个普通按钮都撒彩带。
- **提需求时的标准说法**：
  ```text
  给“发布成功/完成今日全部任务”这个里程碑动作加一点克制的 juice（按压微顿 50ms + 弹性勾选 + 轻量粒子）。
  ```

### `t9` frequency-gated motion（频次门控动效）

- **来源**：@chenchengpro ｜ **症状触发词**：`连点 高频 动画太慢 拖泥带水 rapid clicks slow skip repeat`
- **核心直觉**：**用户每天只见一次的动画可以华丽；用户每分钟按 20 次的操作必须近乎零延迟。**
- **黄金法则**：动效时长应当与操作频率成反比，引导页/支付成功 400ms 很爽，但切 Tab、打开命令面板、键盘上下移动超过 100ms 就会让人抓狂。
- **进阶技巧**：检测连续输入节奏，一旦进入连点模式自动把过渡压到 0–50ms。
- **提需求时的标准说法**：
  ```text
  按 frequency-gated motion 原则分级动效：键盘导航与高频切换去掉过渡动画（≤60ms），只给低频重要状态切换保留柔和动效。
  ```

### `t10` ease-out vs ease-in（缓出 vs 缓入曲线）

- **来源**：@chenchengpro ｜ **症状触发词**：`贝塞尔 bezier 曲线 入场 退场 curve enter exit easing`
- **核心直觉**：**入场永远用 `ease-out`（快起慢停）**，退场才用 `ease-in`（慢起快走），起步快让系统显得无比跟手。
- **为什么入场忌用 ease-in**：`ease-in` 开头像拖着铅球慢慢加速，用户会误以为按钮卡了 150ms 才响应。
- **经典曲线**：入场 `cubic-bezier(0.16, 1, 0.3, 1)`，退场更快（约为入场时长的 70%）。
- **提需求时的标准说法**：
  ```text
  把所有弹窗、抽屉的入场曲线从 linear/ease-in 改为强 ease-out（如 cubic-bezier(0.16,1,0.3,1)），退场改用更短的 ease-in。
  ```

### `t11` interruptible animation（可打断动画）

- **来源**：@chenchengpro ｜ **症状触发词**：`弹簧 spring 中途 折返 锁死 cancel velocity redirect`
- **核心直觉**：用户在动画播到一半时改变主意（比如刚打开抽屉就马上点关闭），**界面必须立刻继承当前速度折返，不能锁死输入或生硬瞬移**。
- **技术秘诀**：基于时间曲线的 `keyframes` 很难平滑中断；基于物理的**弹簧动画（Spring Physics）**天然保留位置与初速度，随时可无缝改目标。
- **标杆案例**：iOS 桌面 App 打开到一半立刻上滑退回，全程丝毫不卡顿。
- **提需求时的标准说法**：
  ```text
  把这个抽屉/浮层做成 interruptible animation（使用弹簧物理而非锁死状态的固定时长动画），确保半途反手操作立刻平滑折返。
  ```

### `t12` spatial continuity / transform-origin（空间连续性与变换原点）

- **来源**：@chenchengpro ｜ **症状触发词**：`弹窗 原点 缩放 方向 popover anchor grow origin`
- **核心直觉**：元素从哪里触发就从哪里展开、收起时再缩回哪里，**让用户的大脑无需重新建立空间坐标系**。
- **立竿见影的 CSS 细节**：下拉菜单把 `transform-origin` 设为 `top left` / `top right`，而不是默认的 `center`，质感立刻提升一个档次。
- **进阶**：Shared Element Transition / View Transitions API（缩略图直接放大成详情大图）。
- **提需求时的标准说法**：
  ```text
  检查所有 popover 和菜单的 spatial continuity：把 transform-origin 锚定到触发按钮方向，避免凭空从屏幕中心缩放。
  ```

### `t13` rubber-banding（橡皮筋阻尼回弹）

- **来源**：@chenchengpro ｜ **症状触发词**：`越界 滚动 阻尼 下拉 回弹 overscroll bounce damping edge`
- **核心直觉**：滚到列表尽头时不是生硬卡死，而是**越用力拉阻力越大（非线性衰减），松手后顺滑弹回原位**，用物理触感温柔告诉你“到头了”。
- **经典公式**：Apple 常用的阻尼函数 `(1 - 1 / (x * c / d + 1)) * d`，越拉越吃力，永远不会无限脱节。
- **适用处**：滚动容器边界、底部 Sheet 拖拽越界、滑块越界微反馈。
- **提需求时的标准说法**：
  ```text
  给这个可拖拽 Bottom Sheet 的顶部越界加上 rubber-banding 非线性阻尼和松手弹簧复位，替代生硬的边界截断。
  ```

### `t14` reduced motion（减少动态效果）

- **来源**：@chenchengpro ｜ **症状触发词**：`a11y 无障碍 晕动 闪烁 prefers-reduced-motion vestibular accessibility`
- **核心直觉**：大面积位移、视差滚动和缩放闪烁会让前庭敏感用户头晕。**尊重 `prefers-reduced-motion` 不是删光所有反馈，而是把“空间移动”替换成“原地淡入淡出”**。
- **常见误区**：把所有 transition 一刀切设成 `0ms`，导致状态切换过于突兀；优雅做法是保留 150ms 的 `opacity` 过渡。
- **提需求时的标准说法**：
  ```text
  为所有位移动效补充 prefers-reduced-motion: reduce 媒体查询，降级为原地 opacity 渐变而非粗暴移除反馈。
  ```
