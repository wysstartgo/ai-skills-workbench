# 开源 `gzh-Skills` 架构、出图规范、安装指南与风控边界

本文档提炼自开源仓库 `SpaceZephyr/creator-buddy`（MIT 协议）根目录 `README.md` 与 `gzh-Skills/README.md`，说明配套脚本执行方式、出图规格与数据安全红线。

- **开源仓库地址**：`https://github.com/SpaceZephyr/creator-buddy/tree/main/gzh-Skills`
- **许可证**：MIT（`space-wechat-layout` / `space-text-logic-diagram` / `space-chart-image` 改编自 `SpaceZephyr/design-buddy`）

---

## 一、配图与封面 Skill 的两种出图路径与微信尺寸规范

### 两种出图路径
1. **HTML 出图（逻辑图 / 排版类首选）**：生成自包含单文件 HTML，可本地浏览器预览、截图导出 PNG 或直接复制富文本 HTML。
2. **模型出图（封面 / 图表首选）**：优先调用当前 Agent 环境内置出图模型直接输出 PNG（Codex 内置 `image_gen` / `image2`，Workbuddy 内置出图模型）；无内置模型时回退到对应 Skill `scripts/` 下的 API 脚本（需自行配置本地环境变量 Key）。

### 微信公众号常用尺寸与「裁切两次」警示
- **头图封面**：`2.35:1`（推荐 `1175×500`）
- **正文配图**：`16:9` 或 `3:2`
- **方图**：`1:1`
- ⚠️ **头图安全区红线**：消息列表与文章顶部显示完整 `2.35:1`，但分享到朋友圈或微信聊天卡片时**只截取正中央的 `1:1` 方形（仅占全宽 42.6%）**。标题铺满全宽会导致分享后两头被截断——务必运行 `skills/space-gzh-cover/scripts/check_cover.py` 输出安全区标注图和分享裁切预览。

---

## 二、典型脚本直接调用示例

除自然语言直接调度子 Skill 外，也可以在终端手动运行内置脚本：

```bash
# 1. 公众号赛道多关键词 7 天爆款趋势分析（输出 data.json + report.html）
python3 skills/baokuan-article-analysis/scripts/daily_sector_trends.py \
  --sector "AI Coding=Codex,Claude Code,AI编程" --days 7 --output-dir ./reports

# 2. 公众号每日爆款关键词抓取
python3 skills/gzh-explosive-content-detector/scripts/fetch_gzh_trends.py \
  --keyword "Codex" --start-date "2026-06-01"

# 3. 公众号 2.35:1 封面分享安全区检查
python3 skills/space-gzh-cover/scripts/check_cover.py <cover.png>

# 4. 小红书热门笔记跨平台选题抓取
python3 skills/xhs-hotnotes/scripts/fetch_xhs_hot_articles.py \
  --keyword "Codex" --start-date "2026-06-01"

# 5. 全域搜索（小红书/B站/抖音，优先 Agent Reach / OpenCLI / bili-cli）
node skills/global-content-search/src/xiaohongshu/search-cli.js \
  --platform bilibili --keyword "AI编程" --limit 10
```

> **上游一键安装命令**（也可直接从本 zip 的 `skills/` 目录拷贝任意单个子 Skill 到 `~/.agents/skills/`、`~/.claude/skills/` 或 `~/.codex/skills/`）：
> ```bash
> npx skills add SpaceZephyr/creator-buddy
> ```

---

## 三、风控、安全与诚实边界

1. **只读公开数据，不做账号自动化**：所有搜索/分析脚本仅读取公开页面、公开 API 或本机已授权的只读 CLI，绝不执行发帖、点赞、收藏、评论、关注、私信等写操作。
2. **绝不绕过限制**：不绕过登录、验证码、权限校验、付费墙或平台风控；高频采集易触发限制，建议小批量、低并发按需采样。
3. **凭据不入库 & 分享前脱敏**：`GUAIKEI_API_TOKEN`、出图 API Key、Cookie、`.env`、带 `xsec_token` 的链接严禁写入仓库或对外分享报告。
4. **诚实能力边界**：
   - 平台数据来自公开接口或入库快照，并非微信/小红书实时官方后台数据；
   - 热门只代表平台传播信号，不等于适合你的账号定位；
   - AI 生图可能出现错别字或版式瑕疵，发布前务必人工目视核对；
   - `global-content-search` 中小红书兜底需 `GUAIKEI_API_TOKEN`，抖音需自行配置只读 `DOUYIN_COMMAND`。
