# 整页视觉流与架构布局详解（07–12｜第三期）

> 来源：[@awe0_io 第三期](https://x.com/awe0_io/status/2132497707084194155) · 演示视频：[02_batch3_layouts_demo_720p.mp4](../assets/videos/02_batch3_layouts_demo_720p.mp4)

## 07｜Z-Pattern（Z 型布局） {#07-z-pattern}

![Z-Pattern Z 型布局 线框图解](../assets/images/07_z_pattern.jpg)

- **一句话理解**：眼睛像写字母 Z 一样走：左上看 logo，右上看按钮，斜着往下，最后落在右下的按钮上。
- **常用在**：落地页、活动页、简洁品牌首屏
- **核心 CSS 实现骨架**：`Top bar (Logo L -> CTA R) -> diagonal visual/copy sweep -> bottom-right primary CTA`
- **直接下给 AI 的精确提示词**：
```text
落地页采用 Z-Pattern Z 型布局（左上品牌标识 → 右上入口按钮 → 中部配图与核心卖点 → 右下主行动号召按钮）
```

---

## 08｜F-Pattern（F 型布局） {#08-f-pattern}

![F-Pattern F 型布局 线框图解](../assets/images/08_f_pattern.jpg)

- **一句话理解**：像看报纸，先横着扫上面两行，再顺着左边一路往下看，重点都放在左边和上面。
- **常用在**：新闻、博客、搜索结果
- **核心 CSS 实现骨架**：`Top headline banner + secondary filter row + left-anchored scannable feed list`
- **直接下给 AI 的精确提示词**：
```text
列表区采用 F-Pattern F 型布局（顶部双行通栏摘要 + 左侧强视觉锚点与垂直内容流）
```

---

## 09｜Holy Grail Layout（圣杯布局） {#09-holy-grail-layout}

![Holy Grail Layout 圣杯布局 线框图解](../assets/images/09_holy_grail_layout.jpg)

- **一句话理解**：上面页头，下面页脚，中间夹三栏：左边导航、中间正文、右边侧栏，像一个三明治。
- **常用在**：门户网站、论坛、三栏文档/后台应用
- **核心 CSS 实现骨架**：`grid-template-rows: auto 1fr auto; grid-template-columns: 240px 1fr 280px;`
- **直接下给 AI 的精确提示词**：
```text
整站结构采用 Holy Grail Layout 圣杯布局（页头 + 页脚 + 中间三栏：左固定导航、中弹性正文、右辅助侧栏）
```

---

## 10｜Single Column（单栏布局） {#10-single-column}

![Single Column 单栏布局 线框图解](../assets/images/10_single_column.jpg)

- **一句话理解**：所有内容排成一条，从上往下一路看到底，不分左右，像在读一张长长的纸条。
- **常用在**：文章详情、手机页面、极简阅读长文
- **核心 CSS 实现骨架**：`max-width: 720px; margin: 0 auto; padding-inline: 24px;`
- **直接下给 AI 的精确提示词**：
```text
阅读区采用 Single Column 单栏居中布局（最大阅读宽度 680–760px，充足留白，自上而下线性阅读）
```

---

## 11｜Accordion（手风琴折叠） {#11-accordion}

![Accordion 手风琴折叠 线框图解](../assets/images/11_accordion.jpg)

- **一句话理解**：一排标题叠在一起，点开一个，下面的内容展开，其他的收起来，像拉手风琴。
- **常用在**：常见问题、设置项、多层级筛选面板
- **核心 CSS 实现骨架**：`stacked <details>/<summary> or aria-expanded items with single-active collapse`
- **直接下给 AI 的精确提示词**：
```text
常见问题/设置区域采用 Accordion 手风琴折叠（标题行整齐堆叠，支持单击展开当前并互斥收起其余项）
```

---

## 12｜Dashboard（仪表盘） {#12-dashboard}

![Dashboard 仪表盘 线框图解](../assets/images/12_dashboard.jpg)

- **一句话理解**：一屏放满数字卡片和图表，关键数据一眼看完，像汽车仪表盘。
- **常用在**：数据后台、运营看板、监控总览
- **核心 CSS 实现骨架**：`top KPI stat row (3-4 metric cards) + 2-column chart panels inside 100vh viewport`
- **直接下给 AI 的精确提示词**：
```text
概览首屏采用 Dashboard 仪表盘布局（顶部 4 格核心 KPI 数字卡 + 下方双栏趋势折线图与柱状图，一屏呈现重点指标）
```

---
