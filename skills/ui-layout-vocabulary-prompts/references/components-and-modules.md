# 页面功能组件术语详解（01–06｜第二期）

> 来源：[@awe0_io 第二期](https://x.com/awe0_io/status/2132132439334265085) · 演示视频：[01_batch2_components_demo_720p.mp4](../assets/videos/01_batch2_components_demo_720p.mp4)

## 01｜Card Grid（卡片网格） {#01-card-grid}

![Card Grid 卡片网格 线框图解](../assets/images/01_card_grid.jpg)

- **一句话理解**：一张张一样大的卡片排成格子，像超市货架，一格一件商品，一眼扫完。
- **常用在**：商品列表、作品集、案例陈列
- **核心 CSS 实现骨架**：`display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 20px;`
- **直接下给 AI 的精确提示词**：
```text
用 Card Grid 卡片网格（桌面 3 列/移动端 1 列、等高卡片、统一封面比例与间距）展示
```

---

## 02｜Sticky Header（吸顶导航） {#02-sticky-header}

![Sticky Header 吸顶导航 线框图解](../assets/images/02_sticky_header.jpg)

- **一句话理解**：往下滑，顶部导航一直贴在最上面，像公交车上的线路牌，随时知道自己在哪。
- **常用在**：长页面、商品详情页、文档站
- **核心 CSS 实现骨架**：`position: sticky; top: 0; z-index: 50; backdrop-filter: blur(8px);`
- **直接下给 AI 的精确提示词**：
```text
顶部采用 Sticky Header 吸顶导航（固定高度、半透明毛玻璃背景与锚点高亮）
```

---

## 03｜Carousel（轮播） {#03-carousel}

![Carousel 轮播 线框图解](../assets/images/03_carousel.jpg)

- **一句话理解**：同一个位置，几张图轮流换着放，像商场门口的滚动广告屏。
- **常用在**：首页海报、活动推荐、用户案例区
- **核心 CSS 实现骨架**：`overflow: hidden; scroll-snap-type: x mandatory; + prev/next controls + dot indicators`
- **直接下给 AI 的精确提示词**：
```text
用 Carousel 轮播展示（带左右切换箭头、底部圆点指示器与滑动阻尼）
```

---

## 04｜Tabs（标签页） {#04-tabs}

![Tabs 标签页 线框图解](../assets/images/04_tabs.jpg)

- **一句话理解**：几块内容叠在一起，点上面的标签切换，像文件夹的分隔页，一次只看一页。
- **常用在**：设置页、商品详情、多视图切换
- **核心 CSS 实现骨架**：`role="tablist" + active underline/pill indicator + single visible role="tabpanel"`
- **直接下给 AI 的精确提示词**：
```text
用 Tabs 标签页切换不同内容分组（激活态明确高亮，切换零页面跳转）
```

---

## 05｜Timeline（时间线） {#05-timeline}

![Timeline 时间线 线框图解](../assets/images/05_timeline.jpg)

- **一句话理解**：一条竖线往下走，事情按时间挂在线上，像地铁线路图，一站接一站。
- **常用在**：更新日志、公司历程、订单物流节点
- **核心 CSS 实现骨架**：`vertical rail border-left/center pseudo-element + circular milestone nodes`
- **直接下给 AI 的精确提示词**：
```text
用 Timeline 垂直时间线呈现发展历程（中轴线与节点徽章交错或左线右卡对齐）
```

---

## 06｜Pricing Table（价格表） {#06-pricing-table}

![Pricing Table 价格表 线框图解](../assets/images/06_pricing_table.jpg)

- **一句话理解**：几个套餐并排成几列，写清价格和功能，中间那列最显眼，像菜单上的「推荐套餐」。
- **常用在**：会员订阅、软件定价页、SaaS 方案对比
- **核心 CSS 实现骨架**：`3-column comparison grid + middle Recommended tier elevated border & accent CTA`
- **直接下给 AI 的精确提示词**：
```text
套餐区采用 3 列 Pricing Table 价格表（中间列置顶推荐徽章并视觉突出，功能点逐行对比）
```

---
