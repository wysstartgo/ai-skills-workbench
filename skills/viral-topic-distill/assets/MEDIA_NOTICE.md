# 资产清单与来源声明（Media & Source Notice）

本 Skill 整合自以下公开来源与开源项目：

- **原推文与长文**：Lonely (`@Lonely__MH`) — 《AI 视频流量密码：2023 万播放怎么来的？YouTube、TikTok、Reddit 通通免费扒，一键出选题「开源！开源！」》(`https://x.com/Lonely__MH/status/2131235730576060745`)
- **开源仓库（MIT License）**：`https://github.com/lonely-dance-lab/viral-topic-distill`
- **在线工作台**：`https://topic.aigce.com`
- **Monid 接入规范**：`https://monid.ai/SKILL.md` · `https://monid.ai`
- **免费社交接口目录**：`https://freeapi.so`

## 图文与演示视频故事板清单（`assets/images/`）

| 文件名 | 内容说明 |
| --- | --- |
| `cover.jpg` | 原文封面主视觉 |
| `01_monid_free_usage_log.jpg` | Monid 控制台 Usage 实测日志：Simple Free Tools 全部显示 `$0.00` |
| `02_freeapi_17_endpoints.jpg` | `freeapi.so` 完整 17 个免费接口（Reddit 5 + TikTok 6 + YouTube 6）与限额说明 |
| `03_youtube_top20_cover_wall.jpg` | YouTube「AI video / best AI tools」Top 20 榜单爆款封面墙 |
| `04_channel_distill_theoretically.jpg` | Theoretically Media 频道拆解：7 分钟内短片（36 万中位数）vs 长视频（6.1 万中位数） |
| `05_xhs_top20_cover_wall.jpg` | 小红书「AI视频教程」Top 20 封面墙（含绿标收藏>赞、橙标评论>赞高亮） |
| `06_douyin_top12_cover_wall.jpg` | 抖音「AI视频教程」Top 12 封面墙（长篇零基础保姆级教程反杀） |
| `07_workbench_setup_ui.jpg` | `topic.aigce.com` 爆款选题工作台配置栏与实时估价界面 |
| `08_workbench_10_topics.jpg` | 一键生成的 10 个带真实数据依据的选题卡片 |
| `09_workbench_full_demo.png` | 开源仓库内置完整工作台示例截图（62 次调用 / 180 条内容 / `$0.0266`） |
| `10_demo_video_5step_storyboard.jpg` | 由原文 34.6 秒 1080p 演示视频（`media_03.mp4`）抽取拼接的 5 步交互全流程故事板（避免原始 MP4 导致 Skill 包体积膨胀） |

## 内置可自托管网页版工作台（`assets/workbench-app/`）

来自 `lonely-dance-lab/viral-topic-distill/app/`（MIT License），其中 `public/index.html` 已按原仓库 README 指引移除作者个人站点的 Cloudflare Web Analytics 统计脚本，可直接在本地执行 `python3 assets/workbench-app/server.py` 启动（`http://127.0.0.1:8765`）或部署至 Cloudflare Workers。
