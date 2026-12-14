---
name: eden-outlier-hunting
description: Use when a creator wants to stop relying on noisy social algorithms for topic ideas, hunt cross-platform viral outliers ranked by creator-normalized multipliers (3x-20x+), analyze long-running paid ads, reverse-engineer hooks and structures, or integrate Eden Discover/Lists/Boards/MCP into an AI content workflow. 当创作者想告别算法乱刷、用 Eden 跨 6 大平台按离群倍数狩猎真爆款、按小号体量筛选可复用结构、分析长跑广告库或通过 Eden MCP 接入 AI 选题与逆向拆解时触发。
---

# Eden 创作者离群内容狩猎与逆向工作流

> 源自 Eden 官网（`https://eden.so/` & `https://eden.so/features/discover/`，Dan Koe 联合创立）及 Kimia 实战用法截图。核心理念：**别再用个人时间线被动接受算法投喂；用「离群倍数（Outlier Multiplier）」精准定位跑赢创作者自身中位数 3×–20×+ 的真爆款，逆向拆解结构后用自己的声音重构。**

## 为什么「离群倍数」比绝对播放量更科学

- 同一条 5 万播放的内容：对百万粉大号是扑街，对 5,000 粉中位数的创作者则是季度级现象爆款。
- **算法定义**：`离群倍数 = 单条表现 ÷ 该创作者近期作品中位数`（用**中位数**而非均值，防止单条偶发神贴拉偏基准线；当天刚发的新贴会做前瞻增速预测，方便在爆款起势早期即捕获）。
- **六大平台口径**：
  - YouTube / TikTok：播放量 vs 创作者中位数
  - X / Substack：点赞数 vs 账号中位数（Substack 覆盖 Articles + Notes）
  - Instagram：Reels 看播放量，图文帖看点赞数
  - LinkedIn：点赞 + 评论

## 五步离群内容狩猎与转化闭环

1. **校准你的专属赛道雷达（Tune Discover）**：
   - 固定内容支柱（如 `Productivity` / `Business` / `Personal Finance` / `Investing`）；
   - 切换 6 大平台（YouTube / TikTok / X / Instagram / LinkedIn / Substack），并按**同体量或目标体量**过滤粉丝区间（`1K–20K` / `20K–100K` / `100K–1M` / `1M–8M` / `8M+`）；
   - 设置离群门槛：**调高（10×–20×+）** 研究经过大考的超级爆款骨架；**调低（3×–5×）** 抢先捕捉正在起风的新趋势；也可直接切预设标签 **`Breakouts` / `Hidden gems` / `Viral now` / `All-time greats`**。
2. **语义搜索 + 精准引号搜索 + 广告库对照**：
   - **语义检索（Search by meaning）**：按口语搜想法（如搜 `"morning routine ideas"` 会自动命中讲 5 AM 起床、晨间焦虑、习惯养成的离群帖，哪怕正文没出现原词）；需要精确词组时加双引号。
   - **长跑广告雷达（Meta + TikTok 10 万+ 广告库）**：按「投放持续天数」排序——**没人会持续花真钱跑赔本广告**，直接看某品牌跑了 100–370+ 天且测试了上百变体的常青转化创意。
3. **搭建「Lists」精选创作者监控池（替代首页算法流）**：
   - 把你欣赏的高水平创作者（如 Dan Koe、Justin Welsh、Alex Hormozi 等）加入专属 `Lists`（如 `All following`），按月度/高赞/离群倍数主动巡检，并结合 Kimia「主动 4 问（Challenge / Connect / Apply / Reflect）」转化成自己的选题。
4. **一键存进「Boards」带数据凭证的灵感板**：
   - 看到好样本一键收藏至对应 `Board`（如 `Hooks that stop the scroll`、`YouTube swipe file`、`Newsletter ideas`），**创作者、互动数与离群倍数原样保留在卡片上**，且直接停靠在写作草稿旁。
5. **用「Boost」闪电菜单逆向拆解并一鱼多吃**：
   - **Reverse Engineer（逆向拆解）**：拆出该帖的 `Hook`（钩子矛盾）+ `Structure`（论证骨架）+ `Angle`（隐藏视角）+ `Steal this`（可套用公式）；
   - **Replicate / Headline Variations**：将验证过的骨架套进自己的观点与口吻，生成多版标题变体；
   - **Break into Post Ideas（一长拆五短）**：将单条长视频/长文瞬间拆成 5 条可独立发布的短帖切角，并保留原帖溯源链接；
   - **Eden MCP 自动化**：直接将 Eden MCP 接入 Claude / ChatGPT / Cursor，在聊天窗口内按 topic、platform、follower range 和 outlier floor 实时拉取赛道离群数据并串联写作、排期与售卖。

## 图文界面拆解与经典案例

详见 [Eden Discover 与 Boost 图文实操手册](references/eden-discover-and-boost-guide.md)，含 3 张一手界面图：
- `assets/images/01-eden-platform-overview.png`：Eden 全链路产品架构（Discover 离群发现 + 多平台排期 + 95% 分成数字产品商店）
- `assets/images/02-eden-discover-outliers-ui.png`：Eden `Discover` 实拍界面（语义搜索、6 平台筛选、Breakouts/Hidden gems 标签与 986×/1250× 离群徽标）
- `assets/images/03-eden-creator-lists-ui.png`：Eden `Lists` 实拍界面（精选 10 位创作者高赞离群流）
