# 招数 3 & 4 全解：Three.js 冻结时钟 60fps 录制 & 云沙箱挂机杂活

![关联视频案例集锦：维港 FPV、月球基地 Three.js 录制、数字人 Renoise 与暴雨城](../assets/images/06-embedded-video-demos.jpg)

---

## 一、招数 3：Three.js 网页 3D“冻结时间”本地录出 1080p 60fps

### 1. 为什么老电脑能录出丝滑 60 帧？
- 浏览器玩 Three.js（例如 GPT-6.3 生成的 9.86 MB 暴雨城、作者 DeepSeek 生成的月球太空站），老电脑实时打开掉帧严重，普通屏幕录制只会录出卡顿。
- **反常识解法**：既然画面是由 `requestAnimationFrame` + 时间戳驱动的，只要用 Playwright 在浏览器注入一段极短的虚拟时钟补丁，**冻结真实墙上时钟，每次人工按 `1/60s`（16.6667 ms）推进虚拟时间并截图**：
  - 哪怕老电脑实际花了 `0.28s` 才画出这一帧（Author 实测月球基地 `2520` 帧共耗时 `12` 分钟），`ffmpeg` 拼出来依然是原生 **42 秒、1920×1080、60fps** 无掉帧大片！

### 2. Three.js 录制三大避坑要点
1. **禁止纯 CPU 软渲染 Headless**：无头 Chrome 默认不启硬件加速（每帧要几分钟），必须带 GPU 参数启动真实 Chrome（macOS 显式启用 Metal，如 `--use-gl=angle --use-angle=metal` 或走有头 Chrome）。
2. **禁止走系统代理**：本地开代理软件常导致 localhost / 静态资源加载卡超时，启动浏览器时显式加 `--no-proxy-server`。
3. **运镜按帧号写死 + 断点续录**：支持 `--start-frame` 断点接续；截图保存完成后抽 3 张关键帧检验光影再让 `ffmpeg` 压制 H.264 MP4。

*(可直接用 `python3 scripts/render_offload.py threejs-recorder-template --out record_threejs.py` 生成完整可跑录制脚本。)*

### 3. 一键复制给 Agent 的招数 3 指令

```text
帮我把这个 Three.js 网页录成 1920×1080、60fps 的视频：
1. 用 Playwright 打开页面，浏览器用带 GPU 的 Chrome（Mac 上开 Metal），不走系统代理。
2. 注入脚本接管 requestAnimationFrame、performance.now 和 Date.now，每帧推进 1/60 秒后截图。
3. 运镜按帧号写在脚本里，支持断点续录。
4. 最后用 ffmpeg 合成 H.264，录完抽 3 帧给我检查。
```

---

## 二、招数 4：Grok Bot / Muse / Renoise 云电脑挂机分工与红线

### 1. 订阅附带云沙箱的真实配置与定位
- **Grok Bot / Muse**：云端完整沙箱，关掉本地笔记本照样挂机干活，但**无独立显卡**（遇到重型 3D 请按招数 2 租按分钟 GPU）。
- **Renoise**：约 **8~9 核 CPU、8 GB 内存**，且支持通过 **MCP** 直接接入 Claude Code / Antigravity；作者实测把香港夜景丢到 Renoise CPU 沙箱里跑，每帧要 `24` 秒（比 Colab T4 慢 6 倍，1 分钟成片跑近一天）。
- **精准分工**：云沙箱 **只接剪辑、HyperFrames 卡片动效、压制字幕、FFmpeg 切气口与转码**；若需要在云上写 `Blender` 工程，仅做 `640×360` 低采样预览，正片一律丢 GPU。

### 2. 零真人云端数字人成片实战管线参考（@leaf_sanren 实测 6 步，仅耗 5.72~14.65 积分）
1. **Nano Banana 3 / 2.1**：用爆款神态截图参考**只换脸**定妆照（放大检查干净度，杜绝肖像风险）；
2. **Gemini Omni 720p**（先跑 `360P/480P` 试错省积分）：首帧驱动+自带原声（要求不看镜头、`No text, no subtitles`，**台词严禁加引号防被画进画面**）；
3. **砍掉片头 1 秒静音**：保住前 3~5 秒完播率；
4. **自拍直出数字分身解说**；
5. **Seed Audio / VoxCPM / IndexTTS**：10s 原声克隆 + 对口型；
6. **HyperFrames 动效 + 切气口扔云沙箱渲染**：切掉句间空白（32 秒压成 26 秒），由 Claude Code 通过 Renoise MCP 在云端完成渲染导出。

### 3. 云沙箱必须绕开的两个坑
- **Renoise 前台 45 秒超时断连**：所有长耗时剪辑/合成命令一律放到后台执行并每隔 1 分钟检查日志；
- **Grok Bot 安全警示**：安全公司 Profero 曾发报告指其沙箱存在凭据泄露隐患，**千万不要往 Grok Bot 云电脑里导入已登录个人账号的浏览器状态/Cookie**！

### 4. 一键复制给 Agent 的招数 4 指令

```text
在云电脑里帮我渲染这个 HyperFrames 工程（Grok Bot、Muse 的云电脑或 Renoise 的云沙箱都行）：
1. 新建一个以今天日期命名的项目文件夹，把工程放进去。
2. 渲染放后台跑，每隔一分钟查一次日志。
3. 渲完检查成片的时长和音画，再传回给我。
4. 如果是 Blender 场景，只渲一张 640×360 的低采样预览图；正片按分钟租显卡去渲，渲完马上关。
```
