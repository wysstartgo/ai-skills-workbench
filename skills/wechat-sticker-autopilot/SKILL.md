---
name: wechat-sticker-autopilot
description: Use when automating a WeChat Official Account Sticker/Image-Post channel (微信公众号贴图号) with an AI agent such as Muse—covering hourly AI news selection (07:00–21:00 CST), ≤250-character Chinese micro-copywriting, 4-image vertical generation (3:4 1536×2048), SOCKS5 local proxy enforcement (127.0.0.1:1080), WeChat backend sticker draft saving (form-encoded type=77 / share_page_type0=8 / scene=1 asset upload), post-save verification, and human-in-the-loop mobile publishing.
---

# 微信贴图号全自动运营手册（`wechat-sticker-autopilot`）

本技能完整整合 Ryan（`@7998l201`）经实测跑通的 12 章实战教程《让 Muse 全权自动运营微信贴图号：手把手实操教程》及全部 9 张概念图解，帮助零基础创作者与 AI Agent（Muse / Claude Code / Codex / OpenClaw 等）建立**「AI 备草稿，人来点发表」**的每日 15 更微信贴图号自动化流水线。

![让 Muse 全权自动运营微信公众号贴图号封面](assets/images/01-cover-wechat-sticker-muse.jpg)

## 核心分工与不可越过的安全红线

> **一句话原则**：**Agent 只负责把内容安全存入「贴图草稿」，人类只负责在手机端「公众号助手」预览并手动点发表。**

![核心分工边界：Agent 存草稿 + 隔离带 ｜ 人类手机预览并手动发表](assets/images/03-boundary-draft-vs-manual-publish.jpg)

| 绝对禁止（硬红线） | 原因与正确边界 |
| :--- | :--- |
| **自动化直接点发表** | 发表动作必须由人类在手机端预览确认后手动点击 |
| **自动化代扫验证二维码** | 微信登录与发表验证必须由管理员本人当场扫码，且不可截图后关页再扫 |
| **编造价格 / 链接 / 事实 / 假热点** | 文案只能精选 + 润色重写，无可靠热点宁可停更报备，绝不凑数 |
| **明文保存或泄露代理凭据** | 文档、记忆、聊天截图中一律只用 `<你的代理地址>` 等占位符 |
| **直连 `mp.weixin.qq.com`** | 所有公众号后台操作必须全程经固定中国 SOCKS5 代理本地转发 `127.0.0.1:1080`；转发未监听立刻停手 |
| **触碰测试草稿 / 重复草稿 / 文章草稿** | 测试草稿绝不动、绝不删、绝不发布；重复草稿由人类核对来源后自行决定 |

## 贴图号构成与端到端流程

微信贴图号与长文章号共用同一个订阅号，但走后台专属的「贴图」草稿类型（`item_show_type = 8`），轻量化、高频更新（每天 `07:00–21:00` 共 15 条）：

![贴图号核心构成：4 张竖图 + ≤250 字短文案](assets/images/02-sticker-anatomy-4imgs-250chars.jpg)

```text
整点触发（北京时间 07:00–21:00，只做当前整点，不补历史）
  ↓
从 GitHub 开源 AI 信息源 + 实时新闻搜索选出当下最热 1 条可靠消息
  ↓
精选 + 润色重写 → ≤250 字口语化中文短文案（含字数统计与来源提示）
  ↓
按文案调性二选一风格（不混搭）→ 生成 4 张同话题不同角度竖屏图（3:4，1536×2048）
  ↓
落盘本地底稿 stickers/YYYY-MM-DD/HHMM.{md,jpg,-2.jpg,-3.jpg,-4.jpg}
  ↓
经 127.0.0.1:1080 代理：素材库上传（scene=1）→ 表单编码存贴图草稿（type=77, share_page_type0=8）
  ↓
执行 4 项存后强制核查（ret 0 + 总数 +1 + item_show_type 8 递增 + 禁区未动）→ 汇报 appMsgId
  ↓
人类在手机端「公众号助手」逐条预览 → 无误后当场扫码发表
```

## 关键硬规格速查表

| 维度 | 现行标准规则 |
| :--- | :--- |
| **贴图构成** | 至少 **4 张**竖屏图 + **1 段 ≤250 字**中文文案（含标点空格，不含标题/来源行） |
| **图片规格** | **3:4 竖屏、`1536×2048`**，文字极少、画面清晰、4 角度不重复（注：2026-10-16 21:00 首条样本使用旧规 `9:16 / 1152×2048`，同日 21:37 起全量升级为 `3:4 / 1536×2048`） |
| **图片风格** | 每条仅选一种、严禁混搭：① **漂亮唯美精美梦幻**（默认优先）；② **幽默俏皮搞笑**（轻松/梗/卡通） |
| **每日节奏** | 北京时间 `07:00–21:00` 整点各 1 条，共 **15 条/天**；不在时段跳过，绝不回补过去时段 |
| **代理通道** | 固定中国 SOCKS5 代理 → 本地转发 `127.0.0.1:1080`，仅用于 `mp.weixin.qq.com` |
| **后端存草稿** | 必须 **表单编码** `application/x-www-form-urlencoded`（JSON 会报 `200002`）+ 图片先走素材库上传（`scene=1`、`writetype=doublewrite`、`groupid=1`）+ `sub=create`、`type=77`、`share_page_type0=8` |
| **存后门禁** | 仅当 `ret 0` + 拿到 `appMsgId` + 草稿总数 `+1` + `item_show_type 8` 正确增加 + 4 图与文案完整 + 测试/重复/文章草稿均未动，才可汇报成功 |

## 专题参考文档导航

| 参考文档 | 涵盖章节与直接可用模板 |
| :--- | :--- |
| [references/setup-cadence-and-prompts.md](references/setup-cadence-and-prompts.md) | **准备清单、每日节奏、文案/生图规范与 3 条一键指令**：5 项前置准备（代理配置表、9+ GitHub AI 开源信息源、2 大风格参考库）、`07:00–21:00` 15 档节奏表、≤250 字文案模板与 6 大避坑、4 图固定角度分工、梦幻/搞笑 2 套提示词模板与自检表，以及可直接发给 Muse/Agent 的「单条准备 / 批量核查 / 定时任务」3 套一键指令。 |
| [references/wechat-draft-api-and-verification.md](references/wechat-draft-api-and-verification.md) | **本地归档、微信贴图后端接口、存后核查与完整实战样本**：`stickers/YYYY-MM-DD/HHMM.*` 目录规范、实测已验证的素材库上传与 `type=77` 表单存草稿核心参数、4 项核查门禁与证据文件结构，以及 `2026-10-16 21:00` 首条真实贴图（Meta Muse Spark Open，205 字、`appMsgId 100000950`）全记录。 |
| [references/mobile-publish-and-troubleshooting.md](references/mobile-publish-and-troubleshooting.md) | **手机端预览发表 SOP、7 大故障排查与每日勾选清单**：公众号助手预览与当场扫码发表步骤、7 类高频异常熔断解法（`127.0.0.1:1080` 断连、会话过期、`200002` 参数错、临时 `file_id` 无 `cdn_url`、草稿数不符、超字数/缺图/混搭、无热点停更）以及早/中/晚手机端日常核对清单。 |
