---
name: douyin-interest-card-dev
description: Use when building, debugging, configuring, verifying, or submitting Douyin Interest Cards (抖音兴趣卡) via interest-card-cli with local coding AI or via Douyin Creator Center AI Studio (AI 工坊) Web Chat—including card architecture, /api/dy_card/data contracts, @open-dy/threejs 3D integration, feed-card.json shell assets via reply, card-to-landing-page handoff, cloud browser screenshots, and publish pre-checks.
---

# 抖音兴趣卡从 0 到送审完整开发手册

本技能融合《抖音兴趣卡 AI 速成版：不写代码 4 步做出来》与《抖音兴趣卡开发全流程（附 2 种开发方式、工程目录、3D 实现思路、送审检查项）》两篇实战文档及全部 16 张图文原图，覆盖零代码快速出卡与工程级定制开发全链路。

![速成版封面：4 步零代码出卡](assets/images/01-cover-quickstart-4steps.jpg)
![全流程封面：架构、工程目录、3D 与送审检查](assets/images/02-cover-full-dev-workflow.jpg)

## 开发方式选型

| 维度 | 模式 A：全流程本地 AI + CLI（推荐） | 模式 B：创作者中心网页 Chat |
| :--- | :--- | :--- |
| 适用人群 | 电脑已装 Claude Code / Codex 与 Node.js ≥22，需要精细控代码、接 3D、反复调手感 | 无本地编程 AI 工具，想在浏览器里直接对话改卡 |
| 操作入口 | 本地目录 + `interest-card-cli` 命令（代码本地改，构建/运行全在云端沙箱） | 抖音创作者中心 → 顶部「AI 工坊」→ 打开项目 → 左侧对话框 |
| 优势 | 完整控制目录结构、类型契约、3D 画布与版本回滚，可批量脚本化回归测试 | 零环境配置，自带项目目录/素材库/规则与记忆/数据库/触发器面板及版本 Diff |
| 详细教程 | [快速上手与网页 Chat 指南](references/quickstart-and-web-chat.md) + [架构、数据与 3D 工程规范](references/architecture-data-and-3d.md) | [快速上手与网页 Chat 指南（网页版）](references/quickstart-and-web-chat.md#方式二基于-chat-在网页上开发) |

## 快速出卡 4 步闭环（模式 A）

1. **装工具与技能**：把官方安装引导提示词发给本地 AI，读取 `https://lf3-static.bytednsdoc.com/obj/eden-cn/nuptubqnuhbo/interest-card-cli-installation-guide.md?c=zhendi`，由其自检本机环境、安装 CLI 与内置 Skill 并输出授权链接。
2. **浏览器 OAuth 授权**：在已登录抖音创作者中心的同一浏览器中打开授权链接，点击「确认授权」直至出现「已授权」。
3. **三要素提需求 + 复述确认**：向 AI 明确交代「① 主题、② 怎么操作、③ 点完看什么」，并追加防翻车口令：**「先别动手，用几句话告诉我：用户点哪里、点完看到什么。我确认了你再做。」**
4. **真机扫码验手感 + 确认后送审**：向 AI 索取 24 小时有效的真机预览二维码，用手机抖音「扫一扫」亲测手感、3D 帧率与音量；确认「① 提交版本、② 名称与简介、③ 投放场景（侧边栏/推荐流/搜索）」后再提交审核。

> 完整提示词模板、登录排错与 V1→V2 需求翻车复盘见 [references/quickstart-and-web-chat.md](references/quickstart-and-web-chat.md)。

## 四大核心组件与 CLI 工作流

一张抖音兴趣卡由**四部分**共同构成（**卡面与落地页必须同时提供，缺一不可**）：

1. **外壳（`feed/feed-card.json`）**：顶部标题（`RecommendReasonPrefix` + `RecommendReasonSuffix`）、底部按钮（`Button`）、9:16 背景图（`CardBackgroundUrl`）、背景音乐（`BgMusicUrl` + `BgmConfig`）和落地页分享链接（`ContentInfoList`），均由抖音渲染，只能填配置。
2. **卡面（`opencard/`）**：嵌入推荐信息流中间的交互区，技术栈为 Taro + React，限制最严（只支持点击，禁滚动、禁拖拽）。
3. **落地页（`src/`）**：点击底部按钮或卡内按钮进入的抖音小程序；可上下滚动、可用 Tailwind，但按钮与输入框须用平台 UI 组件库，且**必须承接卡面结果**。
4. **服务端（`server/`，NestJS）**：卡面与落地页共用；卡面只走固定接口 `/api/dy_card/data`，与落地页自定义接口读取同一份配置源以保证数值、配色与文案绝对一致。

### 云端沙箱标准命令链

本地**不装依赖、不起服务、不跑构建**，所有安装、校验、截图与打包都在平台云端沙箱完成（沙箱闲置约 1 小时休眠，唤醒需多等几十秒）：

```text
create --blank → pull → 本地改代码 → push（双向同步，生成 V1..Vn）
→ verify → browser 云端截图 → preview（24h 真机码）→ publish check → publish submit
```

- 装 3D 依赖：`interest-card-cli deps add "@open-dy/threejs@latest" --target opencard`
- 生成/上传平台素材：`interest-card-cli reply "<单任务指令，明确不要改其他文件>" --json`
- 预检与送审：先跑 `interest-card-cli publish check --json` 确认 11 项全绿且 `canSubmit === true`，再执行 `interest-card-cli publish submit --type card --code-version V14 --scenes "sidebar,feed,search" --json`。

## 平台硬规矩与审核红线速查

| 维度 | 允许 / 必须遵守 | 禁止 / 审核必拒项 |
| :--- | :--- | :--- |
| **卡面组件与样式** | 仅限 `@tarojs/components` 白名单（`View`、`Text`、`Image`、`Button`、`Canvas`、`Swiper`）；样式仅写 CSS 文件 | 禁用 `ScrollView`、`WebView`、`iframe`、任何 HTML 标签（`div`/`img`/`svg`）、`.svg` 图片、Tailwind、`@media` |
| **交互与媒体** | 仅支持点击；3D 触摸仅转发 `touchstart`/`touchend`/`touchcancel`（需加 12px 防误触阈值）；BGM 仅配外壳 | 禁拖拽/滑动/手势跟随/长按/`onTouchMove`；禁竖向滚动；禁自画重复顶栏/底栏按钮；禁卡内自建音乐播放器 |
| **数据与资源** | 统一走 `/api/dy_card/data`（先写 `opencard/card-data/types.ts`）；图片/音频/链接全部用平台地址 | 禁写死前端文案、禁多开第二个 GET 数据接口、禁失败时 Mock 假数据、禁调外网公开 API（天气/行情等）、禁本地/外链/带时效链接 |
| **交付与体验** | 卡面与落地页绑定提交且状态连贯（卡内按钮 `navigateToMiniProgram` 传参 + 去重） | 点了没反应、文案不符、刚进即出结果、图片拉伸变形、内容贴边超框、落地页重头再来 |
| **内容合规与类目** | 轻互动小工具、解压玩法、知识挑战、塔罗、星座、抽签等 | 禁站外导流/下载别家 App/拉群/留联系方式/挂下单；禁金融、医疗、算命风水、新闻时政、法律咨询、陌生人交友、中小学学科辅导 |

## 专题参考文档（按需查阅）

| 参考文档 | 适用场景与核心内容 |
| :--- | :--- |
| [references/quickstart-and-web-chat.md](references/quickstart-and-web-chat.md) | **新手零代码 4 步上手 & 网页 Chat 开发**：前置条件、CLI 官方安装指令原话、OAuth 授权坑位、三要素提示词与防翻车口令、V1/V2 实测对比、抖音创作者中心「AI 工坊」界面拆解与网页素材上传提示词。 |
| [references/architecture-data-and-3d.md](references/architecture-data-and-3d.md) | **底层架构、数据契约、3D 与素材联动**：四部分架构图、云端沙箱双向 `push`、真实工程目录树（含 `.dycard/` 与 `scripts/` 禁区）、`/api/dy_card/data` 接口类型、`@open-dy/threejs` 双坑解法（首帧挂载 + 12px 防滑误触 + 程序化贴图）、`reply` 指令与 `feed-card.json` 完整 Schema、卡面到落地页传参去重方案。 |
| [references/verification-publish-and-pitfalls.md](references/verification-publish-and-pitfalls.md) | **云端验证、送审预检与高频踩坑清单**：`verify` + 云端浏览器三类截图与 `browser act click` 自动化、真机二维码必测项、`publish check --json` 全部 11 个检查字段、平台侧基础元数据字数/字符规范、`publish submit` 命令，以及 6 个真实生产踩坑解法（PowerShell 引号、脏目录提旧版、`rename` 与顶标题、`BgmConfig` 校验库过旧、空落地页被拦、Windows UTF-8 编码）。 |
