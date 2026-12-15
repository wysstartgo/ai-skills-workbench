# 私人动效组件库建设、导演级工作法与 10 条实战 Prompt 全集

> 整理自原文第 06–09 节及 `Prompt Pack`。

## 1. 核心护城河：搭建自己的 `/motion-library`（第 06 节）

每个人都能调同一个大模型，真正拉高成片上限的是你的参考素材库。在 OpenAI 开发者发布片的背后，作者团队搭建了一个包含 **226 个独立动效组件** 的内部资产库（涵盖 Typography、Product UI、Cursor moves、Sound effects 等）：

![OpenAI 内部 226 个动效组件库分类截图](../assets/images/04_openai_motion_226_components.jpg)

> **关键理念**：*“直接给 Codex 看你以前怎么动画化一个鼠标指针，比用文字描述指针怎么动容易十倍。”*

### 建库三条铁律

1. **一个文件只放一个动作**：`光标点击 (cursor click)` 和 `卡片放大 (card zoom)` 拆成两个组件，绝不揉在一块；
2. **按你提问的自然叫法命名**：`typed-title`、`chat-to-work` 比 `comp_014` 更容易被 Astra 精准检索复用；
3. **随手攒零件**：每次跑出一条惊艳的镜头就顺手收进库里，一个月后你的团队就拥有独家“品牌指纹动画风格”。

缺失现成参考时，也可直接从官方库拉取积木起步：
```bash
npx hyperframes add flash-through-white   # Shader 闪白转场
npx hyperframes add data-chart            # 动态数据图表
```

---

## 2. 导演三板斧：先创意后出片 + 双遍自审 + 过夜交付（第 07–09 节）

1. **创意先行（Ideas before pixels）**：永远先让模型给出 10–14 个镜头与转场桥段方案，人工挑选最亮眼的 3–4 个编号后再编码（切忌直接喊 `Make me a cool video`，否则只得到居中渐变大字）。
2. **跨镜头连续性与即兴导演**：Astra 会主动串联前后镜视觉元素（例：把 Codex 加载圆点自动转场成 `GPT-6.3` 中的小数点）；也可单句追改如 `Turn this shot into a racing game. Keep the rain.`
3. **带声双遍自看（Timestamp > Adjective）**：要求每次渲染完必须**开启声音完整看两遍**：专门抓取卡顿、帧率错配（如 60fps 视频里手部按 24fps 抽搐）、突变弹入（未加 ease）、停留不足 2 秒的文字以及音画错拍。人眼提修改意见同样只讲时间戳（`At 0:14 the zoom lands late`），不讲抽象感觉词。
4. **Persistent Mode（`/persistent` 或 `/goal`）过夜模式**：开启桌面端设置 `Settings -> General -> Persistent mode` 后点击无限符号按钮，在手机端散步时随时语音插入修改想法；长跑任务**必须绑定明确的完成判据与最长耗时上限**。

---

## 3. 10 条可直接复制的 Motion Studio Prompt 模板

### 1 · 工作室初始化（Studio setup）
```plaintext
Set up this folder as a motion studio.
Check Node 22.19+ and FFmpeg, install the HyperFrames core skills,
create /refs, /motion-library, /renders and NOTES.md.
Render a 3-second test clip to prove the pipeline works and show me the path.
```

### 2 · 从已有参考视频逆向构建组件库（建库标准模板）
```plaintext
I put {{N}} reference videos in /refs. They are my own work.
For each one, use /reverse-any-video to rebuild it as a HyperFrames project.
Then pull out every reusable piece as its own component in /motion-library:
cursor moves, text reveals, zooms, transitions, UI cards, sound hits.
Write a README with one line and one 2-second preview per component.
Do not invent new styles. I want exactly how these videos move.
```
> 单片细拆版 Prompt：
```plaintext
Watch refs/{{FILE}} with sound. Break it into scenes with timestamps.
For each scene: what moves, how it eases, how long it holds, what sound lands on it.
Then tell me which 5 moves are worth saving as components.
```

### 3 · 先出 10 镜创意清单（停下来等人类点菜）
```plaintext
I want a {{SECONDS}}-second launch video for {{PRODUCT}}.
Audience: {{WHO}}. Feeling: {{FEELING}}.
Here is the rough flow I see: {{CONCEPT IN YOUR OWN WORDS}}.
Do not build anything yet. Give me 10 concrete scene ideas that fit this flow,
each with the transition into the next scene. Stop and wait for my picks.
```

### 4 · 生成第一版初剪（只建相机看得到的 UI + 全打音效）
```plaintext
Build the first cut from ideas {{NUMBERS}}.
Use /motion-library as the reference for how things move.
Keep the UI realistic but only build the parts the camera sees.
Add sound effects on every hit. Target {{SECONDS}} seconds at 60 fps.
Render, watch it end to end, fix what you see, then send me the MP4.
```

### 5 · 强制双遍带声音画自审
```plaintext
After every render, watch the whole clip with sound before you answer me.
Look for: jitter, frame-rate mismatches, elements that pop instead of ease,
text on screen for less than 2 seconds, sound hits that miss the picture.
Give me a list with timestamps, fix each item, render again.
You are done only when a full second watch finds nothing.
```

### 6 · Persistent `/goal` 限时过夜并发精修
```plaintext
/goal Apply every note in NOTES.md and deliver renders/v2.mp4.
Split the scenes across subagents. You have at most {{HOURS}} hours in total.
Done means: renders/v2.mp4 exists, you watched it twice,
and CHANGELOG.md lists what changed per note.
```

### 7 · Blender 3D 写实镜头联动
```plaintext
Build the {{SHOT}} scene in Blender. Generate a reference image first,
then match its light, materials and depth of field.
Render at 60 fps, watch it, and fix any stutter between frames.
```

### 8 · 配乐选曲与 4 帧内对拍微调（Soundtrack）
```plaintext
Here are {{N}} tracks in /music. Listen to each against renders/final.mp4.
Pick the one whose tempo fits the cuts, tell me why,
and move the cut points up to 4 frames so the hits land on the beat.
```

### 9 · 单张静态图拆层转 10 秒动态片（Animate a still）
```plaintext
Here is {{IMAGE}}. Turn it into a 10-second HyperFrames clip.
Split it into layers, give each layer its own track,
and bring them in one after another. End on a clean card with {{LINE}}.
```

### 10 · 渲染报错自动修复（Fix a failed render）
```plaintext
The render failed. Here is the full output: {{PASTE}}.
Find the cause, fix it, run the check, render again,
and tell me in one line what was wrong.
```
