---
name: seedance-2-5-director
description: Seedance 2.5（Higgsfield Web / Higgsfield MCP）全链路 AI 制片与省积分工作流。基于 Higgsfield 官方 51 页制作指南与实战批量出片经验，涵盖「先 480p 草稿找对再 1080p/4K 只渲染一次」成本控制体系（480p 3 积分/秒 vs 1080p 16 积分/秒 vs 4K 28 积分/秒，省 61%–89%）、六大核心能力（50 个参考 [30图/10视频/10音频] 与 Elements、原生四层声音与口型标记 `{}`/`<>`/`()`/`【】`、导演级结构化分块提示词、4–30 秒与双向 Extend、局部 Edit 保留原片、最高 4K 六画幅安全区）、六条标准制作管线（产品锁定、口播种草、数字人口播、剧本转片、实拍 VFX、一镜到底电影）、八大题材起步提示词库、28 个故障修法及生成前 14 项检查脚本。当用户写 Seedance 2.5 视频提示词、用 Higgsfield 省积分出片、控制多角色一致性、做局部 Edit/Extend 或排查废片问题时使用。
---

# Seedance 2.5 制片指南（先出草稿，只渲染一次）

> 核心心法：**「在草稿里找到对的那一条，只渲染一次。」**  
> 生成视频最烧积分的不是成片，而是反复直接出 1080p 产出的废片（10 秒 1080p 试 5 次 = 800 积分；先出 5 次 480p 草稿再渲染 1 条 1080p 成片 = 310 积分，立省 61%）。

本 Skill 完整融合了 Higgsfield 官方 51 页《Seedance 2.5: From First Draft to Final Cut》与 `@nxtxan` 1.5 万字实战拆解及宠物短剧（`Moon & Lily`）批量出片架构，并内置 [scripts/seedance_studio.py](scripts/seedance_studio.py) 提供预算核算、结构化脚手架与生成前 14 项自动体检。

---

## 一、Higgsfield 正确工作顺序（先选项、再参考、最后写短字）

在 Higgsfield 上，提示词只是众多控制项之一；**文字之外的 UI 选择器与参考图往往比正文对画质影响更大**。严格按以下 4 步动笔：

1. **上传并绑定参考**：把人物/产品/场景设定图、Start Frame、Reference、Elements（`@char_` / `@prop_` / `@loc_`）与干净音轨挂上，**图片里的文字标签不算绑定**，必须在提示词里逐行写清「提供什么、忽略什么」。
2. **先调 8 大视觉选择器**（不必全靠文字硬写）：
   - `Era`（1960s–2020s 颗粒与镜头质感，不改调度）· `Genre`（节奏、对比与镜头行为）· `Colour transfer`（Soul Hex 锁定精确 HEX 色板）· `Lighting`（手动调光源角度）· `Camera and lens`（如 24mm / 变形宽银幕 / 微距）· `Emotion`（平静→恐惧旋钮）· `Physics`（Realistic / Superhero / Hyperbolic）· `Montage pacing`（蒙太奇切镜频率）。
   - 复杂空间或运镜可直接使用 **Motion control**（定义或复刻参考视频路径/动作）与 **3D scene builder**（浏览器摆放方块、机位与灯光）。
3. **写结构化动作提示词**：把画面风格交给选择器，把文字篇幅省下来写 **镜头划分、动作时间段、静止锁定、声音分层与排除项**。
4. **先跑 480p Draft 草稿**：Draft（3 积分/秒）**原生带声音**且保留相同提示词、参考、种子、画幅与时长（7 天内可直接升档渲染 1080p 或 4K）。

---

## 二、什么时候用 Draft，什么时候用 Happy Wan / 直接出片？

| 决策场景 | 建议策略 | 算账依据 |
| --- | --- | --- |
| 需要反复试错、调动作/运镜/多角色 | **Seedance 2.5 草稿模式（480p）** | 1080p 保留率 `<81%`（4K `<89%`）时草稿永远更便宜；若开通年付附带无限草稿（Plus 60 天 / Ultra 365 天），草稿 0 积分 |
| 提示词已彻底定死、一次成片或只看 4K 极细质感 | **Happy Wan**（Arena 榜第一）或直接出成片 | 第一次就中的情况下，Draft 会多花 3 积分/秒的预览费 |
| 只需要改局部颜色/标签/背景/去除杂物/换语言 | **Seedance 2.5 Edit**（不重抽全片） | 保留原表演、运镜、时间与声音；按源片时长计费，尽早在 Extend 前修好 |
| 只需要测试复杂动作是否自然 | **先切 5 秒草稿测试**（仅 15 积分） | 花费是 10 秒的一半，有问题早发现，经常出现在第 5–8 秒附近 |

> 完整规格、Arena 11 项盲评胜率、价格节省表与 Higgsfield MCP 批量管线见 [references/01-specs-draft-economics-and-controls.md](references/01-specs-draft-economics-and-controls.md)。

---

## 三、导演级结构化提示词四段骨架（每个块防一种失败）

单个简单镜头一段话即可；只要涉及 **多镜头硬切、多人、或精确时间线**，严格按以下四层分块编写（按需选取，上次哪里失败就一定补齐那一块）：

| 层次 | 关键块名 | 核心职责与防错目的 |
| --- | --- | --- |
| **1. 基础设定** | `[GLOBAL STYLE]` `[SCENE]` `[CHARACTERS]` `[LOCATION]` `[FIRST FRAME AND BLOCKING]` | 锁定整体色调/胶片感与全局排除项；一句话定事件；写清每人长相服饰与数量；场景道具与人分开；写清开场谁在哪、朝哪看，防站位与视线交叉 |
| **2. 镜头序列** | `SHOT 1, 0s to Xs.` + `HARD CUT.` + `SHOT 2...` | **每镜只写 1 个主要动作 + 至多 1 个运镜**（不动写 `static camera`）；时间段必须连续无空隙、不重叠且总和等于片长；**镜头间单独一行写 `HARD CUT.`** |
| **3. 摄影技法** | `[OPTICS]` `[CAMERA]` `[PHYSICS]` `[LIGHTING]` `[AUDIO]` | 锁焦段（35mm/50mm/85mm/100mm macro）；给每个散落物体（背包/兜帽/水花/碎石）写单独物理重量；写有来源和方向的光；声音按四层写清边界与 `"No music"` |
| **4. 锁定校验** | `[FORMAT MODE]` `[ACTION TIMING]` `[LENS LOCK]` `[STILLNESS LOCK]` `[TEXTURE AND REALISM]` `[POSITIVE LOCKS]` | 写明 `real-time motion` 防意外慢动作；卡死关键帧秒数；锁住背景/道具不动；去塑料 CGI 光泽；重申每帧必保的人数、身份与道具 |

### 四种原生声音与文字专用标记（切勿混用括号）

- **`{ }` 台词**：非中文台词前写语言；需要口音时严格按 **语言 → 变体 → 语气 → 说话人 → `{台词}`** 顺序，如 `English, Scottish, dry, quiet, <Ines>, {You're late.}`；**每段 5 秒控制在 1–2 句短句（2–3 词/秒）**，防截断。
- **`< >` 音效与环境声**：按动作时间戳对齐，如 `<sandpaper on wood, then silence>`。
- **`( )` 音乐**：写明风格、进场镜号与混音位置，如 `(soft acoustic guitar from Shot 3, low in the mix)`；不需要时务必显式写 `No music.`。
- **`【 】` 字幕标语**：**精确屏幕文字、价格与 CTA 务必留到后期剪辑软件添加**，不要赌模型直出精确汉字/字母。

---

## 四、六条标准化制片管线快速路由

| 管线 | 核心素材准备 | 典型参数（成本） | 关键防漂移要诀 |
| --- | --- | --- | --- |
| **01 产品锁定** | 灰底 4 视图设定图（Reference）+ 开场图（Start Frame） | 15s · 16:9 · 720p（草稿 45 / 成片 105） | **严禁把开场图当产品参考**；给特效定一条绝不打破的规则（如液体永不盖住 logo）；结尾固定机位停留 |
| **02 口播种草广告** | 产品图 + 出镜人设定图 + 房间照 | 10s · 9:16 · 1080p（草稿 30 / 成片 160） | 按「参考→镜头→布局→动作→质感→AVOID」六段写；**固定自拍机位**（禁边走边拍）；写明真实开合铰链；严守 Reels/TikTok 安全区（顶 14% / 底 35% / 两侧 6%） |
| **03 数字人口播** | 清晰正面人像（手远离脸、素净背景）+ 干净人声 | 5s/句 · 1080p（草稿 15 / 成片 80） | 30s 脚本拆成 6 条 5s（钩子/痛点/产品/证明/优惠/CTA）；指定 `@audio1` 口型精确同步且为唯一人声；系列片先练 `Soul ID` |
| **04 剧本转片** | 剧本拆解 + `char_`/`prop_`/`loc_` Elements | 30s/次 · 1080p（草稿 90 / 成片 480） | 同一物体多状态建多标签（如 `@prop_case-closed` 与 `@prop_case-open`）并注明同一物体；用 LLM 约束标签拼写；单镜出错用 `Edit`，缺时长用 `Extend` |
| **05 实拍 VFX** | 实拍源片（主控）+ 灰底角色图 + 同框比例参照图 | 4–6s · 16:9 · 4K | **Arena 唯一低于五成的项（46.9%），须最严盯防**；短于 4s 先定格补长再剪回；列全禁止改动物体清单；留 1.5s 停顿作剪辑切点 |
| **06 全生成电影** | `char_` / `loc_` Elements | 12s 一镜到底 · 21:9 · 4K（草稿 36 / 成片 336） | **一镜到底最稳**，剪辑、配乐与字幕全留给后期剪辑；每条贴统一 `[FORMAT MODE]`（24fps、180° 快门、实时速度、无音乐无字幕） |

> 六大能力、六条管线完整规则及全部复制级示例见 [references/02-six-capabilities-and-six-pipelines.md](references/02-six-capabilities-and-six-pipelines.md)。

---

## 五、生成前 14 项安检 & 28 个修法闭环

每次点击 `Generate`（无论是出 480p 草稿还是升 1080p/4K 成片）前，过一遍 **14 项核心检查**（完整 14 项与 28 个症状修法见 [references/03-prompt-library-28-fixes-and-14-checks.md](references/03-prompt-library-28-fixes-and-14-checks.md)）：
1. 每个文件一行映射姓名/角色/适用范围，并写出**排除项**（如 `Ignore its background`）。
2. `Start Frame` / `Reference` / `End Frame` 职责分明；首尾帧比例严格一致；多角度同一主体写明仅出一个实例。
3. 粘贴后确认所有 `@Element` 已变为高亮激活标签（非纯文本）。
4. 每镜只有 **1 个主动作 + 1 个运镜**；时间段连续相加等于片长；镜头间写了 `HARD CUT`。
5. 焦段、带来源方向的光照与 `real-time motion` 已锁定；声音分层且含 `No music` / 唯一说话人边界。
6. 不让模型直接生成精确字幕文字；先出 480p 草稿测试，满意后再升档渲染。

### 内置命令行工具（`scripts/seedance_studio.py`）

```bash
# 1. 算积分账本：对比直接出片 vs 先出 480p 草稿的精确积分与省钱比例
python3 <skill目录>/scripts/seedance_studio.py budget --seconds 10 --quality 1080p --takes 5 --keepers 1

# 2. 生成标准制片提示词脚手架（支持 structured / single-take / ugc-ad / avatar / edit / extend-forward / extend-backward / script-meta）
python3 <skill目录>/scripts/seedance_studio.py scaffold --type structured --seconds 15 --shots 3 --ratio 16:9

# 3. 对现有提示词文件做 14 项预检审计（查时间段和/断档/HARD CUT/静机/声音边界/Element标签）
python3 <skill目录>/scripts/seedance_studio.py preflight --file ./prompt.txt --seconds 15
```

---

## 六、参考手册与全套资产索引

- **模型规格、选择器、草稿省钱表、Arena 排名与 MCP 批量流**：[references/01-specs-draft-economics-and-controls.md](references/01-specs-draft-economics-and-controls.md)
- **六大核心能力 × 六条生产管线完整手册**：[references/02-six-capabilities-and-six-pipelines.md](references/02-six-capabilities-and-six-pipelines.md)
- **8 大题材起步提示词库 + 28 个失败修法 + 14 项检查单**：[references/03-prompt-library-28-fixes-and-14-checks.md](references/03-prompt-library-28-fixes-and-14-checks.md)
- **预算计算、脚手架与预检审计脚本**：[scripts/seedance_studio.py](scripts/seedance_studio.py)
- **官方 51 页指南原版 PDF 与图文/视频故事板目录**：[assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)、[assets/seedance_2_5_official_guide_51p.pdf](assets/seedance_2_5_official_guide_51p.pdf)
