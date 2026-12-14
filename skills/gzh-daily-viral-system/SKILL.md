---
name: gzh-daily-viral-system
description: Use when building, operating, or automating a daily WeChat Official Account (微信公众号) viral writing workflow—covering account positioning, viral topic discovery and trend analysis, cloze-style human-skeleton longform/short-post writing with voice profiles, 100k+ title generation, 2.35:1 safe-zone covers, charts and logic diagrams, WeChat HTML layout, and multi-platform video/article repurposing via the 10 open-source gzh-Skills.
---

# 日更爆文公众号写作系统（`gzh-daily-viral-system` 总控）

本技能包完整融合空格.space（`@kongge_space` / 公众号「空格的键盘」，三年 400+ 原创、3 万粉月稳变现 1–2 万）的长文实战方法论、13 张工作流与工具截图，以及开源仓库 `github.com/SpaceZephyr/creator-buddy/tree/main/gzh-Skills`（MIT 协议）下的**全部 10 个核心公众号 Skill + 2 个跨平台搜爆款 Skill + 共享文风档案 + 全部 Python/Node 脚本与 HTML 模板**。

![10 个 Skill 搭建日更爆文的公众号写作系统封面](assets/images/01-cover-10-skills-gzh-system.jpg)

## 爆款权重与核心原则

- **爆款 50 / 30 / 20 法则**：**50% 靠选题、30% 拼标题和封面、20% 才是把话捋顺的基本功**（别把 50% 的精力浪费在润色词句上）。
- **把「想」和「写」彻底分开**：灵感捕获靠情绪波动时语音速记，内容生产靠系统化 Skill 流水线，绝不混在一起。
- **人定骨架，AI 填肉**：观点、结构、起承转合、反常识洞见与真实陷阱必须由人主导（哪怕不完美、有缺口），AI 只负责补全 `xxx` 完形填空、找数据、出配图与排 HTML。

![公众号端到端创作流程：灵感捕获 → AI 协作 → 排版发布 → 多平台分发](assets/images/02-workflow-overview-ai-to-distribute.jpg)

## 六步端到端日更流水线与子 Skill 路由

```text
0. 账号定位 ──→ 1. 灵感捕获 ──→ 2. 选题验证 ──→ 3. 人定骨架+写作 ──→ 4. 起爆款标题 ──→ 5. 封面与配图 ──→ 6. 排版发布与一鱼多吃
gzh-positioning  语音+xxx占位   baokuan-article  gzh-longform-writer  baokuan-title-   space-gzh-cover    space-wechat-layout
                                gzh-explosive    gzh-short-post       generator        space-chart-image  草稿箱静置2天
                                (global/xhs)     + my-voice.md                         space-text-logic   Screen Studio转视频+分发
```

### 10 个核心公众号 Skill（均可独立复制安装）

| 阶段 | Skill ID | 核心能力与内置脚本/模板 | 入口文件 |
| :--- | :--- | :--- | :--- |
| **定位装修** | `gzh-positioning` | 分层访谈/历史反推一句话定位 + 简介/自动回复/自定义菜单三件套（带微信字数校验） | [SKILL.md](skills/gzh-positioning/SKILL.md) |
| **选题数据** | `baokuan-article-analysis` | 按赛道/关键词抓公众号爆款生成 `data.json` + `report.html`（内置 `daily_sector_trends.py`） | [SKILL.md](skills/baokuan-article-analysis/SKILL.md) |
| **每日爆款** | `gzh-explosive-content-detector` | 持续收录低粉高阅读、增长中、原创靠前爆文（内置 `fetch_gzh_trends.py`） | [SKILL.md](skills/gzh-explosive-content-detector/SKILL.md) |
| **长文写作** | `gzh-longform-writer` | 1500–4000 字长文：先诊断手头素材形态再路由 6 种写法 + 完形填空 `xxx` 扩写 + 公众号质检 | [SKILL.md](skills/gzh-longform-writer/SKILL.md) |
| **短文写作** | `gzh-short-post` | ≤1000 字纯文字推送（不配图）：去 AI 腔风格规则 + 压短长文 + 输出前自检 | [SKILL.md](skills/gzh-short-post/SKILL.md) |
| **爆款标题** | `baokuan-title-generator` | 科技/AI 10 万+ 标题方法论（16 种方法）：批量产出、逐个评分、标风险、分角色推荐与 A/B | [SKILL.md](skills/baokuan-title-generator/SKILL.md) |
| **头图封面** | `space-gzh-cover` | 2.35:1 头图封面（1175×500），内置 `check_cover.py` 校验朋友圈 1:1 居中安全区（42.6% 宽）防裁字 | [SKILL.md](skills/space-gzh-cover/SKILL.md) |
| **图表配图** | `space-chart-image` | 10 类专业图表（流程/架构/ER/商业画布/用户旅程/思维导图/竞品/SWOT/路线图/组织架构），6 套风格（内置 `generate_chart.py`） | [SKILL.md](skills/space-chart-image/SKILL.md) |
| **逻辑配图** | `space-text-logic-diagram` | 把段落拆解为递进/流程/循环/层次/对比/矩阵 6 类逻辑关系图（内置 `template.html`） | [SKILL.md](skills/space-text-logic-diagram/SKILL.md) |
| **整篇排版** | `space-wechat-layout` | Markdown/草稿一键转公众号内联样式 HTML 预览页并复制进编辑器（内置 `static-preview-template.html`） | [SKILL.md](skills/space-wechat-layout/SKILL.md) |

### 同仓库附赠扩展与共享文风档案

| 资源 | 说明 | 入口文件 |
| :--- | :--- | :--- |
| **共享个人文风档案** | 「空格的键盘」12 条写作硬约束（时间+动作开篇、极短段落、自问自答、玩法编号等）；被长短文 Skill 共享，说「用我的风格」即生效 | [my-voice.md](skills/references/my-voice.md) |
| `global-content-search` | 全域内容搜索（小红书/B站/抖音关键词、详情、评论与博主监控；完整 Node CLI） | [SKILL.md](skills/global-content-search/SKILL.md) |
| `xhs-hotnotes` | 小红书热门笔记数据搜索与评分（内置 `fetch_xhs_hot_articles.py`），辅助跨平台选题 | [SKILL.md](skills/xhs-hotnotes/SKILL.md) |

## 按场景快速调度指引

1. **新号冷启动 / 掉粉诊断** → 先跑 `gzh-positioning` 收敛定位与三件套。
2. **不知道写什么 / 验证灵感是否踩中需求** → 先跑 `baokuan-article-analysis` 或 `gzh-explosive-content-detector` 拉近期低粉高阅读数据，再用 `xhs-hotnotes` / `global-content-search` 补跨平台语境。
3. **有语音/半成品 `xxx` 骨架要写正文** → 长文调 `gzh-longform-writer`（配合 `my-voice.md` 或用户自定义文风），短推调 `gzh-short-post`；初稿完成后再做「活人思考 / 节奏起伏 / 信息增益 / 对话语气」四问审核。
4. **定稿冲打开率与完读率** → `baokuan-title-generator` 出 10+ 候选自挑微调 → `space-chart-image` & `space-text-logic-diagram` 逐段配图 → `space-gzh-cover` 生成并校验安全区封面 → `space-wechat-layout` 排成公众号 HTML。
5. **发布后一鱼多吃** → 草稿箱静置 1–2 天手机复读 → 公众号发布 → Screen Studio 录屏文章+人脸口播 + 剪映配字幕发 B 站/小红书/抖音 → 用 Distributer 等一键分发到知乎/CSDN/掘金。

## 深度参考文档

- [长文实战全流程、商业变现与工具链图解](references/article-workflow-and-methodology.md) — 完整收录原文商单报价公式、6 步实操细节、全部 13 张界面与方法论原图及工具栈清单。
- [开源 gzh-Skills 出图规范、安装方式与安全红线](references/gzh-skills-index-and-safety.md) — 提取自 `creator-buddy` 仓库 README：HTML/模型双出图路径、公众号尺寸与 2.35:1 裁切警示、只读风控原则与诚实边界。
