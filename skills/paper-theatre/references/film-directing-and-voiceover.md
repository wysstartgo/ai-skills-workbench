# 一句话拍片：导演剧本、镜头规范、配音与出片全流程

本文档对应官方 `paper-theatre` 主流程，完整覆盖从“用户说一句话”到交付带旁白字幕 MP4 成片的 8 个标准步骤。

![纸上剧场成片画面示例：《冰雪女王》《皇帝的新装》《失落的王冠》](../assets/images/06-films-showcase-3.jpg)

## 一、8 步标准制片流水线

### 步骤 1：读需求与刷新目录
- 用户可能只给一句话（如“用纸上剧场做一支一分钟的《丑小鸭》”），也可能附带时长、画风、横竖屏和从展示页复制的英文 id（如 `gerda-g`、`paper-dancer-g`、`toy-room`）。
- **括号或文中出现的英文 id 必须用上**；未指定项按默认：**约 1 分钟、彩纸画风（`paper`）、16:9 横屏**。
- 执行 `node tools/catalog.mjs` 刷新 `public/catalog/catalog.json`；若 `universe/stories/<id>.json` 已有故事规划，优先从其 `cast`、`places` 取素材；已有成片时先问用户是重做还是修改。

### 步骤 2：缺素材先补齐
- 新片只用**生成角色**（`tools/paper/cast/` 下文件名以 `-g` 结尾及 `sea-king`）。
- 缺少的角色按 [character-pipeline.md](character-pipeline.md) 制作，缺少的地点按 [place-and-elements-pipeline.md](place-and-elements-pipeline.md) 制作。

### 步骤 3：先磨故事分场大纲，再写剧本
先写分场大纲，再以“挑剔观众”视角自检一遍：
1. **5 秒钩子**：开头 5 秒内主角出场，并带一个悬念或好看的动作；
2. **一场一变化**：每场只讲一件事，且至少有一次肉眼可见的变化（有人进来、道具移动/变化、天气变化）；
3. **首尾回收**：结尾呼应开头出现过的意象或物件；
4. **短旁白原则**：单句旁白 **≤ 22 个字**，每场 **2–4 句**——画面能演明白的绝不用旁白说；
5. **确认节奏**：用户只给一句话想法时，先把分场大纲发用户确认再拍；用户已给完整情节或明确要求“直接接着做”时无需停顿。

### 步骤 4：编写确定性剧本（`universe/films/<id>.mjs`）

格式规范见仓库 `src/play/director.js` 头部注释，完整成片样板为 `universe/films/little-mermaid.mjs`（6 场）与 `universe/films/ugly-duckling.mjs`（5 场，附 `.plot.md` 与 `.notes.md`）。

#### 基础演出语法
- **场景与站位**：每场 `place` 填地点 id；角色位置填地点的 `marks` 名称或 `[x, y]`（**脚底坐标**）。
- **镜头 `camera`**：`[[时间, 目标, 缩放], ...]`，每场设 **4–6 个关键点**——开场先拉远交代环境（缩放 `0.6–0.8`），说话或特写表情时推近（`1.0–1.3`）；`'@名字'` 表示跟拍该角色。
- **通用动作 `act`**：`wave`、`waveBack`、`cheer`、`point`、`pointBack`、`reach`、`hold`、`nod`、`shake`、`jump`、`surprise`、`sad`、`laugh`、`shiver`、`cast`，以及 `sit`（坐下）、`hug`（拥抱）、`clap`（拍手）。
- **表情 `mood`**：`mouth` 用 `smile` / `grin` / `o` / `frown`，`eyes` 用 `open` / `shut`，`brows` 从 `-12`（担心）到 `12`（惊讶）。
- **视线、进退场与特效**：看向某人用 `look`；进出场用 `go` 走到画面外 `marks`；特效支持 `flash`、`shake`、`sparkle`、`bubbles`。
- **竖屏适配（9:16）**：镜头横向仅可见 **1080 单位宽**，角色站位必须靠得更近。

#### 进阶演出写法
- **水面倒影（可映出另一个角色）**：`cast` 里配 `reflect: { y, as, alpha, from }`（样板 `universe/films/reflect-test.mjs`）。
- **骑乘**：`cast` 里配 `rides: '角色名'`（样板 `universe/films/ride-test.mjs`）。
- **换装与换色**：`cast` 里配 `rig: { outfit: 'robe' }`，中途用 `{ t, ..., do: 'swap' }` 切换。
- **场景可控道具（雪橇、纸船等）**：开场状态写在 `items`，中途用 `{ t, item: 'sleigh', do: 'move' | 'hide' | 'show' }` 控制。
- **钻进特定前景层（火里、船里、浪后）**：地点文件定义命名角色层后，在 `cast` 中写 `layer: '层名'`。

#### 生成角色（`-g`）专属注意事项
- 表情仅支持嘴型 `smile` / `grin` / `o` / `frown` / `shy` 与眼睛 `shut`，**无独立眉毛控制**。
- 无实体手持道具；手里的火光、月光、魔法统一用 **`sparkle`** 表现：`steady: true` 保持常亮、`halo` 加柔光圈、`size` 放大、`at` 写角色名时光点自动落在身体中部双手捧着的高度。
- `look` 仅让头部轻微转动，不够明显；表达“抬头看/望向远处”需靠**镜头构图 + 画面内真实出现被看物体**。
- 默认缩放为 **`0.64`**（场景中约 570 单位高）；儿童可调小至约 `0.56`，远景角色更小。

### 步骤 5：镜头构图 8 条铁律 & 静帧验收

写镜头和摆位时逐条过检：
1. **谁说话谁入镜**；两人对话必须同框；
2. **核心高潮居中放大停够久**（关键动作与特效够大、够亮、留足停留时间）；
3. **视线/指向同框**：伸手够、指着、看着的对象必须在同一画面内；
4. **定格收尾完整**：最后一个画面里的人物不可被边缘切掉或被他人遮挡；
5. **自然移动时长**：从一处走/游到另一处至少给 **1.5 秒**，杜绝瞬移；
6. **不遮脸原则**：手捧光效放在胸口前/下巴以下，不盖脸；前景雪/雨/花瓣不遮挡眼睛；
7. **合理遮挡关系**：水中人物前方应有浪层挡住下半身；道具不与人互相乱挡；
8. **高墙与天空留白**：地点中的高墙/栏杆仅占画面下半部；有烟花、月亮、流星时镜头拉远至看得见天空。

写完剧本立刻抽静帧肉眼验收（每场至少看 2 帧，生成在 `shots/<名>-<秒>.jpg`，不对即调）：

```sh
node tools/stills.mjs story:<id> paper look 20 55
```

![海底宫殿多层纸偶同台成片帧](../assets/images/09-seabed-palace-video-frame.jpg)

### 步骤 6：配旁白与冲突排查

- **推荐方案（ZenMux GenAI 配音）**：环境变量配置 `ZENMUX_API_KEY` 后，在剧本 `voices` 字段给旁白和说话角色分配音色（如 `narrator: { zen: 'Achernar' }`、`mer: { zen: 'Aoede' }`，可附一句英文 `style` 描述嗓音气质；**同一角色跨片保持同一音色**），再执行：
  ```sh
  node tools/zenvoice.mjs <id> --check
  ```
  自动输出 `out/<id>-voice.wav`、记录每句真实时长，并调用听音模型核对是否念错字（他/她及同音字差异不算错）。
- **无 Key 回退方案（macOS `say`）**：`node tools/voice.mjs <id>`（偏电子音，仅限 macOS）。
- **时间重叠修复**：若报 `overlap`，将后一句时间戳后移或将前一句提前。

### 步骤 7：渲染成片与更新封面

```sh
node tools/film.mjs story:<id> paper 1920                      # 横屏 16:9 -> out/<id>-paper.mp4
node tools/film.mjs story:<id> watercolor --ratio 9:16         # 竖屏水彩 -> out/<id>-watercolor-tall.mp4
```

- 出片时若存在对应旁白 `.wav` 会自动混音并按真实时长压制字幕。
- 成片满意后，更新对应故事文件 `universe/stories/<id>.json` 中的 `cover`（`{ "film": "<成片id>", "t": 秒 }` 取最好看的一帧，或 `{ "scene": { place, camera, cast, beats }, "t": 秒 }` 摆拍），用 `node tools/covershot.mjs <故事id>` 验收，并跑 `node tools/catalog.mjs` 刷新展示页。

### 步骤 8：交付说明清单
交付成片时简明交代 4 项：
1. 视频文件路径与最终时长；
2. 本次新建的素材列表；
3. 自己实际检查过的静帧路径；
4. 尚未满意的瑕疵（**若未亲耳听过旁白必须直说**）。
