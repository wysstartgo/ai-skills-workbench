---
name: antigravity-flow-poetry-video
description: 用 Antigravity + 即梦 CLI + Nano Banana 3 + Google Flow (Veo 3.1-Lite) + FFmpeg 全自动制作电影感 AI 古诗词/意境短片（提炼自 @Elleelledu 超小白 5 步实战教程）。覆盖定文案配音节奏（0.92倍语速+诗间留白）、6 版画风盲选与中英“自然电影感”万能生图提示词、5幕19镜多景别扩写与防船只穿帮连戏、Google Flow 单首帧/免费50点与Ultra半价5点批量出片、以及免剪辑软件的 FFmpeg 1080p24fps 竖排诗句混音（sidechaincompress 闪避+高通提鸟鸣+防抖缩略）。当用户想用免费/低成本 Google 与 Gemini 生态全自动生成古风短片、公开课片头或批量控制 Google Flow + FFmpeg 成片时使用。
---

# Antigravity + Google Flow 全自动古诗词短片工作流

> **核心理念**：用 Antigravity 串联「即梦 CLI（免费配音+纯音乐） → Gemini Nano Banana 3（6 版盲选 + 19 镜多景别生图，不扣视频点） → Google Flow `Veo 3.1 - Lite`（免费每日 50 点 / Ultra 半价 5 点，原生带环境音） → 本机 FFmpeg（竖排诗句 + 侧链闪避混音 + 无抖缩放）」，**零代码基础、全程不开剪辑软件**交付 1080p 成片。

![Antigravity 做视频超小白全流程封面](assets/images/00-cover.jpg)

![65 秒古诗词短片 5 幕成品关键帧预览](assets/images/08-poetry-65s-storyboard.jpg)

---

## 一、5 步全自动出片顺序（切忌一上来乱抽视频）

```text
Step 1 定逐字稿 + 即梦 CLI 配音与纯乐器 BGM (0.92x + 诗间1-2s留白定总长)
   ↓
Step 2 Nano Banana 3 出 6 种画风盲选拍板 (出图每日独立额度，不扣视频点)
   ↓
Step 3 锁死主参考图扩写 5 幕 19 镜多景别分镜 (微距/特写/中景/远景 + 严控连戏穿帮)
   ↓
Step 4 拖入 Google Flow 批量跑 Veo 3.1-Lite (优先单首帧，16:9 8s x1 原生音效)
   ↓
Step 5 本机 FFmpeg 免剪辑软件合片 (1080p 24fps + 竖排宋体渐隐渐显 + sidechaincompress 混音)
```

### 各步黄金避坑准则

1. **Step 1 配音太赶怎么办？**：不要整段大比例拉慢（声音会发闷）。只给 AI 下指令：**“语速微调到 0.92 倍保住原声质感，在每段切换处垫出 1~2 秒安静留白”**（例如 5 首诗刚好卡在 `1 分 05 秒`）。安装即梦 CLI 后记得**在 Antigravity 里新开对话**让新技能生效。
2. **Step 2 为什么先出 6 版画风？**：定调后再扩全片，避免返工。**“自然电影感”**英文提示词出图光影最稳，左侧故意留出虚化负空间给后期竖排诗句；Pro 会员每天自带 `150 张 1K` / `75 张 2K` 生图额度，**完全不扣视频点数**。
3. **Step 3 破除 PPT 感与穿帮**：1 分钟成片不要只塞 5~10 张图，扩成 **5 幕 19 镜（微距→特写→中景→远景错排，平均 3 秒一镜）**；审图盯死固定物位置（如明确约定**第 1/2/3/5 幕不准出现船**，只在第 4 幕左岸固定一艘旧木小舟）。
4. **Step 4 Google Flow (`labs.google/fx/tools/flow`) 实用铁律**：
   - 把图手动全选拖进左侧「上传的内容」后（避免文件选择弹窗卡住 Agent），再让浏览器 Agent 全自动批量跑与下载；
   - **优先只填“开始”单首帧，“结束”留空**：Flow 对首尾帧角度变化过大易强拉变形；单首帧 `Veo 3.1 - Lite` (`16:9 · 720p · 8s · x1`) 自带真实鸟鸣/雨声/风声/江涛；
   - **点卡账单**：免费号每天送 **50 点**（次日清零，10点/条 = 每日可免费白嫖 5 条）；`Pro $19.99/月` 送 `1,000 点/月`；`Ultra` 享 **`Veo 3.1-Lite` 半价 `5 点/条`**（实测全程含重抽不到 40 条仅耗 `<200` 点）。
5. **Step 5 FFmpeg 成片与竖排文字防抖**：
   - 严禁逐帧 `zoompan` 动态缩放滤镜以免画面抖动，固定使用 `scale=1920:1080:flags=lanczos`；
   - 扫描本地宋体字体（如梦源宋体），前三幕靠左留白、后两幕靠右留白竖排（从右到左），配合侧链闪避压低 BGM。

---

## 二、5 段懒人复制级核心提示词（替换方括号即用）

> 完整英文“自然电影感”主提示词、5 幕 19 镜模板、Flow 点卡表与 3 首古诗改编（《枫桥夜泊》《山居秋暝》《望庐山瀑布/将进酒》）见参考文件；以下为精简核心结构：

1. **Step 1 配音+纯音乐**：`请用即梦 CLI 处理【逐字稿】：选契合意境声音配音，生成 70s【古琴洞箫】纯音乐；如过快调至 0.92 倍速并在段间加 1~2s 留白控总长在【1分05秒】下载到本地。`
2. **Step 2 六风格盲选**：`用同一画面【雨刚停，枝头两只绣眼鸟...】16:9 画 6 种画风（自然电影感、立体剪纸、透明水彩、二维动画电影、黑白木刻、新中式写意水墨），左留放字空间并制表对比。`
3. **Step 3 锁参考扩 19 镜**：`保持选中图的光影写实质感，按 5 段配音时长扩出 19 张 16:9 写实分镜（微距/特写/中景/远景切换 + 严禁非指定幕出现小舟 + 预留干净放字留白）。`
4. **Step 4 Flow 批量出片**：`分镜图已拖入「上传的内容」，用 Veo 3.1-Lite（16:9, 720p, 8s, x1）批量生成下载：只填「开始」单首帧、「结束」留空；动作克制自然（禁假花瓣雨/浓烟/多余飞鸟），保留原生环境音。`
5. **Step 5 FFmpeg 无抖混音**：`用本机 FFmpeg 1080p 24fps 剪辑，禁用 zoompan 固定 scale=1920:1080:flags=lanczos；幕内硬切、幕间 0.7s 淡黑、尾留 5s 纯乐；配音 1.18 + BGM 0.31（sidechaincompress threshold=0.03:ratio=3.0:attack=80:release=500）+ 原生环境音 0.30 + alimiter=limit=0.95 导出。`

---

## 三、配套参考与实用工具 CLI

1. **5 步完整指令、中英万能模板、Google Flow 点卡对照表 & 3 首古诗改编范例**：[references/01-five-step-prompts-and-quotas.md](references/01-five-step-prompts-and-quotas.md)
2. **FFmpeg 防抖缩放、竖排宋体排布与侧链混音工程详参**：[references/02-ffmpeg-audio-subtitle-engineering.md](references/02-ffmpeg-audio-subtitle-engineering.md)
3. **图文视频来源与资产索引**：[assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
4. **实用助手 CLI (`scripts/poetry_video_helper.py`)**：

```bash
# 1. 输出指定步骤可直接粘贴的中文/英文提示词（支持 step 1..5 或 natural-cinema）
python3 scripts/poetry_video_helper.py prompt --step natural-cinema

# 2. 按 Google Flow 会员档位核算可跑 8s Veo 3.1-Lite 片段预算与消耗百分比
python3 scripts/poetry_video_helper.py flow-budget --tier ultra-base --clips 40

# 3. 生成带 sidechaincompress 侧链闪避与可选第一幕高通鸟鸣提亮的 FFmpeg 混音命令
python3 scripts/poetry_video_helper.py build-ffmpeg-cmd --video joined_1080p.mp4 --voice voice.wav --bgm guqin.wav --out final.mp4 --boost-birdsong
```
