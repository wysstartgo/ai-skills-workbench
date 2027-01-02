# Playwright 确定性逐帧渲染、FFmpeg 竖屏合成与治愈系起号矩阵

---

## 一、为什么必须用“虚拟时钟逐帧”而不是直接录屏？

直接用 OBS 或 `MediaRecorder` 实时录 3D 网页存在两大顽疾：① 高阴影+粒子渲染掉帧会导致车速忽快忽慢；② 浏览器后台节流会直接卡死。

**标准确定性渲染协议（Deterministic Frame Stepping）**：
1. 在 Three.js 网页里判断 `?capture=1`（或调用 `window.__setCaptureMode(true)`）时**暂停 `requestAnimationFrame` 自动循环**；
2. 暴露同步渲染函数：
   ```javascript
   window.__renderAtFrame = (frameIndex, totalFrames) => {
     const t = (frameIndex / totalFrames) * DURATION_SECONDS; // 精确虚拟时间秒数
     updateWorldAtTime(t);      // 按 t 确定性更新车位、风车转角、粒子位置与10秒切景
     renderer.render(scene, camera);
   };
   ```
3. Playwright 循环 `i = 0 .. 719`（24fps × 30s = **720 帧**）：
   - 每次调用 `await page.evaluate(([i, n]) => window.__renderAtFrame(i, n), [i, totalFrames])`；
   - 再对 `<canvas>` 或舞台容器执行 `screenshot({ path: 'frames/frame_0001.png' })`；
   - 即使单帧在普通笔记本 CPU 上渲染耗时 200ms，最终合成的 MP4 依然丝滑恒定 24fps、零掉帧！

---

## 二、FFmpeg 720 帧竖屏合成与音频混流标准命令

### 1. 基础无声高清竖屏 MP4（适配抖音/小红书/视频号/X 全平台）
```bash
ffmpeg -y -framerate 24 -i frames/frame_%04d.png \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -movflags +faststart \
  output/pocket_highway_30s.mp4
```

### 2. 叠加轻柔治愈白噪音/Lo-Fi 音乐（自动 1.5s 淡入淡出）
```bash
ffmpeg -y -framerate 24 -i frames/frame_%04d.png -i bgm_lofi.mp3 \
  -map 0:v:0 -map 1:a:0 -shortest \
  -vf "scale=1080:1920:flags=lanczos" \
  -af "afade=t=in:st=0:d=1.2,afade=t=out:st=28.5:d=1.5,volume=0.85" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -movflags +faststart \
  output/pocket_highway_30s_bgm.mp4
```

---

## 三、单文件 `< 700 KB` 交互式 HTML 打包规范（《口袋公路》UI 蓝图）

- **单文件内联**：将精简版 Three.js 运行时（或 ESM 打包产物）+ 全部程序化建模与 CSS/HUD 内联进单个 `.html` 文件，总体积轻松压在 **< 700 KB**，微信/群聊直接发文件双击即玩。
- **核心交互控件（复刻原版《口袋公路》）**：
  - 左侧竖屏 3D 舞台 + 顶部全屏按钮 + 底部时间轴进度条（`00:00 / 00:30`）；
  - 右侧「沿途风景」栏：**三站连播开关** + 3 张实时缩略图场景卡（枫林小径 / 初雪木屋 / 风车花田）；
  - 底部调节区：**光照强度（0–100%）** + **跟拍距离（60%–140%）** + 主按钮「导出 30 秒短片」/ 副按钮「保存画面（Canvas PNG 一键下载）」。

---

## 四、治愈系“口袋公路”矩阵日更起号打法（来源：@jev_chat 灵感帖）

1. **强辨识度 IP 资产锁定**：**同一辆车（橘白露营车 + 车顶双皮带行李箱）+ 同一个高位微缩跟拍视角**，刷到 0.5 秒即认出账号。
2. **无限低成本世界观延展**：把季节、地貌、天气、太阳仰角与路侧地标做成 JSON 参数，30 秒一条批量日更——“秋天的森林、雨后的江南、飘雪的北海道、日落的冰岛公路、樱花隧道、沙漠星空站”。
3. **高粘性评论区互动钩子**：
   - 文案模板：“**今天第 XX 站：带打工人去【初雪木屋】兜风 30 秒。下一站你想把车开去哪里？评论区点赞最高的地名，明天用代码修路带你去！**”
4. **全平台一鱼多吃**：抖音 / 小红书 / 微信视频号 / X / YouTube Shorts 直接无水印多端分发，同时可以把交互 HTML 部署为粉丝互动小站实现私域沉淀或定制车牌接单。
