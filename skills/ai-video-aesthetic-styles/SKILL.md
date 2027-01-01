---
name: ai-video-aesthetic-styles
description: High-distinction visual style library and 3-layer prompt architect for AI image keyframes and image-to-video (I2V) creation, merging Hailey (@HaileyAILabs) Vol.01 (13 styles, 39 prompts), Vol.02 (19 styles, 77 prompts), and Vol.03 (10 hit Chinese Donghua styles, 40 prompts) plus the live Frame Atlas (https://lhlgithub.github.io/frame-atlas/) into a unified 42-style, 156-prompt, 48-image aesthetic system with 6-color HEX palettes, high-fidelity reproduction prompts, I2V motion locks, explicit negative prompts, and cross-genre remix workflows. Trigger when choosing a distinct AI video or Donghua art style, escaping plastic AI-slop, mapping aesthetics across form/color/material/composition/lighting (造型/色彩/材质/构图/光影), transferring style DNA to new stories, or generating anti-drift I2V prompts.
---

# AI 视频审美武器库（第一弹 + 第二弹 + 第三弹国漫十景完全版）：42 种画风 × 156 组提示词 × Frame Atlas

> 源头出处：[第一弹（13 种画风）](https://x.com/HaileyAILabs/status/2131305004455846239) · [第二弹（19 种画风 + 在线图鉴）](https://x.com/HaileyAILabs/status/2132289200863199469) · [第三弹（10 部爆款国漫画风拆解）](https://x.com/HaileyAILabs/status/2138853597349892097) · 在线交互图鉴：[FRAME ATLAS · 画风志](https://lhlgithub.github.io/frame-atlas/)（[第三辑直达](https://lhlgithub.github.io/frame-atlas/#vol-03) · [GitHub 仓库](https://github.com/lhlGitHub/frame-atlas)）

| 第一弹 Vol.01（13 种经典） | 第二弹 Vol.02（19 种拓展） | 第三弹 Vol.03（10 部爆款国漫） |
|---|---|---|
| ![Vol.01 封面](assets/images/cover.jpg) | ![Vol.02 封面](assets/images/part2_cover.jpg) | ![Vol.03 国漫十景封面](assets/images/part3_cover.jpg) |

> **核心理念**：AI 视频的下一个竞争壁垒是**审美**。从《伍六七》几根极简线条到《灵笼》发丝液膜级精雕，从《鹅鹅鹅》纯黑白炭笔到《雾山五行》浓墨重彩——爆款 IP 从不靠“越复杂越写实”，而靠**一套一眼认出的鲜明视觉语言**。不要对 AI 喊“高级一点”，而要把画面拆成 **造型 · 色彩 · 材质 · 构图 · 光影** 五个可调参数；坚持 **先锁风格基因 + 6 色 HEX 色板 → 再按五维填新故事（甚至跨题材混搭）→ 对齐关键帧后再转图生视频（配防漂移锁与负面限制词）**。

---

## 一、42 种顶级画风全景索引（Vol.01 `101–113` + Vol.02 `201–219` + Vol.03 `301–310`）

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

### Vol. 02（19 种拓展画风 · 77 组提示词 + 6 色 HEX + 负面词）

| 编号 | 画风名称 | 核心媒介分类 | 适用题材 | 直达手册 |
|---|---|---|---|---|
| **201–210** | 孔版撞色动画 / 欧式手绘电影(双图变体) / 东方几何史诗 / 都市浪漫 3D / 哥特瓷偶动画 / 超现实艺术拼贴 / 金箔岩彩装饰画 / 情绪潮玩 3D / 凯尔特神话动画 / 复古几何水粉 | 二维 · 3D · 混合媒介 · 绘画插画 | 创意广告、治愈叙事、暗黑童话、原创潮玩 IP、神话史诗 | [Vol.02 上册（201–210）](references/05-vol2-styles-201-210.md) |
| **211–219** | 微缩雕塑偶电影 / 东方雅致手绘 / 波斯细密画动画 / 东方复古赛璐璐 / 东方青蓝工笔幻想 / 逆光绘本奇幻 / 高彩植物童话水粉 / 欧美复古赛璐璐 / 高精材质童话 3D(含女巫猫变体) | 手工定格 · 绘画插画 · 二维 · 3D | 微缩定格、古风诗词、异域史诗、1950s 时尚、商业奇幻大电影 | [Vol.02 下册（211–219）](references/06-vol2-styles-211-219.md) |

### Vol. 03（10 部爆款国漫 · 国漫十景 `301–310` · 40 组提示词 + 6 色 HEX + 负面词）

| 编号 | 对标国漫 | 画风名称 | 媒介分类 / 核心特征 | 适用题材 | 直达手册 |
|---|---|---|---|---|---|
| **301** | 《雾山五行》 | 金焰重彩 | `二维动画` · 金脊分面 / 火浪飞白 / 纸本远山 | 东方神话、玄幻打斗、游戏角色短片 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#301雾山五行金焰重彩) |
| **302** | 《剑来》 | 古巷金晖三维 | `风格化 3D` · 横臂构图 / 冷暖衣料 / 夕照轮廓 | 古风冒险、少年成长、武侠群像 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#302剑来古巷金晖三维) |
| **303** | 《中国奇谭·鹅鹅鹅》 | 炭笔志怪 | `绘画插画` · 笼中取景 / 朱红狐面 / 羽纹排线 | 中式志怪、寓言故事、实验动画 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#303中国奇谭鹅鹅鹅炭笔志怪) |
| **304** | 《镖人》 | 赭墨硬派武侠 | `二维动画` · 斗笠藏光 / 赭墨排线 / 逆风剪影 | 西域冒险、硬派武侠、历史故事 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#304镖人赭墨硬派武侠) |
| **305** | 《一人之下》 | 月林异人夜战 | `二维动画` · 铲刃反光 / 越肩仰拍 / 冷面喜剧 | 都市异能、追逐戏、动作喜剧 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#305一人之下月林异人夜战) |
| **306** | 《伍六七》 | 月下海岛轻喜剧 | `二维动画` · 抱臂偷瞄 / 月下点红 / 平涂与水粉 | 恋爱喜剧、海岛日常、轻松幽默 IP 短剧 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#306伍六七月下海岛轻喜剧) |
| **307** | 《罗小黑战记》 | 碧海清透手绘 | `二维动画` · 贴水跟拍 / 浪弧取景 / 云团塑形 | 儿童冒险、夏日旅行、治愈动画 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#307罗小黑战记碧海清透手绘) |
| **308** | 《大理寺日志》 | 唐风暮色刀影 | `二维动画` · 低角度近景 / 双线引导 / 金边飞檐 | 古风探案、拟人化动物角色、城市题材 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#308大理寺日志唐风暮色刀影) |
| **309** | 《时光代理人》 | 照相馆都市逆光 | `二维动画` · 手指取景 / 玻璃倒影 / 叶影逆光 | 都市青春、友情故事、音乐短片 | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#309时光代理人照相馆都市逆光) |
| **310** | 《灵笼》 | 废墟冷光科幻 | `风格化 3D` · 双层肖像 / 银发逆光 / 液膜分枝 | 末世科幻、怪物题材、游戏 CG | [Vol.03 国漫十景（301–310）](references/07-vol3-donghua-styles-301-310.md#310灵笼废墟冷光科幻) |

---

## 二、四步标准工作流 + 跨题材混搭心法

1. **定画风（从 42 套中选择 1 套，严禁混搭）**：通过 [scripts/frame_atlas_cli.py](scripts/frame_atlas_cli.py) 按辑数（`--vol 1|2|3`）、6 大媒介分类或国漫作品名筛选，锁定对应的 **通用风格基因 + 6 色 HEX 色板**。
2. **填故事（五维审美迁移与跨题材混搭）**：参照 [五维审美拆解与迁移手册](references/04-five-dimension-prompt-engineering.md)，在不改动 Style DNA 的前提下替换角色、动作、场景与构图；**特别鼓励跨题材撞击**（如：用 `301`《雾山五行》重彩水墨画赛博朋克、用 `303`《鹅鹅鹅》炭笔志怪讲现代寓言、用 `307`《罗小黑战记》清透手绘做太空旅行）。
3. **带全防呆护栏生成关键帧**：Vol.02 与 Vol.03 共 29 套画风均配备独立 **高保真绘画提示词** 与 **负面限制词（Negative Prompt）**，复现或迁移时务必整段保留负面词以锁死结构与材质。
4. **先过关键帧，再转图生视频（I2V）**：遵循每套画风指定的**视频动态提示词**（Vol.03 每套均精细拆到逐秒镜头节奏，如 `第 1 秒锁双眼 → 第 2-3 秒推进 → 最后半秒静止定格`），并始终保留纸纹/排线/金属高光防漂移锁。

---

## 三、CLI 工具与多媒体资产总览

- **本地 42 画风检索、统计与提示词组装 CLI**：[scripts/frame_atlas_cli.py](scripts/frame_atlas_cli.py)（基于全量离线数据 [references/atlas.json](references/atlas.json)）
  ```bash
  # 1. 查看 3 辑 42 画风 / 156 提示词总览统计
  python3 scripts/frame_atlas_cli.py stats

  # 2. 按辑数（--vol 1|2|3）或 6 大媒介分类筛选
  python3 scripts/frame_atlas_cli.py list --vol 3
  python3 scripts/frame_atlas_cli.py list --category "风格化 3D"

  # 3. 关键词/国漫名/材质检索（如：雾山五行、炭笔、赛璐璐、金箔、武侠）
  python3 scripts/frame_atlas_cli.py search --query "雾山五行"

  # 4. 导出任意编号（101–113 / 201–219 / 301–310）完整 6 色 HEX 与 4 组提示词
  python3 scripts/frame_atlas_cli.py show --id 301

  # 5. 一键套用任意画风 DNA 创作跨题材新故事（支持 --json）
  python3 scripts/frame_atlas_cli.py compose --id 301 --title "雨夜赛博义体剑客" \
    --story "霓虹雨夜高架桥上，戴焦墨机械面具的义体剑客横刀迎战无人机群，右半画面留白浮现墨色摩天楼群"
  ```
- **图文视频全量存档**：
  - 视觉样本（共 **48 张** JPG：Vol.01/02/03 三封面 + Frame Atlas 演示封面 + 全部 42 种画风高清代表图 + `202b` 欧式手绘双图变体 + `219b` 女巫猫高精 3D 变体）：`assets/images/`
  - 在线图鉴交互演示视频（17s 录屏）：[frame_atlas_tour_17s.mp4](assets/videos/frame_atlas_tour_17s.mp4)
  - 媒体来源与归档明细：[MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
