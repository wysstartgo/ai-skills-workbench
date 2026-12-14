# 三档模型成本账单、批产工作台设计与 Skill 启动提示词

本文档完整收录子布AI（`@wena93705272064`）对一线教师痛点的调研、WorkBuddy（CodeBuddy）三档模型同题盲测账单、批量生产脚本架构及可直接投喂给任意 AI Agent 的原版提示词。

---

## 一、一线需求背景与三档模型盲测账单（14 倍差价）

![一线教师调研与 WorkBuddy 三档模型同题盲测账单](../assets/images/03-teacher-survey-and-model-cost.jpg)

- **一线真实痛点**：
  - 3,400+ 留言热帖中大量教师高呼「有偿求按人教版/沪科版做好的初中物理交互课件」；
  - 重型开源 AI 课堂（如 4.4 万星 OpenMAIC）最高 677 赞热评劝退原因：**要搭服务器、配 API Key、充额度烧 Token，教室触控大屏断网直接废掉**；
  - 98 赞共鸣大实话：让一线老师自己学 AI 写公开课课件，难度不亚于 60 年代学用电脑。
- **同题盲测条件**：统一课题《牛顿第二定律（F = ma）》，所有成品均通过 Node.js 零 JS 报错、零外网链接、五大模块齐全校验：

| 模型档位 | 实测模型 ID | 成品规模 | 视觉组件 | 实测积分消耗 | 换算单课成本（Pro ¥70/约2,000积分） | 推荐用途 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **免费档（默认）** | `hy4-flash-free` | 56 KB / 1,113 行 | 3 个 Canvas 舞台 | **0.00 积分** | **¥0** | 0 成本试水、日常打样 |
| **性价比档（主推）** | `deepseek-v4.1-flash` | 116 KB / 2,592 行 | 3 Canvas + 7 SVG | 不限轮次 24.94 积分；**加 `--max-turns 8` 约 5–8 积分** | **约 ¥0.2–0.3 / 节** | 批量跑整册教材（月产 200+ 节）、商业交付 |
| **旗舰档（赛课）** | `glm-5.3` | 115 KB / 2,009 行 | 3 Canvas + 30 SVG | 不限轮次高达 **352.27 积分** | 不限轮 ¥12.3（**控轮次约 ¥1.5–3**） | 公开课、赛课大屏镇场（务必卡死轮次） |

> **选型结论**：先用免费档 `hy4-flash-free` 零成本跑通样板；要批量做一整册（如 60 节）开月度 Pro（¥70），锁死 `deepseek-v4.1-flash` + `--max-turns 8`，单课不到 3 毛钱（对比传统外包 ¥3,000/节等两周）。

---

## 二、本地批产脚本（`generate_courseware.py`）三道核心护栏

挂机批产整册教材时，脚本层必须加上以下三道工程护栏：

1. **前置 CLI 参数 + `stdin` 管道传多行提示词 + 锁死轮次**：
   - 必须把 `--model`、`--max-turns 8`、`--permission-mode bypassPermissions` 全放在命令前部，多行提示词走 `stdin` 传入（彻底避开 Windows `.cmd` 批处理遇换行截断后续参数的坑）。
2. **产出即过 Node.js 自动化质检**：
   - 每吐出一份 HTML 立即调用 `node scripts/verify_courseware.mjs <file.html>` 扫描 JS 语法、零外链、Canvas 与五大模块；
3. **自动自愈修补 + CSV 成本记账**：
   - 若质检失败，将具体报错自动塞回原会话让模型定点修一轮；全部绿灯后自动把耗时（如《欧姆定律》端到端 `226.76s` / 96.2 KB / 2,124 行）和积分消耗写入 CSV 账本。

### 3 条典型批产命令形态

```bash
# 1. 单知识点跑一节（主推 DeepSeek + 控 8 轮）
python generate_courseware.py --topic "人教版九年级物理·欧姆定律" --tier pro --max-turns 8

# 2. 直接输入本地教材 PDF 抽取章节生成互动课堂
python generate_courseware.py --pdf "D:\教材\初中物理.pdf" --topic "第7章 力" --tier pro

# 3. 整册目录挂机批量生产（自动质检 + 自动记账）
python generate_courseware.py --batch chapters_example.txt --tier pro --max-turns 8
```

---

## 三、原版一键创建 Skill 启动提示词（可直接投喂任意 Agent）

若需要在全新的 WorkBuddy、Claude Code、Codex 或 Antigravity 环境中一键初始化本规范，可直接复制以下原话：

```text
请帮我创建一个可复用的本地 Skill，名称为 openmaic-courseware，用来把指定教材章节或本地 PDF 转换成「纯离线、零外网依赖、双击即用」的单文件 HTML5 互动课堂。

硬性红线：
1. 100% 单文件内联 HTML/CSS/JS，严禁引入任何外部 CDN 或字体链接，确保断网秒开。
2. 绝不做静态换皮 PPT，必须包含 Canvas 实时仿真实验（2–4 个可拖动滑块 + 实时动画 + 动态坐标曲线 + 6 格数据仪表盘），并保证实验台和滑块一屏全览零滚动。
3. 必须完整落地五大模块：AI 分步微课与浏览器原生中文语音、Canvas 虚拟实验台、三关递进调参闯关小游戏、4 角色离线课堂讨论面板（预留可选 API 设置弹窗）、5 道自动批改随堂测验与电子勋章。
4. 防穿帮规范：所有 Canvas 容器加 overflow:hidden 与 object-fit:contain；绘制圆弧仪表盘时严格保证 endAngle > startAngle，禁止负角度反向画满整圆。
5. 生成完毕后自动用 Node.js 校验 JS 语法零报错与零外链，再输出一节《人教版九年级物理·欧姆定律》跑一遍端到端验收。
```
