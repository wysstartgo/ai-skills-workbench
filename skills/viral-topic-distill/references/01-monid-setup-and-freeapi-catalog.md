# Monid 接入规范、freeapi.so 17 个免费接口与付费接口参数大全

本文档整合自 `https://monid.ai/SKILL.md`、`https://freeapi.so` 及 `lonely-dance-lab/viral-topic-distill` 实测调用代码，确保 Agent 在 CLI、MCP 或纯 REST API 任意环境下都能零踩坑运行。

---

## 一、Monid 定位与接入方式

**Monid** 是面向 AI Agent 的统一工具与数据网关（"OpenRouter for agent tools"）：通过**一个 API Key + 一个钱包余额**按次付费调用 **112 家服务商、4,473+ 个接口**（覆盖社媒、网页搜索/抓取、商业线索、邮箱校验、电商、金融及生图/生视频/语音/音乐模型），无需逐个平台申请开发者账号或按月订阅。

### 方式 1：CLI 接入（适合拥有 Shell 的 Agent，如 Claude Code / Codex / OpenCode）

```bash
# 1. 安装或更新 CLI（若未安装需先征得用户同意）
npm install -g @monid-ai/cli@latest

# 2. 执行交互式配置（--client 和 --email 均可选，未知项省略即可）
monid setup --client <agent-name-if-known>

# 3. 拉取随 CLI 提供的最新 Monid Skill（写入自己的 skills 目录）
monid skill get -o <skills-dir>/monid/SKILL.md

# 4. 连通性自检：查询钱包余额
monid balance
```

> **提示**：早期版本要求 CLI 与 `SKILL.md` 版本严格一致，该旧限制已取消；安装完成后由 `monid skill get` 写入的 skill 接管后续更新。

### 方式 2：MCP 接入（适合原生支持 MCP 客户端且不想装 CLI 的环境）

- MCP Server URL：`https://mcp.monid.ai/v1`
- 认证方式：浏览器 OAuth 登录，无需再装 CLI 或覆盖 `SKILL.md`。
- 客户端配置指南：`https://monid.ai/docs/guide/quickstart-mcp`

### 方式 3：纯 REST API / x402 / 内置 Python 脚本

- REST 基址：`https://api.monid.ai`
- 鉴权请求头：`Authorization: Bearer <MONID_API_KEY>`
- 核心端点：
  - `GET /v1/wallet/balance` — 查询余额
  - `POST /v1/run` — 发起异步调用，Body：`{"provider": "...", "endpoint": "...", "input": {...}}`，返回 `{"runId": "...", "status": "..."}`
  - `GET /v1/runs/{runId}` — 轮询状态（每 1.5s 轮询，直至 `COMPLETED` 或 `FAILED`，超时建议 240s）
  - **大结果溢出处理**：当 `providerResponse.data` 仅包含单键对象且键属于 `["download_link", "content_type", "link_expires_at", "file_expires_at"]` 时，向 `download_link`（仅允许 `https://sfs.monid.ai` 或 `https://sfs.*.monid.ai` 域名）下载完整 JSON。
- 无账户按次支付（x402）：`https://monid.ai/docs/guide/pay-with-x402`
- 本 Skill 已内置零依赖实现：[../scripts/monid_runner.py](../scripts/monid_runner.py)。

### Monid 标准四步工作循环

1. **Discover（发现）**：用简短英文描述需求（如 `"youtube search"`、`"xiaohongshu search"`），返回匹配接口、单价与健康状态（避开标为 `degraded` 的服务商）。
2. **Inspect（检查）**：调用前先阅读接口的 `input` schema、单价和注意事项。
3. **Run（执行）**：提交参数执行，费用从工作区钱包按次扣除，返回结构化 JSON。
4. **Check the result（复核）**：单个接口返回空结果不代表全网无数据，应先换同类别接口重试一次再下结论。

---

## 二、freeapi.so 全部 17 个免费社交接口（Provider: `sft` / `Simple Free Tools`）

入口：`https://freeapi.so` · 控制台余额页：`https://app.monid.ai/access/api-keys`

![freeapi.so 17 个免费社交接口清单](../assets/images/02_freeapi_17_endpoints.jpg)

### 免费额度与重置规则

- **频次上限**：Reddit + TikTok + YouTube 三平台合计 **50 次/小时**、**200 次/天**（约可拉取 2,000–5,000 条帖子/天；单次评论上限：Reddit 25 条、TikTok / YouTube 20 条）。
- **全站免费工具总额度**：**300 次/天**。
- **重置时间**：每日 **UTC 00:00（北京时间早上 08:00）**。
- **空结果免扣次**：未检索到结果的空调用不消耗免费次数；出错调用不扣费。
- **超额策略**：超过免费限额后可按需切换同平台的付费接口。

### 完整 17 个免费接口一览表

| 平台 | 名称 | Endpoint | 原参考价 | 现价 | 常用 `input.body` 参数示例 |
| --- | --- | --- | --- | --- | --- |
| **Reddit** | Reddit Search | `/free/reddit/search` | `$0.0003` | **`$0.00`** | `{"query": "claude code", "sort": "top", "postedWithin": "this-week"}` |
| **Reddit** | Subreddit Posts | `/free/reddit/subreddit-posts` | `$0.00034` | **`$0.00`** | `{"subreddit": "aivideo", "sort": "top", "postedWithin": "this-month", "limit": 15}` |
| **Reddit** | Reddit Post | `/free/reddit/post` | `$0.00045` | **`$0.00`** | 按 `monid inspect` 传帖子链接或 ID |
| **Reddit** | Reddit Comments | `/free/reddit/comments` | `$0.00054` | **`$0.00`** | 帖子链接或 ID（最多 25 条/次） |
| **Reddit** | Reddit User | `/free/reddit/user` | `$0.000792` | **`$0.00`** | 用户名 |
| **TikTok** | TikTok Search | `/free/tiktok/search` | `$0.0003` | **`$0.00`** | `{"query": "AI video", "limit": 20, "sortBy": "most-liked", "postedWithin": "this-month"}` |
| **TikTok** | TikTok Profile | `/free/tiktok/profile` | `$0.00015` | **`$0.00`** | 创作者 handle |
| **TikTok** | TikTok Videos | `/free/tiktok/videos` | `$0.00015` | **`$0.00`** | 创作者主页视频列表 |
| **TikTok** | TikTok Video | `/free/tiktok/video` | `$0.00015` | **`$0.00`** | 单条视频详情 |
| **TikTok** | TikTok Comments | `/free/tiktok/comments` | `$0.00047` | **`$0.00`** | 单条视频评论（最多 20 条/次） |
| **TikTok** | TikTok Transcript | `/free/tiktok/transcript` | `$0.00015` | **`$0.00`** | `{"video": "https://www.tiktok.com/..."}` |
| **YouTube** | YouTube Search | `/free/youtube/search` | `$0.00015` | **`$0.00`** | `{"query": "AI video", "limit": 10}` |
| **YouTube** | YouTube Video | `/free/youtube/video` | `$0.00015` | **`$0.00`** | 单条视频详情 |
| **YouTube** | YouTube Transcript | `/free/youtube/transcript` | `$0.00051` | **`$0.00`** | `{"video": "https://www.youtube.com/watch?v=..."}` |
| **YouTube** | YouTube Comments | `/free/youtube/comments` | `$0.00015` | **`$0.00`** | `{"video": "https://www.youtube.com/watch?v=...", "limit": 20}` |
| **YouTube** | YouTube Channel | `/free/youtube/channel` | `$0.00015` | **`$0.00`** | `{"channel": "@TheoreticallyMedia"}` |
| **YouTube** | YouTube Channel Videos | `/free/youtube/channel-videos` | `$0.00041` | **`$0.00`** | `{"channel": "@TheoreticallyMedia", "limit": 10}` |

![Monid 后台 Simple Free Tools 实测 $0.00 账单截图](../assets/images/01_monid_free_usage_log.jpg)

---

## 三、freeapi.so 官方三大提示词范式（FIND / LISTEN / HOOK）

可直接复用或嵌入选题流程中：

1. **01 FIND（发现爆款 + 创作者基线评分）**
   > `Search TikTok through Monid for "<keyword>" from the last 30 days. Sort the videos by views and return one table: creator, first line of the caption, views, link. Mark every video over 100K views.`
   - 可选升级：追加 `"have Jev on Monid score each creator"`（`typesafe` 付费，`$0.042 / 1M input tokens`），对比创作者自身常态基线评估互动质量。
2. **02 LISTEN（倾听 Reddit 真实需求并打标签）**
   > `Search Reddit through Monid for "<keyword>", top posts of this week. Give me the top six with subreddit, title, upvotes and comments, and tag each one: built, switching, question or result.`
3. **03 HOOK（批量偷师头部视频开场钩子）**
   > `Search YouTube through Monid for "<keyword>". Pull the transcript of the top two English videos and quote the first sentence of each. Tell me in one line what kind of hook each one is.`
   - 典型钩子归类示例：**a stunt（实验/挑战噱头）** 如 `"These are the keys to my Jeep, but I'm going to let my agent control it instead."`；**a promise（反常识/能力承诺）** 如 `"I don't think most people realize even half of what Claude is capable of right now."`。

---

## 四、付费社交与出选题接口实测参数表（按次付费）

> 以下参数全部提炼自 `topic.aigce.com`（`app/public/index.html`）与 63 次实测运行账单，价格以 Monid 后台实时扣费为准。

| 用途 | Provider | Endpoint | 请求 `input` 结构 | 参考单价 | 故障容灾策略 |
| --- | --- | --- | --- | --- | --- |
| **X 原创推文** | `twitterdata.io` | `/users/tweets` | `{"queryParams": {"username": "op7418", "filter": "original", "limit": 50}}` | `$0.00025` / 账号 | — |
| **小红书搜索** | `anyapi` | `/rednote.search` | `{"body": {"query": "AI视频教程", "sort": "general", "max_cost_usd": 0.012}}` | 约 `$0.01` / 词 | 若遇到 `502/503/504` 或超时，等待 3s 重试 1 次；`EveryInfra /xiaohongshu/search` 偶发 `503/504`（不扣费），优先用 `anyapi`，`build_workbench.py` 已同时兼容两家字段名 |
| **抖音视频搜索** | `tikhub` | `/api/v1/douyin/search/fetch_general_search_v2` | `{"body": {"keyword": "AI视频教程", "sort_type": "1", "content_type": "1", "publish_time": "0", "filter_duration": "0", "cursor": 0, "search_id": "", "backtrace": ""}}` | `$0.01` / 词 | `sort_type="1"`（最多点赞）、`content_type="1"`（仅视频）；注意接口**不返回播放量**，数据位于嵌套键 `business_data[*].data.aweme_info` |
| **AI 出选题（主）** | `mrscraper` | `/gemini/ask` | `{"body": {"query": "<prompt>"}}` | 约 `$0.001` / 次 | 解析失败或报错时自动降级到备用接口 |
| **AI 出选题（备）** | `cloro` | `/gemini/ask` | `{"body": {"prompt": "<prompt>", "country": "US"}}` | 约 `$0.005` / 次 | 响应同时兼容标准 JSON 与单引号正则提取 |

---

## 五、同一把 Key 可串联的扩展工具生态（4,473+ 接口）

完成选题蒸馏后，可用同一个 Monid Key 顺手串联上下游动作：

| 延伸场景 | 推荐 Provider | 参考价格 |
| --- | --- | --- |
| 创作者质量打分 | `typesafe` (Jev) | `$0.042 / 1M tokens` |
| 全网扩展背景搜索 / 引用调研 | `exa` / `tavily` | `$0.002 / query` · `$0.008 / credit` |
| 抓取竞品落地页 / 读任意文章 | `firecrawl` / `context.dev` | `$0.001+` · `$0.018 / page` |
| 查品牌负责人 / 校验邮箱 / 补全公司 | `apollo` / `hunterio` / `pdl` | `$0.05` / `$0.01225` / `$0.10` |
| 查 SEO 流量词 | `ahrefs` | `$0.00129+` |
| 通用爬虫 Actor | `apify` | `$0.00045+ / result` |
| 自动发送选题简报邮件 | `agentmail` | `$0.001 / email` |
| 直接复刻爆款生成视频 | `minimax` | `$0.038 / s (480P)` |

---

## 六、官方重要外链汇总

- Monid 官网（含作者推广参数）：`https://monid.ai?fpr=lonely`
- Monid 控制台（账号、钱包、API Keys）：`https://app.monid.ai/access/api-keys`
- Monid 官方 Agent 安装规范：`https://monid.ai/SKILL.md`
- 免费社交接口目录：`https://freeapi.so`
- Monid 文档与索引：`https://monid.ai/docs` · `https://monid.ai/llms.txt` · `https://status.monid.ai`
- Monid CLI 源码：`https://github.com/monid-ai/cli`
