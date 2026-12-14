---
name: creator-storytelling-suite
description: Use when orchestrating end-to-end viral writing and short-form video creation across idea generation, outlier research, authentic storytelling, prose fundamentals, title-thumbnail packaging, and retention neuroscience. 当用户需要打通「灵感选题 → 离群爆款狩猎 → 故事化表达 → 写作基本功 → 标题封面包装 → 爆款叙事心理学」全链路内容创作，或按需调用其中任意单个子技能时触发。
---

# 爆款创作与叙事心理学技能套装（总路由）

> 本套装将 6 个核心一手页面图文融合，封装为 **1 个总路由 Skill + 6 个完全独立、可按需单独加载或单独拷贝安装的子 Skill**，覆盖从「没灵感」到「让人停滑、看完并主动转发」的完整内容生产飞轮。

## 端到端创作飞轮与子 Skill 路由

```text
[1. 灵感永动机 kimia-idea-engine] ←→ [3. 离群内容狩猎 eden-outlier-hunting]
                ↓
[2. 0.01% 故事表达 tim-denning-story-craft] + [4. 写作基本功 kimia-writing-fundamentals]
                ↓
[5. 标题封面钩子包装 kimia-viral-packaging] → [6. 5步爆款叙事心理学 tuan-viral-storytelling-psychology]
```

| 序号 | 子 Skill ID | 来源与核心定位 | 何时加载该子 Skill | 入口文件 |
|---|---|---|---|---|
| **1** | `kimia-idea-engine` | Kimia (`@kimiabuilds`) 核心灵感系统（`How to become ridiculously creative`） | 坐到桌前大脑空白、只会刷手机没灵感、想建主动 4 问思考与线上/线下灵感银行 | [SKILL.md](skills/kimia-idea-engine/SKILL.md) |
| **2** | `tim-denning-story-craft` | Tim Denning 故事化表达框架（`How to articulate your story like the top 0.01%`） | 故事平淡像流水账、总陷进自嗨英雄之旅、需要非线性时间线与情绪共鸣写作 | [SKILL.md](skills/tim-denning-story-craft/SKILL.md) |
| **3** | `eden-outlier-hunting` | Eden 离群内容狩猎平台（`eden.so` & Discover Outliers） | 靠算法乱刷找选题效率低、需要用离群倍数（Outlier Multiplier）跨 6 平台找真爆款并逆向拆解 | [SKILL.md](skills/eden-outlier-hunting/SKILL.md) |
| **4** | `kimia-writing-fundamentals` | Kimia 写作基本功指南（`How to become a ridiculously good writer`） | 文章像维基百科干瘪、满屏行业黑话吓跑读者、不懂用「旧方式→新方式→机制」写长文 | [SKILL.md](skills/kimia-writing-fundamentals/SKILL.md) |
| **5** | `kimia-viral-packaging` | Kimia 爆款包装与标题技巧（`How to make your writing impossible to ignore`） | 好文章发出去没人点、标题含糊自嗨、缩略图不会放大情绪、开头缺乏可信证据 | [SKILL.md](skills/kimia-viral-packaging/SKILL.md) |
| **6** | `tuan-viral-storytelling-psychology` | 爆款叙事心理学（Chris 中文精译 + Tuan Le 40 亿播放原版） | 拍短视频/写长文播放量卡几百、前 2 秒滑走、中段无聊、看完不转发，需要 5 步脑科学过检 | [SKILL.md](skills/tuan-viral-storytelling-psychology/SKILL.md) |

## 推荐组合调用模式

- **从零写一篇高转化长文 / Newsletter**：
  `eden-outlier-hunting`（狩猎离群验证选题）→ `kimia-idea-engine`（主动 4 问出独家视角）→ `kimia-writing-fundamentals`（旧→新→机制骨架 + 降维说人话）+ `tim-denning-story-craft`（注入反差故事、微细节与真实情绪）→ `kimia-viral-packaging`（4 过滤标题 + 情绪放大封面 + 证据钩子）。
- **做一条高完播、高转发的爆款短视频**：
  `eden-outlier-hunting`（找跨平台熟壳子）→ `tuan-viral-storytelling-psychology`（走完 `Stop → Stay → Feel → Finish → Send` 五步脑科学阶梯）→ `tim-denning-story-craft`（砍掉废话、用非线性剪辑和真实故事抓情绪）。
- **独立使用单个子 Skill**：
  `skills/` 下每个目录均具备合法 YAML Frontmatter、完整图文参考文档与独立 `assets/images/`，可直接单独复制至 `~/.agents/skills/`、`~/.claude/skills/` 或 `~/.gemini/config/skills/` 使用。
