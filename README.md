# AI Skills Workbench · 统一技能仓库与可视化寻址工作台

集中收录并统一编目本系列沉淀的 **68 个核心 Skill**（含 **25 个套件内嵌子技能**、**381 份参考文档**、**133 个可执行脚本**、**959 张参考视觉样本** 及 **68 份可一键下载的 `.zip` 安装包**）。

## 一键启动可视化工作台

```bash
git clone https://github.com/wysstartgo/ai-skills-workbench.git
cd ai-skills-workbench
python3 scripts/build_registry.py --serve --port 4173
# 浏览器打开 http://127.0.0.1:4173/workbench/
```

> 离线直开：也可直接在浏览器打开 `workbench/index.html`（内置 `workbench/data/registry.js` 离线注册表；通过 `--serve` 或 GitHub Pages 访问时额外支持点击任意 `references/` 与 `scripts/` 文件在线查看源码）。

## 仓库结构

```text
ai-skills-workbench/
├── index.html                  # 根入口（自动跳转工作台）
├── workbench/                  # 零依赖三栏可视化寻址与详情管理工作台
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── data/registry.{json,js}
├── skills/<skill-id>/          # 68 个 Skill 最新完整源码与图文资产
├── dist/<skill-id>.zip         # 68 个开箱即用独立压缩包
├── scripts/compare_images.py   # 收录前只读比图（需要 Pillow 9.1+）
└── scripts/build_registry.py   # 打包、校验、注册表和 README 同步、本地预览
```

## 收录与更新

1. 图文收录前运行 `python3 scripts/compare_images.py 待收录目录 skills/<skill-id>/assets/images`。可用单张图片代替目录。仅比图需要 Pillow，构建与浏览工作台不依赖它。
2. 先比文件 SHA-256，再按 EXIF 方向校正后的尺寸和完整 RGBA 像素摘要区分相同与近似。缩略图差异只筛选复核候选，不能当成像素一致。逐张核对文字、来源和新增内容；多帧或解码失败须手工核对，工具不自动合并或删图。
3. 确认源码后运行 `python3 scripts/build_registry.py --pack <skill-id>`。只重打指定包，排除缓存，核对包内路径和文件内容后替换。普通构建也校验已有 ZIP；没有包的 Skill 保留在目录中，不计入下载数。

## 分类总览

- **AI 视频与短剧**（`24` 个）：漫剧工业化管线、Seedance 制片、卡点配乐、分镜脚本与数字人直播
- **视觉风格与角色生成**（`10` 个）：3D 角色卡、90 年代文艺胶片提示词、国风建筑、微信贴图与 NotebookLM 视觉引擎
- **爆款写作与内容增长**（`10` 个）：公众号日更体系、X 长文爆款、创作者叙事框架、跨平台选题蒸馏与带货钩子
- **工程效率与界面设计**（`12` 个）：Vibecode 重构审计、工程纪律套装、交互式课件、AI UI 审美与抖音兴趣卡开发
- **认知方法与家庭教育**（`12` 个）：神经科学与自驱力育儿第一性原理、ABC 行为模型与顾问型沟通框架

## 全量 Skill 快速寻址目录（68 个）

| 编号 | Skill ID & 路径 | 分类 | 标题与核心定位 | 资产 (Ref/Script/Img) | Zip 包 |
| --- | --- | --- | --- | --- | --- |
| `SK-01` | [`skills/addiction-uninstall-neuro-protocol/SKILL.md`](skills/addiction-uninstall-neuro-protocol/SKILL.md) | 认知与育儿 | 戒瘾式卸载：拆掉坏习惯的神经认知架构 (Addiction Uninstall Neuro-Protocol) | 3 / 1 / 10 | [`addiction-uninstall-neuro-protocol.zip` (3.62 MB)](dist/addiction-uninstall-neuro-protocol.zip) |
| `SK-02` | [`skills/addictive-learning-neuro-architecture/SKILL.md`](skills/addictive-learning-neuro-architecture/SKILL.md) | 认知与育儿 | 上瘾式学习的神经认知架构：10 套好奇心自转框架 (Addictive Learning Neuro-Architecture) | 3 / 1 / 10 | [`addictive-learning-neuro-architecture.zip` (3.37 MB)](dist/addictive-learning-neuro-architecture.zip) |
| `SK-03` | [`skills/ai-camera-movements-100/SKILL.md`](skills/ai-camera-movements-100/SKILL.md) | 视频制片 | 最全 AI 运镜教程 · 100 招实测提示词库与避坑体系 | 5 / 1 / 6 | [`ai-camera-movements-100.zip` (1.21 MB)](dist/ai-camera-movements-100.zip) |
| `SK-04` | [`skills/ai-cinema-directing-loop/SKILL.md`](skills/ai-cinema-directing-loop/SKILL.md) | 视频制片 | 用 AI 拍出电影感全流程：风格 × 光色 × 表演 × 分镜四步闭环 | 24 / 0 / 10 | [`ai-cinema-directing-loop.zip` (997.2 KB)](dist/ai-cinema-directing-loop.zip) |
| `SK-05` | [`skills/ai-personal-editor-20-frameworks/SKILL.md`](skills/ai-personal-editor-20-frameworks/SKILL.md) | 内容增长 | 把 AI 变成私人编辑：20 大经典写作框架完整实战套装 | 3 / 1 / 41 | [`ai-personal-editor-20-frameworks.zip` (24.88 MB)](dist/ai-personal-editor-20-frameworks.zip) |
| `SK-06` | [`skills/ai-style-cloning-4layer/SKILL.md`](skills/ai-style-cloning-4layer/SKILL.md) | 内容增长 | AI 文风基因复刻与去 AI 味双引擎（ai-style-cloning-4layer） | 2 / 1 / 2 | [`ai-style-cloning-4layer.zip` (514.5 KB)](dist/ai-style-cloning-4layer.zip) |
| `SK-07` | [`skills/ai-ui-craft-workflow/SKILL.md`](skills/ai-ui-craft-workflow/SKILL.md) | 工程与 UI | AI 高质感界面迭代工作流（五步打磨法） | 3 / 0 / 12 | [`ai-ui-craft-workflow.zip` (1016.5 KB)](dist/ai-ui-craft-workflow.zip) |
| `SK-08` | [`skills/ai-video-aesthetic-styles/SKILL.md`](skills/ai-video-aesthetic-styles/SKILL.md) | 视频制片 | AI 视频审美武器库（第一弹 + 第二弹 + 第三弹国漫十景完全版）：42 种画风 × 156 组提示词 × Frame Atlas | 8 / 1 / 48 | [`ai-video-aesthetic-styles.zip` (18.45 MB)](dist/ai-video-aesthetic-styles.zip) |
| `SK-09` | [`skills/ai-video-director-pipeline/SKILL.md`](skills/ai-video-director-pipeline/SKILL.md) | 视频制片 | Claude Code / Codex + Seedance AI 视频全流程总导演工作流 | 4 / 0 / 7 | [`ai-video-director-pipeline.zip` (709.8 KB)](dist/ai-video-director-pipeline.zip) |
| `SK-10` | [`skills/anti-webgame-art-styles-12/SKILL.md`](skills/anti-webgame-art-styles-12/SKILL.md) | 视觉角色 | 去页游味游戏美术圣经：12 种顶级实机画风与 2026 视觉 10 选 | 4 / 1 / 13 | [`anti-webgame-art-styles-12.zip` (11.50 MB)](dist/anti-webgame-art-styles-12.zip) |
| `SK-11` | [`skills/antigravity-flow-poetry-video/SKILL.md`](skills/antigravity-flow-poetry-video/SKILL.md) | 视频制片 | Antigravity + Google Flow 全自动古诗词短片工作流 | 2 / 1 / 9 | [`antigravity-flow-poetry-video.zip` (1.26 MB)](dist/antigravity-flow-poetry-video.zip) |
| `SK-12` | [`skills/astra-hyperframes-motion-studio/SKILL.md`](skills/astra-hyperframes-motion-studio/SKILL.md) | 视频制片 | GPT-6.3 Astra × HyperFrames 动效工作室全流程指南 | 3 / 1 / 7 | [`astra-hyperframes-motion-studio.zip` (3.61 MB)](dist/astra-hyperframes-motion-studio.zip) |
| `SK-13` | [`skills/chinese-aesthetics-video-craft/SKILL.md`](skills/chinese-aesthetics-video-craft/SKILL.md) | 视频制片 | 中式美学 AI 视频全流程：水墨淡彩 × 宋画工笔制作工作流 (Chinese Aesthetics Video Craft) | 3 / 1 / 19 | [`chinese-aesthetics-video-craft.zip` (21.64 MB)](dist/chinese-aesthetics-video-craft.zip) |
| `SK-14` | [`skills/chinese-megastructure-atelier/SKILL.md`](skills/chinese-megastructure-atelier/SKILL.md) | 视觉角色 | 中式美学巨物营造工坊（Chinese Megastructure Atelier） | 3 / 1 / 7 | [`chinese-megastructure-atelier.zip` (1.08 MB)](dist/chinese-megastructure-atelier.zip) |
| `SK-15` | [`skills/clear-expression-7day-sprint/SKILL.md`](skills/clear-expression-7day-sprint/SKILL.md) | 认知与育儿 | 7 天清晰表达训练系统（clear-expression-7day-sprint） | 3 / 1 / 2 | [`clear-expression-7day-sprint.zip` (227.3 KB)](dist/clear-expression-7day-sprint.zip) |
| `SK-16` | [`skills/creator-storytelling-suite/SKILL.md`](skills/creator-storytelling-suite/SKILL.md) | 内容增长 | 爆款创作与叙事心理学技能套装（总路由）（含 6 子技能） | 12 / 0 / 28 | [`creator-storytelling-suite.zip` (6.25 MB)](dist/creator-storytelling-suite.zip) |
| `SK-17` | [`skills/de-ai-writing-distribution/SKILL.md`](skills/de-ai-writing-distribution/SKILL.md) | 内容增长 | 去 AI 味写作与一稿六端裂变系统（De-AI Writing Factory） | 2 / 1 / 6 | [`de-ai-writing-distribution.zip` (1.07 MB)](dist/de-ai-writing-distribution.zip) |
| `SK-18` | [`skills/douyin-ai-commerce-skill/SKILL.md`](skills/douyin-ai-commerce-skill/SKILL.md) | 内容增长 | douyin-ai-commerce-skill | 7 / 1 / 17 | [`douyin-ai-commerce-skill.zip` (1.28 MB)](dist/douyin-ai-commerce-skill.zip) |
| `SK-19` | [`skills/douyin-interest-card-dev/SKILL.md`](skills/douyin-interest-card-dev/SKILL.md) | 工程与 UI | 抖音兴趣卡从 0 到送审完整开发手册 | 3 / 0 / 16 | [`douyin-interest-card-dev.zip` (1.54 MB)](dist/douyin-interest-card-dev.zip) |
| `SK-20` | [`skills/douyin-viral-video-breakdown/SKILL.md`](skills/douyin-viral-video-breakdown/SKILL.md) | 视频制片 | 抖音爆款 AI 视频号 3 步拆解与 Skill 化复刻流水线（video-breakdown） | 6 / 1 / 7 | [`douyin-viral-video-breakdown.zip` (1.45 MB)](dist/douyin-viral-video-breakdown.zip) |
| `SK-21` | [`skills/executive-articulation-90s/SKILL.md`](skills/executive-articulation-90s/SKILL.md) | 认知与育儿 | 像顶尖 0.01% 一样表达：5 步把废话压成 90 秒 (Executive Articulation 90s) | 4 / 1 / 15 | [`executive-articulation-90s.zip` (469.6 KB)](dist/executive-articulation-90s.zip) |
| `SK-22` | [`skills/first-principles-problem-solving/SKILL.md`](skills/first-principles-problem-solving/SKILL.md) | 认知与育儿 | 第一性原理问题拆解与从零重建工作流 (First Principles Problem Solving) | 4 / 1 / 16 | [`first-principles-problem-solving.zip` (8.05 MB)](dist/first-principles-problem-solving.zip) |
| `SK-23` | [`skills/flova-visual-music-signature/SKILL.md`](skills/flova-visual-music-signature/SKILL.md) | 视频制片 | 抖音视觉流音乐号 4 套模板 × 闲鱼动态签名接单全链路 (Flova Koda + Opus 5.6) | 3 / 1 / 20 | [`flova-visual-music-signature.zip` (20.72 MB)](dist/flova-visual-music-signature.zip) |
| `SK-24` | [`skills/focus-science-8-rules/SKILL.md`](skills/focus-science-8-rules/SKILL.md) | 认知与育儿 | 专注力是一门没人教过你的技能（Focus Science 8 Rules） | 3 / 1 / 20 | [`focus-science-8-rules.zip` (4.20 MB)](dist/focus-science-8-rules.zip) |
| `SK-25` | [`skills/frame-accurate-poetry-video/SKILL.md`](skills/frame-accurate-poetry-video/SKILL.md) | 视频制片 | 帧级零错位 × 古诗词大片全自动生产流水线（Frame-Accurate Poetry Video） | 2 / 2 / 6 | [`frame-accurate-poetry-video.zip` (763.9 KB)](dist/frame-accurate-poetry-video.zip) |
| `SK-26` | [`skills/gemini-neon-first-draft/SKILL.md`](skills/gemini-neon-first-draft/SKILL.md) | 视觉角色 | Gemini 4 Neon 高质量第一稿工作流（First-Draft UI Iteration Atelier） | 2 / 1 / 14 | [`gemini-neon-first-draft.zip` (1.17 MB)](dist/gemini-neon-first-draft.zip) |
| `SK-27` | [`skills/gemini-notebook-visual-studio/SKILL.md`](skills/gemini-notebook-visual-studio/SKILL.md) | 视觉角色 | Gemini Notebook 高级视觉化工作流（1 份笔记 × 5 种视觉 × 8 套模板） | 3 / 1 / 13 | [`gemini-notebook-visual-studio.zip` (1.73 MB)](dist/gemini-notebook-visual-studio.zip) |
| `SK-28` | [`skills/ghibli-3d-web-game-pipeline/SKILL.md`](skills/ghibli-3d-web-game-pipeline/SKILL.md) | 工程与 UI | 宫崎骏风格 3D 网页游戏全流程实战：《海风坂》从原型到上线（6 阶段 + 5 段提示词） | 3 / 1 / 8 | [`ghibli-3d-web-game-pipeline.zip` (22.98 MB)](dist/ghibli-3d-web-game-pipeline.zip) |
| `SK-29` | [`skills/gpt-6-3-astra-playbook/SKILL.md`](skills/gpt-6-3-astra-playbook/SKILL.md) | 内容增长 | GPT-6.3 Astra 全场景实战指南（整合架构实测 + 20 条可复用喂法） | 3 / 1 / 15 | [`gpt-6-3-astra-playbook.zip` (1.63 MB)](dist/gpt-6-3-astra-playbook.zip) |
| `SK-30` | [`skills/gpt-game-3d-studio/SKILL.md`](skills/gpt-game-3d-studio/SKILL.md) | 工程与 UI | GPT Game 3D Studio 7.0 — 一个人 + GPT-6.3 制作高质量 3D 游戏完整实战套装 | 19 / 24 / 45 | [`gpt-game-3d-studio.zip` (43.72 MB)](dist/gpt-game-3d-studio.zip) |
| `SK-31` | [`skills/gpt63-astra-community-builds/SKILL.md`](skills/gpt63-astra-community-builds/SKILL.md) | 工程与 UI | GPT-6.3 Astra 官方 21 案例全景图谱与工程模式库 | 3 / 1 / 27 | [`gpt63-astra-community-builds.zip` (8.35 MB)](dist/gpt63-astra-community-builds.zip) |
| `SK-32` | [`skills/gzh-daily-viral-system/SKILL.md`](skills/gzh-daily-viral-system/SKILL.md) | 内容增长 | 日更爆文公众号写作系统（`gzh-daily-viral-system` 总控）（含 12 子技能） | 27 / 5 / 13 | [`gzh-daily-viral-system.zip` (1.20 MB)](dist/gzh-daily-viral-system.zip) |
| `SK-33` | [`skills/handraw-style-open-library/SKILL.md`](skills/handraw-style-open-library/SKILL.md) | 视觉角色 | 手绘风（Handraw）开源画风库 · 9 款上新与 382 画风工作台 | 3 / 1 / 36 | [`handraw-style-open-library.zip` (9.03 MB)](dist/handraw-style-open-library.zip) |
| `SK-34` | [`skills/how-to-learn-anything-15/SKILL.md`](skills/how-to-learn-anything-15/SKILL.md) | 认知与育儿 | 怎样学会任何东西：15 条认知科学高效学习法则 (How to Learn Anything in 15 Rules) | 3 / 1 / 24 | [`how-to-learn-anything-15.zip` (3.83 MB)](dist/how-to-learn-anything-15.zip) |
| `SK-35` | [`skills/idea-to-story-writers-room/SKILL.md`](skills/idea-to-story-writers-room/SKILL.md) | 内容增长 | 人人都是好编剧：从灵光点子到去 AI 味剧本的四步编剧室 | 2 / 0 / 5 | [`idea-to-story-writers-room.zip` (705.5 KB)](dist/idea-to-story-writers-room.zip) |
| `SK-36` | [`skills/interdisciplinary-mental-models-50/SKILL.md`](skills/interdisciplinary-mental-models-50/SKILL.md) | 认知与育儿 | 大跨学科思维模型 · 50 条破局武器 (Interdisciplinary Mental Models) | 4 / 1 / 10 | [`interdisciplinary-mental-models-50.zip` (3.58 MB)](dist/interdisciplinary-mental-models-50.zip) |
| `SK-37` | [`skills/kling45-anime-director/SKILL.md`](skills/kling45-anime-director/SKILL.md) | 视频制片 | 可灵 4.5 动漫导演 | 44 / 39 / 10 | [`kling45-anime-director.zip` (13.97 MB)](dist/kling45-anime-director.zip) |
| `SK-38` | [`skills/low-cost-3d-cloud-render/SKILL.md`](skills/low-cost-3d-cloud-render/SKILL.md) | 视频制片 | 老电脑低成本 3D 渲染与云端卸载实战指南（4 条路线全集） | 2 / 1 / 7 | [`low-cost-3d-cloud-render.zip` (546.0 KB)](dist/low-cost-3d-cloud-render.zip) |
| `SK-39` | [`skills/muse-beat-cut-anthology/SKILL.md`](skills/muse-beat-cut-anthology/SKILL.md) | 视频制片 | Muse 百集音乐卡点大合集工作流 | 3 / 1 / 16 | [`muse-beat-cut-anthology.zip` (10.03 MB)](dist/muse-beat-cut-anthology.zip) |
| `SK-40` | [`skills/muse-image-prompt-debugging/SKILL.md`](skills/muse-image-prompt-debugging/SKILL.md) | 视觉角色 | Muse 原生出图 5 维对齐与误拦排错工作流 (Muse Image Prompt Debugging) | 3 / 1 / 11 | [`muse-image-prompt-debugging.zip` (1.86 MB)](dist/muse-image-prompt-debugging.zip) |
| `SK-41` | [`skills/muse-skills-atlas/SKILL.md`](skills/muse-skills-atlas/SKILL.md) | 工程与 UI | Muse 技能与玩法大全 (134 Skills + 21 Plugins Atlas) | 4 / 1 / 1 | [`muse-skills-atlas.zip` (90.6 KB)](dist/muse-skills-atlas.zip) |
| `SK-42` | [`skills/muse-video-replication-pipeline/SKILL.md`](skills/muse-video-replication-pipeline/SKILL.md) | 视频制片 | 用 Muse 1:1 复刻爆款视频（六步硬门禁流水线） | 2 / 1 / 9 | [`muse-video-replication-pipeline.zip` (844.3 KB)](dist/muse-video-replication-pipeline.zip) |
| `SK-43` | [`skills/one-person-company-20-agents/SKILL.md`](skills/one-person-company-20-agents/SKILL.md) | 工程与 UI | 一人公司 20 个 AI 员工完整蓝图与提示词库 (One-Person Company 20 AI Agents) | 4 / 1 / 41 | [`one-person-company-20-agents.zip` (11.02 MB)](dist/one-person-company-20-agents.zip) |
| `SK-44` | [`skills/openmaic-courseware/SKILL.md`](skills/openmaic-courseware/SKILL.md) | 工程与 UI | 纯离线互动课件制作技能（`openmaic-courseware`） | 3 / 1 / 6 | [`openmaic-courseware.zip` (642.2 KB)](dist/openmaic-courseware.zip) |
| `SK-45` | [`skills/painterly-3d-oneshot-animation/SKILL.md`](skills/painterly-3d-oneshot-animation/SKILL.md) | 视频制片 | 电影级「三渲二」AI 动画与丝滑一镜到底全流程工作流 (Painterly 2.5D/3D One-Shot Animation) | 3 / 1 / 10 | [`painterly-3d-oneshot-animation.zip` (15.62 MB)](dist/painterly-3d-oneshot-animation.zip) |
| `SK-46` | [`skills/paper-theatre/SKILL.md`](skills/paper-theatre/SKILL.md) | 视频制片 | 纸上剧场 · Paper Theatre（可复用角色 IP 与代码驱动动画工坊） | 12 / 0 / 14 | [`paper-theatre.zip` (2.27 MB)](dist/paper-theatre.zip) |
| `SK-47` | [`skills/parenting-first-principles/SKILL.md`](skills/parenting-first-principles/SKILL.md) | 认知与育儿 | 育儿第一性原理（Parenting First Principles）：自驱力 × 家庭系统 × 作业认知 × ABC 习惯矫正 | 5 / 0 / 57 | [`parenting-first-principles.zip` (3.43 MB)](dist/parenting-first-principles.zip) |
| `SK-48` | [`skills/pixel-3d-explainer-workflow/SKILL.md`](skills/pixel-3d-explainer-workflow/SKILL.md) | 视频制片 | 3D 像素科普动画 6 步复刻工作流 | 3 / 1 / 14 | [`pixel-3d-explainer-workflow.zip` (14.67 MB)](dist/pixel-3d-explainer-workflow.zip) |
| `SK-49` | [`skills/pocket-highway-3d-video/SKILL.md`](skills/pocket-highway-3d-video/SKILL.md) | 视频制片 | 口袋公路：纯代码 Three.js 微缩 3D 自驾视频流水线（pocket-highway-3d-video） | 3 / 1 / 5 | [`pocket-highway-3d-video.zip` (10.74 MB)](dist/pocket-highway-3d-video.zip) |
| `SK-50` | [`skills/poteto-56-agentic-engineering-atlas/SKILL.md`](skills/poteto-56-agentic-engineering-atlas/SKILL.md) | 工程与 UI | 土豆姐（`@poteto`）12 年 56 篇 Agent 工程封神图谱与原版咒语库 | 3 / 1 / 16 | [`poteto-56-agentic-engineering-atlas.zip` (3.61 MB)](dist/poteto-56-agentic-engineering-atlas.zip) |
| `SK-51` | [`skills/pstack-craft-suite/SKILL.md`](skills/pstack-craft-suite/SKILL.md) | 工程与 UI | 工程纪律与产品打磨技能套装（`pstack-craft-suite` 总控）（含 7 子技能） | 17 / 0 / 0 | [`pstack-craft-suite.zip` (64.7 KB)](dist/pstack-craft-suite.zip) |
| `SK-52` | [`skills/reelcue/SKILL.md`](skills/reelcue/SKILL.md) | 视频制片 | ReelCue — 帧级卡点影视配乐与六大作曲大师编曲引擎 | 11 / 10 / 10 | [`reelcue.zip` (4.47 MB)](dist/reelcue.zip) |
| `SK-53` | [`skills/seedance-2-5-director/SKILL.md`](skills/seedance-2-5-director/SKILL.md) | 视频制片 | Seedance 2.5 制片指南（先出草稿，只渲染一次） | 3 / 1 / 15 | [`seedance-2-5-director.zip` (2.20 MB)](dist/seedance-2-5-director.zip) |
| `SK-54` | [`skills/seedance-production-pack/SKILL.md`](skills/seedance-production-pack/SKILL.md) | 视频制片 | Seedance 2.5 投产包（想法／剧本 → 投产包） | 11 / 3 / 4 | [`seedance-production-pack.zip` (490.4 KB)](dist/seedance-production-pack.zip) |
| `SK-55` | [`skills/sliced-digital-human-live/SKILL.md`](skills/sliced-digital-human-live/SKILL.md) | 视频制片 | 切片式 AI 数字人直播架构与落地指南 | 3 / 0 / 6 | [`sliced-digital-human-live.zip` (488.9 KB)](dist/sliced-digital-human-live.zip) |
| `SK-56` | [`skills/socratic-ai-thinking/SKILL.md`](skills/socratic-ai-thinking/SKILL.md) | 认知与育儿 | 如何用苏格拉底方法搭配 AI，像天才一样思考 (Socratic AI Thinking) | 3 / 1 / 10 | [`socratic-ai-thinking.zip` (3.31 MB)](dist/socratic-ai-thinking.zip) |
| `SK-57` | [`skills/story-studio-video-commerce/SKILL.md`](skills/story-studio-video-commerce/SKILL.md) | 视频制片 | Story Studio 视频号故事短视频全自动带货工作流 | 3 / 0 / 19 | [`story-studio-video-commerce.zip` (2.08 MB)](dist/story-studio-video-commerce.zip) |
| `SK-58` | [`skills/summer-healing-anime-aesthetics/SKILL.md`](skills/summer-healing-anime-aesthetics/SKILL.md) | 视觉角色 | 夏日治愈系写实二次元美学引擎（Zidan 子丹方法论） | 4 / 1 / 10 | [`summer-healing-anime-aesthetics.zip` (8.03 MB)](dist/summer-healing-anime-aesthetics.zip) |
| `SK-59` | [`skills/taiwanese-youth-cinema-prompts/SKILL.md`](skills/taiwanese-youth-cinema-prompts/SKILL.md) | 视觉角色 | 台式青春文艺电影 20 套提示词库（Selin 的魔法时刻 4.0） | 2 / 1 / 21 | [`taiwanese-youth-cinema-prompts.zip` (3.15 MB)](dist/taiwanese-youth-cinema-prompts.zip) |
| `SK-60` | [`skills/tenx-domain-mastery-loop/SKILL.md`](skills/tenx-domain-mastery-loop/SKILL.md) | 认知与育儿 | 如何 10 倍速掌握陌生领域：语义树 × AI 递归 × 原子概念实战系统 (10x Domain Mastery Loop) | 3 / 1 / 3 | [`tenx-domain-mastery-loop.zip` (66.4 KB)](dist/tenx-domain-mastery-loop.zip) |
| `SK-61` | [`skills/ui-layout-vocabulary-prompts/SKILL.md`](skills/ui-layout-vocabulary-prompts/SKILL.md) | 工程与 UI | AI 网页精准布局术语与提示词指南（12 组图解词库） | 3 / 1 / 14 | [`ui-layout-vocabulary-prompts.zip` (3.83 MB)](dist/ui-layout-vocabulary-prompts.zip) |
| `SK-62` | [`skills/urban-female-character-card/SKILL.md`](skills/urban-female-character-card/SKILL.md) | 视觉角色 | 都市半写实 3D 漫剧女性角色卡设计师（Urban Female Character Card · v2.0） | 6 / 0 / 14 | [`urban-female-character-card.zip` (3.43 MB)](dist/urban-female-character-card.zip) |
| `SK-63` | [`skills/vibecode-v2-master-audit/SKILL.md`](skills/vibecode-v2-master-audit/SKILL.md) | 工程与 UI | Vibe-Coded 项目 10 倍简化与重构总控（Master Prompt Workflow） | 2 / 1 / 0 | [`vibecode-v2-master-audit.zip` (19.5 KB)](dist/vibecode-v2-master-audit.zip) |
| `SK-64` | [`skills/viral-topic-distill/SKILL.md`](skills/viral-topic-distill/SKILL.md) | 内容增长 | 爆款选题蒸馏（Viral Topic Distill） | 3 / 3 / 11 | [`viral-topic-distill.zip` (2.46 MB)](dist/viral-topic-distill.zip) |
| `SK-65` | [`skills/wechat-sticker-autopilot/SKILL.md`](skills/wechat-sticker-autopilot/SKILL.md) | 视觉角色 | 微信贴图号全自动运营手册（`wechat-sticker-autopilot`） | 3 / 0 / 9 | [`wechat-sticker-autopilot.zip` (574.7 KB)](dist/wechat-sticker-autopilot.zip) |
| `SK-66` | [`skills/x-2026-top10-annual-essays/SKILL.md`](skills/x-2026-top10-annual-essays/SKILL.md) | 认知与育儿 | 2026 年度 X 十大爆款长文深度实战系统（`x-2026-top10-annual-essays`） | 14 / 1 / 18 | [`x-2026-top10-annual-essays.zip` (5.21 MB)](dist/x-2026-top10-annual-essays.zip) |
| `SK-67` | [`skills/x-viral-longform/SKILL.md`](skills/x-viral-longform/SKILL.md) | 内容增长 | X 简中区爆款长文写作技能（`x-viral-longform`） | 3 / 0 / 7 | [`x-viral-longform.zip` (816.2 KB)](dist/x-viral-longform.zip) |
| `SK-68` | [`skills/zero-cost-google-digital-human/SKILL.md`](skills/zero-cost-google-digital-human/SKILL.md) | 视频制片 | GPT-6.3 / Antigravity + Google Pro 零成本做数字人 | 2 / 1 / 7 | [`zero-cost-google-digital-human.zip` (448.2 KB)](dist/zero-cost-google-digital-human.zip) |

## 安装单个 Skill 到本地 Agent

以 Codex / Antigravity / Claude Code 为例，可将任意目录软链或解压到全局 `~/.agents/skills/` 或项目 `.agents/skills/`：

```bash
# 方式 1：从仓库复制单个 Skill 目录
cp -r skills/seedance-2-5-director ~/.agents/skills/

# 方式 2：直接解压 dist 下的 zip 包
unzip dist/seedance-2-5-director.zip -d ~/.agents/skills/
```
