---
name: ai-video-aesthetic-styles
description: High-distinction visual style library and 3-layer prompt architect for AI image keyframes and image-to-video (I2V) creation, merging Hailey (@HaileyAILabs) Vol.01 (13 styles, 39 prompts) and Vol.02 (19 styles, 77 prompts) plus the online Frame Atlas (https://lhlgithub.github.io/frame-atlas/) into a unified 32-style, 116-prompt, 33-reference aesthetic system with HEX palettes, reproduction prompts, I2V motion locks, and explicit negative prompts. Trigger when choosing a distinct AI video art style, escaping plastic AI-slop, mapping aesthetics across form/color/material/composition/lighting (造型/色彩/材质/构图/光影), transferring style DNA to new stories, or generating anti-drift I2V prompts.
---

# AI 视频审美武器库（第一弹 + 第二弹合并完全版）：32 种画风 × 116 组提示词 × Frame Atlas

> 源头出处：[第一弹（13 种画风）](https://x.com/HaileyAILabs/status/2131305004455846239) · [第二弹（19 种画风 + 在线图鉴）](https://x.com/HaileyAILabs/status/2132289200863199469) · 在线交互图鉴：[FRAME ATLAS · 画风志](https://lhlgithub.github.io/frame-atlas/)（[GitHub 仓库](https://github.com/lhlGitHub/frame-atlas)）

| 第一弹 Vol.01 封面（13 种） | 第二弹 Vol.02 封面（19 种） |
|---|---|
| ![Vol.01 封面](assets/images/cover.jpg) | ![Vol.02 封面](assets/images/part2_cover.jpg) |

> **核心理念**：AI 视频的下一个竞争壁垒是**审美**。不要对 AI 喊“高级一点”，而要把画面拆成 **造型 · 色彩 · 材质 · 构图 · 光影** 五个可调参数；坚持 **先锁风格基因 + 6 色 HEX 色板 → 再按五维填新故事 → 对齐关键帧后再转图生视频（配防漂移锁与负面限制词）**。

---

## 一、32 种顶级画风全景索引（Vol. 01 `101–113` + Vol. 02 `201–219`）

### Vol. 01（13 种经典画风 · 39 组提示词）

| 编号 | 画风名称 | 核心关键词 / 媒介分类 | 适用题材 | 直达手册 |
|---|---|---|---|---|
| **101** | 现代艺术水粉插画风 | 纯净撞色 · 个性造型 · 非对称留白 (`绘画插画`) | 都市轻喜剧、独立绘本 | [Vol.01 组一：2D 手绘与先锋](references/01-style-catalog-2d-illustration.md#01现代艺术水粉插画风) |
| **102** | 手工织物布偶定格动画风 | 针毡纤维 · 织物反差 · 微缩实景 (`手工定格`) | 温暖童话、手工品牌短片 | [Vol.01 组二：实物手工定格](references/02-style-catalog-stopmotion-craft.md#02手工织物布偶定格动画风) |
| **103** | 手工雕塑黏土定格动画风 | 几何五官 · 哑光手捏 · 冷暖撞色 (`手工定格`) | 荒诞喜剧、脑洞短剧 | [Vol.01 组二：实物手工定格](references/02-style-catalog-stopmotion-craft.md#03手工雕塑黏土定格动画风) |
| **104** | 超现实自然主义电影摄影风 | 真实摄影 · 巨物尺度 · 35mm 自然日光 (`奇幻影像`) | 诗意奇观、公路旅行 | [Vol.01 组三：电影幻想三维](references/03-style-catalog-cinema-fantasy-3d.md#04超现实自然主义电影摄影风) |
| **105** | 有机生物发光奇幻电影风 | 透明羽翼 · 内部生物光 · 湿润生态 (`奇幻影像`) | 奇幻生态探险、神兽邂逅 | [Vol.01 组三：电影幻想三维](references/03-style-catalog-cinema-fantasy-3d.md#05有机生物发光奇幻电影风) |
| **106** | 先锋图形艺术动画风 | 极端比例 · 几何剪影 · 强烈撞色 (`二维动画`) | 暗黑童话、动画节风格 | [Vol.01 组一：2D 手绘与先锋](references/01-style-catalog-2d-illustration.md#06先锋图形艺术动画风) |
| **107** | 梦幻繁花艺术插画风 | 柔润瓷肌 · 精细笔触 · 繁花满版 (`绘画插画`) | 唯美梦境、美妆/香氛美学 | [Vol.01 组一：2D 手绘与先锋](references/01-style-catalog-2d-illustration.md#07梦幻繁花艺术插画风) |
| **108** | 暗夜荧光森林手绘幻想风 | 深蓝夜色 · 极光透光 · 剪影框景 (`奇幻影像`) | 氛围空镜、夜林世界观 | [Vol.01 组一：2D 手绘与先锋](references/01-style-catalog-2d-illustration.md#08暗夜荧光森林手绘幻想风) |
| **109** | 复古欧洲雕塑感手绘动画风 | 冷感正脸 · 菱格纹样 · 哑光蛋彩 (`二维动画`) | 4:3 复古肖像、文艺寓言 | [Vol.01 组三：电影幻想三维](references/03-style-catalog-cinema-fantasy-3d.md#09复古欧洲雕塑感手绘动画风) |
| **110** | 东方清透三维艺术动画风 | 清透三维 · 正面群像 · 月白交领 (`风格化 3D`) | 国风仙侠、志怪群像设定 | [Vol.01 组三：电影幻想三维](references/03-style-catalog-cinema-fantasy-3d.md#10东方清透三维艺术动画风) |
| **111** | 手工剪纸拼贴动画风 | 彩纸撕边 · 几何纸偶 · 分层阴影 (`手工定格`) | 诗意童话、视差剪纸动画 | [Vol.01 组二：实物手工定格](references/02-style-catalog-stopmotion-craft.md#11手工剪纸拼贴动画风) |
| **112** | 欧洲民间雕塑绘画风 | 几何圆弧 · 冷蓝湿地 × 暖橙灯笼 (`绘画插画`) | 民间寓言、冬日群像 | [Vol.01 组三：电影幻想三维](references/03-style-catalog-cinema-fantasy-3d.md#12欧洲民间雕塑绘画风) |
| **113** | 复古手绘赛璐璐动画风 | 深棕勾线 · 暖色平涂 · 舞台幽默 (`二维动画`) | 日常轻喜剧、打工人日常 | [Vol.01 组一：2D 手绘与先锋](references/01-style-catalog-2d-illustration.md#13复古手绘赛璐璐动画风) |

### Vol. 02（19 种新增画风 · 77 组提示词 + 6 色 HEX + 负面词）

| 编号 | 画风名称 | 核心媒介分类 | 适用题材 | 直达手册 |
|---|---|---|---|---|
| **201–210** | 孔版撞色动画 / 欧式手绘电影(双图变体) / 东方几何史诗 / 都市浪漫 3D / 哥特瓷偶动画 / 超现实艺术拼贴 / 金箔岩彩装饰画 / 情绪潮玩 3D / 凯尔特神话动画 / 复古几何水粉 | 二维 · 3D · 混合媒介 · 绘画插画 | 创意广告、治愈叙事、暗黑童话、原创潮玩 IP、神话史诗 | [Vol.02 上册（201–210）](references/05-vol2-styles-201-210.md) |
| **211–219** | 微缩雕塑偶电影 / 东方雅致手绘 / 波斯细密画动画 / 东方复古赛璐璐 / 东方青蓝工笔幻想 / 逆光绘本奇幻 / 高彩植物童话水粉 / 欧美复古赛璐璐 / 高精材质童话 3D(含女巫猫变体) | 手工定格 · 绘画插画 · 二维 · 3D | 微缩定格、古风诗词、异域史诗、1950s 时尚、商业奇幻大电影 | [Vol.02 下册（211–219）](references/06-vol2-styles-211-219.md) |

---

## 二、四步标准工作流 + Frame Atlas 五层提示词结构

1. **定画风（从 32 套中选择 1 套，严禁混搭）**：通过 [scripts/frame_atlas_cli.py](scripts/frame_atlas_cli.py) 按媒介或关键词（`二维动画`/`风格化 3D`/`手工定格`/`水粉`/`金箔`）筛选，锁定对应的 **通用风格基因 + 6 色 HEX 色板**。
2. **填故事（五维审美迁移）**：参照 [五维审美拆解与迁移手册](references/04-five-dimension-prompt-engineering.md)，在不改动第 1 段 Style DNA 的前提下，替换角色比例、服装廓形、动作互动与构图。
3. **带全防呆护栏生成关键帧**：Vol.02 每套风格均额外配备独立 **高保真画面复现词** 与 **负面限制词（Negative Prompt）**，必须整段保留。
4. **先过关键帧，再转图生视频（I2V）**：遵循每套画风指定的**视频动态提示词**，严格控制微动幅度并在末尾加注材质防 3D 化锁。

---

## 三、CLI 工具与多媒体资产总览

- **本地 32 画风检索与提示词组装 CLI**：[scripts/frame_atlas_cli.py](scripts/frame_atlas_cli.py)（基于完整离线数据 [references/atlas.json](references/atlas.json)）
  - `list`：按辑数（`--vol 1|2`）或 6 大媒介分类（`--category`）浏览全部 32 种画风
  - `search`：按材质、色系、关键词全文检索 32 画风
  - `show`：导出任意 ID（`--id 101..219`）的 6 色 HEX 色板、style、scenes、video 与 negative 全套提示词（支持 `--json`）
  - `compose`：指定画风 `--id`、新故事 `--story` 与画幅 `--aspect 16:9|9:16|4:3`，直接拼装可复制生图+I2V 提示词
- **图文视频全量存档**：
  - 视觉样本（共 **37 张** JPG：Vol.01/02 双封面 + Frame Atlas Tour 封面 + 全部 32 种画风代表图 + `202b` 欧式手绘双图变体 + `219b` 女巫猫高精 3D 变体）：`assets/images/`
  - 在线图鉴交互演示视频（17s 录屏）：[frame_atlas_tour_17s.mp4](assets/videos/frame_atlas_tour_17s.mp4)
  - 媒体来源与归档明细：[MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
