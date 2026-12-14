# ReelCue 产品生态、Studio 工作台与安装许可指南

> 整理自 ReelCue 官网（`https://reelcue.cashcash.dev/`）与官方开源仓库（`https://github.com/bmz404/ReelCue`，MIT 许可），完整覆盖 9 大核心特性、免费 Skill vs 付费 Studio v2.3.2 对比、本地运行安装、音源许可清单与官方 FAQ。

---

## 一、ReelCue 的 9 大核心能力

1. **帧级卡点（Frame-Locked to Your Picture）**：在写下第一个音符前，逐帧扫描视频切点、转场速度与运动峰值，自动推算最契合的 BPM 与段落结构，让每次鼓点、重音与微拟音精准落在剪辑帧上。
2. **真实录音室乐器采样（Real Sampled Instruments）**：不是发糊的 AI 合成音频，每件乐器均触发真实录音室采样的乐器音源，保留自然空气感与演奏动态。
3. **代码编排原生分轨（Code-Orchestrated Native Stems）**：每件乐器由代码独立编排并原生独立渲染，零 AI 音轨分离伪影，每轨都清脆可编辑。
4. **傻瓜式混音与一键母带（Effortless Mixing & One-Click Master）**：无需音频工程黑话，直觉旋钮微调单轨，并内置 5 种视频场景一键母带预设。
5. **实时双向 AI 局部精修（Live Two-Way AI Refinement）**：在时间轴选中任意小节或音轨，打字或语音告诉 AI 想怎么改，只重写选中区段并即刻同步回时间轴听效果。
6. **接入本地自有音源库（Sample Your Own Local Sound Library）**：关联电脑里已有采样包，AI 自动锁调（pitch-lock）并对齐速度（tempo-match）编进配乐。
7. **100% 本地隐私与 4 种导出格式（100% Local Privacy & Four Formats）**：原始视频与分轨全程留在本地、不上传云端；支持导出无损 MP4、24-bit MOV、母带 WAV 与完整干净分轨 ZIP。
8. **内置防撞车原创引擎（Unique Arrangement Every Single Time）**：即便复用同一风格包，也会结合独立种子与本地防重账本为每条视频生成独一无二的编曲。
9. **通用本地 MCP 直连任意 AI Agent（Universal MCP）**：内置 Universal Local MCP，无缝对接 Antigravity、Claude Code、Cursor、Codex、Gemini CLI、OpenCode 等任意支持 MCP 的 AI 助手。

---

## 二、版本对比：ReelCue Free Skill vs ReelCue Studio（v2.3.2）

![ReelCue 免费 Skill 与 Studio 工作台对比](../assets/images/free-vs-studio.jpg)

| 能力维度 | ReelCue Free Skill（开源免费版） | ReelCue Studio（桌面工作站 v2.3.2） |
|---|---|---|
| 价格与授权 | **\$0 永久免费**（MIT 开源代码与文档） | 一次买断 **\$19**，前 500 位早鸟价 **\$5**（支持 1 台活跃设备随时解绑迁移 + 自动 UI 更新） |
| 支持平台与语言 | Windows 10/11、macOS（需 Python 3.10+ 与 FFmpeg） | 独立桌面端：Windows 与 macOS（Apple Silicon M 系列 & Intel 通用），支持 8 国语言 |
| AI 助手接入 | 直接供 Antigravity、Claude Code、Codex、Gemini CLI 等调用 `SKILL.md` | 内置 **Universal Local MCP**，直连 Claude、Cursor、Codex、Gemini、OpenCode、Antigravity 双向微调 |
| 帧级切点同步 + 真实采样代码编曲 | 支持 | 支持 |
| 可视化多轨波形时间轴（拖拽/裁剪/静音/独奏） | 不含（纯脚本/命令行工作流） | 支持（4 大工作区标签：**视频 / 分轨 / 混音 / 母带**） |
| 直观调音台与 5 种视频场景一键母带 | 不含（通过 `studio_mixer.py` 代码调参） | 支持 |
| 选中任意小节语音/文字局部 AI 重写 | 通过对话要求 Agent 重跑脚本实现 | 工作台底部内置双向 AI 对话栏，选中区段即时重写回填 |
| 接入本地自有采样文件夹自动锁调变速 | 需手动写脚本接入 | 原生一键挂载，自动锁调与匹配速度 |
| 无损 24-bit MOV、母带 WAV 与分轨 ZIP 导出 | 默认输出 `full.mp4`/`music.mp4` 及 48kHz/24-bit WAV | 一键导出 MP4、24-bit MOV、母带 WAV 与全部分轨 ZIP |
| 官网与入口 | 开源仓库：`https://github.com/bmz404/ReelCue` | 官网：`https://reelcue.cashcash.dev/` · 交互 Demo：`https://reelcue.cashcash.dev/demo?lang=zh` · 说明书：`https://reelcue.cashcash.dev/guide` |

### ReelCue Studio 工作台界面结构

![ReelCue Studio v2.3.2 多轨编辑工作台](../assets/images/reelcue-studio-tracks.png)

- **顶部栏**：撤销/重做、`编辑版 / 原版` 一键 A/B 对比开关、项目名、总线 M/S、深浅主题、8 国语言切换、`全部重置`、`导出`。
- **中部视窗与多轨时间轴**：上方视频同步播放器；下方显示当前速度与调式（如 `BPM 120 · D Dorian`）、单轨 M/S/音量/声像、量化网格（`1/4`）与缩放，并按色彩分组展示原生分轨（如 `鼓组`、`打击乐`、`乐器` 折叠组、`音效` 折叠组，支持 `+` 新增音轨）。
- **底部控制区**：左侧 `视频 / 分轨 / 混音 / 母带` 四大视图切换，右侧为实时 AI 改写指令条（支持文字输入、语音麦克风与本地音源文件夹挂载）。

---

## 三、本地运行环境与安装

### 系统要求
- **操作系统**：Windows 10/11 或 macOS（无需独立 GPU；人声分离如有 NVIDIA 显卡可自动加速）
- **基础依赖**：Python 3.10+ 与 [FFmpeg](https://ffmpeg.org/download.html)（如需对真人乐句变速或移调，FFmpeg 需包含 `rubberband` 滤镜，可通过 `ffmpeg -filters` 核查）

### 安装步骤
在已激活的 Python 虚拟环境中进入本 Skill 目录（`reelcue/`），运行以下命令验证环境，并让 AI 助手使用同一虚拟环境：

```sh
python -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
python scripts/cue.py --help
```

### 可选进阶依赖（按需安装）
- `audio-separator`（BS-RoFormer 影院级人声分离，供 `scripts/vocal_separator.py` 调用，未安装时自动回退 FFmpeg 人声频段隔离）
- `demucs`（备选本地分轨分离）
- `faster-whisper`（供 `scripts/video_analyzer.py --speech` 精准识别对白时间段）
- 若已有干声可免去分离步骤；可选模型首次运行可能会联网下载权重，执行前应先向用户确认。

### 首次调用话术
- **加载 Skill**：`请读取项目里的 reelcue/SKILL.md，用 ReelCue 帮我给视频配乐。`
- **双片（参考 + 目标）**：`第一条是音乐风格参考，第二条是我的视频。请按第一条的风格，为第二条写原创配乐，配上音效，保留对白。`
- **无参考单片**：发视频并附氛围词或指定大师名称（如“按坂本龙一风格配乐，多留白，保留原片独白”）。
- **重配参考片本身**：明确说明`用这条片子作参考，也给它重新配乐`。
- **局部改稿**：保留原项目工作目录，直接说`只换中段主奏，保留鼓、贝斯和音效`。

### 默认交付物

| 文件 | 说明 |
|---|---|
| `full.mp4`、`full.wav` | 完整混音（配乐 + 音效 + 保留原声对白/环境音） |
| `music.mp4`、`music.wav` | 纯配乐，便于单独听审或放回剪辑软件二次精调 |
| 项目工作文件 | `plan.md`、cue 表、`score.py`、分轨 WAV、`mix.json`、素材来源与许可记录、`qc.json`、`manifest.json` |

---

## 四、音乐、采样与音源库许可

> **重要提醒**：“免费”、“免版税（Royalty-Free）”与“开源（MIT / CC0）”法律含义各不相同。本包附带采样索引与抓取脚本，**不随包分发原始音频采样文件或模型权重**。商用前务必逐项核对所选版本及具体文件条款。

| 来源 | 用途与许可注意事项 |
|---|---|
| [MusicRadar / SampleRadar](https://www.musicradar.com/news/tech/free-music-samples-royalty-free-loops-hits-and-multis-to-download-sampleradar) | Nu Disco / Funk 吉他乐句、Dusty Funk 与 Afrobeat 乐队分轨等。按供应方免版税条款用于编曲成品，**不得单独再分发原始采样**。 |
| [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) | 铜管短奏等管弦乐采样（研发记录标为 CC0，使用前仍须核对具体版本）。 |
| [VCSL](https://github.com/sgossner/VCSL) | 箱鼓、军鼓、鼓边等单次打击乐采样（CC0 核查）。 |
| [Osiris Piano](https://github.com/sfzinstruments/Osiris_Piano) | 钢琴采样（CC0 核查）。 |
| [SneakyBass](https://github.com/sfzinstruments/karoryfer.sneakybass) / [Bigcat Cello](https://github.com/sfzinstruments/karoryfer-bigcat.cello) / [ShinyGuitar](https://github.com/sfzinstruments/karoryfer.shinyguitar) | 贝斯、大提琴与吉他采样（CC0 核查）。 |
| [oramics/sampled](https://github.com/oramics/sampled) | 房间与板式混响脉冲响应（IR）；不同文件协议不同，**尤其需核对板式混响的署名要求**，条款不明时改用算法混响。 |
| [Freesound](https://freesound.org/) | `scripts/sfx_fetcher.py` 严格限定抓取 `Creative Commons 0`（CC0-1.0）公共领域拟音；手工使用其他链接须逐页核对作者与条款。 |

> 使用现成真人乐句时，必须在交付说明中注明来源与改编范围，不得将现成乐句本身宣称为全新创作的旋律。

### 方法论致谢（来自上游仓库研发记录）
ReelCue 通用规则与工作流参考吸收了 `jtydhr88/music-composition-skills`（mc-melody 动机/停顿/跳进）、`SJY051/music-composition`（旋律记忆点与配器层次）、`abektes/a22-soundtrack`（cue sheet 时间表）、`iart-ai/javascript-animation-skills`（音画同步）以及若干混音母带与影视情绪特征（FME-24）研究资料；相关外部手册与数据集均不随包分发。

---

## 五、官方常见问题（FAQ）

1. **和普通 AI 音乐生成工具（如 Suno）有什么区别？**
   不是生成一整条压缩音频再勉强拆出模糊分轨，而是由代码驱动真实录音室采样乐器、严格卡住视频切点，每件乐器天生是清晰可编辑的独立分轨。
2. **如何把音乐死死卡在画面切点上？**
   先逐帧扫描全片切点、转场速度与运动峰值，计算最佳 BPM 和段落结构，确保每次鼓点、重音与微拟音落在对应帧上。
3. **视频原本有旁白或人物对白怎么办？**
   完全支持。自动保留原片人声（必要时用 BS-RoFormer 剥离旧 BGM），在说话区间平滑压低音乐并掏空中频（1–4 kHz）给对白让路，停顿处再自然回升。
4. **可以只改其中几秒或某一件乐器吗？**
   可以。因为每件乐器都是原生分轨，在 Studio 中可直接静音/裁剪/复制/混音，或选中任意区段让 AI 只重写那几秒；在 Free Skill 中也可保留项目目录局部重跑指定段落。
5. **支持哪些风格？能用自己电脑里的采样吗？**
   涵盖商业广告、产品发布、科技演示、电影感（含 6 大作曲大师模板）与复古氛围等，内置防撞车原创机制；Studio 与本地脚本均支持挂载自有采样文件夹并自动匹配调性与速度。
6. **成片可以安全商用吗？**
   可以。基于经核验的可商用/CC0 真实乐器采样为你原创编排，无版税抽成、无水印，适合自媒体与客户商单（请勿直接复刻大师原曲旋律或采样参考片音频）。
7. **Free Skill 与 Studio 如何配合？**
   Free Skill 已含完整的帧级卡点真实采样编曲引擎，永久免费；当你需要可视化多轨时间轴、傻瓜混音台、5 套一键母带与 24-bit MOV/分轨 ZIP 导出时，可随时一次买断升级 Studio。
8. **电脑配置要求高吗？视频会上传云端吗？**
   Windows 10/11 或 macOS + Python 3.10+ + FFmpeg 即可流畅运行，**无需独立 GPU**。所有视频解码、混音与导出 100% 本地完成，原片永不离开你的电脑（仅联网拉取公开采样缓存或 AI 助手对话文本受所选 Agent 平台策略约束）。
9. **换电脑了 Studio 许可证怎么办？**
   每个许可证支持 1 台活跃设备，随时可在旧电脑解绑并在新的 Windows 或 macOS 设备上激活，附带自动 UI 更新。

---

## 六、隐私、许可与局限声明

- **本地处理与防泄露**：不要将用户原片、采样缓存、本地历史账本或私人绝对路径提交到公开仓库。
- **许可边界**：ReelCue 自有代码与文档采用 [MIT License](../LICENSE)。第三方采样、录音、模型权重、依赖库以及随文打包的学习示范媒体（见 [MEDIA_NOTICE.md](../assets/MEDIA_NOTICE.md)）均各自适用原条款，MIT 不授予其商用再分发权。
- **技术局限**：自动检测的节拍与切点均为候选值；在线采样链接可能随上游变动失效；人声分离可能存留轻微串音；哈希账本只能捕捉精确复现而不能代替人工听辨相似度。**AI 助手无法真实听音时必须明确标注“待听审”，正式发布前务必由人耳完整听看并复核素材许可。**
