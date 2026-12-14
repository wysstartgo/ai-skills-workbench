---
name: pixel-3d-explainer-workflow
description: 零 3D 建模基础复刻高播放 3D 像素机械/科学原理动画（如 @engineeredwithin1 电钻 610 万播放风格）的 6 步标准化生产工作流，包含 Antigravity + 4 套开源 Skill 安装、逐帧拆解生成《风格说明.md》、270×480→1080×1920 最近邻像素渲染参数、5 段可复制实战指令及 AI 挑错 + 人类“最佳几秒”双轮审片体系。当用户想复刻 3D 像素科普短视频、用 Three.js + Playwright 自动化出片、或搭建爆款视频“先拆风格说明书、再编码迭代”工作流时触发。
---

# 3D 像素科普动画 6 步复刻工作流

> 源头出处：[大卫｜AI抄作业 (@AI_DVD6)](https://x.com/AI_DVD6/status/2132098753955778947) · 原文长文：[不会编程也能做 3D 像素动画？我用 Google Antigravity 跑了一遍（6 个步骤，指令全公开）](https://x.com/i/article/2131853090361856001) · 对标风格参考：[Instagram @engineeredwithin1](https://www.instagram.com/engineeredwithin1/)

## 核心心法：先拆《风格说明.md》，再让 AI 写 3D 代码

不要直接用一句提示词让 AI“帮我做一个 3D 科普视频”。本工作流把原本不可控的审美变成可复用资产：**先让 AI 逐帧看完同账号 2–3 条爆款视频，量化出像素栅格、Toon/Bayer 着色、色板 HEX、BPM 节拍与 HUD 坐标写成《风格说明.md》和 `style-refs/` 代表帧；再换全新科普选题按说明书用 Three.js + Playwright + Python 合成配乐 + FFmpeg 自动化渲染出片，并通过“AI 审片找穿帮 -> 人类指定最佳几秒拉齐全片标准”两轮迭代定稿。**

## 适用场景

- 制作无真人出镜、零旁白纯 HUD 信息卡驱动的 15 秒竖屏（`1080×1920 @ 60fps`）硬核科普 / 机械拆解 / 原理演示动画
- 使用 Google Antigravity + Three.js 自动搭建“浏览器逐帧渲染 + 代码合成电子配乐 + FFmpeg 压制”全链路流水线
- 想“学画风不搬内容”，把某个爆款账号的视觉语法沉淀成长期可换题复用的项目模板

## 目录结构蓝图

运行 `scripts/pixel_3d_planner.py init --project <dir> --topic "<你的选题>"` 可一键创建如下工程目录及骨架文档：

```plaintext
你的项目/
├── refs/               # 放入 2-3 条同风格对标爆款视频（MP4）
├── style-refs/         # 第 03 步：AI 抽取的 9 张代表帧（每条 3 张）
├── 风格说明.md          # 第 03 步：量化后的风格说明书 + 复刻检查清单
├── <topic-slug>/       # 第 04 步：AI 生成的 Three.js 3D 场景与音频合成脚本
├── output/             # 非覆盖式渲染输出：_v1.mp4 / _v2.mp4 / _v3.mp4
└── .agents/skills/     # 第 02 步：安装的 4 套 16 个开源 Skill
```

## 6 步标准生产流程与免费/Pro 门槛

| 步骤 | 目标与产出 | 实测模型与耗时 | 详细文档 |
|---|---|---|---|
| **01｜配环境选模型** | 新建项目、`refs/` 入库，确认可用模型 | 免费版 `Gemini 4 Hydrogen` | [6步指令手册](references/six-step-prompts.md) |
| **02｜装 4 套开源技能** | 1 条指令安装 Three.js(13) + watch + rea-video + webapp-testing 共 16 个 Skill | 免费版 · 约 5 分钟 | [6步指令手册](references/six-step-prompts.md#step-02) |
| **03｜拆风格写说明书** | 逐帧拆解 `refs/`，生成《风格说明.md》+ 9 张代表帧 + 复刻清单 | 免费版 · 约 9 分钟（额度用尽点） | [风格技术规范](references/pixel-3d-style-spec.md) |
| **04｜15 秒首版出片** | Three.js 搭场景 + Playwright 录 900 帧 + Python 合成电音 + FFmpeg 压 `v1` | `Pro / Gemini 4 Neon` · 约 15 分钟 | [6步指令手册](references/six-step-prompts.md#step-04) |
| **05｜AI 挑剔审片改版** | 按 P1 叙事穿帮 / P2 动作僵硬 / P3 风格偏差排序，非覆盖生成 `v2` | `Pro / Gemini 4 Neon` · 约 5 分钟 | [6步指令手册](references/six-step-prompts.md#step-05) |
| **06｜人类锚定最佳几秒** | 人眼找出真 3D 高光秒数（如 2–4s），抹除扁平 2D 剪影/板片，生成 `v3` | `Pro / Gemini 4 Neon` · 约 6 分钟 | [案例拆解与复盘](references/source-article-and-cases.md) |

> **关键坑点提示**：开通 Google AI Pro 后若 `Gemini 4 Neon` 仍呈灰色，需**彻底退出并重启桌面端**；第一版出片若遇报错点 `Retry` 即可接续。

## 核心技术红线（从实测提炼）

1. **严格像素栅格**：成片 `1080×1920 @ 60fps`（15 秒 = 900 帧），但底层 3D 与 HUD 严格渲染在 `270×480` 后做 **`4×4 NearestFilter` 最近邻放大**；仅火花、磁极光环、应力线等局域发光叠加轻量平滑 Bloom。
2. **表面着色与双通道描边**：2–3 阶 Toon 量化光照 + `4×4 Bayer` 有序抖动 + `1px`（成片 `4px`）深蓝紫描边（`#080616` / `#08112C`）。**必须同时结合 Depth 与 Normal 法线通道做描边**，否则机身接缝、窗框折角等内部结构线会发虚。
3. **5 段式节拍结构（120 BPM / 30 帧每拍）**：`0–3s 实速钩子` → `3–5s TOO FAST TO SEE 极慢拆解` → `60%–70% 篇幅逐段 ×2 翻倍提速（3–5 步）` → `倒数 2–4s ALL TOGETHER 白闪回实速` → `最后 1–2s 无缝循环回第 0 帧`。
4. **审片防 2D 偷懒准则**：AI 写首版常把开头、中间镜头偷懒画成“扁平剪影或 2D 板子+横线”。第 06 步必须强制将全片拉齐到“有厚度、有透视、镜头斜 45 度绕转或剖开爆炸的 3D 实物特写”。
5. **学画风，别搬内容**：可复用像素 3D 画风、深蓝紫配色、慢放→提速→循环结构；**严禁照搬原片题材、文案与具体镜头构图**，务必用全新选题、独立建模脚本与自合成配乐。

## 工具脚本与配套资源

- **自动化脚手架与检查工具**：[scripts/pixel_3d_planner.py](scripts/pixel_3d_planner.py)
  - `init`：生成完整项目目录、`STYLE_SPEC_TEMPLATE.md`（中文可直接使用）及 `style-config.json`
  - `storyboard`：按总时长（默认 15s）与 BPM（120 / 128.57）计算 5 段结构精确帧号、拍数与倍速节奏表
  - `prompts`：按步骤号 `1–5` 或 `review` 一键导出干净可复制的中文实战指令
  - `qa`：输出 AI 审片 + 人类最佳几秒检查表（含 v1/v2/v3 常见 WebGL 穿帮坑）
  - `audit`：校验本地项目目录完整性、`refs/`/`style-refs/` 状态与 `output/` 非覆盖版本序列
- **文档集合**：
  - [references/six-step-prompts.md](references/six-step-prompts.md) — 4 套开源 Skill 安装细节、5 条实测完整中文指令、通用审片模板、实测账单与原创合规边界
  - [references/pixel-3d-style-spec.md](references/pixel-3d-style-spec.md) — `270×480` Three.js 管线、Toon/Bayer/描边参数、HEX 色板、HUD 像素坐标系与音乐卡点公式
  - [references/source-article-and-cases.md](references/source-article-and-cases.md) — 原文归档、9 张爆款代表帧解读、飞机圆窗 `v1→v2→v3` 演变复盘与关联教程索引
- **图文与视频原件**：
  - 图库（14 张，含文章原图、9 代表帧、v1/v2/v3 对比及视频关键帧）：`assets/images/`
  - 原片参考与实测成片（2 条 15s MP4）：[对标电钻原片](assets/videos/01_ref_drill_engineeredwithin1_15s.mp4) · [实测飞机圆窗 v3 成片](assets/videos/02_output_airplane_window_v3_15s.mp4)
