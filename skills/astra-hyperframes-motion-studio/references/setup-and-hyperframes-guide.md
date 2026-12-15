# Codex × GPT-6.3 Astra 环境安装与 HyperFrames 四种接入方式

> 数据对齐原文第 02–05 节及官方仓库 [`heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes)。

![GitHub heygen-com/hyperframes 开源仓库截图](../assets/images/01_github_heygen_hyperframes_repo.jpg)

---

## 1. 本地基础环境检查（第 03 节）

确保安装最新版 Codex 并切换到 `gpt-6.3-astra`，且满足 Node & FFmpeg 最低版本要求：

```bash
# 1) 安装或更新 Codex CLI
npm install -g @openai/codex@latest
codex
# 在 Codex 会话中执行：
/model   # 选择 gpt-6.3-astra（桌面端在更新后于输入框下方模型选择器中切换）

# 2) 检查运行依赖
node -v            # 必须 >= 22.19
ffmpeg -version    # 必须正常输出版本号
```

缺失 FFmpeg 时一键安装：
- macOS：`brew install ffmpeg`
- Ubuntu / Debian：`sudo apt install ffmpeg`
- Windows：`winget install Gyan.FFmpeg`

---

## 2. 将 HyperFrames 接入 AI 的 4 种方式（第 04 节）

### 方式一：Codex 官方插件（课程首推，配合发布片工作流最佳）

```bash
codex plugin marketplace add heygen-com/hyperframes
codex plugin add hyperframes@hyperframes
```
重启 Codex 后，Astra 会自动按需加载 HyperFrames 技能说明。

### 方式二：通用 Coding Agent Skills（适配 Codex / Claude Code / Cursor / Gemini CLI）

```bash
npx skills add heygen-com/hyperframes    # 交互菜单勾选 "Core Skills"
# 或脚本静默更新：
npx hyperframes skills update
```

Core Set 提供 6 个技能，最核心的三支为：
- `/hyperframes`：主入口技能，负责一切 HTML 动画、字幕与视频工程构建；
- `/hyperframes-registry`：内置约 `450` 个可复用组件（转场、标题、动态排版、图表 race、运镜）；
- `/reverse-any-video`：将任意参考视频逆向重构成可编辑的 HyperFrames 工程。

**Claude Code 对应安装指令**：
```bash
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
```

**扩展能力（来自 HyperFrames 官方仓库与社区）**：
- 核心工作流技能：`/style-sampling`、`/slideshow`、`/figma`、`/remotion-to-hyperframes`
- 社区技能集（`hyperframes-community-skills`）：`camera-3d-captions`、`vox-explainer`、`p5-paint-animation`、`prod-by-claude`、`session-story`、`day-in-my-life`、`duo`、`x-posting-license`

### 方式三：免终端托管 MCP（ChatGPT / Claude / Grok）

使用 HeyGen 托管 MCP 地址（需登录 HeyGen 账号，远程渲染消耗 HeyGen Credits）：
```plaintext
https://mcp.heygen.com/mcp/hyperframes
```
- **Claude**：`Settings -> Connectors -> Add custom connector` 粘贴 URL 并授权；
- **Grok**：在 Connector 目录直接搜索官方 `HyperFrames by HeyGen`；
- **ChatGPT**：Beta 支持 Business / Enterprise / Edu 空间；Plus 与 Pro 用户建议用本地 Way 1。

### 方式四：HyperFrames Studio 零代码编辑器（网页 / 桌面端）

打开 [`hyperframes.studio`](https://hyperframes.studio) 即可浏览器在线试用或下载 Mac/Win/Linux 桌面端（免费方案内置 Agent，网页新账号附带一次最高 20,000 Credits）。

---

## 3. 10 分钟跑通首条 HTML→MP4 渲染（第 05 节实测）

```bash
npx hyperframes init my-video
cd my-video
npm run dev              # 或 npx hyperframes preview（浏览器时间轴实时预览）
npm run check            # 校验合成规范与时间标签
npx hyperframes render   # 渲染输出至 renders/*.mp4
```

![作者 48.7 秒渲染出 10 秒 1080p MP4 的终端实录](../assets/images/02_terminal_hyperframes_init_render_48s.jpg)

![HyperFrames Studio 可视化时间轴与逐帧批注右侧面板](../assets/images/03_hyperframes_studio_timeline_ui.jpg)

### 极简 HTML 轨道 + GSAP 注册写法（封面《升月》示例原理）

```html
<div id="root" data-composition-id="main" data-start="0" data-duration="10"
     data-width="1920" data-height="1080">
  <img id="sky"   class="clip" data-start="0" data-duration="10"  data-track-index="0" src="sky.png" />
  <h1  id="title" class="clip" data-start="0" data-duration="7.4" data-track-index="1">GPT-6.3 Astra</h1>
  <img id="moon"  class="clip" data-start="0" data-duration="10"  data-track-index="2" src="moon.png" />
  <div id="end"   class="clip" data-start="7.4" data-duration="2.6" data-track-index="6">
    This clip is one HTML file.
  </div>
</div>

<script>
const tl = gsap.timeline({ paused: true });
tl.fromTo("#moon",  { y: 330 }, { y: 0, duration: 2.6, ease: "power3.out" }, 0.2);
tl.fromTo("#title", { y: 420, opacity: 0 }, { y: 0, opacity: 1, duration: 2.4, ease: "power4.out" }, 1.1);
tl.to("#title", { opacity: 0, duration: 0.5 }, 6.8);
tl.fromTo("#end", { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 0.7 }, 7.5);

window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
</script>
```
> **设计技巧**：`#title`（track 1）层级低于 `#moon`（track 2），无需写复杂蒙版即可实现文字从月球地平线背后升起的遮挡效果。

### 首跑三大高频报错一键排查

1. **Chrome not found**：运行 `npx hyperframes browser ensure` 自动安装内置 headless Chrome，或设置 `export HYPERFRAMES_BROWSER_PATH="/path/to/chrome"` 后用 `npx hyperframes doctor` 诊断；
2. **Lint warnings**：运行 `npx hyperframes lint` 查漏掉 `data-start`/`data-duration` 的元素；
3. **成片全黑（Black Video）**：最常见原因是忘记暂停时间轴，或未将 `tl` 注册到与 `data-composition-id` 同名的 `window.__timelines["main"]`。懒得查就直接把报错全文甩给 Astra：`The render failed, here is the output, fix it and render again.`
