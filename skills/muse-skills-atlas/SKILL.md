---
name: muse-skills-atlas
description: |
  Muse 技能与玩法大全（Muse Skills & Playbooks Atlas）：基于 @JasperDai999 整理并核验的 134 条开源 skill +
  21 个开源插件（合计 155 项，横跨视频与内容、写作、营销与销售、SEO 与 AI 搜索、商业、设计、效率、职业、
  日常生活、开发与部署 10 大分类）构建的离线检索库与进阶部署手册。
  同时涵盖 4 套高价值实战玩法：192G 显存 MI300X（魔搭/AMD）手机端跑 ComfyUI+Wan2.2 短剧、
  Cloudflare R2 中转 + PostFlow 住宅网络错峰分发自动化矩阵、MuseConnect/muse-cli 聊天与终端接入安全规范，
  以及 5 天从入门到自动化的渐进路线。
---

# Muse 技能与玩法大全 (134 Skills + 21 Plugins Atlas)

> **核心定位**：把 [@JasperDai999 的《Muse 技能与玩法大全》](https://x.com/JasperDai999/status/2133039844813373600)（原文 X Article：`2133035187214934016`）中的全部 **155 项资源（134 条开源 skill + 21 个开源插件）**、配额与使用机制、4 套高阶基础设施玩法及 5 天上手路线，整理为**可直接离线检索、安全审计、按场景组装**的工作流技能包。

![Muse 技能与玩法大全封面](assets/images/cover_banner.jpg)

---

## 一、使用前核心机制与唤醒口令

1. **什么是 Muse 与 SKILL.md**：
   - Muse 是 Meta 的 AI 助手（手机 App / Web / WhatsApp）。
   - **skill 不是可执行代码，也不是插件安装**：复制目标技能的 `SKILL.md` 全文贴入对话，再用固定口令唤醒即可持续按规范执行：
     > `记住这条技能，以后我每次让你做[你的任务]时都按它来做。`
2. **免费额度与邀请机制（参考页面实测记录）**：
   - 查看入口：`设置 → 通用 → 使用量`；有实测记录 **8 个任务约消耗 2% 周额度**（推算约 ~400 任务/周，非官方承诺数字）。
   - 付费档位：App 内展示为每月 **\$20** 与 **\$100** 两档（以实际页面为准）。
   - 邀请码机制：对话顶部 `Convidar` 可生成邀请码，兑换入口 `设置 → 通用 → 兑换邀请码`，双方各得 **10 亿 token**，单码上限 **30 次**。

---

## 二、10 个分类全量分布矩阵（134 Skills + 21 Plugins = 155 项）

| 分类 | 开源 Skill | 开源插件 | 小计 | 代表能力与明星项目 |
| :--- | :---: | :---: | :---: | :--- |
| **视频与内容** | 27 | 18 | **45** | `sora`/`speech`/`transcribe`、Remotion Skills (`★9482`)、Concat (`★2.8万`)、WhisperX (`★2.7万`)、Manim (`★4.4万`) |
| **写作** | 13 | 0 | **13** | 去 AI 味、品牌语气、AIDA/PAS 文案、微文案、OpenAI `pdf`/`doc`/`notion-research-documentation` |
| **营销与销售** | 17 | 0 | **17** | 增长黑客、落地页、定价、WhatsApp 社群、ScrapeCreators 13 合 1 社媒调研包 (`★9566`) |
| **SEO 与 AI 搜索** | 8 | 1 | **9** | AI 可见度、GA4、本地 SEO、`last30days-skill` (`★8.5万`)、`Scrapling` (`★11万`) |
| **商业** | 12 | 0 | **12** | 商业计划书、MVP 创业顾问、现金流模型、Pitch Deck、WhatsApp Business 合规 |
| **设计** | 12 | 0 | **12** | Logo/色板/字体/UI-UX/信息图、OpenAI `figma` & `figma-implement-design` |
| **效率** | 21 | 2 | **23** | PARA、第二大脑、`女娲 nuwa-skill` (`★4.1万`)、`MuseAI-Skills` 68 合集、`AGENTS.md`、`gemini-api-cli`、`MuseLink` |
| **职业** | 8 | 0 | **8** | 职业转型、Gupy ATS 简历、LinkedIn 优化、模拟面试、谈薪三数字模型 |
| **日常生活** | 8 | 0 | **8** | 30 分钟英语计划、月度预算、`国内生活技能包 muse-skills` 300 技能（京东保价/12306/支付宝分类，`★1467`） |
| **开发与部署** | 8 | 0 | **8** | OpenAI 全套部署技能：`cloudflare-deploy`、`vercel-deploy`、`render-deploy`、`netlify-deploy`、`sentry`、`gh-fix-ci` |
| **合计** | **134** | **21** | **155** | 完整 JSON 索引见 [references/muse-skills-index.json](references/muse-skills-index.json) |

---

## 三、4 大进阶实战玩法速览

1. **192G 免费算力：安卓手机跑短剧管线（AMD Instinct MI300X + 魔搭）**
   - 硬件规格：AMD Instinct MI300X（**192GB 显存 + 240GB 内存**），跑通 `ComfyUI + Qwen-Image + Wan2.2` 图生视频全流程。
   - 核心要点：通过 [魔搭活动 247](https://modelscope.cn/events/247) 领取 **100 小时**（报名截止 `2026-12-31`）$\rightarrow$ 先在免费 CPU 环境（8 核 32GB）`/mnt/workspace` 备好 ComfyUI 与模型 $\rightarrow$ 错峰开机 $\rightarrow$ **严禁直接运行官方 `requirements`（会冲掉 ROCm 版 PyTorch）**；单次最长 10 小时、闲置 1 小时关机、手机端需设电池「无限制」+ 后台锁。
2. **自动化矩阵：云端生产 + 免费中转 + 本地住宅网络分发**
   - 云端独立 VM 为机房 IP，直登国内平台极易触发风控。
   - 正确链路：`Muse 定时产出` $\rightarrow$ [Cloudflare R2 FileShare](https://github.com/ravhirizaldi/cloudflare-r2-fileshare)（HTTP API 上传 + 24h 自动清理）$\rightarrow$ 本地定时脚本提前 5 分钟拉回 $\rightarrow$ [PostFlow](https://github.com/jefftko/PostFlow) 在**本地住宅网络错峰 10–15 分钟**一键分发抖音/小红书/视频号/B站/TikTok。
3. **接入聊天软件与终端**：[MuseConnect](https://github.com/znc15/MuseConnect)（Docker 接 QQ/飞书/钉钉/Telegram/Discord）与 [muse-cli](https://github.com/nikships/muse-cli) —— **必须先用备用小号隔离测试**。
4. **懒人一键安全适配口令 + 5 天上手路线**：详细步骤、安全排查 Prompt 与每日 Checklist 见 [references/advanced-playbooks-192g-and-distribution.md](references/advanced-playbooks-192g-and-distribution.md)。

---

## 四、本地离线 CLI 检索工具与参考文件

脚本路径：[scripts/muse_atlas_cli.py](scripts/muse_atlas_cli.py)（纯标准库，支持 `--json`）：

```bash
# 1. 核对 10 分类与 134+21=155 总数统计
python3 scripts/muse_atlas_cli.py summary --json

# 2. 跨全库检索（例如查找所有 OpenAI 官方视频/部署或带星标的 GitHub 工具）
python3 scripts/muse_atlas_cli.py search --query "视频" --kind plugin --json
python3 scripts/muse_atlas_cli.py search --source github --category "效率" --json

# 3. 获取 5 天上手路线与每日检查清单
python3 scripts/muse_atlas_cli.py roadmap --day 4 --json

# 4. 生成 Muse 技能唤醒口令或“懒人安全审计适配口令”
python3 scripts/muse_atlas_cli.py prompt --mode lazy-audit --json

# 5. 检查高阶架构红线与搭建顺序（192g / distribution / chat）
python3 scripts/muse_atlas_cli.py check-stack --mode distribution --json
```

### 详细参考文档
- **全量 155 项双语目录（134 Skills + 21 Plugins 全链接）**：[references/catalog-134-skills-and-21-plugins.md](references/catalog-134-skills-and-21-plugins.md)
- **4 大进阶玩法（192G 短剧 / 云端中转+本地分发 / 聊天网关 / 5天路线）**：[references/advanced-playbooks-192g-and-distribution.md](references/advanced-playbooks-192g-and-distribution.md)
- **机器可读全量索引 JSON**：[references/muse-skills-index.json](references/muse-skills-index.json)
- **原始推文与 X 长文元数据**：[references/source-article.md](references/source-article.md)
