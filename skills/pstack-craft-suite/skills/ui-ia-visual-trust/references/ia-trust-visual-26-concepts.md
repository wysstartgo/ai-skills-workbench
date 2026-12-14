# 信息架构、容错信任与视觉稳定 26 个核心概念详解

完整收录 `craft-69` 分类 03（信息架构与导航，10 词）、分类 04（容错性与用户信任，8 词）与分类 05（视觉一致性与稳定性，8 词），共 26 个产品界面打磨概念。

## 03 信息架构与导航（Information Architecture & Navigation · 10 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `t16` | **progressive disclosure** | 渐进式披露 | 折叠 / 高级设置 / 认知负荷 | Reveal advanced controls only when needed |
| `t17` | **information scent** | 信息气味 | 迷路 / 找不到 / 导航 | Labels that clearly preview what lies behind a click |
| `t18` | **affordance / signifier** | 可供性与意符 | 看不出能点 / 抓手 / 扁平 | Visual cues that signal what can be interacted with |
| `t19` | **recognition over recall** | 识别优于回忆 | 记不住 / 命令 / 下拉 | Show recognizable choices instead of blank prompts |
| `t20` | **Hick's law** | 希克定律 | hicks / 选项太多 / 犹豫 | Fewer choices mean faster decisions |
| `t21` | **Fitts's law** | 菲茨定律 | fitts / 点不到 / 热区 | Larger, closer targets are faster to hit |
| `t22` | **Jakob's law** | 雅各布定律 | jakobs / 惯例 / 习惯 | Match conventions users already know |
| `t23` | **mental model** | 心智模型 | 看不懂 / 术语 / 数据库 | Speak the user’s model, not the database schema |
| `t24` | **empty state** | 空状态设计 | 暂无数据 / 空页 / 引导 | Turn blank screens into actionable next steps |
| `t25` | **keyboard-first / command palette** | 键盘优先与命令面板 | cmdk / 快捷键 / 键盘 | Navigate and act at typing speed with ⌘K |

### `t16` progressive disclosure（渐进式披露）

- **来源**：@poteto & @chenchengpro 共有 ｜ **症状触发词**：`折叠 高级设置 认知负荷 参数太多 collapse advanced cognitive load`
- **核心直觉**：默认只展示 80% 场景必需的 20% 选项，把低频高级参数收纳进按需展开的次级层级。
- **AI 时代新用处**：Agent Skills 先只暴露一句话简介、命中后再读完整指令，本质也是上下文窗口里的渐进式披露。
- **提需求时的标准说法**：
  ```text
  用 progressive disclosure 收纳这个表单：首屏只保留 3 个高频项，其余放进“高级选项”折叠区。
  ```

### `t17` information scent（信息气味）

- **来源**：@poteto & @chenchengpro 共有 ｜ **症状触发词**：`迷路 找不到 导航 链接 文案 lost navigation link clarity`
- **核心直觉**：用户像觅食动物一样靠文案、面包屑、副标题判断“点进去是不是我要的”，**气味一断，用户就流失**。
- **与渐进式披露共生**：没有强气味的折叠入口等于把功能藏进黑洞。
- **提需求时的标准说法**：
  ```text
  优化导航的 information scent：删掉“通用/更多/其他”，改成前置关键词 + 一句副标题说明包含内容。
  ```

### `t18` affordance / signifier（可供性与意符）

- **来源**：@chenchengpro ｜ **症状触发词**：`看不出能点 抓手 扁平 按钮 clickable handle flat visual cue`
- **核心直觉**：**Affordance（可供性）**是“对象能做什么”（能拖、能点）；**Signifier（意符）**是“告诉你能做什么的视觉线索”（抓手点 `⋮⋮`、下划线、立体按钮）。
- **扁平化过头的灾区**：把按钮做成和普通文字一模一样，等于有 Affordance 却丢了 Signifier。
- **提需求时的标准说法**：
  ```text
  补齐这个可排序列表的 signifier：加上拖拽抓手图标 ⋮⋮、悬停高亮和 cursor: grab，让用户一眼看出它支持拖拽。
  ```

### `t19` recognition over recall（识别优于回忆）

- **来源**：@chenchengpro ｜ **症状触发词**：`记不住 命令 下拉 预览 补全 remember autocomplete dropdown`
- **核心直觉**：人脑从列表中“认出答案”极其轻松，但凭空“背出语法或代号”非常痛苦，**尽量让选项可见、可筛选、带最近使用记录**。
- **落地技巧**：搜索框给最近搜索词、代码编辑器给自动补全、设置项给可视化缩略图预览而非手填参数名。
- **提需求时的标准说法**：
  ```text
  遵循 recognition over recall：把需要用户手填的格式/代号输入框改成带预览和模糊搜索的下拉选择器。
  ```

### `t20` Hick's law（希克定律）

- **来源**：@chenchengpro ｜ **症状触发词**：`hicks 选项太多 犹豫 决策 choices paralysis decision time`
- **核心直觉**：决策时间随选项数量呈对数增长：`RT = a + b · log₂(n + 1)`。**选项越多，犹豫越久，转化越低。**
- **破局之道**：归类分组、推荐高亮默认项、拆成多步引导（向导），而非一次性甩 20 个平级按钮。
- **提需求时的标准说法**：
  ```text
  按 Hick's law 精简工具栏：只保留 4 个最高频主动作并高亮主推荐项，其余归入二级分组菜单。
  ```

### `t21` Fitts's law（菲茨定律）

- **来源**：@chenchengpro ｜ **症状触发词**：`fitts 点不到 热区 44px 拇指 距离 target size touch hit area`
- **核心直觉**：指向目标的时间与距离/尺寸比呈对数增长：`MT = a + b · log₂(D/W + 1)`。高频核心按钮要又大又近，破坏性按钮则故意做小放远。
- **屏幕边缘红利**：桌面端屏幕四角和顶部菜单栏拥有“无限深度”（光标撞边停住），因此 macOS 顶部菜单栏极易点中；移动端拇指热区在屏幕下半部。
- **提需求时的标准说法**：
  ```text
  按 Fitts's law 调整按钮热区：移动端高频主操作放到底部拇指区并保证 ≥44×44pt 触控面积，删除按钮远离主提交键。
  ```

### `t22` Jakob's law（雅各布定律）

- **来源**：@chenchengpro ｜ **症状触发词**：`jakobs 惯例 习惯 导航栏 反直觉 convention familiar pattern`
- **核心直觉**：用户 99% 的时间都花在**别人的网站和 App 上**，所以他们天然期待你的产品和主流产品长得一样顺手。
- **别在基础控件上“发明轮子”**：Logo 在左上回首页、搜索在顶栏、购物车/头像在右上、`⌘K` 开搜索，把创新精力留给核心业务价值。
- **提需求时的标准说法**：
  ```text
  遵循 Jakob's law：导航栏、快捷键和表单控件全部采用主流 Web/OS 惯例，不要为标新立异增加学习成本。
  ```

### `t23` mental model（心智模型）

- **来源**：@chenchengpro ｜ **症状触发词**：`看不懂 术语 数据库 权限 文件夹 jargon user concept metaphor`
- **核心直觉**：用户脑子里有一套“我认为这个系统怎么运转”的模型。**界面越贴合用户心智模型（而非后端数据库表结构），上手越无痛。**
- **典型脱节**：后端用 `ACL_Policy_Binding` 存权限，直接把表名翻译到前端，普通用户根本听不懂；改成“谁可以查看 / 编辑这篇文档”瞬间秒懂。
- **提需求时的标准说法**：
  ```text
  不要直接暴露后端表结构与技术概念，请围绕用户的 mental model 重新组织页面术语和操作路径。
  ```

### `t24` empty state（空状态设计）

- **来源**：@chenchengpro ｜ **症状触发词**：`暂无数据 空页 引导 模板 zero data onboarding CTA`
- **核心直觉**：新用户看到的第一个画面往往是空的。**空状态不是“暂无数据”，而是教用户产品价值并推动第一步行动的重要入口。**
- **好空状态三件套**：① 一句话说清这里以后会装什么；② 一个明确的主按钮（创建/导入）；③ 一键载入示例模板降低起步恐惧。
- **提需求时的标准说法**：
  ```text
  设计有引导力的 empty state：解释价值、提供主创建 CTA，并附带一个“用示例数据体验”快捷入口。
  ```

### `t25` keyboard-first / command palette（键盘优先与命令面板）

- **来源**：@chenchengpro ｜ **症状触发词**：`cmdk 快捷键 键盘 模糊搜索 shortcut fuzzy search power user`
- **核心直觉**：让高频重度用户**双手不离键盘即可完成一切**；`⌘K` 命令面板把几百个深藏的功能压平到 0.5 秒模糊搜索。
- **自我践行（Dogfooding）**：你现在正在看的这个图鉴网站，随时按 `⌘K` 就能秒跳全部 69 个概念。
- **提需求时的标准说法**：
  ```text
  加上 keyboard-first 支持和全局 ⌘K command palette：所有高频操作都能模糊搜索、↑↓选择、Enter 执行并在菜单旁标注快捷键。
  ```

## 04 容错性与用户信任（Error Tolerance & User Trust · 8 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `t26` | **undo over confirm** | 撤销优于确认弹窗 | 弹窗 / 删除 / 撤回 | Let users undo instead of nagging with modals |
| `t27` | **poka-yoke** | 防呆设计 | 误删 / 防错 / 约束 | Make invalid or destructive errors hard to trigger |
| `t28` | **error prevention / recovery** | 防错与优雅恢复 | 报错 / 清空表单 / 纠错 | Prevent mistakes and make recovery effortless |
| `t29` | **complete state coverage** | 全状态覆盖 | 空态 / 加载 / 异常 | Design empty, loading, error, and overflow states |
| `t30` | **graceful degradation** | 优雅降级 | 容错 / 兜底 / 白屏 | Keep core value working when dependencies fail |
| `t31` | **idempotency** | 幂等性 | 重复扣款 / 重试 / uuid | Retrying the same request never double-charges |
| `t32` | **autosave / no lost work** | 自动保存与永不丢稿 | 草稿 / 崩溃 / 刷新 | Persist drafts continuously so crashes lose nothing |
| `t33` | **local-first** | 本地优先架构 | 离线 / 断网 / 同步 | Write locally at 0ms, sync when online |

### `t26` undo over confirm（撤销优于确认弹窗）

- **来源**：@chenchengpro ｜ **症状触发词**：`弹窗 删除 撤回 toast modal delete confirm`
- **核心直觉**：用户习惯了盲点确认框的“确定”，弹窗往往既打断心流又防不住手滑；**把操作做成可逆 + 醒目 Undo 撤销条，既快又真正安全**。
- **例外边界**：真正不可逆的高危动作（发全员邮件、删生产库）才配用二次确认或延时发送（Gmail 的 5 秒取消发送）。
- **提需求时的标准说法**：
  ```text
  按 undo over confirm 改造归档/删除列表项：去掉阻塞确认框，直接执行并弹出带 5 秒撤销按钮的 toast。
  ```

### `t27` poka-yoke（防呆设计）

- **来源**：@chenchengpro ｜ **症状触发词**：`误删 防错 约束 日期 删库 mistake-proofing guardrail constraint`
- **核心直觉**：源自丰田精益生产（如 USB-C 正反都能插、微波炉开门即停）：**从交互结构上让用户根本没法犯低级错**，而不是出错后再弹窗训斥。
- **软件常见防呆**：日期选择器自动灰掉早于出发日的返程日、高危删除要求手输仓库名、信用卡号自动分 4 位并屏蔽字母。
- **提需求时的标准说法**：
  ```text
  给这个日期区间选择器和高危删除流加上 poka-yoke 防呆约束，从源头杜绝非法组合与误删。
  ```

### `t28` error prevention / recovery（防错与优雅恢复）

- **来源**：@chenchengpro ｜ **症状触发词**：`报错 清空表单 纠错 重试 validation form typo preserve`
- **核心直觉**：好错误信息必须回答三件事：**哪里错了、为什么错、点哪里能立刻修好**，而且绝对不能清空用户辛辛苦苦填好的表单。
- **经典细节**：邮箱拼写纠偏（`gmial.com` → 一键改 `gmail.com`）、网络断开提供“重试且保留草稿”。
- **提需求时的标准说法**：
  ```text
  重构报错体验以符合 error prevention / recovery：不要清空用户输入，把错误码改成人话并附带一键修复或重试按钮。
  ```

### `t29` complete state coverage（全状态覆盖）

- **来源**：@chenchengpro ｜ **症状触发词**：`空态 加载 异常 截断 溢出 empty loading error overflow edge`
- **核心直觉**：设计稿通常只画了“数据刚好 3 条、标题刚好 6 个字”的理想态；上线后让页面崩坏的永远是**空、慢、错、缺字段和 80 字超长名**。
- **上线前 6 态检查表**：Ideal / Empty / Loading / Partial / Error / Overflow（超长字符与极端分辨率）。
- **提需求时的标准说法**：
  ```text
  确保这个卡片组件做到 complete state coverage：逐一补齐 empty、loading、error、partial 和超长文本截断态。
  ```

### `t30` graceful degradation（优雅降级）

- **来源**：@poteto & @chenchengpro 共有 ｜ **症状触发词**：`容错 兜底 白屏 500 弱网 fallback offline resilient crash`
- **核心直觉**：边缘模块出错、网络变差或硬件受限时，**局部降级兜底、保住核心主流程不死**。
- **React 实战**：给非核心挂件套独立的 `ErrorBoundary`，一个图表报错不要拖垮整个页面。
- **提需求时的标准说法**：
  ```text
  为每个次级模块包独立错误边界与缓存兜底，落实 graceful degradation，确保核心路径永不被边缘接口拖垮。
  ```

### `t31` idempotency（幂等性）

- **来源**：@chenchengpro ｜ **症状触发词**：`重复扣款 重试 uuid 弱网 duplicate charge retry safe`
- **核心直觉**：同一个操作执行 1 次和执行 10 次的结果完全一致，**这是弱网环境下敢于自动重试与放手让用户连点的底气**。
- **标准做法**：客户端为每次写意图生成唯一 `Idempotency-Key`（UUID），服务端首次成功后缓存结果，后续重试直接原样返回，不要重复扣款或建重复订单。
- **提需求时的标准说法**：
  ```text
  给这个创建订单/扣款接口补上 idempotency（客户端生成并透传 Idempotency-Key，服务端去重），保证弱网重试不产生副作用。
  ```

### `t32` autosave / no lost work（自动保存与永不丢稿）

- **来源**：@chenchengpro ｜ **症状触发词**：`草稿 崩溃 刷新 丢数据 localStorage draft crash reload`
- **核心直觉**：写满半小时的长表单因为浏览器崩溃或误点返回瞬间清空，是**最快把用户逼成一生黑的事故**。
- **最低成本防线**：防抖实时落盘到 `localStorage` / `IndexedDB`，刷新回来自动恢复并显示“已恢复未提交草稿”。
- **提需求时的标准说法**：
  ```text
  为长表单和编辑器加上 autosave / no lost work：输入时防抖写入本地草稿，意外关闭或刷新后自动恢复，提交成功后清理。
  ```

### `t33` local-first（本地优先架构）

- **来源**：@chenchengpro ｜ **症状触发词**：`离线 断网 同步 sqlite indexeddb offline sync instant local`
- **核心直觉**：把**用户设备上的本地数据库当成主数据源**，云端只做后台多端同步与备份，飞机上、地铁里照样 0ms 流畅编辑，不要被弱网绑架。
- **代表产品**：Linear、Obsidian、Figma、Apple Notes；底层常配合同步引擎与 CRDT 冲突合并。
- **提需求时的标准说法**：
  ```text
  评估是否能把核心笔记/任务模块做成 local-first：先写本地 IndexedDB/SQLite 立即响应，再由后台队列增量同步云端。
  ```

## 05 视觉一致性与稳定性（Visual Consistency & Stability · 8 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `t34` | **layout shift (CLS)** | 布局偏移 | 跳动 / 误触 / 广告顶下来 | Reserve space so late content never shifts clicks |
| `t35` | **stable identity** | 稳定标识 (Key) | key / index / 串行 | Bind rows to stable IDs, not array indexes |
| `t36` | **visual hierarchy** | 视觉层级 | 重点 / 对比度 / 字号 | Guide the eye by size, contrast, and spacing |
| `t37` | **design tokens** | 设计令牌 | 变量 / 主题 / 深浅色 | Centralize colors, spacing, and radii as tokens |
| `t38` | **optical alignment** | 视觉对齐 | 歪了 / 居中 / 播放键 | Align by visual weight, not just bounding boxes |
| `t39` | **concentric radius** | 同心圆角 | 圆角 / 嵌套 / 缝隙 | Inner radius equals outer radius minus padding |
| `t40` | **tabular numerals** | 等宽数字 | 数字抖动 / 计时器 / 表格 | Fixed-width digits stop live counters from jittering |
| `t41` | **information density** | 信息密度 | 紧凑 / 留白 / 专业工作台 | Pack high signal cleanly for frequent power workflows |

### `t34` layout shift (CLS)（布局偏移）

- **来源**：@chenchengpro ｜ **症状触发词**：`跳动 误触 广告顶下来 占位 jump misclick reserve space`
- **核心直觉**：异步图片、字体或横幅加载出来瞬间把页面往下顶，导致用户**正要点“取消”却误点了“扣款”**，极其破坏信任。
- **根治方法**：图片/视频必写 `width`/`height` 或 `aspect-ratio`，异步模块用固定高度骨架占位，字体配 `font-display: optional/swap` + metric overrides。
- **提需求时的标准说法**：
  ```text
  排查页面里的 layout shift (CLS)：所有异步图片和横幅必须提前预留 aspect-ratio 或固定最小高度，保证内容到达时零跳动。
  ```

### `t35` stable identity（稳定标识 (Key)）

- **来源**：@chenchengpro ｜ **症状触发词**：`key index 串行 列表 重排 list reorder state mismatch`
- **核心直觉**：列表重排、插项、筛选时，每一行必须绑定**跨渲染不变的唯一业务 ID**，否则输入框内容串行、勾选错乱、过渡动画全炸。
- **铁律**：动态列表严禁把数组下标 `index` 或 `Math.random()` 当 React/SwiftUI/Vue 的 key/id。
- **提需求时的标准说法**：
  ```text
  检查所有动态列表渲染的 stable identity：把数组 index key 替换为稳定的实体 ID，防止插项/排序时局部状态错位。
  ```

### `t36` visual hierarchy（视觉层级）

- **来源**：@chenchengpro ｜ **症状触发词**：`重点 对比度 字号 留白 contrast scale typography scan`
- **核心直觉**：**当页面里每个元素都在大喊大叫时，等于没人听得见重点。**用大小、字重、颜色对比度和留白引导视线按「1 → 2 → 3」自然扫读。
- **实战做法**：一个区域只允许 1 个实心主按钮，次级信息大胆降灰（不要全用纯白/纯黑），善用留白而不是到处画边框线。
- **提需求时的标准说法**：
  ```text
  拉大这张卡片的 visual hierarchy：突出核心标题与主数字，弱化辅助时间戳和次级按钮，删掉多余分割线改用间距分组。
  ```

### `t37` design tokens（设计令牌）

- **来源**：@chenchengpro ｜ **症状触发词**：`变量 主题 深浅色 硬编码 规范 css variables theme semantic`
- **核心直觉**：把颜色、圆角、字号、间距抽象成跨平台共享的**语义变量**（如 `surface.elevated`、`text.muted`），让主题切换、深浅色与多端一致变成改一行配置的事。
- **两层结构**：基础色板（`gray-900`）→ 语义令牌（`bg-surface`），组件代码只消费语义层。
- **提需求时的标准说法**：
  ```text
  清理硬编码颜色和圆角，统一改为引用语义化 design tokens，确保深浅色模式与多端风格一致。
  ```

### `t38` optical alignment（视觉对齐）

- **来源**：@chenchengpro ｜ **症状触发词**：`歪了 居中 播放键 图标 偏移 off-center play icon geometry`
- **核心直觉**：数学坐标完全居中的不对称图形（如三角形 `▶`、圆形字母 `O`），**人眼看起来往往是歪的**，必须按视觉重心微调 1–4px。
- **高频位置**：播放按钮右移 2–4px、带图标按钮的左侧 padding 比右侧略小、超大号标题左边微负缩进与正文对齐。
- **提需求时的标准说法**：
  ```text
  给播放图标和带左侧 icon 的胶囊按钮做 optical alignment 微调，让视觉重心而不是纯外接框居中。
  ```

### `t39` concentric radius（同心圆角）

- **来源**：@chenchengpro ｜ **症状触发词**：`圆角 嵌套 缝隙 拐角 nested border radius corner math`
- **核心直觉**：嵌套圆角矩形如果内外用同一个 `border-radius`，拐角处边距会突然变厚显得非常廉价；**严格遵循 `内圆角 = 外圆角 - 内边距`**，边缘弧度立刻如丝般顺滑。
- **极简检验法**：仔细盯住角落里的缝隙，同心圆角的缝隙在四边和转角处处处等宽。
- **提需求时的标准说法**：
  ```text
  修正嵌套卡片和图片容器的 concentric radius：用 CSS 变量按 innerRadius = outerRadius - padding 自动计算内圆角。
  ```

### `t40` tabular numerals（等宽数字）

- **来源**：@chenchengpro ｜ **症状触发词**：`数字抖动 计时器 表格 对齐 jitter counter table monospace`
- **核心直觉**：计时器、实时价格、进度百分比、财务表格里的数字，**只需加一行 `font-variant-numeric: tabular-nums`**，就再也不会左右抽搐，而且列对齐完美工整。
- **多端写法**：CSS `font-variant-numeric: tabular-nums`；SwiftUI `.monospacedDigit()`；Android Compose `fontFeatureSettings = "tnum"`。
- **提需求时的标准说法**：
  ```text
  给所有倒计时、指标数字和表格金额加上 tabular numerals（tabular-nums / monospacedDigit），消除跳动并确保纵向对齐。
  ```

### `t41` information density（信息密度）

- **来源**：@chenchengpro ｜ **症状触发词**：`紧凑 留白 专业工作台 一屏 compact dense pro dashboard`
- **核心直觉**：不是越“极简大留白”就越高级：**营销落地页要低密度讲故事，而每天盯 8 小时的专业工具（IDE/终端/工单台）需要克制而高效的高密度**。
- **好高密度 ≠ 杂乱**：通过强对齐、等宽元数据、弱化边框和清晰视觉层级，让一屏装下 3 倍信息却依然透气好扫读。
- **提需求时的标准说法**：
  ```text
  这是一个高频专业工作台，请提高 information density：压缩无效留白与卡片嵌套，让用户一屏扫完关键状态与操作。
  ```
