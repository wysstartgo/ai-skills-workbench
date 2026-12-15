# 真实战绩标杆、Blender/C++ 上限与外链索引

## 1. 原文核心作者与实证案例索引

- **原帖与长文作者**：[slash1s (@slash1sol)](https://x.com/slash1sol/status/2132187700958572639) · [长文课程链接](https://x.com/i/article/2132170483470614528)
  - Substack：[https://substack.com/@slash1s](https://substack.com/@slash1s)
  - Telegram：[https://t.me/+Sqnn8R9rT0UyZDky](https://t.me/+Sqnn8R9rT0UyZDky)
  - Product Hunt：[https://www.producthunt.com/@slash1s](https://www.producthunt.com/@slash1s)
- **开源引擎团队与社区**：
  - GitHub 仓库：[heygen-com/hyperframes](https://github.com/heygen-com/hyperframes)（Apache 2.0 协议，100K+ Stars）
  - 在线 Studio：[hyperframes.studio](https://hyperframes.studio)
  - 相关贡献者与团队：[@HeyGen](https://x.com/HeyGen) · [@HyperFrames_](https://x.com/HyperFrames_) · [@Miguel07Code](https://x.com/Miguel07Code) · [@jake11moran](https://x.com/jake11moran)（[原推](https://x.com/jake11moran/status/2131949540957950131)）

## 2. OpenAI GPT-6.3 Astra 官方发布片真实数据

1. **主发布片**：由 [`@danielfradin`](https://x.com/danielfradin) 制作，配合 [OpenAI 官方发布帖](https://x.com/OpenAI/status/2131466959531442389)（[公告文](https://openai.com/index/introducing-gpt-6-3-astra/)），全片由 GPT-6.3 Astra 完成。
2. **开发者发布片**：由 [`@dkundel`](https://x.com/dkundel) 在单个 Codex 线程独立导演（[OpenAIDevs 发布帖](https://x.com/OpenAIDevs/status/2131537032006762719) · [工具栈揭秘回复](https://x.com/dkundel/status/2131529979389509730)）：
   - `18 分钟`产出 `14` 个视频创意点子；
   - 再过 `23 分钟`交付带音效的 `52 秒`初剪给团队审片；
   - 睡前用 `8 分钟`发了 `5` 条修改笔记并设 `6.5 小时`截止限期；
   - `5.5 小时`后模型在睡梦中并行交付 `2 版完整成片`（使用 `subagents` 并行分工）。
3. **技术上限（第 10 节）**：
   - **3D 历史考据还原**：[`@sharifshameem`](https://x.com/sharifshameem/status/2131470229683548483) 展示 6.3 Astra 检索 1966 年被大火烧毁的旧金山 Sutro Baths 历史建筑图纸与百张老照片，直接驱动 **Blender** 重建了精度极高的 60 秒 3D 历史场景；
   - **自写 C++ 渲染器**：`@dkundel` 确认其中一幕甚至由 Astra 从零编写 C++ 渲染器直接输出 **4K ProRes** 素材；
   - **听音对拍剪辑**：另开一条线程跨线程引用工程，让模型试听曲库音乐并调整剪辑点（4 帧内偏移）对准鼓点。

## 3. 成本、耗时与能力边界清单

- **Token 成本**：仅开发者片初剪一条就消耗约 **`30M` Tokens**（含检索调研约 **`40M` Tokens**），需付费 ChatGPT（Plus/Pro/Business/Edu/Enterprise）方可使用 GPT-6.3 Astra；
- **渲染样本实测**：本文封面同款 10 秒 1080p MP4（随包存于 [01_astra_moon_cover_10s.mp4](../assets/videos/01_astra_moon_cover_10s.mp4)）在 2 核无独显机器上渲染用时 `48.7 秒`（`30fps`, `CRF 16`, `9.6 MB` 本地成品 / `3.22 MB` X 压制版）。
- **核心前提**：创意品味仍在人类手中——`14` 个点子是模型给的，最后拍板选哪 `4` 个、按什么顺序串联讲故事，依然决定视频成败。

![封面 10 秒动态视频首帧示例](../assets/images/06_demo_frame_rising_moon.jpg)
