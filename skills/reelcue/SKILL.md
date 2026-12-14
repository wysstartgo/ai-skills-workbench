---
name: reelcue
description: Use ReelCue (also called RealQ) to compose original, frame-locked cinematic music for videos using code-orchestrated real sampled instruments, synced CC0 sound effects, and dialogue preservation, integrated with 6 master film-scoring style modules (Hans Zimmer 汉斯·季默, Joe Hisaishi 久石让, Ryuichi Sakamoto 坂本龙一, Trent Reznor & Atticus Ross 特伦特·雷诺, Ludwig Göransson 路德维希·戈兰松, Max Richter 马克斯·里希特). Trigger for AI film scoring, video BGM composition, cut-locked soundtracks, composer-style scoring rules, reference-matched rescoring, or ReelCue Studio / Free Skill guidance.
---

# ReelCue — 帧级卡点影视配乐与六大作曲大师编曲引擎

![ReelCue 影视配乐封面](assets/images/cover.jpg)

> **核心理念**：画面负责告诉你“发生了什么”，声音负责决定你“有什么感觉”。影视配乐不是靠盲盒抽卡生成一首好听的独立歌曲，而是让 AI Agent 逐帧扫描视频切点、运动峰值与对白区间，**用代码编排真实录制的乐器采样与 CC0 拟音**，把情绪转折、重击和留白精确咬合到每一帧画面上。

---

## 一、首次对话与素材接收（First Contact）

读取当前请求与上下文。若用户未显露语言偏好，默认跟随用户语言（无偏好时默认英文）。若在**未附带视频素材**的情况下被触发（且用户不是单纯咨询大师理论或工具安装），直接发出下面这段引导并等待回复，无需死板照搬字句：

> 把你要配乐的视频发给我。我会按你的剪辑节奏写一段原创配乐，给关键动作配上音效，并完整保留原片对白。
>
> **心里有参考感觉？** 先发参考视频或链接，再发你的视频素材，并可附上一句：
> “第一条是我的音乐风格参考，第二条是我的视频。请按第一条的风格为第二条写原创配乐，配上音效并保留对白。”
>
> **没有参考片？** 直接发你的视频素材，顺手说几个想要的氛围词（例如“克制但有后劲”“像汉斯·季默那种压迫感”或“轻快但别太吵”）。

素材角色明确后立刻开工：
- 用户显式标注的角色优先；仅当用户按上述顺序发送且无歧义时按顺序推断，角色不明时再追问。
- 若用户只给了目标视频，跳过参考音频分析与对比。
- 若用户明确要求重配参考片本身，先移除旧配乐（并保护对白），严禁直接采样参考片原声带。
- 改稿时复用同一项目目录，只重做需修改的段落或分轨，保留已通过的段落。

---

## 二、六大影视配乐大师速查路由

调用大师模板前，必须先遵循 [电影配乐模板共用路由与执行规则](references/styles/README.md)：**显式指定作曲家/模板优先**；剧情片/预告片/叙事纪录片可按戏剧张力和对白密度路由；常规商业广告与产品演示若未点名大师或特定技法，则走常规曲风路由；每条 cue 以一个主模板为主。

| 编号 | 作曲家 / 常用别名 | 核心听感与心理开关 | 适用画面 | 可执行规则模块 | 原理解读与视频案例 |
|---|---|---|---|---|---|
| 01 | **汉斯·季默** (Hans Zimmer / 季默 / 汉斯基莫) | 极简 4 和弦催眠堆叠、常驻超低频胸口压迫、谢泼德音阶、高潮前抽空 | 科幻、宏大世界观、太空/城市大远景、硬核科技发布、倒计时、追逐 | [模块 01：季默式「催眠堆叠」](references/styles/zimmer.md) | [原理与案例 01](references/masters-theory-and-video-cases.md#01汉斯季默hans-zimmer不靠旋律靠身体反应) |
| 02 | **久石让** (Joe Hisaishi / 宫崎骏 / 吉卜力) | 五声音阶透亮、流动分解和弦伴奏 × 童谣式简短旋律、钢琴→木管→弦乐三批进场 | 治愈动画、旅行 Vlog、自然风光、童年怀旧、家庭/宠物/夏天 | [模块 02：久石让式「克制的透亮」](references/styles/hisaishi.md) | [原理与案例 02](references/masters-theory-and-video-cases.md#02久石让joe-hisaishi像夏天加了冰的汽水克制但后劲很大) |
| 03 | **坂本龙一** (Ryuichi Sakamoto / 教授) | 极致减法、每小节≤4音、1.5–3 秒强制留白、贴耳毛毡钢琴机械声、乐句悬空不落主音 | 人物纪录片、深度独白、文艺短片、建筑/极简设计、雨夜/告别 | [模块 03：坂本龙一式「留白与贴耳」](references/styles/sakamoto.md) | [原理与案例 03](references/masters-theory-and-video-cases.md#03坂本龙一ryuichi-sakamoto敢留白安静本身就是高级感) |
| 04 | **特伦特·雷诺 & 阿提克斯·罗斯** (Trent Reznor & Atticus Ross / 社交网络) | 原声钢琴三层劣化（低通+失真+音高微偏）、100% 机械低频脉冲、锁死音量天花板不爆发 | 科技/商业深度解析、悬疑犯罪、黑客/代码/AI、深夜办公室、人性暗面 | [模块 04：雷诺/罗斯式「被弄坏的温暖」](references/styles/reznor-ross.md) | [原理与案例 04](references/masters-theory-and-video-cases.md#04特伦特雷诺trent-reznor把温暖的乐器弄坏一点点) |
| 05 | **路德维希·戈兰松** (Ludwig Göransson / 奥本海默 / 黑豹) | 独奏小提琴阶梯式加速（非平滑渐快）× 失真 808 重低音与反拍错位工业鼓点 × 抽空 Drop | 快节奏高燃混剪、商业广告大片、强反转、人物传记高光、硬核科普/动作 | [模块 05：戈兰松式「古典的失控 × 说唱的重击」](references/styles/goransson.md) | [原理与案例 05](references/masters-theory-and-video-cases.md#05路德维希戈兰松ludwig-göransson把说唱的节奏感塞进交响乐) |
| 06 | **马克斯·里希特** (Max Richter / On the Nature of Daylight) | 4 小节缓慢下行低音循环、按循环次数逐层解锁弦乐声部、跨小节半拍挂留刺痛、老胶片混响 | 情感高潮、人生感悟长视频、公益/品牌片、悲剧结局、历史反思、慢动作 | [模块 06：里希特式「下沉的循环」](references/styles/richter.md) | [原理与案例 06](references/masters-theory-and-video-cases.md#06马克斯里希特max-richter像剥洋葱一样用很理性的结构把人弄哭) |

---

## 三、六阶段执行工作流（Workflow）

执行任何实际视频配乐任务前，先阅读 [本地工具与脚本手册](references/tools.md) 与 [制作与混音判断指南](references/production.md)。每次剪辑必须编写独立的作曲脚本（如 `score.py`），**默认保持原片画面、时长、帧率与剪辑顺序不变**，仅使用本地合成、代码编排与合规采样，不调用外部盲盒 AI 音乐生成服务，也不让用户挑预设。

### 阶段 1：确立输入与保护人声对白
- 仅有参考片时，向用户索要目标视频（除非用户明确要求重配参考片）。受限链接、版权不明或无配乐的参考链接，要求用户提供有权使用的本地文件；严禁绕过访问控制。
- 在独立工作目录处理媒体，绝不覆写原片。
- 用 `ffprobe` 检查目标视频全部音频流，保留有价值的对白、环境音与有效音效。优先使用干声；如需剥离旧配乐，调用 `scripts/vocal_separator.py`（BS-RoFormer，或回退本地 Demucs/FFmpeg），并核查残留串音、吞字、相位与时间偏移；分离失败则请用户提供干净干声。

### 阶段 2：音画分离分析
- **分析参考音乐**（如有）：运行 `scripts/cue.py profile` 并听审或检查独立分轨，提炼速度、摇摆感、乐器职责、音区、明亮度、空间混响、和声动向、密度与情绪弧线，总结 3 个核心特征与不确定项（避免将对白、音效和静音混入统计；无法听音时明确标注推断项）。
- **分析目标画面**：运行 `scripts/video_analyzer.py` 逐帧扫描切点、转场速度与运动峰值，结合原始帧时间戳定位关键动作、排除静态片头，并核对半速/倍速与自由节奏适配度。

### 阶段 3：路由模板并编写编曲计划与 Cue 表
- 应用 [电影配乐模板共用规则](references/styles/README.md) 决定是否加载 01–06 某一大师模板，记录模板 ID、作用时段、覆盖的默认参数及过渡方式。
- 编写 `plan.md` 与 `cue sheet`：写清参考特征、总时长、对白区间、调性、和声进行、节奏动机、主奏设计、段落长度、分轨进出场、高潮与尾音余量、新写音乐创意；每个 cue 点记录时间、画面含义、音乐变化/保持、音效、感知峰值与对齐目标帧。
- 缩短靠删减重复并重写过渡，拉长靠发展动机与配器，始终保留完整情绪弧线。

### 阶段 4：代码作曲、采样校音与试听防重
- 按角色选用合法授权采样、真乐器分轨、单次打击乐（`scripts/cue.py kits` + `scripts/loop_fetcher.py`）或本地合成；严格核验版权、音高（`librosa.yin` + `arrange.shift_to_note`）与和声兼容度（`arrange.chroma_compatibility_score`）。
- 传入独立或用户指定的随机种子；**严禁照搬参考旋律、大师原曲标志动机或历史已用主奏**。在提交前运行 `scripts/ledger.py` 检查本地防撞车账本（精确命中则返回码 1，必须重写）。
- 先渲染 15–20 秒小样（短片则渲染全片），独奏检查主奏与律动过渡，在局部修复别扭乐句、频段打架与人声遮蔽；若当前 Agent 无法真实听音，明确标注为“待听审预览”。

### 阶段 5：设计同步音效与六阶段混音母带
- 使用 `scripts/sfx_fetcher.py`（免 API Key 获取 CC0 公共领域电影拟音）或本地合规拟音构建 `fx.wav`；音效以**听觉峰值对齐画面动作帧**（提前扣减起音时间）。
- 使用 `scripts/studio_mixer.py`（Active-RMS 增益分级、互补 EQ、140 Hz 以下低频居中单声道、SSL 风格总线粘合压缩、4× 过采样磁带暖色与真峰值限制）及 `arrange.duck_for_dialogue` 保护对白清晰度（避免双重闪避）。
- 在 `stems/` 同级生成 `mix.json`，运行 `scripts/cue.py finish` 合成封装，输出完整混音与独立纯音乐分轨。

### 阶段 6：编码质检、整片听审与交付
- 解码检查最终成品（`ffmpeg -v error -i full.mp4 -f null -`），核验时长、帧率、开头、结尾、同步精度、响度（默认目标约 −14 LUFS）与真峰值（≤ −1 dBTP），对比参考与成品的律动、音区、能量和乐器角色，并复核重复旋律/采样风险。
- 完整听看全片，明确告知用户“谁实际听了音频、哪些项尚未人工听审”。
- 交付四件核心文件与简短交付说明（样本来源与许可、保留原声说明、质检数据、待听审项），经用户确认前标注为预览版，且不要在公开材料中泄露客户隐私路径或未授权案例：
  - `full.mp4`、`full.wav`（完整混音：配乐 + 音效 + 保留原声）
  - `music.mp4`、`music.wav`（纯配乐，方便回剪辑软件二次精调）

---

## 四、按需查阅的参考文档与脚本索引

按任务需要按需读取对应文件，不要一次性全量灌入上下文：

### 1. 大师方法论、视频示范与生态文档
- [六大配乐大师心法、7 段视频拆解与反“抽卡”原理](references/masters-theory-and-video-cases.md)：完整收录 CASH 卡师原文的白话心理声学拆解、6 位大师 4 条核心 Agent 编码规则、7 段随文示范视频的音画逐帧分析（含本地缩略图与 MP4 路径）及为何盲盒抽卡做不出影视配乐。
- [ReelCue 产品生态、Studio 工作台与安装许可指南](references/reelcue-ecosystem-and-studio.md)：完整收录 `reelcue.cashcash.dev` 与 `github.com/bmz404/ReelCue` 的 9 大核心特性、免费 Skill vs 付费 Studio v2.3.2 对比与界面说明、Python/FFmpeg 安装、音源库许可清单、官方 FAQ 与隐私限制。
- [本地媒体素材许可声明](assets/MEDIA_NOTICE.md)：明确区分 MIT 代码/文档与随文打包的仅供学习参考的图文/视频边界。

### 2. 核心制作与本地工具文档
- [电影配乐模板共用路由与执行规则](references/styles/README.md)：显式点名优先级、留白插缝（pocket filling）、单轨入混核查、采样与原创性红线。
- [制作与混音判断指南](references/production.md)：旋律动机写作、快切/慢镜编排、单音测频与变调上限、音效峰值卡点与 6 步混音返工策略。
- [本地工具与脚本手册](references/tools.md)：`scripts/cue.py`、`scripts/video_analyzer.py`、`scripts/arrange.py`、`scripts/loop_fetcher.py`、`scripts/vocal_separator.py`、`scripts/sfx_fetcher.py`、`scripts/studio_mixer.py`、`scripts/ledger.py` 与内置样本索引（`scripts/kit_catalog.json.gz`、`scripts/sampleradar_catalog.json`）的完整命令行与 API 用法。

### 3. 六大作曲家可执行风格模块（10 段式硬规则）
- [01 汉斯·季默 — 催眠堆叠](references/styles/zimmer.md)
- [02 久石让 — 克制的透亮](references/styles/hisaishi.md)
- [03 坂本龙一 — 留白与贴耳](references/styles/sakamoto.md)
- [04 特伦特·雷诺 / 阿提克斯·罗斯 — 被弄坏的温暖](references/styles/reznor-ross.md)
- [05 路德维希·戈兰松 — 古典的失控 × 说唱的重击](references/styles/goransson.md)
- [06 马克斯·里希特 — 下沉的循环](references/styles/richter.md)

### 4. 随包附带元信息与依赖
- [Python 依赖清单](requirements.txt) · [MIT 开源许可证](LICENSE) · [Agent 元数据](agents/openai.yaml)
