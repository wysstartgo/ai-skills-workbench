---
name: openmaic-courseware
description: Use when converting a textbook chapter, STEM concept, or local PDF into a pure-offline, zero-CDN, single-file HTML5 interactive classroom (离线互动课件) with real-time Canvas physics/science simulation, 3-level parameter tuning challenges, 4-persona classroom discussion, auto-graded quizzes, Node.js automated quality checks, batch generation via WorkBuddy/CodeBuddy, or headless 2K demo video recording.
---

# 纯离线互动课件制作技能（`openmaic-courseware`）

本技能整合子布AI（`@wena93705272064`）的 48 小时实战复盘《把课本里的物理电路图做活了：用 WorkBuddy 3 分钟出一节离线互动课（附 5 个真坑和 Skill）》全部正文、6 张高清界面/账单/避坑对照图，并配套可直接运行的 Node.js 自动质检脚本 `scripts/verify_courseware.mjs`。

核心目标：把需要搭服务器、配 API Key、烧 Token 且断网打不开的重型 AI 课堂，拆成**像 PPT 一样拷进 U 盘、教室触控大屏断网双击秒开的单文件 HTML5 互动课**（实测《欧姆定律》仅 **96 KB / 2,124 行**，批量生产单课约 **¥0.2–0.3**、耗时 **3–4 分钟**）。

![把物理课本做活了：3 分钟 3 毛钱出离线互动课封面](assets/images/01-cover-offline-physics-courseware.jpg)

## 五大必选模块（缺一不可）

生成的单文件 HTML 必须完整落地以下五大互动模块，并采用适配教室触控大屏的三栏布局（左栏常驻黑底公式卡+学习目标、中栏互动舞台、右栏多角色课堂讨论）：

1. **AI 分步微课 + 原生中文语音**：按「情境 → 探究 → 公式 → 易错」分步讲解，调用浏览器原生 `window.speechSynthesis`（`zh-CN`）朗读，断网可用；
2. **Canvas 实时虚拟实验台**：**绝不做静态换皮 PPT**，必须由真实数学/物理公式驱动——含 **2–4 个可拖动滑块 + 实时 Canvas 动画 + 动态坐标曲线（如 `I-U` 曲线带当前红点）+ 6 格实时数据仪表盘 + 实验数据记录表（一键生成结论/清空）**；
3. **三关递进调参闯关小游戏**：学生先用公式心算目标参数，再拖动滑块把仪表指针调入绿色靶区，即时评星（最高 9 星）并解锁称号；
4. **4 角色离线课堂讨论面板**：内置离线预设圆桌对话与快捷追问芯片（如授课教师、学习助手、专门替学生问出考场第一大坑的「阿哲」、总结同学「思思」），并在顶栏预留**可选 API 设置弹窗**，联网可进阶、断网也能完整演练；
5. **5 道自动批改随堂测验与电子勋章**：覆盖高频考场易错点，逐题校验公式与标准答案零出错，交卷即时判分解析并颁发勋章。

## 四条不可违背的硬性红线

1. **100% 单文件纯离线、零外链**：所有 HTML/CSS/JS/SVG 全部内联在同一 `.html` 文件中，**严禁引入任何外部 CDN、外网图片或在线字体链接**（如 Google Fonts、unpkg、jsdelivr），确保教室断网秒开。
2. **一屏全览零滚动 & 防穿帮**：
   - 所有 Canvas 容器必须加 `overflow: hidden` 与 `object-fit: contain`，明确网格包裹层级，确保**实验舞台、操作按钮、全部滑块与曲线在一屏内完整可见，绝不把滑块挤到折叠线外**；
   - 绘制半圆/圆弧仪表盘时**严格保证 `endAngle > startAngle`**（推荐顺时针区间 `0.82 * Math.PI` → `2.18 * Math.PI`），严禁传负终止角（如 `-0.16π`）导致圆弧绕底画满怪圆并被裁切。
3. **学科公式与标准答案零差错**：物理/数学/化学等学科常量、单位换算、推导过程与 5 道测验题答案必须逐条验算核对，并在公式卡显式标出高频易错概念（如“三个同一：同一段导体、同一时刻、同一套单位；R 由导体本身决定，与 U、I 无关”）。
4. **机器质检 + 人眼实操双验收**：生成后立即执行自动化校验脚本确认零 JS 报错与零外链，再**必须在浏览器中双击打开、逐个拖动滑块与通关表盘做人眼验收**（机器全绿不代表无视觉穿帮）。

## 标准生成与验收流程

1. **确定输入与模型策略**：接收教材章节名（如「人教版九年级物理·欧姆定律」）或本地 PDF 片段；若通过 CLI/WorkBuddy 批产，**强制加 `--max-turns 8`（复杂课题最多 10）**防模型自我打磨烧光积分，Windows 环境务必将所有 CLI 参数前置、多行提示词走 `stdin` 管道传入。
2. **编写单文件离线 HTML**：按三栏大屏布局与五大模块规范一次输出完整 `.html` 文件，并严守 `endAngle > startAngle` 与一屏全览约束。
3. **运行自动化质检脚本**：
   ```bash
   node scripts/verify_courseware.mjs <生成的课件.html>
   ```
   若任一检查项失败，把精准报错回传并定点修复，直至全部通过。
4. **人工浏览器双击实操验收**：断网/离线打开检查——表盘圆弧是否顺时针正常、3 个滑块是否一屏可见、曲线红点与 6 格仪表是否同步跳动、三关调参是否能正常亮三星。
5. **可选导出 2K 演示视频**：需要短视频传播时，按 [references/five-pitfalls-and-2k-recording.md](references/five-pitfalls-and-2k-recording.md) 的无头浏览器 + FFmpeg 配方导出 `2560×1440` 30fps `CRF 14` 成片，并采用电脑网页端直传避免微信二次压糊。

## 专题参考文档与工具脚本

| 文件 | 涵盖内容 |
| :--- | :--- |
| [scripts/verify_courseware.mjs](scripts/verify_courseware.mjs) | **零依赖 Node.js 自动质检脚本**：校验零外部 HTTP(S) 资源/CDN/字体链接、提取 `<script>` 用 `vm.Script` 查 JS 语法零报错、检测 `<canvas>` 与五大模块关键词及圆弧负角度风险。 |
| [references/ui-layout-and-five-modules.md](references/ui-layout-and-five-modules.md) | **三栏大屏 UI 蓝图与《欧姆定律》96 KB 样板全拆解**：左栏黑底公式速查卡、中栏实时电路+6 格仪表+I-U 曲线+数据记录表、三关调参表盘（0.400 A 靶区）、4 角色圆桌讨论与随堂测验细节（附 3 张实景高清大图）。 |
| [references/batch-workbench-and-cost-guide.md](references/batch-workbench-and-cost-guide.md) | **三档模型盲测账单与本地批产工作台**：`hy4-flash-free` / `deepseek-v4.1-flash` / `glm-5.3` 14 倍差价全表、`generate_courseware.py` 三道护栏与 3 条常用命令、原版一键建 Skill 提示词。 |
| [references/five-pitfalls-and-2k-recording.md](references/five-pitfalls-and-2k-recording.md) | **48 小时 5 个真坑实录与纯代码 2K 录屏配方**：Windows `.cmd` 换行截断、不限轮次烧 352 积分、表盘 `-0.16π` 与按钮挤飞滑块前后对照、2K 1.5x 超采样 `CRF 14` 抗平台二压方案、面向老师/家长的去黑话改写对照表。 |
