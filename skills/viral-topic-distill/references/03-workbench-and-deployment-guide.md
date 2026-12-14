# 双模式工作台与部署指南（离线分析报告 + 自托管网页版）

本 Skill 同时内置两套**零外部依赖**（仅需 Python 3 标准库或纯浏览器）的可视化交付系统，分别服务于 **Agent 深度拆解** 与 **零门槛交互式选题**。

---

## 模式 A：Agent 离线 7 模块深度分析报告

由 [../scripts/build_workbench.py](../scripts/build_workbench.py) 与模板 [../workbench/index.html](../workbench/index.html) 驱动，将 `<工作目录>/data/` 下的真实 JSON 数据编译为纯静态网页 `<工作目录>/workbench/index.html` + `data.js`。

### 生成命令

```bash
# 1. （可选）如果没有安装 Node/@monid-ai/cli，可直接用内置纯 Python 脚本拉取数据：
export MONID_API_KEY="你的_Monid_Key"
python3 scripts/monid_runner.py collect \
  --work-dir ./my_niche \
  --keywords "AI video,AI tools" \
  --channel "@TheoreticallyMedia" \
  --subreddits "aivideo" \
  --deep

# 如用户已确认开启付费对标，追加（需显式加 --confirm-paid 确认开关）：
python3 scripts/monid_runner.py collect \
  --work-dir ./my_niche \
  --keywords "AI video,AI tools" \
  --channel "@TheoreticallyMedia" \
  --subreddits "aivideo" \
  --x-users "op7418,dotey" \
  --xhs-keywords "AI视频教程" \
  --dy-keywords "AI视频教程" \
  --deep --confirm-paid

# 2. Agent 分析 data/ 后写入 data/insights.json，然后一键生成离线报告：
python3 scripts/build_workbench.py ./my_niche
```

### 报告内置 7 大模块

1. **01 总览**：核心 KPI 卡片（频道视频数、赛道视频数、Reddit 热帖数、付费平台内容数、总花费与扣费次数）+ 核心发现提炼。
2. **02 赛道爆款**：YouTube vs TikTok 播放 Top 12 柱状对照 + TikTok 开头字幕原文卡片墙。
3. **03 频道蒸馏**：按 `splitSeconds` 分层的播放中位数 KPI + **交互式对数散点图（横轴时长、纵轴对数播放量，悬停看标题，点击直达视频）** + 标题套路与高频词中位数排行 + 开头字幕对照。
4. **04 评论区和 Reddit**：四类热评归纳卡片 + 按视频切换的热评原文列表 + Reddit 高赞热帖榜。
5. **05 付费平台对标**：支持按账号切换的 **X 原创推文榜**、带绿标（收藏 > 点赞）和橙标（评论 > 点赞）的 **小红书笔记表**、以及本 Skill 增强支持的 **抖音视频表**（展示点赞、收藏、评论、时长与发布日期）。
6. **06 选题清单**：编号呈现的 10 个带数据依据的可拍选题。
7. **07 调用账单**：按服务商汇总的调用次数、出错次数与真实花费，及逐条 UTC 时间戳明细表。

### 内置安全检查

- `build_workbench.py` 在写出 `data.js` 前执行严格断言，一旦检测到 `API_KEY`、`apiKey`、`callerId`、`ownerId` 立即中止报错，防止凭证随报告外泄。
- 若想生成与网页版一致的 LLM 出选题提示词，可执行：
  ```bash
  python3 scripts/monid_runner.py distill-prompt --work-dir ./my_niche --persona "我做 AI 视频教程，主发 X 和小红书"
  ```

---

## 模式 B：自托管互动式网页工作台（`topic.aigce.com` 同款）

源码完整打包在 [../assets/workbench-app/](../assets/workbench-app/)，已按上游 README 要求移除作者个人站的 Cloudflare Web Analytics 统计脚本，开箱即用。

![网页工作台配置界面与实时估价栏](../assets/images/07_workbench_setup_ui.jpg)

![网页工作台完整示例结果页面](../assets/images/09_workbench_full_demo.png)

### 方式 1：本机一键启动（推荐，Key 仅在本机转发）

```bash
cd assets/workbench-app
python3 server.py
# 默认监听 http://127.0.0.1:8765（可用 PORT=9000 python3 server.py 自定义端口）
```

> **重要**：请通过 `http://127.0.0.1:8765` 访问，不要直接双击 `public/index.html`（`file://` 协议无法跨域调用 `/api/*`）。没有 Monid Key 也可直接点击 **「先看示例结果 →」**，立即载入内置 `public/sample.json`（AI 视频赛道真实数据）。

### 方式 2：部署到 Cloudflare Workers（公网自用或团队共享）

```bash
cd assets/workbench-app
cp wrangler.example.jsonc wrangler.jsonc
# 按需填写 account_id 与自定义域名 routes（只有一个账号或使用 workers.dev 可不填）
npx wrangler deploy
```

### 转发架构与 Key 安全设计

由于 `api.monid.ai` 不允许浏览器直接跨域调用，`server.py` 与 `worker.js` 提供完全一致的轻量化同源代理：

| 代理路由 | 转发目标 | 安全护栏 |
| --- | --- | --- |
| `POST /api/start` | `POST https://api.monid.ai/v1/run` | 仅校验同源 `Origin`（本机仅允许 `127.0.0.1`/`localhost`；Worker 仅允许同 `host`），请求体限制白名单字段 `{provider, endpoint, input}` |
| `GET /api/runs/:id` | `GET https://api.monid.ai/v1/runs/:id` | 正则严格限制 `runId` 格式 `[A-Za-z0-9_-]{6,64}` |
| `GET /api/balance` | `GET https://api.monid.ai/v1/wallet/balance` | 响应头强制 `Cache-Control: no-store` |
| `GET /api/file?u=...` | 下载大体积结果文件 | 严格白名单校验 `https://sfs.monid.ai` 或 `https://sfs.*.monid.ai`，防止 SSRF |

- **Key 生命周期**：仅通过请求头 `X-Monid-Key` 透传，服务端不落盘、不打印访问日志（`log_message` 静默）；前端仅在用户主动勾选「记住在这台电脑上」时存于本地 `localStorage`。

### 内置 AI 出选题提示词与容灾机制

网页工作台点击「出选题」时，会自动将各平台高热数据浓缩为 6,000 字以内的结构化摘要（`digest()`），并拼装以下提示词：

```text
你是自媒体选题策划。我是：<用户定位>。
下面是刚从各平台抓到的真实数据。请给我 10 个能直接做的选题。
要求：每个选题都要能在数据里找到依据，依据写出平台和具体数字，不许编数据；标题用中文，具体、口语化；形式从「短视频 / 图文 / 长文 / 串帖」里选。
只输出 JSON 数组，不要其他文字：[{"t":"选题标题","why":"依据，30字以内","fmt":"形式"}]
```

- **主备切换**：先调用 `mrscraper /gemini/ask`（约 `$0.001`）；若返回为空或 JSON 解析失败，自动切换 `cloro /gemini/ask`（约 `$0.005`），且兼容标准 JSON 数组与单引号类 JSON 正则兜底解析。
