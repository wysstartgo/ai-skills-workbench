---
name: ui-speed-motion-craft
description: Use when diagnosing or polishing frontend responsiveness, perceived speed, loading feedback, optimistic updates, caching/prefetching, tactile game-feel micro-interactions, spring/easing curves, or reduced-motion accessibility using craft-69's 17 speed and motion concepts.
---

# 前端响应速度与动效手感（`ui-speed-motion-craft`）

专治页面「显得慢、转圈焦虑、点击没手感、动画拖泥带水或一打断就锁死」等前端体感问题，覆盖 `craft-69` 分类 01（响应速度 8 词）与分类 02（动效手感 9 词）。

## 一、症状 → 精确术语速查矩阵

### 响应速度与感知快感（8 词）

| 界面症状 / 痛点 | 精确概念 | 立刻可落地的工程改法 |
| :--- | :--- | :--- |
| 接口暂时压不下去，但白屏死等让人焦虑 | `perceived latency`（感知延迟） | 首帧 <16ms 按压反馈 + 骨架屏 + 流式递进渲染 |
| 60ms 请求也弹全屏转圈，或者 5 秒任务毫无进度 | `response time limits`（0.1s / 1s / 10s） | ≤100ms 静默完成；>300ms 才淡入微加载；>3s 给确定进度与取消按钮 |
| 筛选/切换标签有割裂感，用着不“上瘾” | `Doherty threshold`（400ms 心流线） | 把核心交互端到端压进 <400ms（本地内存过滤 + 后台增量同步） |
| 点赞、勾选、收藏要等接口返回才变色 | `optimistic UI`（乐观 UI） | 点击即刻更新界面状态，后台发请求，失败再平滑回滚并提示 |
| 页面切入先白屏再跳出一整块内容 | `skeleton screen`（骨架屏） | 用贴合最终布局的静态/微闪占位消除空白焦虑 |
| 切回列表页又重新转圈等数据 | `stale-while-revalidate`（SWR） | 0ms 先渲染本地缓存旧数据，同时静默拉新并无感替换 |
| 点开详情页每次都得等半秒 | `prefetch on intent`（意图预取） | 监听 hover/focus/指针逼近趋势，在点击落地前预拉数据 |
| 做了花哨的 loading 动画，结果内容生硬闪出 | `animate the result, not the wait` | 省掉花哨转圈，把动效预算花在数据抵达后的入场呈现上 |

### 动效、手感与微交互（9 词）

| 界面症状 / 痛点 | 精确概念 | 立刻可落地的工程改法 |
| :--- | :--- | :--- |
| 鼠标移出菜单边缘 1 像素子菜单就秒关、边缘误吞操作 | `coyote time`（土狼时间） | 离开热区或触发子菜单切换时给予短暂宽限期 / 安全三角 |
| 支付成功、重击确认缺乏瞬间爆发力 | `impact frame`（冲击帧 / 闪帧） | 插入 1–2 帧高对比度微闪/快门脉冲强化关键瞬间 |
| 按钮点击像戳棉花，没有物理重量感 | `hitstop / juice`（顿帧与果汁感） | 在核心反馈点叠加微停顿、缩放回弹、轻触觉/粒子细节 |
| 高频连点（如翻页、切 Tab）动画排队变慢 | `frequency-gated motion`（频次门控） | 侦测连续高频触发时自动缩短或跳过过渡动画 |
| 弹窗入场太慢或退场显得黏糊 | `ease-out vs ease-in`（缓出 vs 缓入） | 元素入场用 `ease-out`（快进轻停），退场用 `ease-in`（干脆撤出） |
| 动画播到一半再点击被锁死或瞬移跳变 | `interruptible animation`（可打断动画） | 用物理弹簧模型保留当前速度，支持中途随时折返重导向 |
| 弹窗凭空从屏幕正中冒出来，丢失视觉来源 | `spatial continuity / transform-origin` | 从触发按钮的位置与原点展开缩放，保持空间连续 |
| 列表滑到顶/底像撞水泥墙般生硬截断 | `rubber-banding`（橡皮筋阻尼回弹） | 越界时施加阻尼阻力并柔和回弹 |
| 晕动症用户看大幅位移/缩放动画感到不适 | `reduced motion`（减少动态效果） | 严格响应 `prefers-reduced-motion`，将位移缩放降级为平静淡入淡出 |

## 二、审查流程与完整词条参考

审查或改造前端页面时，按 **「先测真实延迟与三阈值 → 再补乐观更新/SWR/预取 → 再校准曲线/打断/无障碍」** 推进。

查阅 [references/speed-and-motion-17-concepts.md](references/speed-and-motion-17-concepts.md) 获取全部 17 个概念（`t1`–`t15`、`c1`、`c3`）的完整直觉拆解与标准「提需求时的说法」。
