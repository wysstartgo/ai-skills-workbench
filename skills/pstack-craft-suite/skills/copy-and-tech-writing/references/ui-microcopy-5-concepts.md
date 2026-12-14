# 界面文案与微文案 5 个核心概念详解

完整收录 `craft-69` 分类 06（Copy & Microcopy）全部 5 个界面文案打磨概念，与去 AI 味（unslop）及技术写作规范协同使用。

## 06 界面文案与微文案（Copy & Microcopy · 5 词）

| 编号 | 英文术语 | 中文名 | 常见症状关键词 | 一句话核心 |
| :--- | :--- | :--- | :--- | :--- |
| `t42` | **microcopy** | 微文案 | 焦虑 / 扣费 / 隐私 | Short reassurance right where hesitation happens |
| `t43` | **verb-first labels** | 动词前置标签 | 确定 / 取消 / 按钮文案 | Name buttons after the exact action they perform |
| `t44` | **one verb per action** | 一动一词 | 移除 / 删除 / 归档 | Use one consistent verb for the same operation |
| `t45` | **let the layout explain** | 用布局自解释 | 说明书 / 废话 / 缩略图 | Show structure visually instead of writing paragraphs |
| `t46` | **front-loading** | 核心信息前置 | 扫读 / 标题 / 前缀 | Put the deciding words at the very start |

### `t42` microcopy（微文案）

- **来源**：@chenchengpro ｜ **症状触发词**：`焦虑 扣费 隐私 转化 提示 anxiety billing trust helper text`
- **核心直觉**：藏在按钮下方、输入框占位、报错条里短短 5–12 个字，专门在**用户犹豫的那半秒精准拆掉心理顾虑**。
- **最高 ROI 场景**：要手机号（说明“仅用于安全验证，不发营销短信”）、绑卡试用（说明“14 天内不会扣费，到期前 3 天邮件提醒”）。
- **提需求时的标准说法**：
  ```text
  打磨注册和支付按钮周围的 microcopy：用一句话提前回答用户最担心的扣费、隐私和可逆性问题。
  ```

### `t43` verb-first labels（动词前置标签）

- **来源**：@chenchengpro ｜ **症状触发词**：`确定 取消 按钮文案 歧义 ok cancel action button clear`
- **核心直觉**：用户不读弹窗正文，只扫按钮。**把具体动词放按钮第一位**（如「丢弃草稿」「退出登录」），永远不要用含糊的「是 / 否 / 确定」。
- **灾难经典**：标题问“是否取消本次预订？”，下面两个按钮写着 `[取消] [确定]`，到底哪个才是取消预订？
- **提需求时的标准说法**：
  ```text
  把所有确认弹窗里的“确定/取消/是/否”改成 verb-first labels（如「丢弃更改」「继续编辑」），不看正文也能秒懂后果。
  ```

### `t44` one verb per action（一动一词）

- **来源**：@chenchengpro ｜ **症状触发词**：`移除 删除 归档 混用 词典 remove delete archive consistent`
- **核心直觉**：在整套产品里，**一种语义只用唯一一个动词，不要随手换近义词**，否则用户会怀疑“移除、删除、清理”是不是有隐藏区别。
- **经典词表**：`删除` = 永久销毁；`移除` = 仅解除关联（对象本身还在）；`归档` = 隐藏但随时可找回。
- **提需求时的标准说法**：
  ```text
  建立产品动词词表并落实 one verb per action：严格区分“移除（解绑）”与“删除（销毁）”，全站统一不混用。
  ```

### `t45` let the layout explain（用布局自解释）

- **来源**：@chenchengpro ｜ **症状触发词**：`说明书 废话 缩略图 预览 wall of text visual preview`
- **核心直觉**：如果你发现界面必须写三行灰字解释“怎么用”，**通常不是文案写得不够好，而是布局和可视化没做好**。
- **神级示范**：选“侧边栏在左/右”或“深色/浅色”时，放两张迷你线框缩略图，0 个解释字，0.2 秒全懂。
- **提需求时的标准说法**：
  ```text
  遵循 let the layout explain：删掉长段帮助说明，把抽象的布局/外观下拉框改成带实时迷你线框图的可视化单选卡片。
  ```

### `t46` front-loading（核心信息前置）

- **来源**：@chenchengpro ｜ **症状触发词**：`扫读 标题 前缀 通知 scan headline first words`
- **核心直觉**：用户在屏幕上按 **F 型扫读**，往往只瞄每行最左边的 2–4 个词。把**结论、状态和关键词顶到最前面**，废话一律砍掉。
- **立改示例**：“关于您昨日提交的付款申请现已审核失败” → **「付款失败：银行卡余额不足（工单 #402）」**。
- **提需求时的标准说法**：
  ```text
  用 front-loading 重写这批通知标题和菜单项：把状态/动作关键词放到前 4 个字里，去掉“关于/点击此处/请您”等无效前缀。
  ```
