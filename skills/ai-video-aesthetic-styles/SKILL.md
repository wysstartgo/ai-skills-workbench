---
name: ai-video-aesthetic-styles
description: High-distinction visual style library and 3-layer prompt architect for AI image keyframes and image-to-video (I2V) creation, featuring 13 festival-grade aesthetic styles, 13 original keyframe references, and 39 tested prompts (Style DNA + Full Keyframe + I2V Motion Lock) from Hailey (@HaileyAILabs). Trigger when the user wants to pick a unique AI video art style, escape generic plastic 3D/AI-slop visuals, decompose visual aesthetics across form/color/material/composition/lighting (造型/色彩/材质/构图/光影), transfer an art style onto a new story or character, or write keyframe and I2V anti-drift prompts (水粉插画/羊毛毡布偶/黏土定格/剪纸拼贴/超现实电影/生物发光/先锋图形/梦幻繁花/暗夜荧光森林/复古欧洲雕塑/东方清透三维/欧洲民间绘画/复古赛璐璐).
---

# AI 视频审美武器库：13 种顶级画风与 39 组三段式提示词系统

![AI 视频审美图鉴封面](assets/images/cover.jpg)

> **核心理念**：AI 视频的下一个竞争壁垒是**审美**。不要只告诉 AI “高级一点”“更有电影感”，而是把画面拆成 **造型 · 色彩 · 材质 · 构图 · 光影** 五个维度逐项锁定；坚持 **先确定风格 → 再设计内容 → 先把关键帧做对 → 再做图生视频**，就能换故事、换角色也不跑偏，持续输出一眼惊艳的统一视觉语言。

---

## 一、13 种顶级画风速查路由矩阵

根据用户的故事题材、情绪基调与制作媒介，先定位所属画风家族，再按需读取对应图鉴中的**完整三段式提示词**（可复用风格基因 + 样片关键帧 + 图生视频防漂移建议）：

| 编号 | 画风名称 | 核心审美关键词 | 适用题材 / 情绪 | 画风家族与直达手册 |
|---|---|---|---|---|
| **01** | **现代艺术水粉插画风** | 纯净撞色 · 个性造型 · 非对称留白 · 干笔排线 | 都市轻喜剧、独立绘本短片、情绪随笔、生活趣味 | [组一：2D 手绘与先锋动画](references/01-style-catalog-2d-illustration.md#01现代艺术水粉插画风) |
| **02** | **手工织物布偶定格动画风** | 针毡纤维 · 织物反差 · 微缩实景 · 标志性轮廓 | 温暖童话、治愈奇想、手工质感品牌短片 | [组二：实物手工定格动画](references/02-style-catalog-stopmotion-craft.md#02手工织物布偶定格动画风) |
| **03** | **手工雕塑黏土定格动画风** | 几何五官 · 哑光手捏痕迹 · 冷暖撞色 · 荒诞表演 | 荒诞喜剧、脑洞短剧、角色戏剧反差 | [组二：实物手工定格动画](references/02-style-catalog-stopmotion-craft.md#03手工雕塑黏土定格动画风) |
| **04** | **超现实自然主义电影摄影风** | 真实摄影 · 巨物尺度反差 · 35mm 自然日光 · 轻微胶片 | 诗意奇观、公路旅行、治愈孤独、自然电影预告 | [组三：电影、幻想与三维](references/03-style-catalog-cinema-fantasy-3d.md#04超现实自然主义电影摄影风) |
| **05** | **有机生物发光奇幻电影风** | 透明羽翼 · 组织内生物光 · 湿润生态 · 冷青暖金 | 奇幻生态探险、神秘神兽邂逅、电影级微距奇观 | [组三：电影、幻想与三维](references/03-style-catalog-cinema-fantasy-3d.md#05有机生物发光奇幻电影风) |
| **06** | **先锋图形艺术动画风** | 极端比例 · 几何剪影 · 强烈撞色 · 干笔刷痕 | 暗黑童话、史诗隐喻、强戏剧冲突、独立动画节风格 | [组一：2D 手绘与先锋动画](references/01-style-catalog-2d-illustration.md#06先锋图形艺术动画风) |
| **07** | **梦幻繁花艺术插画风** | 柔润瓷肌 · 精细笔触 · 繁花满版 · 晴空浪漫 | 浪漫童话、人物肖像短片、唯美梦境、美妆/香氛美学 | [组一：2D 手绘与先锋动画](references/01-style-catalog-2d-illustration.md#07梦幻繁花艺术插画风) |
| **08** | **暗夜荧光森林手绘幻想风** | 深蓝夜色 · 极光透光 · 幻想生态 · 剪影框景 | 氛围空镜、世界观建构、空灵神秘夜林叙事 | [组一：2D 手绘与先锋动画](references/01-style-catalog-2d-illustration.md#08暗夜荧光森林手绘幻想风) |
| **09** | **复古欧洲雕塑感手绘动画风** | 冷感正脸 · 雕塑五官 · 菱格纹样 · 哑光蛋彩水粉 | 复古人物肖像、克制文艺寓言、4:3 经典画幅 | [组三：电影、幻想与三维](references/03-style-catalog-cinema-fantasy-3d.md#09复古欧洲雕塑感手绘动画风) |
| **10** | **东方清透三维艺术动画风** | 清透三维 · 正面全身群像 · 几何交领廓形 · 低饱和月白 | 国风幻想群像、仙侠/志怪角色设定、清雅东方世界观 | [组三：电影、幻想与三维](references/03-style-catalog-cinema-fantasy-3d.md#10东方清透三维艺术动画风) |
| **11** | **手工剪纸拼贴动画风** | 彩纸纤维与撕边 · 几何纸偶 · 分层接触阴影 | 诗意童话、节日/儿童叙事、手工层次视差动画 | [组二：实物手工定格动画](references/02-style-catalog-stopmotion-craft.md#11手工剪纸拼贴动画风) |
| **12** | **欧洲民间雕塑绘画风** | 几何圆弧体块 · 织物纹样 · 冷蓝湿地 × 暖橙灯笼 | 民间寓言、群像行进叙事、冬日暮色诗意长镜 | [组三：电影、幻想与三维](references/03-style-catalog-cinema-fantasy-3d.md#12欧洲民间雕塑绘画风) |
| **13** | **复古手绘赛璐璐动画风** | 深棕手绘勾线 · 有限暖色平涂 · 舞台式日常幽默 | 日常轻喜剧、打工人/萌宠互动、经典手绘动画质感 | [组一：2D 手绘与先锋动画](references/01-style-catalog-2d-illustration.md#13复古手绘赛璐璐动画风) |

---

## 二、四步标准创作工作流（从选题到关键帧与视频）

帮用户把任意故事、脚本或创意落地为高辨识度 AI 关键帧与图生视频提示词时，严格执行以下 4 步：

### 第 1 步：先锁画风，不混搭失焦
- 根据故事主题、情感温度和角色数量，从上方 13 种画风中选定 **1 种主风格**（若用户未指定，提供 2–3 个最契合的候选并说明理由），并读取对应图鉴中的**可复用风格提示词（Style DNA）**。
- **绝不删减风格基因末尾的 `禁止……` 反油腻约束**——正是这些精准负向词挡住了 AI 默认的塑料 3D、光滑矢量、日漫大眼、泛黄复古滤镜与廉价光效。

### 第 2 步：按「五维审美法」设计新故事内容
读取 [五维审美拆解与新故事迁移方法论](references/04-five-dimension-prompt-engineering.md)，在**保持 Style DNA 原封不动**的前提下，逐项替换故事层：
1. **造型（Form）**：角色年龄/比例/标志性发型/服装大廓形与饰品（确保契合该风格的比例语言，如水粉的纤细四肢+大廓形、黏土的长三角鼻与细颈、东方的修长交领）。
2. **色彩（Color）**：严格沿用该风格的有限色板与主次撞色关系（1 个主色调 + 1–2 个高纯度焦点色），避免乱塞杂色破坏画风统一。
3. **材质（Material）**：在画面内显式制造**材质反差**（如平滑瓷肌 vs 细密花瓣毛发、哑光绒毡 vs 粗糙木纹、湿润深青苔藓 vs 透明发光羽翼）。
4. **构图（Composition）**：选用与该风格绑定的标志性构图语言（对角线留白、巨物局部出框、包围式剪影、满版花卉交叠、正面平视群像、木桥横向行进引导线）。
5. **光影（Lighting）**：匹配该风格的光线物理（弱化立体阴影的平面感 vs 柔和自然侧光+真实接触阴影 vs 极光/生物光局部透射）。

### 第 3 步：组装「可直出关键帧提示词」
采用经过验证的三段式结构输出完整生图提示词：
1. **风格基因段**（直接复用所选画风的 `可复用风格提示词`，含全部 `禁止` 项）
2. **场景故事段**（标题 + 角色造型与动态 + 核心道具/动物互动 + 环境与配色 + 镜头构图与材质焦点）
3. **成片规格护栏**（默认 `单张16:9横屏原创动画关键帧，无文字、无水印、无拼图。`；复古欧洲雕塑感肖像风格 09 默认 `4:3`，竖屏需求按用户要求调整）

### 第 4 步：输出「图生视频（I2V）动态与防漂移提示词」
- **先对关键帧，再做视频**：提醒用户先抽到造型、材质、比例都满意的关键帧，再进入图生视频。
- **动态极克制、锚定核心动作**：优先安排局部微动（发丝/衣摆/花瓣轻摆、动物呼吸与眨眼、蒸汽/水流/极光缓动、定格顿帧节奏、分层视差），避免大幅剧烈运镜导致结构崩坏。
- **必带材质与画风防漂移锁**：结尾必须明确锁定画风底线（如`保持二维手绘质感`、`保持纤维稳定`、`避免变脸和3D化`、`禁止纸张材质变成3D`、`保持五官、服饰和人数一致`）。

---

## 三、按需查阅的参考资料与样片索引

- **组一图鉴（风格 01 / 06 / 07 / 08 / 13，含 5 张高清样片与 15 组完整提示词）**：[01-style-catalog-2d-illustration.md](references/01-style-catalog-2d-illustration.md)
- **组二图鉴（风格 02 / 03 / 11，含 3 张高清样片与 9 组完整提示词）**：[02-style-catalog-stopmotion-craft.md](references/02-style-catalog-stopmotion-craft.md)
- **组三图鉴（风格 04 / 05 / 09 / 10 / 12，含 5 张高清样片与 15 组完整提示词）**：[03-style-catalog-cinema-fantasy-3d.md](references/03-style-catalog-cinema-fantasy-3d.md)
- **五维审美拆解、新故事迁移模板与 I2V 防漂移手册**：[04-five-dimension-prompt-engineering.md](references/04-five-dimension-prompt-engineering.md)
- **样片来源与归档说明**：[MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
