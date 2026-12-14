---
name: ai-camera-movements-100
description: 最全 AI 运镜 100 招实测提示词库与避坑工作流（`ai-camera-movements-100`，源自 @servasyy_ai 本地视频模型 H3 全量实测 100 招 + 飞书完整版 + 5 条避坑红线）。收录三大类 10 小类（基础推拉摇移环绕升降 `#01–#40`、动感跟拍甩镜变焦 `#41–#70`、高概念主观视角/FPV 无人机/子弹时间/探针微缩 `#71–#100`）全部 100 条完整英文时间线 Prompt（81 招纯文生直出 + 19 招挂参考图锁人锁景），实测 88/100 通过，12 招偏离逐条附偏离原因与修正改法，并内置检索/渲染/红线体检 CLI。当用户要写 AI 视频运镜提示词、做推拉/环绕/希区柯克变焦/一镜到底/FPV 穿云/甩镜转场、排查黑屏遮挡或人物漂移乱码问题时触发。
---

# 最全 AI 运镜教程 · 100 招实测提示词库与避坑体系

> 完整融合 huangserva（`@servasyy_ai`）X 长文《[最全 AI 运镜教程：100 招全部实测，从入门到大片，一步步照着写](https://x.com/servasyy_ai/status/2132305782649868656)》及关联飞书公开文档（[100 个 AI 运镜提示词完整版（H3 实测）](https://wcn8cliso7ii.feishu.cn/wiki/BL57waNEFibw5HkmlAacfwH2n6g)），打包全部 **100 条可复制时间线原文 + 12 条偏离修正改法 + 6 张实测矩阵大图**。

![AI 运镜 100 招实测封面](assets/images/01_cover.jpg)

## 实测总览与核心结论

- **测试口径**：本地开源视频模型（H3）零成本跑完 **100 招**——初版直接跑通过率 50%，补齐 **5 条避坑红线**后后 90 招通过率拉升至 **92.2%**，整套 **88 / 100 完全通过**，**12 / 100 部分偏离**（全部保留原词并逐条附偏离原因与修正改法）。
- **两大调用方式（共 100 招）**：
  - `✍️ 纯文生视频直出（81 招）`：含 `<Subject 1>` / `<Subject 2>` 主体场景原文；换题材时**只替换主体与场景，下方 `[Shot 1] Camera timeline` 时间线原文保持不动**。
  - `📷 建议挂参考图（19 招）`：强依赖人物/场景一致性，占位 `[你的主角]` / `[你的主角A]` / `[你的角色B]` / `[你的场景]`，使用时上传参考图并替换描述。

---

## 五条避坑红线（通过率从 50% 拉到 92.2%）

写任何 AI 视频运镜 Prompt 前，先过这 5 条红线（也可直接运行 `scripts/cam_prompt.py audit --prompt "..."` 自动体检）：

1. **红线 1｜前景遮挡必须压在 1 秒内**：穿门、擦镜、木桌沿、暗部入画，起幅遮挡不超 1/3 画面，必须显式写清 `clears completely within 0.8 seconds, zero blackout`（防止黑屏 2 秒像断片）。
2. **红线 2｜城市与夜景千万别写文字招牌**：模型遇招牌必出乱码字，改写“无字彩色霓虹灯管、玻璃幕墙反光、光斑散景”，加上 `zero text, no signboards, no lettering anywhere`。
3. **红线 3｜大环绕优先单主体，多人必挂参考图**：纯文生双人 360° 极易换装串色/来回摆转；单主体写死 `strictly unidirectional clockwise 360-degree orbit without reversing`，多人动作交互务必挂参考图锁死外观。
4. **红线 4｜甩镜只在同一光区单向甩一次**：6 秒内跨明暗光区来回两甩必变成硬切；改为同一光区单向甩一次并写 `0.6s continuous motion blur smear, never whipping back`。
5. **红线 5｜侧面平行跟拍放宽街，写死 90° 侧影**：窄巷纵深会把侧面镜头吸成正后追拍；换宽街/公路/长廊，写死 `strict 90-degree side profile parallel tracking, never drifting behind the subject`。

---

## 三大类 10 小类全量导航（按需加载）

| 分类模块 | 覆盖招式 | 通过率 | 参考文档 |
|---|---|---|---|
| **第一大类：基础运镜** | 推拉 `#01–#10` · 摇移 `#11–#20` · 环绕 `#21–#30` · 升降 `#31–#40` | `35 / 40` | [references/01-basic-moves-01-to-40.md](references/01-basic-moves-01-to-40.md) |
| **第二大类：动感实战** | 跟拍 `#41–#50` · 甩镜转场 `#51–#60` · 光学变焦 `#61–#70` | `26 / 30` | [references/02-dynamic-moves-41-to-70.md](references/02-dynamic-moves-41-to-70.md) |
| **第三大类：高概念炫技** | 主观视角 `#71–#80` · 无人机航拍 `#81–#90` · 特种特效 `#91–#100` | `27 / 30` | [references/03-high-concept-71-to-100.md](references/03-high-concept-71-to-100.md) |
| **避坑红线与 12 招偏离修正** | 5 条避坑铁律 + 全部 12 条 `⚠️ 部分偏离` 原委与改法 | `92.2%` 优化闭环 | [references/04-five-redlines-and-12-fixes.md](references/04-five-redlines-and-12-fixes.md) |

---

## 精选高赞主力招式速查（原文推荐 20 招）

| 类别 | 高光招式 | 核心场景 |
|---|---|---|
| **基础运镜 (8 招)** | `#01` 慢推 · `#02` 急推 · `#05` 穿门推镜 · `#14` 平行横移 · `#21` 360° 全景环绕 · `#30` 过肩半弧切换 · `#33` 大摇臂升拉 · `#35` 上帝视角拉升 | 情绪推进、开场进景、角色出场、双人反打、宏大收尾 |
| **动感实战 (6 招)** | `#41` 背后紧跟尾随 · `#43` 侧面同步横跟 · `#52` 高速纵甩 · `#53` 遮挡擦镜换季 · `#61` 希区柯克变焦 · `#64` 前景移后景变焦 | 赛场入场、骑行横跟、零硬切甩转场、悬疑眩晕 |
| **高概念炫技 (6 招)** | `#71` 第一人称走路 · `#73` SnorriCam 胸挂 · `#75` 兵器绑定 · `#81` FPV 贴崖俯冲 · `#92` 速度斜坡变速 · `#93` 探针微缩穿梭 | 前 3 秒强抓眼球、动作随刃翻转、商业微距产品片 |

![实测矩阵总览](assets/images/02_img_2132303120378277888.jpg)

---

## 零依赖 Prompt 检索、替换与红线审计 CLI（`scripts/cam_prompt.py`）

无需手翻几千行长文，直接用内置脚本调用全量 100 招 JSON 数据库（[references/camera_moves_100.json](references/camera_moves_100.json)）：

```bash
# 1. 按分类/模式/关键词检索运镜
python3 scripts/cam_prompt.py list --sub orbit --status pass
python3 scripts/cam_prompt.py list --search "环绕"

# 2. 查看某招完整原文 + 实测表现（含偏离原因与修正改法）
python3 scripts/cam_prompt.py show --id 21
python3 scripts/cam_prompt.py show --id 15

# 3. 自动把 [你的主角] / [你的场景] 占位替换成自己的题材
python3 scripts/cam_prompt.py render --id 61 --subject "穿风衣的女侦探" --scene "雾气弥漫的老式档案长廊"

# 4. 提交模型前对任意自写提示词做 5 条红线体检
python3 scripts/cam_prompt.py audit --prompt "A neon street signboard at night with 360 orbit around two fighters and dark occlusion"
```
