---
name: viral-topic-distill
description: 爆款选题蒸馏与多平台数据工作台。基于 Monid 统一接口（含 freeapi.so 全部 17 个免费 YouTube、TikTok、Reddit 接口，以及按次付费的 X、小红书、抖音接口），横向拆解赛道爆款与开头钩子、纵向蒸馏对标频道的时长与播放中位数公式、归类热评与 Reddit 观众真实痛点，最终输出 10 个句句有数据依据的可直接开拍选题，并支持一键生成本地 7 模块分析报告或启动零依赖网页版爆款选题工作台。当用户说「找选题」「拆爆款」「对标账号」「蒸馏频道」「评论区在问什么」「爆款选题蒸馏」「扒 YouTube/TikTok/Reddit/小红书/抖音 爆款」「启动选题工作台」时使用。
---

# 爆款选题蒸馏（Viral Topic Distill）

> 一句话方法论：**横着看赛道什么火，竖着看一个头部账号怎么持续做火，再听评论区和社区的观众在要什么，最后蒸馏成 10 个句句有数据依据、可直接开拍的选题。**

本 Skill 完整融合了开源项目 `lonely-dance-lab/viral-topic-distill`、在线工作台 `topic.aigce.com`、`monid.ai/SKILL.md` 接入规范与 `freeapi.so` 17 个免费社交接口能力，同时支持 **Agent 自动化深度拆解（CLI / MCP / 纯 Python 脚本）** 与 **本地/云端可视化网页工作台** 两种执行模式。

---

## 一、五条硬规矩（不可违背）

1. **先免费，后付费（付费前必须报价确认）**
   - YouTube、TikTok、Reddit 统一走 Monid 免费接口（provider：`sft` / `Simple Free Tools`，每次 `$0.00`）。
   - X、小红书、抖音与大模型出选题接口均按次付费。调用任何付费接口前，先通过 `monid inspect` 或本 Skill 价格表告知**预计调用次数与最高总价**，等用户明确说「确认」后再执行。
2. **严守免费额度边界**
   - 免费额度：**每小时 50 次、每天 200 次**（YouTube / TikTok / Reddit 三平台合计；全部免费工具合计 300 次/天），每日 **UTC 00:00（北京时间 08:00）** 重置；空结果不计次数。
   - 字幕接口额度偏紧，**只读播放量排名前几条的字幕**。一次完整深拆约消耗 50–60 次免费额度（精简版 10–20 次）。
3. **只用真实跑出来的数据，严禁编造**
   - 每条结论与每个选题的「数据依据」必须写清**来源平台、具体数字与样本条数**。样本量小（例如某类短片仅 4 条）必须如实注明，绝不夸大。
   - 对比播放量一律使用**中位数（median）**，不用易被单条爆款拉偏的平均数。
4. **出错不重复硬刷**
   - 接口返回 `5xx`、`temporarily unavailable` 或超时时，记录错误并在等待 3 秒后最多重试或换同类服务商 1 次；仍失败则跳过并在汇报中透明说明（出错调用不扣费）。
   - 当 `/free/youtube/channel-videos` 失败时，自动降级为 `/free/youtube/search` 搜频道 handle 并按作者名严格过滤。
5. **绝对不泄露凭证**
   - 严禁在 Markdown 报告、`data/` JSON、`workbench/data.js` 或终端日志中输出 `API_KEY`、`apiKey`、`callerId`、`ownerId` 或临时签名下载链接。`build_workbench.py` 内置凭证泄露断言检查。

---

## 二、两种运行模式（按场景选择）

| 模式 | 适用场景 | 入口方式 | 特点 |
| --- | --- | --- | --- |
| **模式 A：Agent 深度蒸馏（推荐）** | 让 AI Agent 自动拉数、读字幕拆钩子、按时长算中位数、归类热评并生成 7 模块离线报告 | `@monid-ai/cli` / Monid MCP / `scripts/monid_runner.py` → `scripts/build_workbench.py` | 拆解最细（含散点图、中位数对照、标题套路统计、完整账单审计），一次 50–60 次免费调用 |
| **模式 B：可视化网页工作台** | 交互式填关键词、实时看封面墙、一键点「出选题」或先看真实示例数据 | 零依赖本地启动 `python3 assets/workbench-app/server.py`（打开 `http://127.0.0.1:8765`）或部署到 Cloudflare Workers | 所见即所得，含封面墙、高藏赞/高评赞标识、`sample.json` 离线示例、一键复制 Markdown 与导出 JSON |

> 网页工作台的部署与安全转发架构详见 [references/03-workbench-and-deployment-guide.md](references/03-workbench-and-deployment-guide.md)。

---

## 三、标准六步蒸馏工作流（Agent 模式）

### Step 0：环境准备与范围确认

1. **接入 Monid（三选一）**
   - **CLI 方式**（推荐，有 shell 时）：对 Agent 说 `set up https://monid.ai/SKILL.md`，或执行：
     ```bash
     npm install -g @monid-ai/cli@latest
     monid setup
     monid balance
     ```
   - **MCP 方式**：在客户端接入 `https://mcp.monid.ai/v1`（浏览器 OAuth 登录，无需装 CLI）。
   - **无 Node 备选（纯 Python 3）**：设置环境变量 `export MONID_API_KEY="你的Key"`，直接使用本 Skill 内置的 [scripts/monid_runner.py](scripts/monid_runner.py)（零第三方依赖），先运行 `python3 scripts/monid_runner.py balance` 验证连通。
   - 详细安装、MCP 配置与 17 个免费接口完整清单见 [references/01-monid-setup-and-freeapi-catalog.md](references/01-monid-setup-and-freeapi-catalog.md)。

2. **向用户确认四项输入（未答项给出合理默认值）**
   - **我的定位**：例如「做 AI 视频教程，主发 X / 小红书 / 抖音」
   - **赛道关键词**：2–3 个（英文平台务必用英文词，如 `AI video`, `best AI tools`）
   - **YouTube 对标频道**：频道名或 `@handle`（如 `@TheoreticallyMedia`），以及 1–2 个相关 Reddit 社区（如 `aivideo`）
   - **是否开启付费平台对标**：默认**不开启**（仅跑免费三平台）；若开启，明确 X 账号、小红书/抖音关键词并先报价确认。

3. **统一数据目录**：在当前工作目录创建 `data/`，所有原始拉取结果按下方文件命名约定落盘，便于一键生成工作台。

---

### Step 1：横向拆赛道（免费 · YouTube + TikTok）

1. 通过 `monid discover -q "youtube search"` / `"tiktok search"` 确认 `sft` 接口参数（或直接调用 `/free/youtube/search` 与 `/free/tiktok/search`）。
2. **YouTube**：每个关键词搜 10 条，按播放量合并去重排序，存为 `data/yt-search-<词>.json`。
3. **TikTok**：每个关键词搜 10–20 条（推荐 `sortBy: "most-liked"` + `postedWithin: "this-month"`），按播放量合并排序，存为 `data/tt-search-<词>.json`。
4. **读开头钩子**：对 TikTok 播放最高的 **前 5–8 条**调用 `/free/tiktok/transcript`（存 `data/tt-tr-<视频id>.json`），提取开头前 1–3 句原文。
5. **输出归纳**：
   - YouTube 高播标题句式（如 `Best / Top N / Ranked / Free / I Tried All`）
   - TikTok 霸榜题材结构（如海外千万播放的「拟人化狗血连续剧」等跨区套利品类）
   - 开头第一句钩子分类：**冲突 / 提问 / 结果前置 / 直接进对白 / 挑战实验（stunt）/ 价值承诺（promise）**，每类附 1 条真实原文与播放量。

---

### Step 2：纵向蒸馏对标频道（免费 · YouTube 频道）

1. 调用 `/free/youtube/channel` 与 `/free/youtube/channel-videos` 拉取对标账号基础信息与近期视频（单次约 10 条）。
2. **补齐样本至 ~30 条**：若不足 30 条，用「频道名 + 高频主题词」调用 `/free/youtube/search` 补搜 2–3 轮，合并存入 `data/ch-videos-<任意>.json`；处理时按视频 `id` 去重，并按 `handle` 严格过滤，只保留该频道自身视频。
3. **时长分层 + 中位数对比**：观察视频时长分布寻找自然分界点 `splitSeconds`（如 400 秒 ≈ 7 分钟），将视频分为短片 vs 长视频/教程，**分别计算播放中位数与最高值**。
4. **开头结构对照**：用 `/free/youtube/transcript` 读取两类视频中播放最高的各 3–4 条字幕（存 `data/ch-tr-<视频id>.json`），对比开头前 15 秒的叙事模板（如短片「第 1 秒进台词无寒暄」vs 长视频「发生了什么 → 今天看什么 → 开源吗/多少钱」）。
5. **蒸馏成一句话频道公式**：`什么内容形态 + 什么发布时机 + 什么标题句式 + 什么开头结构`。

---

### Step 3：倾听观众需求（免费 · 评论区 + Reddit）

1. **YouTube 热评挖掘**：从 Step 1 与 Step 2 中挑选播放最高的 **3–5 条视频**，每条调用 `/free/youtube/comments` 拉取最多 20 条评论（存 `data/cmt-<视频id>.json`），按点赞数降序排列。
2. **需求四分法归类**：将热评归纳为 **「提问 / 抱怨吐槽 / 求推荐或幕后 / 想要完整版或延伸」** 四类，每类保留至少 2 条原话与点赞数——**每一条高赞抱怨都可以直接改写成下一条爆款标题**。
3. **Reddit 社区热帖扫描**：调用 `/free/reddit/subreddit-posts`（`sort: "top"`, `postedWithin: "this-month"`, `limit: 15`）或 `/free/reddit/search`（存 `data/rd-<任意>.json`），识别社区高赞内容范式（如反差脑洞、`built / switching / question / result` 标签分类）。

---

### Step 4：跨平台付费对标（可选 · 先报价、确认后再跑）

仅当用户确认开启付费平台时执行，先汇报单价与上限总价：

| 平台 | Monid Provider & Endpoint | 参考单价 | 核心采集策略与判读信号 | 存储文件名 |
| --- | --- | --- | --- | --- |
| **X (Twitter)** | `twitterdata.io` · `/users/tweets` | 约 `$0.00025`/账号 | 拉 3–5 个对标账号近 50 条原创推文（`filter: original`），按浏览量排；重点识别「时间跨度前后对比」与「提示词/工具合集」 | `data/x-<用户名>.json` |
| **小红书** | `anyapi` · `/rednote.search`（超时可换服务商，避开 `degraded`） | 约 `$0.01`/关键词 | 用 `sort: "general"`（综合排序，勿用返回新帖的热门排序），看前 20 篇；重点关注 **「收藏 > 点赞」**（高干货教程信号）与 **「评论 > 点赞」**（强互动漫剧/争议信号） | `data/xhs-search-<词>.json` |
| **抖音** | `tikhub` · `/api/v1/douyin/search/fetch_general_search_v2` | 约 `$0.01`/关键词 | 按点赞排序、仅视频（`sort_type: "1"`, `content_type: "1"`），接口**不返回播放量**；观察点赞、收藏、评论与视频时长，识别「长篇零基础保姆级教程」等反直觉爆款 | `data/dy-search-<词>.json` |

> 六大平台爆款规律对照表与 AI 视频赛道真实拆解样本（63 次调用不到 3 毛钱）详见 [references/02-six-platform-viral-playbook.md](references/02-six-platform-viral-playbook.md)。

---

### Step 5：蒸馏 10 个带依据的选题 & 生成可视化工作台

1. **合成 10 个可直接做的选题**
   - 结合用户的「自身定位」与前面拉回的真实数据，输出 10 个具体、口语化的中文选题。
   - 每条必须包含：**选题标题 + 内容形式（`短视频` / `图文` / `长文` / `串帖`）+ 一句话数据依据（含平台与具体数字，严禁编造）**。
2. **导出真实调用账单**
   - CLI 用户运行：`monid runs list -l 100 -j > data/runs.json`
   - 使用内置 `scripts/monid_runner.py collect` 时，会自动生成同等结构的 `data/runs.json`。
3. **写入结构化结论 `data/insights.json`**（所有字段均可省略；省略模块工作台会自动隐藏或提示）：
   ```json
   {
     "track": "赛道名称（如 AI 工具 / AI 视频）",
     "headline": "总览页一句核心大标题",
     "findings": [
       {"h": "一句话核心发现。", "p": "带样本量与具体数字的数据依据"}
     ],
     "trackNotes": {
       "yt": "YouTube 标题与封面规律总结",
       "tt": "TikTok 题材与开头钩子规律总结"
     },
     "channel": {
       "name": "对标频道名",
       "handle": "@handle",
       "subs": 204000,
       "splitSeconds": 400,
       "splitLabels": ["短片", "教程 / 资讯"],
       "note": "时长与播放中位数对比结论",
       "openingNote": "两类视频开头前几句结构差异",
       "titlePatterns": [{"match": "You'll See Today", "label": "中文解释"}],
       "keywords": ["高频模型或主题词"]
     },
     "voice": {
       "groups": [{"tag": "嫌声音假", "quote": "高赞评论原话与赞数"}],
       "redditNote": "Reddit 社区高赞内容规律"
     },
     "paid": {
       "note": "付费平台采集说明与实际花费",
       "xhs": "小红书收藏/评论比规律总结",
       "dy": "抖音点赞/收藏/时长规律总结",
       "skipped": [{"name": "跳过平台名", "note": "跳过或报错原因"}]
     },
     "topics": [
       {"h": "选题标题", "p": "来自实测数据的一句话依据", "fmt": "短视频"}
     ]
   }
   ```
4. **一键生成离线交互工作台**：
   ```bash
   python3 <skill目录>/scripts/build_workbench.py <工作目录>
   ```
   生成 `<工作目录>/workbench/index.html` 与 `data.js`（7 个模块：总览、赛道爆款、频道蒸馏散点图、评论区与 Reddit、付费平台对标 [X / 小红书 / 抖音]、选题清单、调用账单），双击即可本地打开，数据完全不上传。

---

## 四、`data/` 文件命名约定速查

| 文件名模式 | 数据内容 |
| --- | --- |
| `yt-search-<词>.json` | YouTube 关键词搜索结果 |
| `tt-search-<词>.json` | TikTok 关键词搜索结果 |
| `tt-tr-<视频id>.json` | TikTok 爆款开头字幕 |
| `ch-videos-<任意>.json` | 对标频道视频列表（可多份合并、按 `id` 去重、按 `handle` 过滤） |
| `ch-tr-<视频id>.json` | 对标频道视频字幕 |
| `cmt-<视频id>.json` | YouTube 视频热评 |
| `rd-<任意>.json` | Reddit 热帖 |
| `x-<用户名>.json` | X 账号原创推文（按次付费） |
| `xhs-search-<词>.json` | 小红书笔记搜索（兼容 AnyAPI / EveryInfra 两种返回结构） |
| `dy-search-<词>.json` | 抖音视频搜索（兼容 TikHub `business_data` 原始结构与扁平列表） |
| `runs.json` | Monid 调用明细与扣费账单 |
| `insights.json` | Agent 提炼的结论、频道公式与 10 个选题 |

---

## 五、标准五段式汇报格式

每次任务完成后，严格按以下 5 部分向用户交付：

1. **调用与花费账单**：跑了哪些接口、成功/失败各多少次、免费调用 vs 付费调用明细与合计金额（USD / 约合 RMB）。
2. **3–5 条最核心发现**：每条一句话加粗结论 + 原始平台、样本量与中位数/最高数据。
3. **10 个可直接开拍的选题**：编号列表，每条标明内容形式（短视频 / 图文 / 长文 / 串帖）与数据依据。
4. **异常与跳过说明**：透明列出超时、5xx 或跳过项（确认未扣费）。
5. **工作台产物路径**：给出本地 `<工作目录>/workbench/index.html` 路径（或本地网页工作台启动命令）。

---

## 六、内置资产与参考导航

- **Monid 接入 & 17 个免费接口完整手册**：[references/01-monid-setup-and-freeapi-catalog.md](references/01-monid-setup-and-freeapi-catalog.md)
- **六大平台爆款规律 & AI 视频实测基准案例**：[references/02-six-platform-viral-playbook.md](references/02-six-platform-viral-playbook.md)
- **离线报告与网页版工作台部署指南**：[references/03-workbench-and-deployment-guide.md](references/03-workbench-and-deployment-guide.md)
- **离线报告生成脚本**：[scripts/build_workbench.py](scripts/build_workbench.py)（配套模板 [workbench/index.html](workbench/index.html)）
- **纯 Python Monid 采集与账单脚本**：[scripts/monid_runner.py](scripts/monid_runner.py)
- **自托管网页版工作台源码**：[assets/workbench-app/server.py](assets/workbench-app/server.py)、[assets/workbench-app/worker.js](assets/workbench-app/worker.js)、[assets/workbench-app/public/index.html](assets/workbench-app/public/index.html)
- **图文案例与演示视频故事板索引**：[assets/MEDIA_NOTICE.md](assets/MEDIA_NOTICE.md)
