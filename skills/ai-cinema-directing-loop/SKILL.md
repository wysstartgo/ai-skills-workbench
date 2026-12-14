---
name: ai-cinema-directing-loop
description: Complete 4-step AI film directing closed-loop suite ("给 AI 讲戏四部曲" by Miller @TuyetloanP81840, unifying N°08 东方风格师, N°09 大师配色师, N°10 表演指导, and N°11 分镜导演). Takes a solo creator from a short script to a cohesive, cinematic AI short film across 4 ordered stages—Style Anchor (15 Eastern cinema styles, 4-layer ablation), Color & Lighting Script (15 master cinematographers, 5 color knobs, camera-model audit), Realistic Acting Direction (4-step inner/outer acting, 5 emotion shapes, 10 tested cards, micro-expression dictionary), and Storyboard Directing (beat breakdown, locking cards, 7 camera moves, 4 shot-transition hooks, batch generation sheet & shot review). Trigger for AI short films, AI dramas, cinematic video prompts, fixing plastic AI look/color drift/wooden acting/face-swapping across shots (AI拍电影/电影感全闭环/东方风格师/大师配色师/表演指导/分镜导演/给AI讲戏).
---

# 用 AI 拍出电影感全流程：风格 × 光色 × 表演 × 分镜四步闭环

![AI 电影感全闭环封面](assets/images/cover.jpg)

> **总导演第一性原理**：AI 不缺算力，缺的是一个能把戏讲清楚的导演。不要再给 AI 贴无效标签（“王家卫风格”“ARRI 65”“崩溃大哭”“镜头缓缓推近”），而是把真实片场**美术、摄影灯光、演员、分镜**四个工种的讲戏语言按顺序串成一条上下游接力的生产线：**风格篇定世界 → 光色篇定情绪 → 表演篇教演员 → 分镜篇装成戏**。

![四道工序与翻车排查地图](assets/images/01_four_step_pipeline_map.jpg)

---

## 一、四步接力总骨架（上下游物料交付，顺序不可颠倒）

无论使用即梦、可灵、H3、Seedance、Runway 还是 GPT Image，都严格按以下 4 道工序推进，每道工序交付标准物料喂给下一道：

| 工序与搭档模块 | 核心职责与第一性原理 | 向下游交付的标准物料 | 完整执行手册与子库入口 |
|---|---|---|---|
| **第 1 步 · 风格篇**<br>`N°08 东方风格师` | **风格与内容分开写**；删掉空洞导演名，按「光影、色彩、质感、构图（视频换运镜）」4 层固定决定建构电影世界 | 一段整部片原样复用的 **「风格锚」** | [01 东方风格师执行指南](references/01-style/GUIDE.md)<br>（内含 15 张东方风格卡、5 个导演决定、混搭词库与删层诊断表） |
| **第 2 步 · 光色篇**<br>`N°09 大师配色师` | **型号不是配方，描述才是**；删掉无效摄影机/胶片型号，选定 5 种配色思路之一并拧准「主色、饱和度、反差、黑位、高光」5 个旋钮 | **「情绪色卡」**、分段色彩剧本与防漂色 **「保色锚」** | [02 大师配色师执行指南](references/02-color/GUIDE.md)<br>（内含 15 位大师配色卡、5 种思路、调色行话词典与 52 图体检表） |
| **第 3 步 · 表演篇**<br>`N°10 表演指导` | **心里写重、脸上写少**；删掉情绪形容词，按「触发 → 想要 → 藏着 → 漏出来 → 最后收回」和 5 种演法（冻/盖/压/漏/泄）写按秒微动作 | 可直接塞进视频提示词的 **「按秒表演动作句」** | [03 表演指导执行指南](references/03-acting/GUIDE.md)<br>（内含 5 种演法、10 张实测表演卡、微表情词典、台词规范与修片表） |
| **第 4 步 · 分镜篇**<br>`N°11 分镜导演` | **先拆戏再拆镜、先锁住再开拍**；拆情绪节拍、立三张锁定卡（文字锁衣服 + 垫图锁脸）、用 4 招接镜（动作/声音/视线/颜色）并按表审片返工 | **分镜表、三张锁定卡、批量生成清单与审片指令** | [04 分镜导演执行指南](references/04-storyboard/GUIDE.md)<br>（内含 7 步总流程、讲戏版提示词、审片返工与完整 12 镜《雨夜》案例） |

---

## 二、快速路由：按用户意图或出片翻车症状精准进入

收到用户请求后，先判断属于**全流程新片开拍**、**单工序作业**还是**翻车诊断修片**，只按需加载对应模块，不要一次性灌入全部 19 份底层参考文档：

### 1. 按创作阶段路由
- **拿着 100–300 字故事/剧本要拍完整短片**：按 `第 1 步（选风格锚）→ 第 2 步（定色卡/保色锚）→ 第 3 步（写关键人物镜按秒表演）→ 第 4 步（拆节拍、立锁定卡、出分镜表与批量生成清单）` 逐步推进，每步确认交付物再进下一步。
- **只想选画风 / 改写单图单镜风格**：直接加载 [01 东方风格师](references/01-style/GUIDE.md) 与 [15 张东方风格卡](references/01-style/风格卡.md)。
- **只想调色 / 翻译调色行话 / 清理无效机器型号**：直接加载 [02 大师配色师](references/02-color/GUIDE.md) 与 [15 位大师配色卡](references/02-color/配色卡.md)。
- **只想写角色微表情 / 潜台词表演 / 模型演技校准**：直接加载 [03 表演指导](references/03-acting/GUIDE.md) 与 [演法和表演卡](references/03-acting/演法和表演卡.md)。
- **已有剧本要拆分镜 / 写讲戏视频提示词 / 审片返工**：直接加载 [04 分镜导演](references/04-storyboard/GUIDE.md) 与 [案例《雨夜》](references/04-storyboard/案例_雨夜.md)。

### 2. 出片翻车反查地图（单症状定向止血）

| 出片翻车症状 | 根因定位 | 立刻调用的诊断模块 | 核心改法（一次只改 1–2 处） |
|---|---|---|---|
| **画面一股塑料 AI 味 / 像精修网图** | 风格 4 层缺失（最常见缺光影或质感颗粒） | [风格删层诊断表](references/01-style/诊断表.md) | 删掉空洞导演名，按 `光影 → 质感 → 色彩 → 构图` 顺序逐层补齐 |
| **镜头间发灰、进视频色温乱跳、堆了一堆 ARRI/柯达型号无效** | 缺 5 个色彩旋钮与保色锚，堆砌无效设备字符 | [设备参数体检表](references/02-color/设备参数体检表.md) + [调色行话词典](references/02-color/调色行话词典.md) | 删掉全部相机/胶片型号，补齐主色/饱和度/反差/黑位/高光与保色句 |
| **演员木头脸，或哭笑五官拉满像抽搐小品** | 写了抽象情绪词、信号过载或缺少末尾“收回” | [看片和修片](references/03-acting/看片和修片.md) + [微表情词典](references/03-acting/微表情词典.md) | 删掉情绪词与翻车词，保留 1–2 个部位漏气口，按秒写“先反应 → 漏一下 → 收回去” |
| **单镜还行，剪一起换脸、串色、运镜不动、镜头断层** | 运镜只喊术语、没立锁定卡、相邻镜没写死衔接 | [分镜体检](references/04-storyboard/体检.md) + [锁住](references/04-storyboard/锁住.md) + [衔接检查](references/04-storyboard/衔接检查.md) | 文字锁死衣服 + 垫同一张清晰人物卡锁脸；运镜绑定人物心里变化；逐对补全动作/声音/视线/颜色接法 |

---

## 三、全流程总控铁律（贯穿四步）

1. **绝不堆砌四类无效废词**：禁用单独的导演名/片名/明星名当配方、禁用摄影机与胶片型号（如 `ARRI ALEXA 65`、`Kodak 500T`）、禁用情绪结果词（“崩溃大哭”“咬牙切齿”）、禁用孤立运镜术语（“镜头缓缓推近”）。
2. **锁定资产一字不改**：第 1–2 步产出的「风格锚 + 保色锚」，与第 4 步的「人物卡、场景卡、声音卡」，定稿后在整场戏所有提示词里原样复用，绝不随意改写；**文字锁衣服，垫图锁脸**。
3. **先审首帧再跑视频，审片只给 4 种指令**：执行顺序严格为 `资产 → 首帧 → 审图 → 视频 → 审片 → 返工`；首帧不通过绝不跑视频。审片结论只用 **定稿 / 重跑 / 改提示词重跑 / 改首帧重跑** 四选一，单镜最多跑 4 次（第 3 次不行改首帧/提示词，第 4 次不行换拍法），剪辑可绕开的小瑕疵不盲目重跑。
4. **中文模型用中文、英文模型用英文**：面向即梦、可灵、H3、Seedance、GPT Image 默认输出自然流畅的中文讲戏提示词；面向 Midjourney/Runway 等英文模型同步提供英文版。

---

## 四、全量配套资料与速查模板索引

- **总篇精解、10 张对照图与《港式茶餐厅》四步提示词生长演示**：[00-master-loop-and-teahouse-demo.md](references/00-master-loop-and-teahouse-demo.md)
- **子库 01 · 东方风格师（N°08）**：[GUIDE.md](references/01-style/GUIDE.md) · [五个导演决定](references/01-style/五个导演决定.md) · [15 张风格卡](references/01-style/风格卡.md) · [词库与混搭](references/01-style/词库与混搭.md) · [诊断表](references/01-style/诊断表.md)
- **子库 02 · 大师配色师（N°09）**：[GUIDE.md](references/02-color/GUIDE.md) · [五种配色思路](references/02-color/五种配色思路.md) · [15 位大师配色卡](references/02-color/配色卡.md) · [调色行话词典](references/02-color/调色行话词典.md) · [设备参数体检表](references/02-color/设备参数体检表.md)
- **子库 03 · 表演指导（N°10）**：[GUIDE.md](references/03-acting/GUIDE.md) · [演法和 10 张表演卡](references/03-acting/演法和表演卡.md) · [微表情词典](references/03-acting/微表情词典.md) · [台词规范](references/03-acting/台词.md) · [看片和修片](references/03-acting/看片和修片.md)
- **子库 04 · 分镜导演（N°11）**：[GUIDE.md](references/04-storyboard/GUIDE.md) · [拆戏和分镜表](references/04-storyboard/拆戏和分镜表.md) · [讲戏版提示词](references/04-storyboard/讲戏版提示词.md) · [锁住](references/04-storyboard/锁住.md) · [衔接检查](references/04-storyboard/衔接检查.md) · [生成清单和审片](references/04-storyboard/生成清单和审片.md) · [体检](references/04-storyboard/体检.md) · [案例《雨夜》](references/04-storyboard/案例_雨夜.md)
- **随包官方 Excel 速查表与分镜模板（`assets/templates/`）**：
  - [01_东方风格速查表.xlsx](assets/templates/01_东方风格速查表.xlsx) · [02_大师配色速查表.xlsx](assets/templates/02_大师配色速查表.xlsx) · [03_表演速查表.xlsx](assets/templates/03_表演速查表.xlsx) · [04_分镜表模板.xlsx](assets/templates/04_分镜表模板.xlsx)
- **来源与媒体说明**：[MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
