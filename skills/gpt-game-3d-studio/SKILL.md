---
name: gpt-game-3d-studio
description: "GPT Game 3D Studio 7.0 完整实战套装（含 @HaileyAILabs《拾迹之旅》13 章 3D 游戏制作教程、27 条编号实操提示词、全套 13 章模板/CSV/Playwright 脚本、Tripo MCP 建模与 9.5 分双评审门禁、60 秒宣传片与 21 张图卡）。从一句创意出发完成剧本、概念图、3D 资产整合、Three.js 实现、浏览器自动试玩、实机预告剪辑与独立双评审交付。"
---

# GPT Game 3D Studio 7.0 — 一个人 + GPT-6.3 制作高质量 3D 游戏完整实战套装

![一个人 + GPT-6.3 从零做一款 3D 游戏：《拾迹之旅》实战教程（附完整 Skill）](assets/images/00_cover.jpg)

> **一体化整合说明**：本技能完整保留开源仓库 [`lhlGitHub/gpt-game-3d-studio`](https://github.com/lhlGitHub/gpt-game-3d-studio)（v7.0.0）全部核心代码、16 篇原生规范、18 个可执行自动化/录制/评审脚本、Three.js 飞行与三套离散机制模板，并无缝合入 **Hailey（`@HaileyAILabs`）** 发布的《拾迹之旅》**13 章全流程实操教程**、**27 条按章编号复制即用提示词**、**13 章完整附件包**（`PROJECT.md`/`ART.md`/`ASSETS.csv`/关卡交接表/画面检查表/声音清单/Playwright 复测脚本/9 项双评审表/37 镜剪辑表/道具定稿与实机对照）以及 **21 张高清教程图卡 + 5 段实机/转台/宣传片 MP4 视频**。

## 来源与溯源清单

| 来源模块 | 作者 / 维护者 | 链接 | 内容摘要 |
| --- | --- | --- | --- |
| 13 章实战教程长文 | Hailey（`@HaileyAILabs`） | https://x.com/HaileyAILabs/status/2138204237326672101 | 2026-12-30 发布；《一个人 + GPT-6.3，从零制作一款高质量 3D 游戏教程》（X Article `2138124345314570240`，1 封面 + 19 正文图 + 2 段高清视频） |
| 正式上线宣传片推文 | Hailey（`@HaileyAILabs`） | https://x.com/HaileyAILabs/status/2137744294421147965 | 2026-12-29 发布；《拾迹之旅》（TRACEBOUND）60 秒 1080p 实机宣传片《乘浪》与上线介绍 |
| 先导片引用推文 | Hailey（`@HaileyAILabs`） | https://x.com/HaileyAILabs/status/2137472813745451440 | 2026-12-28 发布；45 秒先导片预告 |
| 在线试玩游戏 | 《拾迹之旅》TRACEBOUND | https://tracebound.world/ | 免下载 3D Web 游戏（电脑浏览器 W 划船 / A·D 掌舵 / R 加速）；章节直达：[王宫相认](https://tracebound.world/?trial=echo) · [飞瀑峡谷](https://tracebound.world/?trial=gorge) |
| 官方开源 Skill 仓库 | `lhlGitHub/gpt-game-3d-studio` | https://github.com/lhlGitHub/gpt-game-3d-studio | GPT Game 3D Studio 7.0.0（MIT 开源代码与文档；含 `setup_studio.py`/`factory.py`/`gate5.py`/`vision5.py`/`film.py` 等 18 个脚本） |
| 13 章教程附件包 | v7.0.0 Release | https://github.com/lhlGitHub/gpt-game-3d-studio/releases/download/v7.0.0/tracebound-tutorial.zip | 含 `13章实操手册.html`、`13章实操指令.md`（27 条提示词）、`技术手记.txt` 及 01–13 章全部模板/样本数据（已解包归档至 `tutorial/`） |

---

## 13 章实操路线与扩展参考导航

| 导航文档 | 适用场景 |
| --- | --- |
| [`references/tracebound-13-chapter-tutorial.md`](references/tracebound-13-chapter-tutorial.md) | 完整阅读 13 章图文+视频+技术手记合一实战手册（从环境搭建、剧本倒推、首段回放、概念图、Tripo MCP 建模、跨关存档、画面调优、分轨配音、Playwright 自动测试、9.5 双评审到 60 秒宣传片剪辑与 Vercel 上线） |
| [`references/prompts-27-playbook.md`](references/prompts-27-playbook.md) | 按 01–13 章顺序直接复制 **27 条编号完整提示词**（将【】内换成你的游戏创意，每次发一条） |
| [`references/media-and-tutorial-index.md`](references/media-and-tutorial-index.md) | 查阅全部 21 张文章配图、5 段 MP4 视频、4 套道具定稿、8 张实机画面诊断对照及 `tutorial/` 目录下全部 CSV/JSON/Playwright 脚本清单 |
| [`README.zh-CN.md`](README.zh-CN.md) | 快速查看 `setup_studio.py` + `factory.py` 安装与机械蛾 36 秒示例试跑命令 |

---

## 官方核心工作流规范（GPT Game 3D Studio 7.0 原文）

先确定玩家做的关键动作、反馈、失败后的恢复方式和结尾。仅请求评估、教程或设计时按该范围回答。实际制作时，主动完成实现、运行、修复和验收。遵循用户已确认的创意、引擎、预算和授权。版本号表示工作流版本。

## 细节打磨，9.5 分以上再返回

最终游戏须按[双评审规则](references/gate5.md)验收。两份独立评审逐项引用实机证据，各自的加权总分和风格、模型、材质、光照、层次、动作、生命感七个分项都至少为 9.5/10，且无阻断。制作人不能冒充第二位评审。未达标先按影响修复并复测。证据不足、授权缺失或无法取得独立判断时如实报告进度，不把候选称为正式成品。允许按用户要求展示原型和诊断。发布 Skill 不等于给模板游戏打分。

## 以《拾迹之旅》为品质参考

创作前读[六项制作与复核要求](references/cinematic.md)，参考[《拾迹之旅》的实机案例](references/tracebound.md)，结合用户指定风格建立独立美术目标。先做玩家机位的概念图，再实现一段真正可操作、可以犯错和恢复的场景。正式制作时将允许复核的目标图放入项目根目录 art-target.png，对照角色动作、前中远景、材质和决策反馈，先修短板再扩关。使用外部引擎时提供等价证据。内置模板用于技术验证，不能直接代表作品质量。

## 一句创意启动

完整制作先读[7.0 制作与适配指南](references/director7.md)。由当前 GPT 负责选型、创作、调用工具、实测和返工，用户无需逐环节补提示。将最关键的动词改成相反动作，检查预期结果是否随之改变。保留原始创意与前后证据在项目内。先验收最难的十几秒，再扩关。每章都要对照目标图和实机。工具无法自动匹配时继续编写专用玩法与回放。按用户授权范围交付，默认仅本地保存游戏和评审材料。

## 选择路径

1. **接续项目**。找出项目规则、稳定版本、启动命令、存档与交付包。检查 pipeline.json、current.json 和工作记录。恢复资产任务后再考虑新提交。用[工具手册](references/tools.md)检查证据与版本。保留现有玩法和引擎。
2. **匹配机制**。先判断是否适用连续飞行或自定义决策图，再读取[生产线](references/factory.md)和[三种技术示例](references/scenarios.md)。用当前 Skill 目录作为 S，在项目工作目录先运行 `python3 "$S/scripts/setup_studio.py"`。若缺依赖，使用可用的项目环境或按安装说明在隔离目录补齐。GPT 根据创意编写 brief.json、改项目 src、运行 factory.py、检查实机表现和迭代，避免只换标题。先验证最小可玩循环，再铺设关卡。
3. **其他玩法**。读取[通用制作规则](references/director5.md)与[集成表](references/integrations.md)。编写匹配的场景、机制、独立预期状态、操作回放和拍摄适配。不可把离散换道说成实时物理赛车，或把三项经营决策说成开放世界。

## 生产与复核

- **故事与镜头**。读[从剧本到资产](references/story-art.md)，让关键转折通过玩家操作发生。用[拾迹的 11 项实验](references/tracebound.md)检查动作接触、玩家预期、通路、镜头和结局回应。按需求实际制作概念参考和单体图。
- **资产**。沿用用户指定的工具和资产来源。未指定时，按风格、镜头、动画和性能预算选择已授权素材、程序化建模、本地建模或其他可用方案。高精度要求不指定供应商。Tripo MCP 是可选集成，仅在选用并获得相应授权时调用。未选用时跳过连接、上传和云任务检查，直接完成制作、测试与交付。所有来源均按[实机效果和资产要求](references/assets5.md)验收。原创音乐默认由 Sound 生成。保留用户已有音乐工作流。
- **测试**。按[行为与画面检查](references/vision5.md)从正常入口操作，验证失败恢复、移动端、真实状态与帧间隔。保留失败证据。先修最影响玩家结果的问题，再用相同机位对照。禁止删断言、调低阈值或只改分数。
- **影片与交付**。读[拍摄与验收](references/playtest-film.md)，抽查动作、事件、最快切点和结局，试听实际成片。根据[九项量表](references/quality.md)完成双评审。内置生产线仅交付 approve 和 verify 通过的 current.json 版本，附游戏、操作、成片、验收依据和局限。仅按授权部署到指定位置，复验下载内容。按需整理[教程与制作记录](references/record.md)。
