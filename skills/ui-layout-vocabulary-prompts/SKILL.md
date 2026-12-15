---
name: ui-layout-vocabulary-prompts
description: 用精准前端设计术语消灭 AI 界面排版随机乱猜的实战词汇图谱（整合 @awe0_io 两期共 12 组标准 UI 组件与页面布局命名、线框原理、日常类比、常用场景与可直接组合的 Prompt 词组）。涵盖第 2 期 6 个高频组件（Card Grid 卡片网格、Sticky Header 吸顶导航、Carousel 轮播、Tabs 标签页、Timeline 时间线、Pricing Table 价格表）和第 3 期 6 个宏观与结构布局（Z-Pattern Z型布局、F-Pattern F型布局、Holy Grail Layout 圣杯布局、Single Column 单栏布局、Accordion 手风琴折叠、Dashboard 仪表盘）。当用户嫌弃“AI排出来的页面总乱/重点不突出/组件长歪”，或在写前端 UI Prompt 前需要精准指定界面骨架与组件名称时触发。
---

# AI 网页精准布局术语与提示词指南（12 组图解词库）

> 源头出处：[阿零 (@awe0_io) 第二期（6 组件）](https://x.com/awe0_io/status/2132132439334265085) · [阿零 (@awe0_io) 第三期（6 布局）](https://x.com/awe0_io/status/2132497707084194155)

| 高频组件 6 组（第二期） | 页面骨架布局 6 组（第三期） |
|---|---|
| ![高频组件 6 组总览](assets/images/00_overview_batch2_components_6.jpg) | ![页面结构 6 组总览](assets/images/00_overview_batch3_layouts_6.jpg) |

## 核心原则：说名字，别说感觉

> **“整齐”“突出”“好看一点”都不是布局；标准英文/中文术语才是 AI 唯一不会猜错的指令。**

当你跟 AI 说“做个价格页 / 加个轮播 / 重点突出一点”时，同一需求对应多种实现结构，模型只能盲猜。用以下结构化口令直接指定**宏观页面骨架 + 局部功能组件**：

```plaintext
# 组合式零歧义 Prompt 示例：
- 官网组合：「落地页用 Z-Pattern，顶部用 Sticky Header，案例区用 Carousel，套餐区用 Pricing Table。」
- 资讯/社区：「整体用 Holy Grail Layout 圣杯布局，信息列表区遵循 F-Pattern，文章详情用 Single Column，常见问题用 Accordion。」
- 数据产品：「登录后主视口用 Dashboard（顶部 4 卡 + 双图表），配置页用 Tabs 切换，版本说明用 Timeline。」
```

---

## 12 组标准 UI 术语速查矩阵

### 第一组｜6 个页面局部与功能组件（第二期）

| 编号 | 精准术语 | 生活化比喻（秒懂结构） | 最常用场景 | 详图与 CSS 规范 |
|---|---|---|---|---|
| **01** | `Card Grid` 卡片网格 | 超市货架，一格一物尺寸统一 | 商品列表、作品集 | [组件手册](references/components-and-modules.md#01-card-grid) |
| **02** | `Sticky Header` 吸顶导航 | 公交车线路牌，向下滚动始终贴顶 | 长页面、商品详情页 | [组件手册](references/components-and-modules.md#02-sticky-header) |
| **03** | `Carousel` 轮播 | 商场门口滚动屏，同位多图切换 | 首页海报、活动推荐 | [组件手册](references/components-and-modules.md#03-carousel) |
| **04** | `Tabs` 标签页 | 文件夹分隔页，点选即切不跳转 | 设置页、商品详情 | [组件手册](references/components-and-modules.md#04-tabs) |
| **05** | `Timeline` 时间线 | 地铁线路图，按时间顺序挂节点 | 更新日志、公司历程 | [组件手册](references/components-and-modules.md#05-timeline) |
| **06** | `Pricing Table` 价格表 | 菜单“推荐套餐”，并排多列突出中间 | 会员订阅、SaaS 定价页 | [组件手册](references/components-and-modules.md#06-pricing-table) |

### 第二组｜6 个整页架构与视觉流布局（第三期）

| 编号 | 精准术语 | 视觉动线 / 结构比喻 | 最常用场景 | 详图与 CSS 规范 |
|---|---|---|---|---|
| **07** | `Z-Pattern` Z 型布局 | 左上 Logo → 右上按钮 → 斜扫 → 右下 CTA | 落地页、活动页 | [页面布局手册](references/page-layouts-and-containers.md#07-z-pattern) |
| **08** | `F-Pattern` F 型布局 | 看报纸般先扫顶部两行再顺左侧下行 | 新闻、博客、搜索结果 | [页面布局手册](references/page-layouts-and-containers.md#08-f-pattern) |
| **09** | `Holy Grail Layout` 圣杯布局 | 页头页脚上下夹三栏（左导/中正/右侧） | 门户网站、论坛 | [页面布局手册](references/page-layouts-and-containers.md#09-holy-grail-layout) |
| **10** | `Single Column` 单栏布局 | 长纸条居中从上看到底，不分左右 | 文章详情、手机页面 | [页面布局手册](references/page-layouts-and-containers.md#10-single-column) |
| **11** | `Accordion` 手风琴折叠 | 标题叠放，点开其一其余自动收起 | 常见问题、设置项 | [页面布局手册](references/page-layouts-and-containers.md#11-accordion) |
| **12** | `Dashboard` 仪表盘 | 汽车仪表盘，一屏放满关键指标与图表 | 数据后台、运营看板 | [页面布局手册](references/page-layouts-and-containers.md#12-dashboard) |

---

## 配套组装 CLI 与多媒体资料

- **零依赖 Prompt 组装与查询 CLI**：[scripts/ui_layout_vocab.py](scripts/ui_layout_vocab.py)
  - `list` / `search` / `show`：查看任意术语的原理、使用场景、CSS 布局骨架与标准描述短句
  - `compose-prompt`：按目标页面场景（`landing` / `pricing` / `portal` / `article` / `dashboard`）或自定义术语编号组合（如 `--terms 2,7,1,6,11`），自动生成附带精确 CSS 骨架的零歧义 AI 编程 Prompt
- **图文视频全量存档**：
  - 线框图图鉴（**14 张高清图**：2 张六格总览 + 12 张单术语线框注解卡）：`assets/images/`
  - 原帖动画演示视频（2 条 720p HD MP4，各 28.1 秒，共约 3.2 MB）：
    - [第二期 6 组件动画演示](assets/videos/01_batch2_components_demo_720p.mp4)
    - [第三期 6 布局动画演示](assets/videos/02_batch3_layouts_demo_720p.mp4)
