---
name: muse-beat-cut-anthology
description: 用对话式编程环境（Muse + Python + FFmpeg）把多季多集系列 AI 短片（如 100 集）与一整首完整歌曲自动合成为百级切片音乐卡点大合集的工作流。覆盖音频频谱通量与自相关测拍（BPM/首拍/逐拍 RMS）、高潮锚点反推切片起点、十朝代双语 ASS 字幕与全程水印生成、每 30 切片分段防漂移 xfade 拼接、调亮与纯净版双版本输出、以及 3 秒淡出片头+0秒音乐起奏时间差公式。当用户想把多条 AI 短剧/国风视频按音乐拍点剪成巡礼大合集，或需要自动化计算多集高潮卡点与 FFmpeg 批渲染流水线时触发。
---

# Muse 百集音乐卡点大合集工作流

> 源头出处：[安富佳（Andy feng） (@andyfeng2016)](https://x.com/andyfeng2016/status/2125194098219094197) · 原文长文：[用 Muse 剪出百集大合集：251 个切片，卡着《琵琶曲》的每一拍](https://x.com/i/article/2125187070352412673)

## 核心心法：复刻一套公式 + 6 段 Muse 问法

本流程全程**不打开任何剪映/PR 等桌面剪辑软件**，完全在对话中驱动 Muse 调 Python（音频分析/字幕计算）与 FFmpeg 完成。对标案例《千年一舞 · 华裳孔雀》把 10 季共 **100 集 10 秒短视频** 与一首 234.6 秒《琵琶曲》精确对位成 **251 个切片、232.4 秒大合集**：
1. 测出每拍精准时刻与 RMS 能量曲线，**高潮短切（0.5–1.5 拍）、低能长镜（2–3 拍）**；
2. 利用**高潮锚定公式**反推每集切片起点，确保每集舞蹈“开屏”高潮正好压在切片最后一拍；
3. **每 30 个切片渲染成一个中间段**，先统一 `fps=30` 解决 `xfade` timebase 报错，并按 `拍数 × T + 0.09` 补偿转场吃掉的时长；
4. 先调亮（`gamma=1.10`）再分两路压制：**带双语水印版 + 无水印纯净版**；
5. 片头音乐从 **0 秒直入**，通过让正片提前 `片头时长 - 第一拍位置` 接入，保住整支 251 切片节拍严丝合缝。

## 准备清单

- **环境**：能读写目录并执行 Python + FFmpeg / FFprobe 的 Agent 环境（原文使用 Muse）
- **多集素材**：如 100 集同角色一致的 10 秒竖屏单集（含统一命名与各集“高潮/开屏时刻表”）
- **音频自备**：完整的目标歌曲 MP3/音频（商业曲目无合法自动下载接口，需用户自行提供）
- **免费字体**：`Noto Serif CJK SC`（中英标题说明）、`Noto Sans CJK SC`（半透明角标水印）

## 6 步生产流水线

| 步骤 | 目标与关键参数 | 详细文档 / 工具 |
|---|---|---|
| **01｜测节拍与能量** | 单声道解码 → 频谱通量起音 → 自相关测拍周期 $T$ → 对齐首拍 + 逐拍 RMS 能量分级 | [节拍与切片引擎](references/beat-and-slice-engine.md) |
| **02｜定 251 切片计划** | 按能量分配拍数（高 `0.5–1.5` / 中 `1–2` / 低 `2–3`），高潮锚定公式算源起点，二轮出镜前移 `1.5 拍` | [scripts/anthology_beat_planner.py](scripts/anthology_beat_planner.py) |
| **03｜双语 ASS 与水印** | 10 朝代口径提前映射；中文 `37px #F7F3E8`、英文斜体 `24px #C9A227`、`70ms` 淡入淡出；左上 `21px` 全程水印 | [字幕、调色与片头规范](references/ass-grading-intro-spec.md) |
| **04｜分段渲染再拼接** | 每 30 切片合成 1 段（共 9 段）；两路 `xfade 0.09s` 前必过 `fps=30` 防 `Invalid argument` | [节拍与切片引擎](references/beat-and-slice-engine.md#step-04) |
| **05｜调亮与纯净版** | 在叠字幕**之前**加 `ffmpeg eq (gamma=1.10)`，同步输出带字幕版与无水印纯净版 | [字幕、调色与片头规范](references/ass-grading-intro-spec.md#step-05) |
| **06｜3 秒淡出片头** | 桃花坞底图 `zoompan` `1.00→1.05` + 五层标题 `\fad(300,1200)` + `0.4s` 叠化 + `正片提前 2.43s` | [字幕、调色与片头规范](references/ass-grading-intro-spec.md#step-06) |

## 两条硬核防翻车公式

```plaintext
# 1. 高潮锚定切片起点公式（让第 6-8s 开屏瞬间落在切片最后一拍）
切片源起点 = 开屏时刻 - (切片拍数 - 1) × T
（第二轮同一集再次出镜：源起点再前移 1.5 × T，取开屏前蓄势动作防重复）

# 2. 片头 0 秒起音乐 vs 正片防错拍公式
正片切入偏移 = 片头时长 - 歌曲第一拍时间
（例：3.0s 片头 - 0.570s 首拍 = 正片从自身第 2.43s 开始播，整片后段 250 个切点零错位）
```

## 适用边界（3 条实战教训）

1. **碎切 vs 连贯**：巡礼型百集大合集靠 `0.38–2.26s` 碎切建立震撼感；若是**单季/单舞种合集**，切忌碎切打断舞姿连贯，应整集保留只裁片头蓄势对位。
2. **如实标注估算口径**：若前 90 集未逐一标定实测峰值而是统一锚在 `7.0s`，对外说明务必声明“切点严卡节拍网格，个别高潮落点按统一编排估算”。
3. **音轨响度与纯净备份**：全片音轨须做 `loudnorm I=-13, TP=-1.5, LRA=11`；调色与改字幕前务必先留一版**无水印无字幕纯净成片**。

## 配套 CLI 与文档归档

- **自动计算与 ASS 生成工具**：[scripts/anthology_beat_planner.py](scripts/anthology_beat_planner.py)
  - `plan`：按歌曲时长、BPM、首拍位置与高潮峰值时刻，自动导出完整轮切计划（支持高/中/低能量交替模拟、每 30 切片分段编号、`拍数×T + 0.09` 转场时长补偿）
  - `intro-offset`：计算片头音乐零秒接入提前量并生成现成 `ffmpeg` 调亮 / `zoompan` / `loudnorm` / `xfade` 命令参数
  - `ass-gen`：根据片名与切片计划直接生成规范的 UTF-8 `.ass` 双语字幕与全程水印文件（含 3 秒片头五层标题与 `\fad(300,1200)`）
  - `dynasties` / `prompts` / `qa`：导出 10 朝代标准双语对照表、全套 7 条 Muse 中文指令与 5 项发版前硬性核查清单
- **深度参考文档**：
  - [references/beat-and-slice-engine.md](references/beat-and-slice-engine.md) — 音频拍点测算、RMS 分档表、720×1280/768×1152 背景虚化填充与分段渲染规范
  - [references/ass-grading-intro-spec.md](references/ass-grading-intro-spec.md) — ASS 颜色字号坐标系、10 朝代英文标准名、调亮 `eq`、片头 5 层参数与质检清单
  - [references/source-prompts-and-cases.md](references/source-prompts-and-cases.md) — 100 集一致性前置单集指令、6+1 条给 Muse 原样指令、3 条实战复盘与参数总表
- **图文与视频样本**：
  - 图表与分镜样本（16 张，含成片数据表、RMS 曲线、ASS 规格、参数总表、9 朝代拼图与调亮对比）：`assets/images/`
  - 成片三段精华演示（26 秒 MP4）：[01_pipa_100ep_highlight_26s.mp4](assets/videos/01_pipa_100ep_highlight_26s.mp4)（完整 232.4s 原片链接见 [MEDIA_SOURCE_NOTE.md](assets/videos/MEDIA_SOURCE_NOTE.md)）
