---
name: zero-cost-google-digital-human
description: GPT-6.3 Astra / Antigravity（Gemini 4）+ Google AI Pro（Flow + Colab）零成本做个人数字人完整工作流（源自 @leaf_sanren 实战拆解及 14 方案横评姊妹篇）。含中文定制原声四步线（Nano Banana 3 0积分定妆照 → Omni 1.2 Flash 720P转1080P说话 → Colab A100 IndexTTS 10秒声音克隆 → LatentSync 1.6 对25帧重画口型，约24 Flow积分+2 Colab单元/8秒）、英文快速三步线（录自拍虚拟形象+定妆照，仅8积分/8秒）、google-colab-cli 运维指令、5 种真实翻车实录（Google Vids / Veo 3.1 Lite / 开源 H3 / 自训 Wan 2.1 LoRA），并内置额度测算与定妆/Flow/Colab 指令生成 CLI。当用户说「零成本做数字人」「用 Google Pro/Flow/Colab 做口播」「IndexTTS 克隆声音」「LatentSync 对口型」「Omni 1.2 Flash 台词/字幕翻车」「算 Flow 积分够做几分钟」时触发。
---

# GPT-6.3 / Antigravity + Google Pro 零成本做数字人

> 源自 Leaf Yeah!（`@leaf_sanren`）实战指南《[超详细｜GPT-6.3 + Google Pro 零成本做数字人：中文 4 步、英文 3 步、5 种翻车](https://x.com/leaf_sanren/status/2132104281272861177)》，并串联其两篇姊妹横评：[14 种数字人对比](https://x.com/leaf_sanren/status/2104888575754228185) 与 [6 个省钱办法（Wan 3.0 / SeeCut）](https://x.com/leaf_sanren/status/2123352552305754457)。  
> 前提条件：只需拥有 Google AI Pro（`$20/月`：`1,000` Flow 积分 + `200` Colab 算力单元），调度 Agent 可用 GPT-6.3 Astra 或免费内置的 **Antigravity（Gemini 4）**，除会员外**不多花一分钱**。

![零成本数字人封面](assets/images/01_cover.jpg)

---

## 两条路线决策树（准备：1 张正面照 + 1 段 10 秒原声）

根据对**① 像不像本人、② 要不要说中文、③ 要不要用自己的声音**三个要求分流：

| 路线 | 适用场景 | 核心链路 | 单条 8s 消耗 & Pro 月产 |
|---|---|---|---|
| **路线 A · 中文定制原声（4 步）** | 三者都要（像本人 + 说中文 + 用自己原声） | `Nano Banana 3` 定妆照 (`0`分) → `Flow Omni 1.2 Flash` `720P→1080P` (`24`分) → `Colab IndexTTS` 克隆声音 → `LatentSync 1.6` 统一 `25fps` 对口型 (`~2` 单元) | `24` Flow + `~2` Colab 单元<br/>Pro 每月 ~`40` 段 ≈ `5.3` 分钟纯口播 |
| **路线 B · 英文出海主播（3 步）** | 说英文、可用原生拟声 | `Flow` 扫码自拍建虚拟形象 → 配 `Nano Banana 3` 定妆照 → `360P→720P` 直接出片 | `8` Flow 积分（`0` Colab）<br/>Pro 每月 ~`125` 段 ≈ `16.6` 分钟 |

> 实战组合技巧：一条 1 分钟口播视频，大部分镜头切换为**录屏 + 配图（配合开源剪辑 [`SeeCut`](https://github.com/YeJe-cpu/SeeCut)）**，真正需数字人露脸只需 2–3 段（16–24 秒），Pro 额度足够每月稳定高频产出。

---

## 会员额度与 `google-colab-cli` 基础准备

```bash
uv tool install google-colab-cli
colab usage       # 查看剩余算力单元（有效期约3个月可结转）
colab sessions    # 检查是否遗忘未关机器
colab stop        # 跑完立刻关机（发呆也扣单元！）
```

- **Google AI Pro (`$20/mo`)**：`1,000` Flow 积分/月（月底清零） + `200` Colab 单元 + Flow 生图/超分 (`720P/1080P`) 免费 (`0` 积分)。
- **Google AI Ultra (`$100 / $200`)**：Flow `10,000` / `25,000` 积分 + Colab `1,000` / `2,000` 单元。

---

## 中文版四步执行摘要（严守细节防变老、字幕穿帮与错位）

1. **Step 1 定妆照（`0` 积分）**：切忌拿口播截图（张嘴握麦+暗光会让 Flow 做出深皱纹）当首帧！用 **Nano Banana 3** + 结构化 JSON 约束生成 **闭嘴、4/10 微笑、手放画外、真实皮肤毛孔无美颜、9:16 竖屏** 定妆照。
2. **Step 2 Flow 出片（`24` 积分，`720P→1080P`）**：模型选 **Omni 1.2 Flash** (`9:16`, `720P`, `8s`)，**不用 `360P`（中文口型嘴僵，超分救不回）**；场景与情绪用英文写（用中文写场景会被烧成底部字幕），仅中文台词写明 `says the line exactly once` 且控制在 8 秒说完（约 `25–34` 汉字），结尾加 `no subtitles`。
3. **Step 3 IndexTTS 克隆声音**：在 Colab 用 `10` 秒干净原声克隆出**与 Flow 台词一字不差**的音频（声纹相似度实测 `0.87`）。注意 A100 硬盘仅 `236 GB`，只下必需文件并每分钟把成片拉回本地防断联丢失。
4. **Step 4 LatentSync 1.6 重画口型（`~2` 单元）**：先将 Flow `24fps` 视频统一转 **`25fps`** 再跑对口型，仅重画嘴部周围，保留表情与手势；最后用多模态 Agent（GPT-6.3 或 Antigravity）抽帧放大核对**人脸相似度、嘴角牙齿与音画偏移**，并用**未经二次压缩的原始克隆音轨**封装交付。

---

## 五种翻车路线避雷（三天实测对比结果）

| 测试方案 | 结论 | 真实翻车现象 |
|---|---|---|
| **Google Vids** | ❌ 中文不可用 | 英文 `1080P` 快且自然（Pro `25` 次/月），但中文台词直接提示不支持 |
| **Veo 3.1 Lite** | ⚠️ 吞词过滤 | 两句台词触发「音频被过滤」，改一句也会丢失后半段词 |
| **原生开源 H3** | ⚠️ 显老皮肤糊 | 声线一致但皮肤偏糊、笑起来法令纹过深 |
| **H3 + 3秒真人视频** | ⚠️ O型嘴畸变 | 眼神稳了，但嘴型偶发噘成 O 形，未突破开源模型天花板 |
| **L4 自训 Wan 2.1 LoRA** | ❌ 恐怖谷 | `1.3B` 小模型跑 `300` 步：从“巨恐怖”变成“小恐怖”，算力不够练 `14B` |

---

## 配套 CLI 与离线详尽指南

```bash
# 1. 测算账号额度与可产口播时长
python3 scripts/dh_studio.py quota --tier pro --mode cn

# 2. 检查台词在 8 秒单段内是否会抢话吞字
python3 scripts/dh_studio.py check-script --line "会员每个月送的积分，其实能直接做数字人。今天我就用谷歌全家桶，给大家跑一遍。"

# 3. 一键生成定制版 Nano Banana 3 定妆 JSON / Omni 1.2 Flash 台词 / Colab Agent 指令
python3 scripts/dh_studio.py prompt --type casting --glasses "black thin-frame glasses"
python3 scripts/dh_studio.py prompt --type flow-cn --line "你的8秒中文台词"
python3 scripts/dh_studio.py prompt --type colab-agent --line "你的8秒中文台词"
```

| 参考文件 | 内容说明 |
|---|---|
| [references/01-chinese-and-english-step-by-step.md](references/01-chinese-and-english-step-by-step.md) | 完整可复制指令：Nano Banana 3 JSON 定妆模板、Omni 1.2 Flash 中/英提示词、Colab 全自动换声对口型 Agent 指令与 Flow 扫码建虚拟形象图解 |
| [references/02-five-pitfalls-and-companion-series.md](references/02-five-pitfalls-and-companion-series.md) | 5 大翻车实测复盘、关联姊妹篇（14 方案横评：HeyGen AV5 / AV4 / Seedance / Wan 3.0 / 6 省钱法则 + SeeCut 网感剪辑）摘要 |
| [scripts/dh_studio.py](scripts/dh_studio.py) | 额度测算、台词秒数检查与模板生成 CLI |
| [assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md) | 7 张原图图解及作者/引用来源说明 |
