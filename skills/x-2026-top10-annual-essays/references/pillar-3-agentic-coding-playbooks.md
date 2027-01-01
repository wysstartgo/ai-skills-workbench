# 支柱三：AI Agent 工程化与 Claude Code 大工程实战范式（#09 – #10 深度精加工）

> **核心主题**：当编程模型从“单文件补全助手”跃迁为“能自主运行数小时的云端工程代理”，工程师的核心竞争力从“手写每一行代码”彻底转向**定义结果指标、构建自验证闭环、沉淀规则库与把控高风险回滚点**。本支柱深度精加工 Addy Osmani（#09，全 12 招含可直接复制的 Prompt 与 JSON 配置）与 Claude Code 创始人 Boris Cherny（#10，从 2026 年初本地多 Worktree 到 2026 年底 95% 云端 Projects 的完整演进）。

---

## 文章 #09：Addy Osmani — 《How to hand Claude Code bigger work》（如何把大工程交给 Claude Code）

- **原始出处**：[@addyosmani](https://x.com/addyosmani/status/2136723307953262903) · 发布于 2026-12-26 · 163 万浏览 / 1.44 万收藏 / 原文 4,025 词（含 25 条官方文档外链）
- **原始档案**：[09_addy_osmani_large_projects_claude_code.md](originals/09_addy_osmani_large_projects_claude_code.md) · 收藏卡：[card_09_addy_osmani_claude.jpg](../assets/images/card_09_addy_osmani_claude.jpg)

### 完整 12 招实战体系（含原版 Prompt、命令与 JSON 配置）

#### 1. 教 Claude 启动并真实运行你的应用（自验证基石）
- **核心痛点**：单元测试全绿 ≠ 应用真的能启动跑通。
- **做法**：用一次专门的学习会话让 Claude 摸清启动命令、环境变量/Token、数据库依赖并**沉淀成仓库内的 Skill**，后续每次改动直接 `/verify`（桌面端可自动在 Browser 面板点击验证）。
- **实测战果**：哪怕极简 demo server，Claude 30 秒生成 skill 的过程中就顺手挖出了“传入未知端口会导致整台服务崩溃”的隐藏 Bug。
- **核心命令与进阶手段**：
  ```shell
  /run-skill-generator
  # 务必人工审阅生成的 Skill 后再 commit，确保本地与云端 Claude 共享！
  # 后续验收使用 /verify，高价值系统叠加 E2E、Property Tests、TLA+、Lean 与多 Agent 对抗审查
  ```

#### 2. 给 Claude 完整且有野心的大问题，而不是零碎修补
- **反模式**：“帮我修这个崩溃” → 只修 1 个点。
- **正模式**：直接给足同等上下文（崩溃日志目录、版本 Commit 映射、复现步骤），要求“消灭整类崩溃，并告诉我你缺什么权限才能每周自动跑”。
- **实测战果**：12 份崩溃报告中，Claude 自动归因出 2 个根因覆盖 11 份并补齐测试；对第 12 份主动列出缺失的日志/连接器权限清单（对应桌面端输入框旁 `+ → Connectors`）。
- **原版可复制 Prompt**：
  > `Look at the crash reports in crash-reports/ and find the causes behind most of them. Reproduce each one, fix it, and show me it no longer happens. Then tell me what access you were missing, so that you could do this every week without me.`
- **升维法则**：把你上次提的小需求整体拉高一级（“修这条 flaky test” → “修完所有 flaky tests 并保持永不复发”）。

#### 3. 只描述“目标结果 + 约束 + 验收数字”，把实现步骤留给 Claude
- **反模式**：微管理步骤（先改 A、再存 B、再开 subagent C）会强迫 Claude 走低效老路。
- **实测战果**：CSV 导出耗时 3.2 秒，Prompt 未提任何瓶颈线索，仅要求 20,000 条记录压到 `< 100ms` 且输出一致、测试全过；Claude 自主定位 3 处瓶颈优化到 **40ms**。
- **原版可复制 Prompt**：
  > `The CSV export in src/export.js is too slow. Get an export of 20,000 readings under 100 ms, with the same output as today and every test still passing. How you get there is up to you. Show me the times before and after.`
- **技巧**：**量化数字承担了大部分驱动力**（可以故意设得乐观些）；长任务配合 `/goal` 让另一模型独立验收；没有数字时用失败测试、截图或旧版本对照作为基线；只在发布等刚性流程写死步骤。

#### 4. 大任务开工前，先让 Claude “反向面试”你（Interview First）
- **核心痛点**：跑几小时的长任务最怕第一步假设就猜错方向。
- **原版可复制 Prompt**：
  > `I want to let customers download their tide history as CSV from this project. Before you plan or write anything, look at the code, then interview me about what's still unclear. Ask one question at a time, start with the ones where my answer would change the design, and give me your best guess with each. Stop when the rest no longer matters, and sum up what we decided.`
- **两个神级加分项**：
  1. 面对不熟的代码库，先让 Claude 做 **Blind Spot Pass（盲区扫描，Thariq Shihipar 提出）**：“告诉我那些我甚至不知道自己不知道的事”。
  2. 交给云端长跑时附加 **`implementation-notes.md` 约定**：
     > `Keep an implementation-notes.md as you go. If you have to depart from what we agreed, take the safer option, write down what you did and why, and carry on. Read that file first when you come back.`

#### 5. 用第二个隔离的 Claude 专门“证伪”第一个的结论（Adversarial Falsification）
- **核心痛点**：让同一个 Claude 自我检查，本质是在验证它自己的偏见假设。
- **原版可复制 Prompt**：
  > `Have one subagent list everything wrong with server.js. Then have a second, fresh subagent try to prove each finding wrong by running the code. Show me only the ones that survive, with what you ran.`
- **并发/竞态 Bug 核武器**：遇到双 Worker 抢占类竞态缺陷，要求先用 **TLA+** 建模找出触发序列，再回到真实代码复现，最后才修补。写作场景同样适用（让第二个 subagent 专门挑出无依据断言）。

#### 6. 用 `Stop` Hook 强制在结束前跑测试（杜绝“嘴上说完了但构建已挂”）
- **可直接落地的 `.claude/settings.json`**（提交到仓库，桌面端与云端单会话自动生效）：
  ```json
  {
    "hooks": {
      "Stop": [
        {
          "hooks": [
            { "type": "command", "command": "npm test >&2 || { echo 'Tests failed'; exit 2; }" }
          ]
        }
      ]
    }
  }
  ```
- **避坑细节**：
  - 别让 Stop hook 与 Prompt 约束打架（如 Prompt 限死只改 1 个文件但修复必须动第 2 个文件，会导致死循环）。
  - Claude Code 连续拦截 **8 次**后第 9 次会强制放行结束（每次调用工具会重置计数）；测试太慢时只挂核心子集；Project 多线程不走 Stop hook，需依赖 CI。

#### 7. 同一个错误纠正两次，就必须沉淀成规则（Living `CLAUDE.md` Hygiene）
- **原版可复制 Prompt**：
  > `You used the old date helper again. Add a short rule to CLAUDE.md so this doesn't happen next time, say where the new helper is, and show me the line before you save it.`
- **进阶反问（排查缺失上下文）**：
  > `What would you have needed to see to get this right the first time?`
- **维护红线**：`CLAUDE.md` 严格控制在 **~200 行以内**（过长会显著稀释注意力）；复杂流程抽成 Skill；每次切换新模型或定期执行 `/doctor prompt-audit CLAUDE.md` 清理过时规则。

#### 8. 用自然语言为 Auto Mode 划清红线（`soft_deny` / `allow` + 权限硬锁）
- **本机配置 `~/.claude/settings.json`**（注意：autoMode 必须在用户主目录配置，项目内 `.claude/settings.json` 会忽略 autoMode；云端会话无法读本机配置，因此需把自然语言禁令同步写进根目录 `CLAUDE.md`）：
  ```json
  {
    "autoMode": {
      "soft_deny": [
        "$defaults",
        "Deleting or rewriting anything under data/tide-archive/"
      ],
      "allow": [
        "$defaults",
        "Restarting the harbor-log dev server on port 4000"
      ]
    }
  }
  ```
- **双保险铁律**：
  1. 列表中**永远保留 `"$defaults"`**，防止覆盖官方默认安全底线。
  2. Auto Mode 通常无需审批即允许项目内文件编辑，因此对绝不可修改的目录必须在仓库 `.claude/settings.json` 叠加硬拒绝权限规则如 `Edit(data/tide-archive/**)`，同时保留 `soft_deny` 防住 `rm` 等 Shell 命令。终端可用 `/auto-mode-setup` 生成初稿。

#### 9. 把长任务迁移到云端，合上笔记本就走（Cloud / Projects / Remote Control / Duet）
- **桌面端**：新建时选 Cloud，或跑一半点会话标题旁 `⋯ → Continue in cloud`。
- **项目管理**：用 **Projects**（以结果对话，由主 Claude 并发调度多个云端隔离仓库会话，Anthropic 团队 **90%+** 工作已切换为此模式）。
- **终端三剑客**：
  - 启动云端：`claude --cloud "Fix the flaky test in auth.spec.ts"`
  - 转桌面端：`/desktop`
  - 必须跑在本机但用手机监控：`/rc`（Remote Control，需 Claude 账号登录而非 API Key）
  - 把云端分支拉回终端：`claude --teleport`（需先 commit/stash 本地改动且云端已 push）
- **语音驱动（Claude Duet）**：散步时语音布置想法，回家前 PR 与视频预览已就绪。

#### 10. 把永无止境的工程杂活设为云端定时任务（Scheduled Cloud Chores）
- **入口**：桌面端侧边栏 `Scheduled → New task → Cloud`（或终端 `/schedule`），每周一 9:00 自动跑。
- **原版 Flaky Test 周巡检 Prompt**：
  > `Go through our recent CI runs and pick the flakiest test that doesn't have an open pull request yet. Fix its root cause. Then open a draft pull request showing that it failed before, and passes 20 times in a row now. If you can't find one, or can't reproduce it, skip the pull request and tell me what you checked.`
- **真实数据锚点**：Boris Cherny 的每日定时杂活任务在几周内跨多个应用自动开了 **388 个 PR**，经人工审阅最终合并了 **180 个**（你无需全部合并；遇到烂 PR 时顺手让 Claude 修订其任务指令防复发）。

#### 11. 让 Claude 自己把 PR 推到“可合并状态”（`/ship` 与云端 Auto-Fix）
- **本地命令**：先跑 `git status`（防误提交临时文件！注意 `/ship` 只按文件名查密钥、不扫描文件内容），再跑 `/ship`（轻度审查 `/ship low`，中止 `/ship stop`）。
- **安全警告**：务必**先关闭 GitHub Auto-merge** 并开启分支保护；开源公开仓库中 `/ship` 不会自动提交，需手动在分支 commit 后于终端执行 `/ship`。
- **云端方案**：云端会话直接建 PR 后，在 Changes 卡片 `⋯` 开启 **Auto-fix**（需装 Claude GitHub App），笔记本合盖也能自动响应 CI 报错与评审意见。

#### 12. 审代码之前，先逼 Claude 交出“最难回滚清单”（Pre-Review Risk Triage）
- **核心痛点**：长跑产出几千行 diff，逐行通读已不可持续，必须把人类注意力精准集中在**高回滚成本区域（鉴权、计费、删数据、数据库迁移）**，其余靠第 1/5/6 招自动验证兜底。
- **原版可复制 Prompt**：
  > `Before I read the code: which of these changes would be hardest to undo if it's wrong? For each change, show me what you ran to check it. Then list what you didn't check, and any decision you made that I should know about.`
- **实操贴士**：务必自己亲手复跑其中至少一项验证（因为上述报告仍是 Claude 自述）；想中途插嘴提问又不污染主上下文时，用 **`Cmd+;`（Windows `Ctrl+;`）或 `/btw`** 打开侧聊；终端用 `/diff`（需 `/tui fullscreen` 且宽 ≥ 110 列）并排看变更。
- **终极心法**：每次大任务结束后复盘“我还在哪一步被迫亲自出手？”，补齐那一项工具/规则，并维护一份“当前模型做不到的任务清单”，每次新模型发布就重新拿出来试跑。

---

## 文章 #10：Boris Cherny — Claude Code 创始人亲授 2026 终极工作流

- **原始出处**：[@bcherny](https://x.com/bcherny/status/2135821781680509089) · 发布于 2026-12-23 · 1,331 万浏览 / 17.26 万收藏（与 2026 年初版本形成鲜明代际跃迁）
- **原始档案**：[10_boris_cherny_claude_code_workflow.md](originals/10_boris_cherny_claude_code_workflow.md) · 收藏卡：[card_10_boris_cherny_workflow.jpg](../assets/images/card_10_boris_cherny_workflow.jpg)

### 一、代际演进对照：2026 年初（本地多核） vs 2026 年底（云端异步自治）

| 维度 | 2026 年初（本地并行时代） | 2026 年底（云端自治时代） |
|---|---|---|
| **主战场** | 本机终端开 3–5 个独立 `git worktree` 并行跑 | **95% 工作在云端 Claude Projects**，彻底告别本地切 Tab |
| **执行模式** | 手动 `Shift+Tab` 切 Plan Mode + 逐步批复 | **Auto Mode 默认开启**，仅对生产推送保留人工卡口 |
| **审查机制** | 开第二个 Claude 以 Staff Engineer 视角挑刺 | 自动化 `/code-review` + CI + 定时 Routines 巡检 |
| **知识沉淀** | 单一活文档 `CLAUDE.md`（犯错即写规则） | 升级为工程宪章三件套：**`PRODUCT.md` + `DESIGN.md` + `SECURITY.md`（含威胁模型）** |
| **任务颗粒度** | 模块/功能开发 + `/techdebt` 清理 | 直接委派曾经觉得“太难”的系统级工程与量化性能目标 |

### 二、Boris Cherny 2026 年底 12 条云端原生工作流清单
1. **95% 驻留云端 Projects**：不再盯终端标签页，把项目管理、子会话调度全部交给云端 Project 容器。
2. **跨设备异步推进**：电脑/手机随时启动、检查、验收，把“坐班编码”变为“异步工程调度”。
3. **永远提供确定性验证机制**：测试套件、浏览器真实 UI 操作、日志断言——没给验证手段就等于盲飞。
4. **默认开启 Auto Mode**：降低机械审批疲劳，仅在生产发布与破坏性边界设人工门禁。
5. **用定时 Routines 持续清扫技术债**：自动清理死代码、跑模糊测试（Fuzzing）、优化 CI 耗时（实测数周产出 388 PR / 合并 180 PR）。
6. **只描述目标，不指定过程**：让模型自主寻路，避免人类旧经验束缚更优方案。
7. **全面打通 MCP 连接器**：把 GitHub、Slack、设计/业务文档直接接入上下文，消除人工复制粘贴。
8. **把团队原则写入结构化宪章文件**：
   - `PRODUCT.md`（产品目标、用户边界、核心取舍）
   - `DESIGN.md`（视觉与架构规范）
   - `SECURITY.md`（威胁模型与安全底线）
   - 配合活文档 `CLAUDE.md`（每纠偏一次即追加短规则）
9. **全流程自动化 `/code-review` 与 CI 闭环**：让 AI 先打完第一轮严苛审查并自动修复红灯。
10. **给出可量化的优化目标**：例如“将 CI P90 耗时压到 5 分钟以内”，让 Agent 自己跑基准、定位瓶颈、循环迭代直至达标。
11. **索要解释性产物与 Walkthrough 视频**：面对陌生模块或复杂改动，让 Agent 生成架构说明文档与演示视频，极速完成人类认知对齐（Onboarding）。
12. **主动挑战“过去觉得 AI 做不了”的系统级难题**：不要提前自我设限裁剪任务，直接交出全量难题探测当前前沿边界。

---

## 联合落地检查表（#09 Addy Osmani + #10 Boris Cherny 工程实施 5 步走）

1. **Day 1（搭验证基建）**：跑 `/run-skill-generator` 固化启动与 `/verify` 流程 + 在 `.claude/settings.json` 配好 `Stop` 测试 Hook。
2. **Day 2（立工程宪章）**：建立/精简 `< 200` 行 `CLAUDE.md`，补齐 `PRODUCT.md` / `DESIGN.md` / `SECURITY.md`，并配好 `autoMode`（含 `$defaults`）+ 关键目录 `Edit(...)` 硬拒绝。
3. **Day 3（换提问范式）**：大任务先做 5 分钟反向面试 + Blind Spot Pass → 输出带硬指标的结果型 Prompt + `implementation-notes.md` 约定。
4. **Day 4（上线对抗与审查协议）**：关键路径启双 subagent 证伪审查；合并前必跑“最难回滚清单”提问；优先审鉴权/计费/迁移/删数据。
5. **Week 2（迁云端与定时杂活）**：1 个高频枯燥任务（flaky test / 死代码 / 依赖升级）挂进云端 Scheduled Routines，开启 PR Auto-Fix 闭环。
