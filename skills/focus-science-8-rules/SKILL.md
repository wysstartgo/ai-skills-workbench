---
name: focus-science-8-rules
description: 专注力科学 8 条实证法则（Focus Is a Skill Nobody Taught You / The Focus Manual）。完整收录 @MaiYangAI 中文译文图卡（10 张）与 @DivyamT001 英文原版图卡（10 张）及中英翻译合集站（yangwenmai.github.io/cards），围绕注意力残留、47% 走神基线、静音手机争议效应、如果-那么执行意图、未闭环任务规划、挑战-能力心流匹配、微休息边界与慢性睡眠债 8 条真实研究结论，提供专注诊断、执行意图构建、未闭环停车场、任务难度/休息调参及睡眠债风险自检 CLI。
---

# 专注力是一门没人教过你的技能（Focus Science 8 Rules）

![专注力是一门没人教过你的技能 — 8 条源自真实研究的结论，其中 1 条尚存争议](assets/images/00_cover.jpg)

> **核心命题**：专注力不是靠「咬牙硬撑」的天赋，而是一套可拆解、可训练、有实证心理学与神经科学支撑的行为系统。本技能基于 **Divyam（`@DivyamT001`）** 的《The Focus Manual》10 页英文原卡与 **Mai Yang（`@MaiYangAI`）** 重排翻译的 10 页中文图卡，完整提炼 **8 条源自真实研究的专注法则（如实标注其中 1 条尚存争议与 1 条产出提升未证实的证据边界）**，并配套可直接执行的日常协议与纯 Python 标准库 CLI 工具。

## 来源与溯源清单

| 来源模块 | 作者 / 维护者 | 链接 | 内容摘要 |
| --- | --- | --- | --- |
| 中文译文推文 | Mai Yang（`@MaiYangAI`） | https://x.com/MaiYangAI/status/2138490726337896807 | 2026-12-31 发布；按原版视觉风格精排的 10 张中文知识图卡（`1500×2000`）与导读说明 |
| 英文原版推文 | Divyam（`@DivyamT001`） | https://x.com/DivyamT001/status/2137781996424487008 | 2026-12-29 发布；《The Focus Manual》原版 10 张英文图卡（`1500×2000`），附论文出处与统计效应量 |
| 中文译文合集站 | Mai Yang | https://yangwenmai.github.io/cards/ | 英文多页知识图卡中文译文合集站（支持中/英切换、按主题/作者筛选、Lightbox 缩放对照） |
| 合集开源仓库 | `yangwenmai/cards` | https://github.com/yangwenmai/cards | 知识图卡双语归档与前端站点源码仓库 |

---

## 适用场景

当用户遇到以下任意问题时，应主动调用本技能：

1. **深度工作难以进入状态 / 频繁分心**：需要从实证角度排查注意力损耗源，而非泛泛鸡汤建议。
2. **多任务切换后脑子发懵、效率骤降**：需要处理「注意力残留」并设计任务收尾切换协议。
3. **总觉得自己走神就是自律差**：需要以 `46.9%` 人类走神基线纠偏内疚感，建立「察觉—回拉」元认知回路。
4. **列了目标却迟迟不动手 / 未完成事项反复打断思路**：需要把模糊目标写成「如果……那么……」执行意图，并把未闭环事项转入可信日程计划。
5. **做任务要么无聊走神、要么焦虑拖延**：需要根据挑战-能力匹配曲线调整约束或拆小步长。
6. **高强度冲刺后靠刷几分钟手机/短休却依然产出疲软**：需要认清短休（≤10 分钟）与长休的证据边界。
7. **长期每天睡 6 小时自认为「已经习惯了」**：需要用慢性睡眠债实验曲线识别「主观困倦钝化 vs 客观专注滑坡」盲区。

---

## 8 条实证专注法则总览（含证据状态标注）

> **科学诚实原则**：原卡明确标注了「8 条结论中有 1 条尚存争议」（结论 3：静音手机仅放手边是否耗脑力），并如实区分了短休对「精力/疲劳」有效但对「整体产出」未证实（结论 7）。运用本技能时，**严禁夸大结论或隐瞒争议边界**。

| # | 法则主题 | 中文核心结论 | 英文原题（The Focus Manual） | 关键研究与实证数据 | 证据状态 | 一句话行动指令 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **注意力残留** | 你的大脑还停在上一个任务里 | Your brain is still on the last task. | Leroy, 2009 (*OBHDP*)：未收尾切换任务会让旧任务思绪滞留并拖累新任务表现 | 实证确立 | **在截止时间前收尾，再切换任务**（先收尾，再切换） |
| 2 | **47% 走神基线** | 你有 47% 的时间都在走神 | Your mind is elsewhere 47% of the time. | Killingsworth & Gilbert, 2010 (*Science*)：随机抽样 2,250 人，**46.9%** 的回答显示心思不在当前任务（图卡以 469/1,000 红点呈现） | 实证确立 | **走神很正常。察觉它，然后拉回来** |
| 3 | **静音手机争议** | 静音的手机放一旁，会消耗你的脑力吗？ | Can a silent phone drain you? | Ward 2017 曾称「仅放手边就耗脑力」；**Hartanto 2024 综合 33 项研究得出 `d = -0.02`（几乎为零、无统计显著性）**；但 **Böttger 2023 综述则发现了效应** | **尚存争议（Disputed）** | **该担心的不是看到它，而是拿起它**（管住拿手机的手） |
| 4 | **执行意图触发** | 别「硬逼自己专注」，设一个触发条件 | Don't "try to focus." Set a trigger. | Gollwitzer & Sheeran, 2006：综合 **94 项实验**，`if-then` 计划带来中到大幅提升（`d = 0.65`，原卡换算为 **100 次里有 68 次**制定者胜过未制定者） | 强元分析支持 | **写一条：「如果到了 ___，那么我就 ___。」** |
| 5 | **未闭环认知噪音** | 没做完的事，会在脑子里吵个不停 | Unfinished tasks won't shut up. | Masicampo & Baumeister, 2011 (*JPSP*)：未完成目标会不断打断阅读与思考；**写下具体执行计划**即可立刻平息干扰——甚至在任务真正做完之前 | 实证确立 | **写下还没做完的事，并定好什么时候做** |
| 6 | **挑战-能力匹配** | 觉得无聊或压力太大？调整任务难度 | Bored or stressed? Change the task. | Csikszentmihalyi, 1975；Fong et al., 2015：综合 **28 项研究**，挑战与当前能力匹配度与心流（Flow）呈中等正相关 | 元分析支持 | **太简单？加一条限制。太难？把任务砍半** |
| 7 | **微休息效应边界** | 短休能补充精力，却不一定提高产出 | Breaks refill energy, not output. | Albulescu et al., 2022 (*PLOS ONE*)：综合 **22 组样本**（≤10 分钟短休），精力更充沛 `d = 0.36`、疲劳更低 `d = 0.35`，但 **产出更高 `d = 0.16`（未证实）** | 精力确立 / **产出未证实** | **高强度工作后，需要更长的休息**（累垮前先休息） |
| 8 | **慢性睡眠债盲区** | 睡满 6 小时感觉还行，其实早就透支了 | Six hours of sleep feels fine. It isn't. | Van Dongen et al., 2003 (*Sleep*, 48 名成年人)：连续 **14 晚 ≤6 小时睡眠**，专注力损伤等价于 **整整 2 晚通宵不睡**，但主观困倦感很早就平台化 | 经典实验室证据 | **别信「我已经习惯了」。保护好你的睡眠** |

---

## 「存下这一页」8 条行动速查清单（双语对照）

直接复刻第 10 页总结卡（`zh_10_save_this_checklist.jpg` / `en_10_save_this_checklist.jpg`），适合贴在桌面或作为每日开工/复盘检查项：

1. **先收尾，再切换**（*Finish, then switch*）—— 旧任务会留下注意力残留（*Old tasks leave residue*）
2. **察觉走神，再拉回来**（*Notice the drift, come back*）—— 大脑有 47% 的时间在走神（*Minds wander 47% of the time*）
3. **管住拿手机的手**（*Stop picking up your phone*）—— 仅仅放在手边可能并无大碍（*Just having it near may be harmless*）
4. **「如果到了 ___，那么我就 ___」**（*"If it's ___, then I ___"*）—— 明确触发条件胜过空有决心（*Triggers beat good intentions*）
5. **给未闭环事项定计划**（*Plan your open loops*）—— 写下计划就能让未完成的事安静下来（*A plan quiets unfinished tasks*）
6. **让挑战与能力匹配**（*Match challenge to skill*）—— 无聊就加难，焦虑就拆小（*Bored: harder. Stressed: smaller*）
7. **累垮前先休息**（*Break before you're fried*）—— 10 分钟短休有助于恢复精力（*10 minutes helps energy*）
8. **保护好你的睡眠**（*Protect your sleep*）—— 你根本感觉不到自己透支有多严重（*You won't feel how bad it got*）

---

## 四步日常专注执行协议（Standard Focus Workflow）

当用户请求「帮我制定今天/本周专注方案」或「诊断我为什么总是无法专注」时，按以下四步输出可执行方案：

### 第一步：睡眠与基线体检（Rule 8 + Rule 2）
- 先核查近 14 晚平均睡眠是否 `≤ 6h`。若已进入慢性睡眠债区间，优先发出「主观适应错觉」预警（不能用加咖啡或硬熬替代睡眠修复）。
- 明确告知 47% 走神属于人类默认基线，要求把精力花在「缩短察觉延迟、零自责拉回」而非追求「零走神」。

### 第二步：清空未闭环噪音 + 写执行意图（Rule 5 + Rule 4）
- 开工前花 2 分钟把脑子里盘旋的所有未完成杂事写入「未闭环停车场」，且**每条必须写清执行时间与下一步动作**（只列清单不定时间无法充分平息认知干扰）。
- 为当天最重要的一项深度任务写出明确触发式执行意图：
  > `如果 [具体时间 / 刚完成的日常动作]，那么我就 [2 分钟内可启动的最小具体动作]。`
  > 示例：`如果现在是 9:00，那么我就打开方案文档写完第一段提纲。`

### 第三步：单线程推进 + 难度实时调参 + 控手机拿起（Rule 1 + Rule 3 + Rule 6）
- **控手机拿起而非焦虑可见性**：重点放在提高「拿起并解锁」的动作摩擦（例如放到需起身才够得到的距离、关闭通知预览或放进抽屉），而非把注意力浪费在纠结「桌面静音手机是不是在吸走智商」。
- **卡顿 5 分钟即调难度**：
  - 感到无聊走神 → **加一条限制**（限时 25 分钟、限定字数/结构、一次过不回头修改）。
  - 感到焦虑拖延 → **把任务砍半**（只做大纲/单函数/前 3 页，降低启动阻力直到落回心流通道）。
- **切任务前先做 3 分钟收尾**：完成当前子里程碑，或写明「当前进度 + 下次接续第一句/第一行」再切换，切断注意力残留。

### 第四步：按工作强度分级休息（Rule 7）
- 轻中度连续工作：在彻底精疲力竭前插入 **≤10 分钟微休息**（起身走动、看远处、喝水），用来**恢复精力与降低疲劳**。
- 高强度深度工作（如连续 60–90 分钟攻克复杂架构、写作或研究）：不要指望 5 分钟短休直接拉高产出，应安排 **更长的脱离休息（20–45 分钟真正离线恢复）**。

---

## 配套 CLI 工具（纯 Python 3 标准库，零外部依赖）

本技能内置 [`scripts/focus_science_cli.py`](scripts/focus_science_cli.py)，全部命令均支持 `--json` 输出，便于 Agent 或脚本自动集成：

```bash
# 1) 诊断当前工作状态命中了哪些专注力损耗源（覆盖全部 8 条法则）
python3 scripts/focus_science_cli.py audit-focus \
  --switches-without-finish 4 \
  --phone-pickups 9 \
  --unplanned-loops 5 \
  --state anxious \
  --intensity heavy \
  --break-minutes 5 \
  --sleep-hours 5.8 \
  --sleep-nights 10

# 2) 构建「如果……那么……」执行意图并校验是否过于空泛（Rule 4, d = 0.65）
python3 scripts/focus_science_cli.py if-then \
  --cue "每天上午 9:00 坐到工位泡好咖啡后" \
  --action "立刻打开需求文档并写完前 3 条验收标准" \
  --fallback "如果临时有人打断，就记录到停车场并在 10:00 重新启动"

# 3) 未闭环事项停车场：写入/查看/关闭带明确排期的未完成事项（Rule 5）
python3 scripts/focus_science_cli.py park-loops \
  --store /tmp/open_loops.jsonl --action add \
  --task "回复财务报销单" --when "今天 16:30" --next-step "核对发票金额并提交审批"
python3 scripts/focus_science_cli.py park-loops \
  --store /tmp/open_loops.jsonl --action list

# 4) 根据当前状态与任务强度生成难度微调与休息时长建议（Rule 6 + Rule 7）
python3 scripts/focus_science_cli.py tune-task \
  --task "撰写 Q2 架构复盘报告" --state anxious --intensity heavy --duration-min 90

# 5) 评估慢性睡眠债与主观困倦钝化风险（Rule 8, Van Dongen 2003）
python3 scripts/focus_science_cli.py sleep-debt \
  --avg-hours 6.0 --consecutive-nights 14 --self-rated-sleepiness 3
```

---

## 参考文档导航

- [`references/8-rules-evidence-handbook.md`](references/8-rules-evidence-handbook.md)：8 条实证专注法则完整深度手册（含论文出处、样本量、Cohen's *d* 效应量、争议点拆解、原卡方法注脚与中文原卡图文嵌入）。
- [`references/focus-protocols-and-checklists.md`](references/focus-protocols-and-checklists.md)：可直接复制落地的 8 套实操检查单、执行意图模板库、未闭环停车场、心流调参矩阵与 14 天睡眠护栏。
- [`references/bilingual-20-cards-gallery.md`](references/bilingual-20-cards-gallery.md)：中英 20 张高清原卡（10 张中文译卡 + 10 张英文原卡）逐页双语对照图集与合集站介绍。
