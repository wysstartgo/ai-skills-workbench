---
name: paper-theatre
description: Use when producing reusable paper-cutout picture books or animated fairy-tale short films with Paper Theatre (纸上剧场 / paperX)—including creating articulated characters via Codex/GPT-Image (3-sheet vector or whole-picture IP), generating prop sheets and parallax stage sets, writing deterministic timeline scripts, switching across 5 art styles, running ZenMux/macOS voiceovers, rendering 16:9 or 9:16 videos, or browsing the Andersen Universe catalog.
---

# 纸上剧场 · Paper Theatre（可复用角色 IP 与代码驱动动画工坊）

本技能整合实践哥 Li（`@MinLiBuilds`）的开源动画系统 **纸上剧场（paperX，MIT 协议）** 全套内容：长文方法论、在线展示台（`https://labs.minlibuilds.com/paperX`）、GitHub 仓库（`https://github.com/limin112/paperX`）的官方 Skill、全部 8 份生图提示词模板、`universe/GUIDE.md` 制作规范及 14 张实景原图。

![纸上剧场角色 IP 阵容封面](assets/images/01-cover-ip-cast-lineup.jpg)

## 核心理念：图像模型只用一次，演出全靠代码

传统视频模型做动画有四大痛点：**换镜头变脸、微调动作需整段重算、资产无法跨片复用、算力昂贵**。纸上剧场回归真实动画工作室逻辑：
1. **角色只画一次**：用图像模型（Codex / GPT-Image）画参考图 + 零件图 + 表情图，一条命令切开、描成纯色形状并装上关节，从此变成可无限复用的普通文件；
2. **剧本即确定性数据**：第几秒谁在哪、做什么动作/表情、镜头怎么走、念什么旁白全部写成时间轴数据，同一秒永远是同一帧，想改哪帧就改几个数字；
3. **五画风一键切换**：彩纸叠层（`paper`）、水彩（`watercolor`）、水粉厚涂（`gouache`）、蜡笔（`crayon`）、彩铅（`pencil`），角色与场景不动，仅换画风文件即可重出成片（横屏 16:9 / 竖屏 9:16 均可）。

> 当前开源宇宙资产规模：**13 个故事（14 个故事规划）、53 个演员、37 个地点、414 个元素、5 种画风**。

![五种艺术画风同镜头一键切换对比](assets/images/14-five-art-styles-comparison.jpg)

## 环境准备与三步上手

### 1. 本机前提与启动双服务
需要 **Node.js ≥ 22**、本机装有 **Chrome**、`ffmpeg` 在 `PATH` 中；若使用系统自带 `say` 配音需 macOS（配置 `ZENMUX_API_KEY` 则可走 GenAI 高自然度配音）。

```sh
git clone https://github.com/limin112/paperX
cd paperX
npm install
npm start
```

`npm start` 同时拉起两个本地服务：
- `5183`（`npx vite`）：素材展示页 `http://localhost:5183/workbench.html` 与播放器 `http://localhost:5183/play.html?story=<id>&style=paper`（首次打开自动生成目录约 3–4 分钟，之后秒开）。
- `5184`（`npx vite --config vite.film.config.mjs`）：截图和出片专用，保存代码不会刷新页面。动工前用 `curl -s -o /dev/null -w "%{http_code}" http://localhost:5184/api/files` 检查是否存活。

### 2. 接入 AI 编程助手（OpenCode / Qoder / Codex 等）

```sh
curl -fsSL https://opencode.ai/install | bash   # 安装 OpenCode
opencode auth login                             # 选 StepFun，填入 API Key
opencode -m stepfun-ai/step-5                   # 在 paperX 仓库根目录启动
# 或单命令直跑：
opencode run -m stepfun-ai/step-5 "用纸上剧场做一支一分钟的《丑小鸭》"
```

### 3. 核心命令速查

| 目的 | 标准命令 |
| :--- | :--- |
| 刷新展示页素材目录（彩纸 / 全五画风） | `node tools/catalog.mjs` / `node tools/catalog.mjs --all-styles` |
| 导入三图生成矢量角色 | `node tools/import-character.mjs <id> --parts refs/<id>-parts.png --faces refs/<id>-faces.png --name <名> --skeleton humanoid\|fishtail [--no-back-hair]` |
| 导入整图高保真 IP 角色（如鲸鱼娘） | `python3 tools/picture-character.py refs/<id>-picture.json` |
| 生成角色设定图（默认彩纸 / 水彩） | `node tools/sheet.mjs <id>` / `node tools/sheet.mjs <id> --style watercolor` |
| 导入道具表为元素 | `node tools/import-elements.mjs <主题> --sheet refs/el-<主题>-1.png --names a,b,c` |
| 检查元素表 / 地点三景 / 故事封面 | `node tools/elements.mjs <主题>` / `node tools/setshot.mjs <地点id> [--zoom 1]` / `node tools/covershot.mjs <故事id>` |
| 抽取成片指定秒数静帧 | `node tools/stills.mjs story:<id> paper <名> 20 55` |
| 配旁白（推荐 ZenMux + 听音核字 / 回退系统 `say`） | `node tools/zenvoice.mjs <id> --check` / `node tools/voice.mjs <id>` |
| 渲染最终视频（横屏 1920 / 竖屏 9:16） | `node tools/film.mjs story:<id> paper 1920` / `node tools/film.mjs story:<id> watercolor --ratio 9:16` |

## 关键红线（绝不可违背）

- **不用视频模型、不从网上下载图片**：图像模型只用于生成角色和道具表（`character-pipeline.md`、`place-and-elements-pipeline.md`）。
- **一次只跑一个渲染命令**：检查阶段一律用默认彩纸画风（蜡笔/彩铅慢 2–4 倍），定稿后再换画风出片。
- **必须用读图工具亲眼验收**：命令跑通不算完成；角色、地点、静帧必须逐张打开核对，至少改 1–2 轮（同一生图请求最多重发 2 次）。
- **不写额外检查脚本、不做无休止多轮自查**，也不修改 `kit.mjs`、`cast.mjs`、`src/play/`、`tools/import-*.mjs` 等公共底层文件。
- **新片优先使用生成角色**（`tools/paper/cast/` 下以 `-g` 结尾及 `sea-king`）；用户口令中括号里的英文 id（如 `gerda-g`、`toy-room`）必须严格采用。

## 专题参考文档与原版提示词导航

| 参考文档 | 核心内容与内置图文 |
| :--- | :--- |
| [references/film-directing-and-voiceover.md](references/film-directing-and-voiceover.md) | **一句话拍片全流程**：目录读取、分场故事打磨 5 准则、剧本 `universe/films/<id>.mjs` 全字段（`camera`/`act`/`mood`/`reflect`/`rides`/`swap`/`layer`/`sparkle`）、8 条镜头构图铁律、静帧抽检、ZenMux 与系统配音及出片交付规范。 |
| [references/character-pipeline.md](references/character-pipeline.md) | **双路线做角色 IP**：路线 A（三张图 `1-reference` / `2-parts` / `3-faces` → `import-character.mjs` → `NUDGE` 精调，支持 5 画风）；路线 B（整图高保真 IP 如「鲸鱼娘」：`4-noarms` / `5-arms` / `6-face` + `picture.json` → `picture-character.py`）。 |
| [references/place-and-elements-pipeline.md](references/place-and-elements-pipeline.md) | **做元素与多层视差地点**：地点简报、纯品红底（`#FF00FF`）道具表生图、`import-elements.mjs` 切图入库、`StageSet` 坐标尺度（3200–4000 × 1500–2200，角色高 570）、远中近景 `depth` 与微动效、`marks` 站位与 `setshot` 验收。 |
| [references/studio-guide-and-case-studies.md](references/studio-guide-and-case-studies.md) | **工作室规范、任务书模板与实战复盘**：完整仓库目录与 `GUIDE.md` 骨骼/零件命名/rig 标记/SVG 常见坑、两份真实任务书模板（《冰雪女王》角色+拍片 / 一句话原创年夜饭）、10 个真实项目 3.8 小时 / \$20.58 账本、同一角色跨 3 故事复用、展示页工作台指南、未来玩法与 V1 已知限制。 |
| `references/prompts/`（8 份原版生图模板） | 直接替换 `{{...}}` 即可喂给 `codex exec -m gpt-6-astra`：[1-reference.md](references/prompts/1-reference.md)、[2-parts-humanoid.md](references/prompts/2-parts-humanoid.md)、[2-parts-fishtail.md](references/prompts/2-parts-fishtail.md)、[3-faces.md](references/prompts/3-faces.md)、[4-picture-noarms.md](references/prompts/4-picture-noarms.md)、[5-picture-arms.md](references/prompts/5-picture-arms.md)、[6-picture-face.md](references/prompts/6-picture-face.md)、[place-1-elements.md](references/prompts/place-1-elements.md)。 |
