---
name: story-studio-video-commerce
description: Use when building or operating automated historical and biographical short-video workflows for WeChat Channels (视频号) monetization with Story Studio, when writing anti-AI-slop narrative hooks, configuring Doubao TTS and Coli alignment, choosing consistent storyboard art styles, exporting JianYing Pro drafts, or optimizing book and silver-economy conversion copy. 当用户想用开源 Story Studio 自动化制作历史/人物故事短视频、磨视频号高完播钩子与口播稿、配豆包语音与剪映专业版草稿，或规划视频号图书/滋补带货变现时触发。
---

# Story Studio 视频号故事短视频全自动带货工作流

> 整理自夏木 GROW（`@Tanghulu188`）开源实战复盘与 `Story Studio（故事工坊）` 完整流水线（开源仓库：`https://github.com/konlu/story-studio`）。核心能力：**一句话驱动「选题核史 → 3 秒黄金钩子 → 去 AI 味口播正文 → 豆包配音 → Coli 本地毫秒级字音对齐 → Audio-First 三套画风参考图锚定生图 → 自动导出带推拉运镜与 Cut Punch 的剪映专业版草稿」，全流程可连跑，也可按需单步调用。**

## 开源部署与极速上手（3 种方式）

- **方式 1（推荐 · 对话框一句话安装）**：在 Codex / Claude Code / Cursor 中发送：
  ```text
  请帮我把这个 GitHub 仓库克隆安装到你的 skills 目录，并完成依赖检查：https://github.com/konlu/story-studio
  ```
- **方式 2（终端一键克隆）**：
  - macOS / Linux：`git clone https://github.com/konlu/story-studio.git ~/.codex/skills/story-studio`
  - Windows (PowerShell)：`git clone https://github.com/konlu/story-studio.git "$HOME\.codex\skills\story-studio"`
- **方式 3（Release 压缩包）**：下载 GitHub Release `.zip` 解压后运行 `install.bat`（Windows）或 `./install.sh`（macOS/Linux）。

## Audio-First 五步自动化流水线

```text
[Step 1 核史 + 多版钩子 + 去AI味口播稿] → [Step 2 豆包 TTS / 自备音频 + Coli 毫秒字音对齐]
                ↓
[Step 3 Audio-First 8秒/镜分镜 + 参考图锚定三画风出图] → [Step 4 pyJianYingDraft 自动导剪映草稿]
                ↓
[Step 5 剪映内自动识别字幕 + 轻量氛围特效（落叶/飘雪）→ 导出 4K/1080P 发布挂车]
```

### Step 1：双 Writing-DNA 文案创作与黄金钩子筛选
- **两大爆款叙事骨架**（基于 370+ 篇爆款逐字稿蒸馏）：
  - **历史叙事风**：问题驱动，以具体历史行动与制度因果推进，结尾严密兑现开头承诺，拒绝空洞升华。
  - **真实人物故事风**：`钩子先行 → 巅峰数字 → 可谁也没想到 → 磨难场景 → 金句收尾`。
- **操作规范**：
  1. 先核实人物/历史关键时间点与真实数字，**严禁编造违背史实的引语或经历**；
  2. 每次务必生成 **10 版以上不同类型开头钩子**（人物故事 A/B/C/D/E 型，历史史实 `K1–K9` 型）供人工挑优，且每版写清首句字数、全段字数、预估朗读秒数与正文「衔接与兑现」路径；
  3. 选定钩子后再出完整口播稿（字数误差控在 ±5%）；文案质量决定上限，实测 **Claude Opus 4.6** 与 **Gemini 3.8 Flash** 去 AI 味表现最佳，值得跨模型盲测打磨。
- 详见完整钩子库与示范：[文案 DNA 与 K1–K9 钩子手册](references/writing-dna-and-hooks.md)。

### Step 2：配音合成与本地毫秒级字音对齐
- **路径 A · 豆包语音大模型（推荐）**：走火山引擎 V3 双向流式 WebSocket（支持 `seed-tts-2.0` 与克隆音色）；推荐先分析高流量对标账号音色并在豆包复刻保存，复制 `API Key`、`APP ID` 与 `音色ID` 交由 Agent 配置。内置 `ffprobe` 完整性校验（防缺字漏字）、文本哈希防重复扣费，Key 走系统底层 DPAPI 加密不落明文。
- **路径 B · 自备 MP3**：将真人录音或外部合成的 `voice.mp3` 放入项目目录，指令 Agent 直接读取对齐。
- **Coli 本地离线对齐（基于 sherpa-onnx）**：毫秒级提取每句台词起止时间戳，并自动对照原文纠正人名与历史专有名词，为分镜提供精确秒数基准（不再按字数瞎猜）。

### Step 3：Audio-First 分镜规划与三画风参考图锚定
- **先音频后分镜**：以 Coli 时间戳为基准，默认约 **8 秒/图** 规划，从第 0 帧即覆盖画面，逐镜核验人物年龄段（青年/中年/晚年）、时代服饰、发式与建筑形制。
- **内置三套成熟画风**（每套均附日景+雨夜双基准参考图）：
  1. **厚涂历史漫画风** (`historical-comic`)：赭金焦褐厚涂张力，适配**历史史实类**视频（自带 3:4 与 4:3 金箔榜书封面）；
  2. **黑白纪实叙事风** (`monochrome-narrative`)：冷峻胶片颗粒与面部岁月质感，适配**近现代人物与深度传记**；
  3. **历史写实风** (`historical-realism`)：自然电影实拍光照与克制笔触，适配纪实沉浸感叙事。
- **防画风漂移机制**：生图优先推荐 Codex（实测 `6 luna low` 即可稳出好图，也支持外部生图 API 或仅导出分镜表+提示词去 Midjourney/即梦/ComfyUI）。出图前注入同风格**基准参考图库**，首张验收笔触与明暗后再批量生成。
- 详见配置图解与画风基准：[配音、画风对照与剪映导出手册](references/audio-storyboard-and-styles.md)。

### Step 4 & Step 5：pyJianYingDraft 自动出草稿 + 剪映收尾导出
- **自动生成可编辑剪映专业版草稿**：
  - **平滑慢推拉（Ken Burns）**：按单图停留时长自动算缓入缓出推拉（约 16–20 秒走完 12% 幅度），彻底消除死板静帧；
  - **切点冲击缩放（Cut Punch）**：在镜头切点自动写入出镜微推近（`1.28x`）与进镜拉回（`1.50x`）关键帧，兼具硬切张力且杜绝自带转场闪黑帧；
  - **防丢资产托管**：图片与音频自动拷入剪映草稿目录。
- **剪映内人工收尾（故意不把字幕硬编码进草稿）**：打开草稿后使用剪映内置「识别字幕」（省心且字号位置可控），再按题材点缀轻量氛围特效（如落叶、飘雪），直接导出 4K/1080P。

## 视频号商业变现闭环（35–55+ 高净值人群）

历史与人物故事精准触达视频号高信任、低退货中老年受众，支持 4 条变现路径（详见 [视频号变现与实战数据手册](references/wechat-channels-monetization.md)）：
1. **挂车图书带货（占比 78%，最稳主力）**：传记/社科书客单 49–88 元，佣金 **30%–50%**；重点用「结尾自然转化型（65%）」「中段借物引出型（22%）」「全文主题贯穿型（13%）」无缝切入。
2. **传统滋补与银发健康品**：五黑糕、人参茶、阿胶糕、非遗草本茶饮，借故事中「中年劳累/守家奉献」切入，复购黏性极强。
3. **视频号创作者分成计划**：借历史人物强讨论度拉高评论区互动，万次有效播放广告分成约 20–50 元。
4. **微信私域高客单转化**：视频号立厚重信任 → 导流企微/社群，承接读书会、家风圈子、文创与国学高客单产品。

## 速查导航（按需加载）

| 当前任务 | 加载参考文档 | 对应视觉资产 (`assets/images/`) |
|---|---|---|
| 写爆款历史/人物口播稿、生成 10+ 开头钩子 | [writing-dna-and-hooks.md](references/writing-dna-and-hooks.md) | `01-overview`, `02-hooks-k1-to-k4.png`, `03-hooks-k5-to-k9.png` |
| 配豆包语音 API/音色、选三套画风基准图、查剪映运镜参数 | [audio-storyboard-and-styles.md](references/audio-storyboard-and-styles.md) | `04`–`05`（豆包控制台），`06`–`11`（三画风日/夜基准图） |
| 设计视频号挂车选品、带货转化话术与核对实战标杆指标 | [wechat-channels-monetization.md](references/wechat-channels-monetization.md) | `12`–`19`（播放/均播/点击率/GMV 佣金/橱窗实证图） |

## 执行防坑提醒

- **不要迷信「一键全自动躺火」**：工具负责把查资料、对时间戳、锁画风、打推拉关键帧这些脏活累活降到分钟级；**文案钩子与选题打磨必须亲自测试把关**（每次生成 10+ 钩子赛马，多模型对比择优）。
- **绝不按字数硬猜切镜**：必须先走配音 → Coli 本地转录出真实时间戳，再反推 8 秒/镜分镜表，才能音画严丝合缝。
- **字幕留给剪映识别**：不在脚本中强行烧录硬字幕，把排版和字号微调权留给剪映专业版。
