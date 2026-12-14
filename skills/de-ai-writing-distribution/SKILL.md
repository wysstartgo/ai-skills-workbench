---
name: de-ai-writing-distribution
description: 去 AI 味写作与一稿六端原生裂变系统（De-AI Writing & 6-Platform Distribution Factory，@Stanleysobest《AI Agent 内容工业化》第 2 篇）。包含「AI 塑料味处决黑名单（BANNED_WORDS.md 6大重灾区）」「≤120 行法医级个人声纹库（VOICE.md）」「5 分钟人类原始弹药 + 蓝图追问」「主笔 × 毒舌主编上下文隔离双进程改稿」以及「1 鱼 6 吃原生裂变协议（X ≤256 加权字符主推、X 串推、小红书卡片、抖音 60 秒带换气停顿口播、评论区钓鱼首评、公众号长阅读）」，并内置零依赖脚手架与 AI 味体检扫描 CLI。当用户说「去 AI 味」「别写得像机器人」「提取写作声纹」「VOICE.md」「毒舌主编改稿」「一稿多发 / 一稿六端裂变」「改写为 X/小红书/抖音/公众号」「搭个人内容中台」时触发。
---

# 去 AI 味写作与一稿六端裂变系统（De-AI Writing Factory）

> 源自 Stanley（`@Stanleysobest`）开源/实战方法论系列第 2 篇《[别再让 AI 替你写塑料废话了：用 AI Agent 搭一套「去 AI 味写作与一稿六端裂变系统」](https://x.com/Stanleysobest/status/2131980658792915049)》。  
> 上游姊妹篇：[第 1 篇《跨六大平台爆款数据蒸馏系统》](https://x.com/Stanleysobest/status/2131794999499223421)（对应仓库内 `viral-topic-distill`）。

![撕掉 AI 塑料味主视觉](assets/images/01_cover_tear_ai_slop.jpg)

## 核心铁律：AI 塑料味是怎么被“喂”出来的？

在贴指令前先堵死 3 个底层死穴——模型写得像机器人通常不是模型笨，而是**生产流水线本身就是错的**：

| 死穴 | 失败机制 | 工程解法 |
|---|---|---|
| **1. 同窗大杂烩** | 找资料、构思、起草、审稿塞进同一对话，模型触发概率均值回归，滑向安全却平庸的「均值废话（Average Slop）」 | 拆分为 **蓝图确认 → 主笔起草 → 全新干净上下文毒舌主编手术** 三段隔离进程 |
| **2. 零声纹约束** | 只喊“接地气、干货、不要 AI 味”，未建个人语言指纹，模型只能回退到低配公众号腔 + 英文翻译腔 | 从 5–8 篇标杆文章法医级提取 **≤ 120 行 `VOICE.md`**，并挂载硬红线 `BANNED_WORDS.md` |
| **3. 生搬硬套多发** | 同一篇母稿复制粘贴发全网，违背 X（信息密度）、小红书（视觉清单）、抖音（每 8 秒换气与冲突）原生语法 | 定稿后再运行 **「1 鱼 6 吃」原生语法裂变协议** |

---

## 工作区中台结构（衔接上游爆款选题雷达）

运行 `python3 scripts/studio_kit.py init --dir ./content-studio` 一键初始化本地内容中台：

```text
content-studio/
├── VOICE.md                      # 你的永久声纹基因（≤ 120 行，随爆款微调迭代）
├── BANNED_WORDS.md               # 6 大类 AI 塑料味处决黑名单（逢见必杀）
├── samples/                      # 放 5–8 篇本人满意或对标的非 AI 时代标杆文章
├── 01_topics/                    # 上游 topic-distill 产出的高胜率选题与痛点证据链
├── 02_raw_notes/                 # 人类 5 分钟语音倒出的真实观点、案例与狠话
├── 03_drafts/                    # v1_raw.md（主笔）→ v2_final.md（毒舌主编）
└── 04_distribution/              # 一键裂变的 X / 小红书 / 抖音 / 公众号 / 首评成品
```

---

## 四步工业化流水线（严格按序执行）

### Step 1：法医级提取个人声纹（`VOICE.md`）

![写作声纹 VOICE.md](assets/images/03_voice_fingerprint.jpg)

向 `samples/` 放入 5–8 篇代表作后，提取不总结剧情、只解剖语言指纹的 `VOICE.md`（**≤ 120 行**）：
1. **句式与呼吸感**：平均句长、长短句交替节奏、段落换行频率；
2. **开篇与转折习惯**：前 3 句抓人模板与段间衔接方式；
3. **词汇偏好与比喻**：具象动词、口语词与跨界类比习惯；
4. **态度与情绪温度**：冷峻克制 / 犀利反讽 / 一线实操老炮；
5. **10 条语言红线**：结合 `BANNED_WORDS.md` 明文禁令。

### Step 2：人类 5 分钟「原始弹药投喂」与蓝图追问

![AI 黑话处决](assets/images/04_delete_banned_words.jpg)

**严禁拿到选题直接让 AI 写全文！** 必须先由人类用语音或随手记录向 `02_raw_notes/raw_notes.md` 倒进 3 样东西：
1. **核心偏见 / 反常识立场**：市面上大家都在瞎扯什么？
2. **1–2 个真实经历或实测数字**：机器编不出来的血肉与踩坑现场；
3. **想留给读者的一句狠话**。

随后要求 Agent **只出蓝图与标题（≤ 100 个 X 加权字符）**，标出 `raw_notes.md` 嵌入位置，并**主动向用户追问 2 个缺失细节**；人工拍板后再进入 Step 3。

### Step 3：双进程对抗编辑（主笔 × 毒舌主编）

![主笔与毒舌主编](assets/images/02_writer_vs_toxic_editor.jpg)

利用独立会话或隔离 Subagent，彻底分离写作上下文与审稿上下文：
- **进程 A（主笔 Agent）**：读取大纲、`VOICE.md`、`BANNED_WORDS.md` 与 `raw_notes.md`，一气呵成产出 `03_drafts/v1_raw.md`。
- **进程 B（独立干净上下文 · 毒舌主编 Agent）**：不看进程 A 过程，以陌生人冷酷视角执行三轮手术输出 `03_drafts/v2_final.md`：
  1. **【杀废话】**：处决黑名单词汇与骑墙过渡段，**至少砍掉 15%–20% 水字数**；
  2. **【破排比】**：打碎工整三段式/四字排比，改写为长句配极短句；
  3. **【逼具象】**：把空洞形容词全部替换为具体数字、动作或画面；
  4. **附《手术日志》**：列出切掉的最重 AI 味病灶。

> **本地量化体检 Gate**：在进程 B 前后可运行 `python3 scripts/studio_kit.py scan-slop --file 03_drafts/v1_raw.md` 快速扫描黑名单命中、对称排比与空洞形容词密度。

### Step 4：「母稿 → 六大平台」原生语法裂变（1 鱼 6 吃）

![一稿六端裂变](assets/images/05_six_platform_distribution.jpg)

母稿 `03_drafts/v2_final.md` 定稿后，按各平台算法与阅读姿势一次性生成 6 份成品写入 `04_distribution/`（详尽字数、节奏与结构校验见 [六端提示词与参数规范](references/02-prompts-and-six-platform-specs.md)）：

| 编号 | 分发产物 | 原生算法硬指标 |
|---|---|---|
| 1 | **X 引流主推短推** | **≤ 256 个 X 加权字符**（中文/全角=2，英文数字=1），首句强反差钩子 + 3 个短 bullet + 长文导流 |
| 2 | **X 串推版（Thread）** | 5–7 条高密度短推，每条结尾带悬念断句，适合独立发布二次吃流量 |
| 3 | **小红书图文脚本** | 1 个封面大字（≤ 15 字，含明确收益/痛点）+ 6–8 页滑动卡片（每页 ≤ 80 字，强清单收藏感）+ 标签 |
| 4 | **抖音/短视频 60s 口播** | 彻底去掉书面语；前 3 秒零铺垫抛冲突结果；用 `/` 标出换气停顿与重音词 |
| 5 | **评论区钓鱼首评** | 3 条适合置顶引发站队争论的开放式问题，拉高互动权重 |
| 6 | **公众号 / Newsletter** | 小标题层级重构 + 导语悬念 + 核心金句加粗，适配长阅读呼吸感 |

> 字符校验命令：`python3 scripts/studio_kit.py x-len --file 04_distribution/01_x_main.txt --limit 256`

---

## 按需加载参考文档与工具

| 模块 | 文件路径 | 核心用途 |
|---|---|---|
| **黑名单与声纹模板** | [01-banned-words-and-rewrite-table.md](references/01-banned-words-and-rewrite-table.md) | 完整 6 大重灾区处决表（含图 6 逐行原文对照）+ `BANNED_WORDS.md` / `VOICE.md` / `raw_notes.md` 模板 |
| **四步提示词与裂变细则** | [02-prompts-and-six-platform-specs.md](references/02-prompts-and-six-platform-specs.md) | Step 1–4 完整可复制指令、双进程调度约定、X 加权规则与全流程每周 2 小时排班表 |
| **中台脚手架与体检 CLI** | [scripts/studio_kit.py](scripts/studio_kit.py) | `init` 初始化目录、`scan-slop` 扫描 AI 塑料味、`x-len` 校验 X 加权字符 |
| **视觉素材溯源** | [assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md) | 本 Skill 6 张原图清单、关联第 1 篇说明与系列预告记录 |

## 清醒收尾

这套「声纹库 + 黑名单 + 毒舌主编双进程 + 六端裂变」架构能把一切平庸表达磨损削到零，但 AI 只是一台诚实的放大器：**机器负责消灭 80% 搬砖与改写体力活，人类必须死守那 20% 真金白银交学费换来的反常识洞察与一手体验。**
