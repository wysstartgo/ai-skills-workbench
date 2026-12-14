---
name: frame-accurate-poetry-video
description: Frame-accurate AI long-form video replication and original classical Chinese poetry film production Skill (by Andy Feng @andyfeng2016, battle-tested across 87 shots / 7,298 frames / 243.27s with zero frame drift). Provides dual workflows—Workflow A (URL frame-accurate shot-by-shot replication) and Workflow B (TTS-first classical poetry cinema)—feeding a shared 6-stage industrial engine enforcing 9 non-negotiable engineering rules and 14 failure fixes (strict shot-vs-subtitle track separation, cumulative frame rounding with concat-filter re-encoding, 5-point full-clip visual QC, localized OpenCV Telea watermark removal, 3-item secondary ASR audio verification against classical Chinese/Japanese TTS mispronunciation, and 4-variant +faststart delivery). Trigger for AI long-video replication, classical Chinese poetry video pipelines, fixing AI video frame/subtitle drift, TTS mispronunciation QA, or batch AI video assembly (逐帧复刻/古诗词大片/长视频零错位/二次验音/五点抽检/分批替换).
---

# 帧级零错位 × 古诗词大片全自动生产流水线（Frame-Accurate Poetry Video）

![3875 帧零错位 × 古诗词大片全自动 Skill 封面](assets/images/cover.jpg)

> **核心定位**：告别“5 秒炫技盲抽”。面向 1–2 分钟及以上 AI 长视频的**双引擎工业级生产协议**（经《岳阳楼记》129.17s/46 镜/3875 帧、《水调歌头》54.10s/19 镜/1623 帧、《念奴娇·赤壁怀古》60.00s/22 镜/1800 帧，合计 **87 镜 / 7,298 帧零错位** 实测校准）。无论**逐帧复刻（工作流 A）**还是**原创古诗词大片（工作流 B）**，产出「镜头槽位表」后均汇入同一套共享工业引擎验收交付。

![双引擎全自动生产流水线总览](assets/images/01_dual_engine_architecture.jpg)

---

## 一、双入口选择（收到任务先定工作流）

| 入口 | 触发条件 | 槽位表生成铁律 | 产出交接给共享引擎 |
|---|---|---|---|
| **工作流 A：视频逐帧复刻** | 用户提供 X / 平台参考视频链接或本地原片 | ① `yt-dlp`（Node 运行时）+ `ffprobe` 锁定规格；② `scene>0.35` + 1fps/关键帧联系表 + **逐镜抽首中末帧手检补抓镜内硬切**；③ **镜头槽位表与字幕表严格分轨**（底部条带 10fps 帧差锁定字幕切点，写入独立 `subtitles.py`，绝不按字幕段切段） | **工作流 A 视觉镜槽位表** + 独立 `subtitles.py` |
| **工作流 B：原创诗词大片** | 用户选定一首古诗词 / 短文本从零创作 | ① **朗读先行、时长定镜**：先按意群拆句，逐句 TTS 并把全部读音验修通过，再按公式 `镜时长 = 句 TTS 时长 + 0.55s 呼吸（下限 2.6s，片头留 0.6s）` 反推槽位表（跨版本逐字节锁定音轨与字幕不动）；② 开工前写死「一句一镜 + 贯穿色调弧」（如 `冷银月色 → 暖金灯火` 或 `青灰江天 → 暖金火光 → 冷银江月`）；③ 先出人物参考图经用户确认后再量产 | **工作流 B 朗读时点槽位表** + 锁定朗读轨 + 人物锚 |

---

## 二、不可绕过的 9 条硬规矩（全部作为 Agent 强制约束）

每一条规矩都对应一次真实的整版返工事故，执行全流程**严禁绕过任何一条**：

1. **切点与字幕分轨**：镜头槽位表只认画面切点（复刻）或朗读时点（原创），字幕独立成轨，**绝不按字幕段切段拼片**（字幕切点 ≠ 画面切点，差 0.17s 即可引发全片连锁漂移）。
2. **累计取整重编码**：单槽帧数严格采用累计取整公式 `round(t_end × fps) - round(t_start × fps)`（严禁单段各自四舍五入）；拼片强制使用 **`concat filter` 重编码**（禁用 `concat demuxer copy`），拼后以 `ffprobe` 断言总帧数，**差 1 帧必查不过关**。
3. **钉死唯一母版**：续批替换时，所有参考首帧只从钉住的唯一母版（文件名 + `ffprobe` 实测总帧数）提取；一旦发现错帧母版，**整版禁用并记录原因**。
4. **4 项落位验证 + 双口径如实报数**：必须对**最终输出文件本身**跑齐 4 项验证才许说「落位通过」：① 输出文件自身重测切点（≤2 帧）；② 槽位时长比对（≤2 帧）；③ 边界首末帧核对；④ 字幕切换帧手检。**手验命中数与自动检测命中数必须分开报**（如“手验 18/18、自动 9/18”），严禁掺水。
5. **5 点全程抽检**：严禁只看首帧交付。对每段生成视频按 `0.3s` / `25%` / `50%` / `75%` / `末-0.4s` 五个点抽帧拼成对照条检查（防影棚首帧、构图漂移、Morph 重影、现代货船等年代穿帮、尾段假字）；声称已修的镜头必须用同法复验全段。
6. **声称「音频已修好」必须齐备三件套**：① 在**最终成品混音**中换更强/不同 ASR 模型对修复窗口做**二次识别**（语言与文本全对）；② 切出覆盖修复句上下文的 **~10 秒核查短片段**供人耳直接听验；③ 修复版**强制启用新文件名**防客户端缓存播旧版。任一缺失视为未修好，重合成重跑。
7. **参数只写实测值**：所有时长、帧数、响度、offset 均以工具实测为准；估算值（如 BPM）必须显式标明“估算”。
8. **遇 502/503 绝不硬刷**：生成服务报错时严禁死磕浪费配额，直接留 2× 静帧 Zoompan 占位并排入下一批补生成，本批照常交付并如实点名漏镜。
9. **交付必带证据**：每次交付必须附带 **5 点对照图 + 落位验证表**，即使远端视频链接失效也能直接看图核验。

---

## 三、六步标准工业执行流程

执行全片制作前，按需阅读 [双引擎规格与 FFmpeg/OpenCV/混音参数手册](references/01-dual-workflow-and-frame-specs.md) 与 [9 条军规与 14 症状翻车急救手册](references/02-nine-rules-and-14-fixes-playbook.md)：

1. **环境自检与防断联**：确认 `yt-dlp`（带 Node 运行时）、`ffmpeg/ffprobe` 8.x、Python + Pillow、`faster-whisper`、`demucs`、OpenCV 与 Noto Sans CJK 字体就绪。遇出口代理 TLS 报错时，**绝不关闭证书校验**，应备份 `certifi` 的 `cacert.pem` 并追加出口 CA 证书。
2. **选入口定槽位表**：
   - 复刻线：运行 [download_and_analyze.py](scripts/download_and_analyze.py) 导出规格、自动切点、联系表与底部 10fps 字幕切换帧，人工补检镜内硬切后定死槽位表；
   - 原创线：先完成全词 TTS + 错音修复（遇古文日语腔先放回整句上下文重合成再按词时间戳裁切，仍误读则用同音字强改并在文档备案如「山岳潜形→山月前行」），反推槽位表并确认人物参考图与全片色调弧。
3. **分批生成（单轮 ≤6 镜）+ 2× Zoompan 兜底交付 v1**：首轮先真生成前 6 镜，其余槽位将对应母版帧放大 2 倍（2560 宽）做平滑 Zoompan 静帧运镜，**v1 即交付完整全片时长**；用户每次回复“继续”，按槽位替换下一批 ≤6 镜直至全真成片。
4. **视觉清洗、5 点抽检与字幕烧录**：每批替换前跑 [assemble_and_verify.py](scripts/assemble_and_verify.py) 的 `qc-strip` 生成 5 点对照条（修不了换硬约束重做，如“江面无船 / No text, no watermark”）；双行水印仅对局部裁片做 **OpenCV Telea inpaint**；720p 清除旧字幕模糊影先垫半透明黑条 `drawbox=y=598:h=122:color=black@0.38:t=fill`，再烧录 ASS 双行字幕。
5. **帧级拼片、混音与四项落位验证**：使用 `concat filter` + 累计取整重编码并断言总帧数不差 1 帧；复刻换声用 `demucs` 两轨 `no_vocals.wav` + `atempo`（1.0–1.8，间隙=0，总漂移 ≤0.2s），朗读拉至 **-16 LUFS**、背景乐 sidechain 压低约 **6 dB**、成品稳定在 **-14 LUFS**，替换音轨时视频流 `-c:v copy` 零重编码损伤；跑齐 4 项落位验证与音频二次识别三件套。
6. **四版本 `+faststart` 打包与发帖包交付**：同时输出 **HD（crf 19）**、**轻量版（854×480 crf 25）**、**聊天预览版（640×360 crf 27，约 10 MB）** 与 **无声版**，全部校验 `moov` 在文件头（offset ≈ 36），再拆出正文、A/B 评论串与封面发帖包。

---

## 四、5 条真实边界（向用户坦诚披露，不吹嘘全自动魔法）
1. `demucs` 分离原片伴奏时，个别乐段仍可能存留极轻原声痕迹（无分轨条件时整轨换乐）。
2. 夜景与同色调转场自动场景检测必然漏检（如《水调歌头》自动仅命中 9/18），必须靠逐帧步进手检兜底。
3. 顽固古文误读采用同音字代合成时，必须独立维护“字幕展示文本”与“TTS 发音文本”差异备案。
4. 单轮并发受生视频配额限制（≤6 段），长片需按“静帧过渡 → 逐批替换”节奏推进。
5. 非 Premium 普通 X 账号发帖受单条 280 加权字符（中文计 2）、视频 ≤140 秒 / 512 MB 约束，长内容需拆串文。

---

## 五、按需查阅的参考手册与可执行脚本

- **双引擎工程参数、音视频公式与交付规格手册**：[01-dual-workflow-and-frame-specs.md](references/01-dual-workflow-and-frame-specs.md)
- **三片实战战绩、9 条硬规矩与 14 症状翻车急救手册**：[02-nine-rules-and-14-fixes-playbook.md](references/02-nine-rules-and-14-fixes-playbook.md)
- **视频分析与切点/字幕分轨脚本**：[download_and_analyze.py](scripts/download_and_analyze.py)
- **五点抽检、Zoompan 兜底、帧级拼片与四版本打包脚本**：[assemble_and_verify.py](scripts/assemble_and_verify.py)
- **图解与来源说明**：[MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
