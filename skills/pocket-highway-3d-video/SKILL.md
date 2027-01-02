---
name: pocket-highway-3d-video
description: "零 AI 视频模型，用纯代码 Three.js + Playwright 逐帧渲染 + FFmpeg 合成微缩 3D 治愈自驾竖屏视频工作流（《口袋公路》，来源：@jev_chat 杰哥的AI踩坑日记 及灵感源 @danielkempe）。完整整合程序化微缩露营小车（含车顶行李箱与双皮带细节）、数学样条曲线道路与自动种树撒花、移轴微缩景深/光影/雾效/粒子系统、单路三景每 10 秒无缝切换（枫林小径 / 初雪木屋 / 风车花田，并拓展雨后江南 / 冰岛日落）、Playwright 虚拟时钟 720 帧确定性渲染 + FFmpeg 竖屏成片管线、<700 KB 单文件可交互 HTML 打包规范与“带打工人全世界兜风”日更起号矩阵。附纯标准库 CLI，可一键生成可直接在浏览器运行的 Three.js《口袋公路》单文件 HTML 与 Playwright+FFmpeg 出片脚本。"
---

# 口袋公路：纯代码 Three.js 微缩 3D 自驾视频流水线（pocket-highway-3d-video）

![口袋公路三站微缩 3D 风景总览：枫林小径 · 初雪木屋 · 风车花田](assets/images/00_cover_three_scenes.jpg)

> **来源锚点**：[@jev_chat 杰哥的AI踩坑日记 实作主帖](https://x.com/jev_chat/status/2138942319290384859)（2027-01-01） · [治愈系起号灵感原帖](https://x.com/jev_chat/status/2138920269691629973) · [灵感源 @danielkempe 微缩开车捡橡果游戏](https://x.com/danielkempe/status/2138730277971382501)

---

## 一、核心范式：零 AI 视频模型，为什么用“3D 网页 + 逐帧渲染”吊打抽卡？

传统 AI 视频模型做日更治愈风景号有三大死穴：角色/车辆每集变形、抽卡积分成本高、无法精确复刻同一机位与参数。**《口袋公路》**改用 **Code-to-Video（代码即片场）** 四步架构彻底破局：

1. **程序化微缩 3D 资产（Three.js）**：连车顶行李箱上的两根皮带都由代码精确建模；一条 `CatmullRomCurve3` 数学样条曲线生成道路，沿曲线法向量自动种树、摆木屋/风车、撒花瓣与蘑菇，100% 永不穿模变形。
2. **微缩模型摄影质感（Miniature / Tilt-Shift）**：高位长焦跟拍摄影机（FOV 32°–38°）+ 浅景深/移轴虚化 + `DirectionalLight` 长投影 + `FogExp2` 空气感雾效 + 飘落粒子（枫叶/雪花/花瓣）+ 轮胎尾尘。
3. **单路多景参数化切换（1 Road × N Worlds）**：只修一条主路，把色彩、雾效、光照、植被与粒子抽象成 `ThemePreset` 参数包；默认 30 秒片长每 **10 秒**无缝切换一站（`00–10s 枫林小径` → `10–20s 初雪木屋` → `20–30s 风车花田`），更换参数即可批量生成新世界。
4. **确定性离线出片（Playwright + FFmpeg）**：页面暴露虚拟时钟钩子 `window.__renderAtFrame(i, total)`，由 Playwright 无头浏览器逐帧步进精确截取 **720 帧（24fps × 30s）**，再由 FFmpeg 无损合成为 `720×1280` 或 `1080×1920` 竖屏 MP4；同时整套应用可打包为 **< 700 KB 单文件交互 HTML**，浏览器打开即可切换风景、调光照强度、调跟拍距离与保存画面。

---

## 二、标准四步落地流程（Workflow）

1. **选场景参数与微缩视觉规范**：查阅 [Three.js 微缩世界架构与参数化场景手册](references/threejs-miniature-architecture.md)，确定目标世界（默认三站连播或自定义新主题如雨后江南/冰岛日落）。
2. **一键生成单文件交互 3D 网页**：运行 CLI `build-html` 生成完整可运行的《口袋公路》单文件 HTML，在浏览器中实时微调**光照强度**、**跟拍距离**与**三站连播**效果。
3. **导出确定性 720 帧竖屏视频**：运行 CLI `render-kit` 获取可直接执行的 Playwright 逐帧脚本 `render_frames.mjs` 与 FFmpeg 合成/配乐混流命令（详见 [Playwright + FFmpeg 离线出片与起号矩阵手册](references/playwright-ffmpeg-pipeline-and-growth.md)）。
4. **矩阵化日更与评论区点单**：用 CLI `series-plan` 生成 7/30 天“同一辆车，每天带打工人去全世界兜风”选题排期，引导评论区投票决定明天开去哪。

---

## 三、零依赖 CLI 工具（`scripts/pocket_highway_cli.py`，支持 `--json`）

```bash
# 1. 查看 5 套参数化微缩场景配方（枫林小径 / 初雪木屋 / 风车花田 / 雨后江南 / 冰岛日落）
python3 scripts/pocket_highway_cli.py presets

# 2. 一键生成可直接在浏览器打开的《口袋公路》单文件交互式 Three.js HTML
python3 scripts/pocket_highway_cli.py build-html --out /tmp/pocket_highway.html

# 3. 生成 Playwright 720 帧确定性渲染脚本 + FFmpeg 竖屏合成命令
python3 scripts/pocket_highway_cli.py render-kit \
  --html /tmp/pocket_highway.html --width 720 --height 1280 --fps 24 --duration 30

# 4. 生成「每天 30 秒带打工人兜风」7 天起号排期与评论区互动脚本
python3 scripts/pocket_highway_cli.py series-plan --days 7
```

---

## 四、深入手册与全量图文视频归档

- **Three.js 程序化建模、单路三景与微缩摄影规范**：[references/threejs-miniature-architecture.md](references/threejs-miniature-architecture.md)
- **Playwright 虚拟时钟逐帧、FFmpeg 合成与治愈系起号矩阵**：[references/playwright-ffmpeg-pipeline-and-growth.md](references/playwright-ffmpeg-pipeline-and-growth.md)
- **原帖图文视频与三幕关键帧画廊**：[references/visual-showcase-and-sources.md](references/visual-showcase-and-sources.md)
- **本地视觉与视频资产**：
  - 视觉样本（5 张 JPG）：`00_cover_three_scenes.jpg`（三幕横版总览）、`scene_01_maple_forest.jpg`、`scene_02_snow_village.jpg`、`scene_03_windmill_meadow.jpg`、`inspiration_acorn_game.jpg`
  - 离线可播放视频（2 条 MP4）：[miniature_3d_roadtrip_30s.mp4](assets/videos/miniature_3d_roadtrip_30s.mp4)（杰哥 30s 三景成片 3.83 MB）与 [acorn_game_inspiration_58s.mp4](assets/videos/acorn_game_inspiration_58s.mp4)（Daniel Kempe 58s 灵感原片 6.94 MB）
