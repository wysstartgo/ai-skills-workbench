---
name: gemini-notebook-visual-studio
description: Gemini Notebook（原 NotebookLM，接入 Nano Banana 3）全模态视觉化创作工作流。把 1 份纯文字笔记、英文长文、X 文章、研报或带字幕 YouTube 视频一键变成 5 种高级中文视觉成品（杂志级高密度信息图、交互式思维导图、防踩坑流程图、Nano Banana 3 多页原生漫画与按页 Revise 修订、带配音的动态解说视频概览），内置完整 8 套提示词模板、200 字角色卡机制、单源锁定防串味工作台设法、Google AI Free/Plus/Pro 权益限额对照及自动化脚本。当用户说「用 Gemini Notebook / NotebookLM 出图」「长文转信息图/漫画/解说视频」「把文章变成杂志图解或连载漫画」「NotebookLM Studio 怎么写提示词」时使用。
---

# Gemini Notebook 高级视觉化工作流（1 份笔记 × 5 种视觉 × 8 套模板）

> 核心理念：**接入 Nano Banana 3 后，Gemini Notebook（`https://notebooklm.google.com`）已从单纯的阅读摘要工具升级为「文档 → 杂志级中文图解 / 思维导图 / 防踩坑流程图 / 多页连载漫画 / 带配音动态解说视频」的全模态视觉工坊。**

本 Skill 完整整理了从 **30 秒防串味工作台设置**、**五大视觉模块分步实操**、**8 套开箱即抄提示词模板**（外加 200 字角色卡与漫画单页 Revise 修订模板）到 **Google AI Pro 算力省流与复盘闭环** 的全套方法论，并配备辅助脚本 [scripts/notebook_visual_kit.py](scripts/notebook_visual_kit.py) 用于长文预处理与参数化输出提示词。

---

## 一、30 秒把工作台设好（出图不串味、不跑偏的四步前序）

在右侧 Studio 面板点击任何视觉生成按钮前，先严格完成以下 4 步：

1. **稳妥导入源材料**
   - 左栏点击 **「+ 添加来源」**（支持 PDF、Markdown、Word、网页、图片、音频及带字幕的公开 YouTube 链接；单来源上限 **50 万字词**，本地单文件上限 **200 MB**；无现成资料可用左栏 `Web / Fast Research` 搜网导入）。
   - **X 长文防丢坑**：直接贴 X 新链接有时会抓取不全，建议将正文复制存为 `.md` / `.txt` 或导出 PDF 后本地上传（或用 `scripts/notebook_visual_kit.py prepare` 先按章节清洗整理）。
2. **单源勾选 + 关闭网页搜索（防串味双锁）**
   - 在左栏 **仅勾选目标这一篇来源**（生成特定输出时可额外配大纲笔记或角色卡）。
   - 若只想让推理严格围绕已选文档回答，顺手在聊天框 **关闭网页搜索**（生成的信息图、漫画等仍可能存在细节误差，成图后务必核对）。
3. **中栏 `[1][2]` 引用溯源核对**
   - 先在中间对话区输入指令提炼文章主干（例如以 Dan Koe 长文《How to fix your entire life in 1 day》为例，提炼「底层逻辑、1 天重启协议、人生游戏化 6 要素」）。
   - 点击回答内的 `[1]`、`[2]` 编号直接跳回左栏原文位置，核对是否存在理解偏差（注：文档极短时引用可能直接指向整份文档）。
4. **「保存为笔记（Save to note）」固化骨架**
   - 大纲理顺后点击 **「保存为笔记（Save to note）」**，它会自动出现在左栏「来源」区（注：老版留在 Studio 栏的旧笔记仍需手动转为来源）。后续出图时 **只勾这份精炼笔记**，右侧 Studio 就会严格沿着这套骨架生成，大幅减少噪声与废话。

> 完整图文流程拆解与工作台截图指引见 [references/01-workspace-and-studio-workflow.md](references/01-workspace-and-studio-workflow.md)。

---

## 二、5 大视觉板块 × 8 套模板快速路由

右侧 Studio 面板共 **9 大工具**（音频概览、演示文稿、视频概览、思维导图、报告、闪卡、测验、信息图、漫画）。下表列出最核心的 5 种视觉化产出及对应的模板选型：

| 视觉板块 | 对应 Studio 工具 | 适用内容 | 内置提示词模板（8 套核心 + 2 套辅助） |
| --- | --- | --- | --- |
| **1. 中文结构信息图** | `信息图`（选中文简体） | 几千字长文、英文深文、工作汇报压缩成一图秒懂 | **模板 1**：杂志级高密度结构图解（瑞士网格、`#F6F5F0` 暖白 + `#1A1D21` 炭黑 + `#FF4D2D` 国际橙，单条 ≤18 字） |
| **2. 交互式思维导图** | `思维导图` | 先快速把长文拆成可逐级点击展开的树状知识结构 | 直接点击生成后在中栏按节点逐支追问展开 |
| **3. 防踩坑流程图** | `信息图`（勾选梳理后的步骤笔记） | 带先后顺序的方法论、工具教程、操作避坑清单 | **模板 2**：科技蓝图白板防踩坑流程图（深蓝实线正常流 + 红虚线感叹号标避坑雷区，动作词开头） |
| **4. Nano Banana 3 原生连载漫画** | `漫画`（选中文简体 + 横/纵向 + 1 页/中/长） | 把硬核理论、避坑对比或读书笔记改成高完读率连环画 | **模板 3**：RPG 闯关奇幻冒险风（横向 · 画风选「奇幻」）<br>**模板 4**：高对比冷暖撞色反差拆解风（横向 · 画风选「默认」）<br>**模板 5**：无边框水彩专栏长卷风（纵向 · 画风选「水彩」，末页带可保存海报总结卡）<br>配套：**200 字角色与画风设定卡** + **单页 Revise 精准纠错模板** |
| **5. 动态解说视频（双框分离）** | `视频概览`（必开「检查制作者备注」） | 带中文配音与动态图表的短视频，适合 X/公众号/汇报传播 | **模板 6（方案 A）**：Vox 编辑部剪纸拼贴风（Custom 框 + 内容聚焦框）<br>**模板 7（方案 B）**：科技极简暗黑 / 发布会动态风（Custom 框 + 内容聚焦框）<br>**模板 8（方案 C）**：Kurzgesagt 高饱和几何隐喻科普风（Custom 框 + 内容聚焦框） |

> 所有 **8 套完整提示词全文 + 角色卡 + Revise 纠错模板 + 官方参数表** 位于 [references/02-eight-visual-prompt-templates.md](references/02-eight-visual-prompt-templates.md)。

---

## 三、关键高阶技巧（省算力、保一致、可修订）

1. **漫画先理脚本、再加 200 字角色卡、错字单页 Revise**
   - 先在中栏让 AI 按原文真实章节（如 Dan Koe 全文 I–VII 共 7 章）对齐分镜脚本，再粘贴到「描述您要创作的漫画」框（选「中」或「长」时最终页数随内容略有浮动；选「1 页」为单页模式）。
   - 上传一篇约 200 字的 `角色与画风设定.md`（锁定主角外貌、发型、标志性单品配色与画风），生成时**同时勾选「角色卡 + 目标文章」**（注：可显着稳定风格与辨识度，但角色细节仍可能存在轻度变化）。
   - 哪一页出现错字或道具错误，无需整套重抽：直接停在该页点击 **Revise（修改）**，用 `【位置】【原问题】【修改为】【要求】` 模板定向修正。
2. **动态视频「双框严格分离」+ 必开「检查制作者备注（Producer notes）」**
   - **Custom 视觉风格框（点击「自定义」填入）**：**只写纯粹的画面视觉描述**（画风、HEX 配色、纸张/玻璃材质、几何元素、字幕字体），**绝对不要混入剧情内容**。
   - **内容聚焦框（自定义主题）**：**专门写讲什么、从哪个钩子切入、重点拆哪几块、讲给谁听**。
   - 生成前务必打开底部开关 **「检查制作者备注（Producer notes）」**：先让系统生成口播与画面草稿大纲，确认并微调脚本后再真正渲染成片，避免反复重生成白烧 Pro 每 5 小时滚动算力池。
3. **跨长文日常闭环与免费/Pro 权益最大化**
   - 遇到英文长文、行业研报或带字幕的 YouTube 长访谈，统一沉淀进专题笔记本：周一到周五攒笔记，周末用 **音频概览（深度探讨）** 生成双人播客磨耳朵，搭配 **闪卡 + 测验** 查漏补缺。
   - 完整额度对照（Free 50 源 / Plus 100 源 / Pro 300 源、每 5 小时算力刷新机制）与 Antigravity / MCP 自动化能力边界详见 [references/03-notebooklm-quotas-and-automation.md](references/03-notebooklm-quotas-and-automation.md)。

---

## 四、实用命令行工具（可选加速）

本 Skill 自带纯 Python 3 脚本 [scripts/notebook_visual_kit.py](scripts/notebook_visual_kit.py)（零外部依赖）：

```bash
# 1. 列出全部 8 套核心模板与 2 套辅助模板编号
python3 <skill目录>/scripts/notebook_visual_kit.py list

# 2. 按用户主题直接渲染某套模板（自动拆分视频双框内容）
python3 <skill目录>/scripts/notebook_visual_kit.py render \
  --template video-vox \
  --topic "Dan Koe：如何用 1 天重启人生与人生游戏化系统" \
  --focus "痛点提问开篇，拆透底层身份认同、1天重启协议与6要素游戏化" \
  --pages 7

# 3. 预处理长文 / X 粘贴文本为干净 Markdown 源（统计词数、提取章节、生成 Step 0 大纲提示词）
python3 <skill目录>/scripts/notebook_visual_kit.py prepare \
  --input ./raw_article.txt --out ./source_clean.md
```

> 若当前 Agent 环境已连接 `notebooklm` MCP 服务（`manage_notebook` / `manage_source` / `generate_artifact`），在创建笔记本与导入来源阶段可直接调用 MCP；针对 Nano Banana 3 原生多页漫画及自定义双框视频等仅在最新 Web UI 开放的特性，建议按本 Skill 生成提示词后在 `https://notebooklm.google.com` 执行可视化渲染。

---

## 五、参考文档与随包资产导航

- **工作台 4 步设置与 5 大板块操作细节**：[references/01-workspace-and-studio-workflow.md](references/01-workspace-and-studio-workflow.md)
- **完整 8 套高阶提示词模板 + 角色卡 + Revise 模板**：[references/02-eight-visual-prompt-templates.md](references/02-eight-visual-prompt-templates.md)
- **Free/Plus/Pro 额度、学习闭环与 MCP 边界说明**：[references/03-notebooklm-quotas-and-automation.md](references/03-notebooklm-quotas-and-automation.md)
- **预处理与模板渲染 CLI**：[scripts/notebook_visual_kit.py](scripts/notebook_visual_kit.py)
- **全套实拍截图与 3 段演示视频故事板索引**：[assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
