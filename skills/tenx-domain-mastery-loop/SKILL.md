---
name: tenx-domain-mastery-loop
description: |
  《如何 10 倍速学习，几乎任何东西》陌生领域快速攻克系统（10x Domain Mastery Loop）。
  完整整理 @yzn_apple（Wangwang Yang）长文核心方法论、结构可视化图谱与纯标准库「原子概念库」CLI。
  核心体系：用马斯克「语义树（先树干主枝后树叶）」替代线性抠细节，用「问题导向实战闭环」替代应试理解思维，
  以「概念（必要性+准确性）× 关系（分类/比较/因果相关）× 流程（陈述性→程序性转化）」搭建知识网络，
  并通过「自上而下搭框架 → AI 辅助 3–5 轮递归费曼 → 含 AI 回复后主动检索（老教授绿茶法则）→ 实践反馈与每日/每周维护原子概念目录」
  加速知识网络从无到有、由粗变精。
---

# 如何 10 倍速掌握陌生领域：语义树 × AI 递归 × 原子概念实战系统 (10x Domain Mastery Loop)

> **核心破局结论**：很多人想转行、做副业、学 AI 却长期困在原地，并不是理解得慢，而是犯了两个根本错误——**① 一上来就抠树叶细节而没有语义树结构；② 沿用学校“理解知识点就结束”的应试习惯，而不是为了解决真实问题去使用知识。**
>
> **成人真正高效的学习回路**：`遇到问题 → 针对性学习 → 行动并获取反馈 → 修正认知 → 再次行动`（不要为了学习而寻找问题，而要为了解决问题去学习）。

![如何10倍速学习封面](assets/images/00_cover.jpg)

---

## 一、学习一个陌生领域，本质上在学哪三样东西？

衡量新手与专家的标尺从来不是“在这个领域待了几年”，而是**大脑里的知识网络是否清晰**。任何领域都可抽象为 3 个基本要素：

| 要素 | 核心定义与评判标准 | 对学习与实战的意义 |
| :--- | :--- | :--- |
| **1. 概念（思考工具）** | 好概念必须同时满足：**① 必要性**（有独立存在价值）；**② 准确性**（描述清晰、尽量零歧义） | 学习 = 对大脑概念做**新增 / 更新 / 删除**；实践 = 调用已有概念 |
| **2. 关系（织就网络）** | 从三大透镜建立连接：**① 分类关系**（从属/同属/相交）；**② 比较关系**（大小/异同/并列/递进）；**③ 因果与相关**（因果/相关/无关） | 把孤立知识点织成能解释世界的知识网络 |
| **3. 流程（落地行动）** | 完成从**陈述性知识**（Declarative：知道是什么）到**程序性知识**（Procedural：知道如何去做）的转化 | 围绕目标有序组织知识与行动（懂高中物理 $\neq$ 能当电工） |

![陌生领域知识网络架构：语义树与三要素](assets/images/01_semantic_tree_and_3_elements.svg)

---

## 二、4 步 10 倍速攻克任意陌生领域闭环

想把掌握速度提 10 倍，只需加速两件事：**让知识网络从无到有** + **在实践中让网络由粗变精**。

| 阶段 | 核心执行方法 | AI 时代关键增效规则 |
| :--- | :--- | :--- |
| **Step 1 · 自上而下** | 围绕明确目标（学 AI / 转产品 / 做副业）建初始框架：① 通读 1 本最经典教材；或 ② 让 AI 识别核心概念与关系 | 唯一核心目的：**确定优先学哪些主干知识**，绝不从第一个碰到的细节盲目啃起 |
| **Step 2 · 递归学习（3–5 轮）** | 借用编程「递归」思路，把上一轮解释作为下一轮起点：`理解概念 → 用自己的语言解释 → 发现偏差 → 修正理解 → 再次解释` | 每轮把**自己写好的理解**发给 AI 帮挑偏差和漏洞，经 **3–5 轮**即可把模糊概念压实 |
| **Step 3 · 主动检索（老教授绿茶法则）** | 学前先写已有理解（预习）；读完书、听完课立刻合书默写或口述两问：**① 它主要讲了什么？② 对我最重要的两点是什么？** | **AI 聊天防盲看铁律**：先自己回忆再让 AI 纠偏；把每段 AI 长回复当文章读，读完立刻口述两问，避免陷入无休止翻聊天记录 |
| **Step 4 · 实践反馈与「原子概念」目录** | 选一个真实问题动手解决，用实践暴露隐性理解偏差 | 建专门目录 **`原子概念`**：① **每日晚间**更新当天发现有偏差的概念；② **每周/每月**系统梳理重构核心知识网络 |

![4步10倍速攻克陌生领域闭环](assets/images/02_4stage_10x_mastery_loop.svg)

---

## 三、本地语义树拆解、AI 递归费曼与「原子概念库」CLI（纯标准库，支持 `--json`）

脚本路径：[scripts/tenx_mastery_cli.py](scripts/tenx_mastery_cli.py)

```bash
# 1. 为任意陌生领域生成「自上而下语义树 + 三大关系透镜」AI 提问模板（Step 1）
python3 scripts/tenx_mastery_cli.py domain-tree \
  --domain "AI 产品经理" \
  --real-problem "从 0 到 1 规划并上线一个 AI 个人知识库 MVP" --json

# 2. 生成第 N 轮（1–5 轮）「AI 递归费曼纠偏」提示词（先交自己的解释，禁止 AI 替答）（Step 2）
python3 scripts/tenx_mastery_cli.py recursive-prompt \
  --concept "陈述性知识与程序性知识" \
  --round 1 \
  --my-explanation "陈述性知识是背下来的定义，程序性知识是真干活时的操作步骤" --json

# 3. 读完书/文章/AI 长回复后执行「两问主动检索卡」自检（Step 3）
python3 scripts/tenx_mastery_cli.py recall-check \
  --source-title "与 AI 讨论 RAG 召回率优化" \
  --main-point "召回率瓶颈常出在切块粒度与混合检索权重，而非单纯换大模型" \
  --top-two "1.先做语义+BM25混合检索;2.用真实badcase建立回归评估集" \
  --next-action "今天下午抽取 30 条线上失败 query 跑一遍 BM25 对比实验" --json

# 4. 维护本地「原子概念」目录（新增/修订版本记录 + 每日/每周复盘清单）（Step 4）
python3 scripts/tenx_mastery_cli.py atomic-concept \
  --dir /tmp/atomic_concepts \
  --action upsert \
  --name "语义树" \
  --necessity "区分主干原理与枝叶细节，防止陷入无抓手的细节泥潭" \
  --definition "将陌生领域按基础原理(树干)→核心模块(主枝)→具体细节(树叶)分层组织的认知结构" \
  --relations "分类:认知结构; 比较:优于线性逐页啃书; 因果:无树干则树叶无处依附易遗忘" \
  --revision-note "实战中发现先用 AI 抽核心概念和因果关系比纯看目录快 3 倍" --json

# 5. 将静态概念转化为「问题 → 学习 → 行动 → 反馈 → 修正」程序性行动清单
python3 scripts/tenx_mastery_cli.py convert-procedural \
  --concept "主动检索（Active Recall）" \
  --goal "彻底戒掉看完 AI 回复转头就忘、反复翻聊天记录的坏习惯" --json
```

---

## 四、深入参考文档与结构图谱

- **全文完整深度架构手册（含马斯克语义树、老教授绿茶故事与四步闭环详解）**：[references/10x-learning-architecture-handbook.md](references/10x-learning-architecture-handbook.md)
- **AI 协作 Prompt 模板集与「原子概念」目录规范**：[references/ai-prompts-and-atomic-concept-templates.md](references/ai-prompts-and-atomic-concept-templates.md)
- **封面与 2 张知识结构可视化架构图说明**：[references/visual-architecture-guide.md](references/visual-architecture-guide.md)

---

## 原始出处

- **作者**：`@yzn_apple`（Wangwang Yang）
- **原推文**：[x.com/yzn_apple/status/2137754490514370964](https://x.com/yzn_apple/status/2137754490514370964)
- **原文长文**：[《如何10倍速学习，几乎任何东西》](https://x.com/i/article/2137750597470392320)
