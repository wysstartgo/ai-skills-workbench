---
name: gpt-6-3-astra-playbook
description: GPT-6.3 Astra (gpt-6.3-astra) 全场景实战喂法与生产力工作流合集（整合 @AYi_AInotes 17 大神级实测与 4 套高阶工作流 + @Mileson07 15 个可复现案例、20 条零门槛直抄提示词与新手 8 问避坑）。覆盖三大能力跃迁（订阅 3× 额度、原生音视频理解、Codex ∞ 24h 持久模式 + Clock 工具）、三层能力模型（找出来→推出来→做出来）、Blender/Three.js 零外部素材交付、<100KB 离线网页、三轮“每次只改一件事”精修法、5 道无文件认知校验题、Critical 网安风控与 >272K/Fast 计费跳档防烧钱护栏及 CLI 工具。当用户使用 GPT-6.3 Astra、开启 Codex ∞ 持久模式、分析录屏/音频/文档一致性、制作 3D/网页/解说成片、选档位或控制 API 成本时使用。
---

# GPT-6.3 Astra 全场景实战指南（整合架构实测 + 20 条可复用喂法）

> **核心结论**：GPT-6.3 Astra（API 模型号 `gpt-6.3-astra`）既能跑 Codex **`∞` 24 小时持久模式 + 多子代理返工**，也是极强的**“音视频 + 多文档交叉对照 + 一事一改三轮精修”**协作者。本 Skill 合集将两套高频实战体系融为一体：**高阶重工业交付战法**与**人人可复制的 20 条日常喂法及新手排雷清单**。

![GPT-6.3 Astra 实测案例与喂法总览](assets/images/00-cover-gpt63-astra.jpg)

---

## 一、核心升级与三层能力模型

![GPT-6.3 Astra 核心升级全景图](assets/images/01-overview-upgrades.jpg)

![GPT-6.3 Astra 更新的 4 项实用能力](assets/images/09-mileson-4changes.jpg)

### 1. 四大核心升级要点
1. **订阅额度直接翻 3 倍，标准 API 同价提速**：`Plus / Pro / Business` 的 Standard 用量提至 6.2 的 **3×**（已全量推至 ChatGPT Work、Codex 与 GitHub Copilot）；上下文 **105 万 Token**（最大输入 92.2 万 / 输出 12.8 万），生成速度 **+25%**；`Terminal-Bench 4.1` 达 **67.3%**；OpenAI 内部 **855 条建站对比中近八成评审更偏爱 6.3**。
2. **原生看视频、听声音（不再抽帧 + ASR 猜字）**：声音 Token 与连续视频帧统一编码，能主动决定**在哪几秒提帧率细看或倒回重听**（官方发布片中它自己抓出了“60fps 视频手部仅 24fps 更新”的卡顿并修掉）。`LVBench` 准确率 **90.6%**，1 小时视频分析成本从 `$5.11` 降至 **`$0.26`**。
3. **跨文档 / 录屏 / 聊天记录对齐**：把 PRD 文档、真实操作录屏与聊天修改散落记录同轮喂入，可逐条输出“需求句 ↔ 录屏第几秒 ↔ 已实现 / 改了 / 未演示”。
4. **Codex 持久模式（Persistent Mode `∞`）+ Clock 工具**：在推理滑块旁点亮 **`∞`**，可围绕单一目标自主循环推进最长 **24 小时**，五层闭环为：**目标与工时（Clock） → 调研建模 → 原生视听自检 → 子 Agent 批评返工 → 成片/网页交付**。

![持久模式 ∞ 五层自进化闭环](assets/images/03-five-layer-loop.jpg)

### 2. 三层递进用法（新手先从第一层试起）

| 能力层级 | 核心动作 | 最小验证方式 | 典型代表案例 |
| :--- | :--- | :--- | :--- |
| **第一层：找出来** | 在录屏/音频/文档中定位毫秒级失误或节点 | **拖回它指出的那一秒亲自回看** | Ramp 需求↔录屏对齐、国足/梅西战术剪辑、口播挑花絮、会议待办三分类 |
| **第二层：推出来** | 根据局部声画线索反推 3D 空间、运动轨迹或未知状态 | **强制它把第二种合理猜测并列写出，标清依据** | 仅听 56s 环境音画出铁路道口、网球单机位反推 3D 轨迹、1900 YC 历史建筑 |
| **第三层：做出来** | 调用 Blender/Python/Three.js/C++ 自主建模渲染并验收 | **先交最难的 10 秒样片或离线双击打开测试** | 50m/2% 额度 9.86 MB 暴雨城、巴黎地铁 1:1、歸藏 3D 小岛、`<100KB` 天空鲸 HTML |

---

## 二、高胜率喂法总原则（4 句自检 + 一事一改三轮法）

![第一版不满意，下一句怎么说：先搭空间 → 再改材质 → 最后出片](assets/images/10-mileson-3turn-iteration.jpg)

### 1. 下手前必问的四句话
1. **我手上有什么？**（哪些录屏、文档、照片、声音；传文件前遮掉隐私与账号）
2. **做完以后我要拿到什么？**（只要分镜/剪辑表，还是可播放 MP4 / `<100KB` 单文件 HTML）
3. **哪个地方不能猜？**（无图颜色材质、没录到的步骤、无依据参数——**必须写死“不确定就标出或留空”**）
4. **我可以用哪个动作检查它做对了？**（拖到第 X 秒看、断网点两次文件、检查 10 倍速是否准确耗完 33 秒）

### 2. 复杂视觉/视频交付铁律：每次只改一件事，保住已做对的部分
- **Turn 1（先搭空间/骨架）**：只给户型图、照片或目标脚本，核对房间顺序、机位与分镜逻辑（先交付分镜或 10 秒最难片段）。
- **Turn 2（锁定镜头，只调材质/细节）**：位置确认后锁定机位与结构，只修地板、墙面质感或模型穿模。
- **Turn 3（最后出片配旁白与声效）**：画面站稳再指定画幅（如 `9:16` 竖屏）和配音配乐同步。

---

## 三、核心 Prompt 模板速览（完整套系见参考文档）

### 模板 1：零外部素材 Blender + Three.js（`∞` 持久模式首选）
```text
做一个能在浏览器里直接打开的 [暴雨废墟 / 暗黑地牢 / 未来都市] 3D 场景，严禁使用任何外部素材。
用 Python 在 Blender 里从零生成全部 3D 模型与骨骼动画，再交回 Three.js 渲染。
环境音效与交互声音也由模型代码实时合成，最终打包成单个可运行网页或公开链接交付。
开启持久模式（∞），使用 Clock 控制总预算不超过 [2 小时]，期间自主看渲染画面自检返工。
```

### 模板 2：需求文档 × 录屏验收（零幻觉定位遗漏）
```text
你是第一次跟着我操作的用户。请对照需求文档、聊天变更记录和录屏，找出最容易跟丢的一步。
按列输出：需求原句（含条款号）、口播内容、录屏画面及起止秒数；把【已演示 / 演示失败 / 没有拍到】严格分开，没拍到的严禁脑补。
最后只建议我补录一段：写明从哪个动作开始，到看到什么结果结束。
```

### 模板 3：原生音视频战术/教学解说成片（或 MV 踩点表）
```text
我给你一段我有权使用的视频。
请结合画面与原生声音分析：[指出动作/战术/演奏哪里出了问题并逐个打分；或列出第 10-15 秒听到的声音与看到的动作]。
先交分镜剪辑表/最难的 10 秒；确认后剪成完整成片（含高亮框、箭头、距离或音符标注、全程口播及适配节奏原创配乐）。
```

### 模板 4：极限体积 / 定制 GPU 渲染（`<100KB` 或 `C++/Rust`）
```text
// 极限单文件 HTML：
不使用外部字体、图片和脚本，在单个离线 HTML（小于 100000 字节）内做出 [可交互呼吸灯/三维微景观]；返回文件、实际字节数及你亲手测过的检验步骤。
// 极限自定义渲染器（@dkundel 6h 范式）：
Use C++ or Rust to build a custom GPU renderer and output a 40s photorealistic clip with specific camera POV & light source. Work in Persistent mode for 6h and self-critique renders.
```

---

## 四、新手选档、视频上传排查 & 防踩坑边界

![视频传不上去？先查这三处](assets/images/12-mileson-video-upload-check.jpg)

![计费跳档与三坑开工核对清单](assets/images/05-pricing-and-pitfalls.jpg)

1. **找不到 `GPT-6.3 Astra` / 视频传不上去三步排查**：
   - **看入口**：分开展示 Chat/Work 时切到 **Work**；或在 **Codex** / 统一输入框点模型列表认准全名 **`GPT-6.3 Astra`**（别选成 `6 Pro`，旧对话可能锁在 `6.2`）。
   - **看文件**：仅支持有权分享的 **MP4 或 WebM**，上限 **`512 MB`**；临时聊天与锁定模式不支持视频理解；Work 与 Codex 的视频权限可能不同。
   - **选思考档位**：日常先用 **Medium** → 难题深推用 **Max** → 多线拆开对照用 **Ultra** → 反复渲染返工才去 Codex 设置开 **Persistent (`∞`)**。
2. **验证“AI 是听出来的还是靠画面猜的”**：追问 **`第 10 到 15 秒，分别写出你听到的声音和看到的动作`**，大字小字与快速闪过的画面需截短段落再亲自抽看原片。
3. **三大重工踩坑护栏**：
   - **Critical 网安风控极紧**：写用户态驱动、汇编或安全排查需拆小任务，并在首段明确写“**本地授权合规开发与防御性测试**”防误杀。
   - **工时非线性膨胀**：暴雨城 50 分钟耗 2% Pro 额度，《清明上河图》耗 3 小时，复杂单世界可跑满 24 小时——务必设中期渲染验收节点。
   - **`>272K` 与 `Fast` 计费跳档**：标准 API（`<=272K`）输入 `$8/M`、缓存 `$0.4/M`、输出 `$40/M`；**一旦跨过 `272K` 或开 `Fast` 模式，输入变 `2×`、输出变 `1.5×~2×`**！重活优先用订阅端 **3× 额度**。

---

## 五、完整参考档案与自动化 CLI

1. **全网 17 大神级高阶实测档案（`@AYi_AInotes`）**：[references/01-17-verified-cases-catalog.md](references/01-17-verified-cases-catalog.md)（含全部 17 案例视频拼版 `06`~`08`、工时/三角面/骨骼账单与试玩链接）。
2. **4 套重工喂法、防风控与 API 价目指南（`@AYi_AInotes`）**：[references/02-four-prompt-workflows-and-guardrails.md](references/02-four-prompt-workflows-and-guardrails.md)。
3. **15 个实操案例、20 条零门槛直抄提示词 & 8 个新手必问（`@Mileson07`）**：[references/03-15-practical-cases-and-20-prompts.md](references/03-15-practical-cases-and-20-prompts.md)（含 5 道零素材认知校准题标准答案、原帖 verbatim 提示词与官方 `help.openai.com` 索引）。
4. **视觉资产溯源清单**：[assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)。
5. **一体化 Prompt 生成、质检与 API 算费 CLI**：[scripts/astra_playbook.py](scripts/astra_playbook.py)

```bash
# 查看/定制全部模板（含 threejs-game / qa-screencast / 3turn-scene-iterate / under-100kb-html / audio-reconstruct / meeting-triage / custom-gpu-renderer 等）
python3 scripts/astra_playbook.py prompt --template qa-screencast --topic "订单导出弹窗"

# 开工前质检（检测外部素材风险、持久模式缺预算、Critical 网安声明、以及多轮硬塞未拆轮次）
python3 scripts/astra_playbook.py audit-prompt --text "帮我改房源纹理，同时改成9:16竖屏加旁白再生成模型"

# API 账单跳档预警（<=272K vs >272K / Fast 2x）
python3 scripts/astra_playbook.py estimate-cost --input-k 200 --cached-k 100 --output-k 15
```
