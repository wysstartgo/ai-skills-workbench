# 产品判断与打磨 11 个核心概念详解

完整收录 `craft-69` 分类 07（Product Judgment & Craft）全部 11 个概念，含症状触发词、底层原理、工程/产品抓手与可直接复用的「提需求时的说法」。

## 07 产品判断与打磨（Product Judgment & Craft · 11 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `t47` | **job to be done** | 待办任务 (JTBD) | 电钻 / 需求 / 本质 | Design for the outcome users hire the tool for |
| `t48` | **time to value / aha moment** | 首次价值时间与顿悟时刻 | ttv / 注册墙 / 转化 | Shorten the path from arrival to first payoff |
| `t49` | **pit of success** | 成功之坑 | 默认 / 安全 / 顺手 | Make the right outcome the path of least resistance |
| `t50` | **sensible defaults** | 明智默认值 | 开箱即用 / 配置 / 决策疲劳 | Work well out of the box without 10 required fields |
| `t51` | **escape hatch** | 逃生舱 / 专家出口 | sql / json / 底层 | Keep simple GUI while offering raw expert control |
| `t52` | **low floor, high ceiling** | 低门槛高上限 | 新手 / 专家 / 能力曲线 | Easy to start in seconds, deep enough for experts |
| `t53` | **paper cuts** | 微小割手体验 | 小毛病 / 细节 / 体验 | Fix small recurring annoyances before they add up |
| `t54` | **friction log** | 摩擦日志 | 走查 / 阻塞 / 卡顿 | Log every real stumble across an end-to-end flow |
| `t55` | **Kano model (delighter)** | 卡诺模型与惊喜点 | 惊喜 / 必备 / 满意度 | Today’s delighters decay into tomorrow’s baseline |
| `t56` | **peak-end rule** | 峰终定律 | 结尾 / 记忆 / 峰值 | People judge an experience by its peak and ending |
| `t57` | **dogfooding** | 吃自己的狗粮 | 自用 / 自测 / 闭环 | Use your own product daily to catch flaws fast |

### `t47` job to be done（待办任务 (JTBD)）

- **来源**：@chenchengpro ｜ **症状触发词**：`电钻 需求 本质 目标 drill hole outcome user goal`
- **核心直觉**：用户不是想买一把 6mm 电钻，而是**雇佣你的产品帮他在墙上打一个 6mm 的洞（甚至只是把画稳稳挂上去）**。
- **提问公式**：“当用户处于 [场景] 时，他们想完成 [进度]，最终达成 [结果]。” 围绕 Job 设计而不是堆砌 Feature 列表。
- **提需求时的标准说法**：
  ```text
  先用 job to be done 审视这个需求：用户真正想完成的结果是什么？有没有比新增一堆配置开关更直接的解法？
  ```

### `t48` time to value / aha moment（首次价值时间与顿悟时刻）

- **来源**：@chenchengpro ｜ **症状触发词**：`ttv 注册墙 转化 沙盒 留存 signup wall onboarding sandbox`
- **核心直觉**：**TTV** 是从打开产品到第一次体验到核心魔法（**Aha Moment**）的耗时，每多挡一道注册墙或调查问卷，就会流失一半新用户。
- **做法**：先给可玩沙盒/预置示例让用户爽到，在用户准备“保存成果”那一刻再引导注册。
- **提需求时的标准说法**：
  ```text
  压缩新用户的 time to value：把非必要资料填写挪到体验完核心 aha moment 之后，首屏直接提供一键体验模板。
  ```

### `t49` pit of success（成功之坑）

- **来源**：@chenchengpro ｜ **症状触发词**：`默认 安全 顺手 易用 easy right path guardrail default`
- **核心直觉**：好的产品和 API 设计让用户**“哪怕什么文档都不看、顺手按最懒的方式用，也会自然而然跌进正确、安全的结果里”**。
- **反面教材**：必须看 10 页文档、小心翼翼避开 5 个暗坑才能用对的工具。
- **提需求时的标准说法**：
  ```text
  按 pit of success 重新设计默认流和 API：让最省力、最直觉的用法默认就是安全且符合最佳实践的。
  ```

### `t50` sensible defaults（明智默认值）

- **来源**：@chenchengpro ｜ **症状触发词**：`开箱即用 配置 决策疲劳 zero config out of box preset`
- **核心直觉**：90% 的用户永远不会去改默认设置。**替用户做好深思熟虑的默认决定**，是减少决策疲劳最有诚意的体贴。
- **原则**：能自动探测（时区、语言、主题、网络区域）就不要问用户；选对 80% 场景的最佳配置作为默认值。
- **提需求时的标准说法**：
  ```text
  给所有配置项补齐 sensible defaults（自动探测环境并预填最佳实践值），让用户不改任何参数就能一键跑通。
  ```

### `t51` escape hatch（逃生舱 / 专家出口）

- **来源**：@chenchengpro ｜ **症状触发词**：`sql json 底层 进阶 高级 power user raw query override`
- **核心直觉**：高度封装和“帮用户做决定”很爽，但总有 5% 的极端高级需求超出了抽象范围，**留一个直通底层的专家出口（Raw SQL / JSON / CLI / 自定义 CSS）**，高手才不会被憋死。
- **提需求时的标准说法**：
  ```text
  保留简洁可视化配置的同时，给高级用户留一个 escape hatch（可切换编辑原始 JSON / 表达式），避免抽象把专家锁死。
  ```

### `t52` low floor, high ceiling（低门槛高上限）

- **来源**：@chenchengpro ｜ **症状触发词**：`新手 专家 能力曲线 excel figma beginner expert depth`
- **核心直觉**：像 Excel、Figma、VS Code 一样：**新手 5 分钟就能做出有用东西（低门槛），专家钻研 5 年依然探索不完天花板（高上限）**。
- **实现组合拳**：`sensible defaults` + `progressive disclosure` 降低地板，`keyboard-first` + `escape hatch` 抬高天花板。
- **提需求时的标准说法**：
  ```text
  不要为了讨好新手砍掉专业能力，请用 low floor, high ceiling 思路分层：默认傻瓜开箱即用，进阶提供快捷键与脚本扩展。
  ```

### `t53` paper cuts（微小割手体验）

- **来源**：@chenchengpro ｜ **症状触发词**：`小毛病 细节 体验 烦人 tiny friction polish death by cuts`
- **核心直觉**：Death by a thousand paper cuts：**单看微不足道、排不进大需求池的微小毛刺，每天扎用户 20 下，最终默默把人扎跑**。
- **顶级团队习惯**：定期留出“Paper Cut Sprint / Quality Friday”，专门成批消灭这些 10 分钟就能修好的小膈应。
- **提需求时的标准说法**：
  ```text
  帮我做一次 paper cuts 扫雷：检查焦点管理、ESC 关闭、复制多余空白、筛选态持久化这些微小割手细节。
  ```

### `t54` friction log（摩擦日志）

- **来源**：@chenchengpro ｜ **症状触发词**：`走查 阻塞 卡顿 体验记录 walkthrough audit user pain`
- **核心直觉**：像第一次用产品的新人一样从头走到尾，**实时记下每一处让你愣住 2 秒、皱眉、多点一次或去查文档的瞬间**，比事后回忆真实十倍。
- **Google / Stripe 经典做法**：新入职员工第一周必交一份 Friction Log，趁他们还没对产品缺陷“脱敏”前抓出最真实的阻力。
- **提需求时的标准说法**：
  ```text
  请假装你是第一次接触这个产品的新手，走一遍核心流程并输出一份按严重度分级的 friction log（🟢顺畅 / 🟡卡顿 / 🔴阻塞）。
  ```

### `t55` Kano model (delighter)（卡诺模型与惊喜点）

- **来源**：@chenchengpro ｜ **症状触发词**：`惊喜 必备 满意度 优先级 must-be performance decay`
- **核心直觉**：功能分三类：**必备型**（没有就骂街，有也不夸）、**期望型**（越快越好）、**惊喜型 Delighter**（没期待但突然出现会让人发推安利）。
- **残酷规律**：惊喜点会随时间下沉，十年前“自动保存”是惊喜，今天没有就是事故。务必先保住必备型，再点缀 1–2 个惊喜点。
- **提需求时的标准说法**：
  ```text
  用 Kano model 排个优先级：哪些是漏掉就会崩盘的 must-be，哪 1–2 个低成本细节可以做成让人惊喜的 delighter？
  ```

### `t56` peak-end rule（峰终定律）

- **来源**：@chenchengpro ｜ **症状触发词**：`结尾 记忆 峰值 收尾 memory peak ending experience`
- **核心直觉**：诺奖得主丹尼尔·卡尼曼发现：人们对一段体验的记忆**不是全程平均分，而是由最强烈的情绪峰值（Peak）和结尾时刻（End）主导**。
- **发力点**：把最精致的微交互和温暖反馈砸在**任务完成的收尾一刻**（发版成功、清空收件箱、导出完成），并不要让流程死在丑陋的报错结尾。
- **提需求时的标准说法**：
  ```text
  利用 peak-end rule 重点打磨流程的“完成收尾页”：给清晰成果摘要、轻盈动效和顺手的下一步出口。
  ```

### `t57` dogfooding（吃自己的狗粮）

- **来源**：@chenchengpro ｜ **症状触发词**：`自用 自测 闭环 反馈 use own product tight loop`
- **核心直觉**：研发与产品团队每天拿自己的产品干真实的工作，**当你自己被那个卡顿按钮每天气三次，下午你就忍不住把它修好了**。
- **警惕盲区**：自用极擅长抓性能、流畅度和高频痛点，但容易对新手门槛“脱敏”，需配合外部新用户的 `friction log` 互补。
- **提需求时的标准说法**：
  ```text
  设计一套 dogfooding 反馈捷径（如内测版摇一摇/快捷键一键截屏提 Issue），把团队日常自用发现的痛点秒变任务卡。
  ```
