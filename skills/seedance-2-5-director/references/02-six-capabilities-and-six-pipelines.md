# Seedance 2.5 六大核心能力与六条标准制片管线

本文档完整拆解 Seedance 2.5 的 6 项核心能力规范与 6 条可重复生产管线，附带官方原生英文提示词与中文解析，以及对应实测视频故事板对照。

---

## 第一部分：六大核心能力深度规范

### 能力 1：50 个参考、三类帧角色与 Elements（防主体走样）

![50 参考文件与角色跨镜头一致性演示](../assets/images/08_video_demo_50_references.jpg)

#### 1. 稳定配额范围（计划创作时以「最稳范围」为准）

| 素材类型 | 硬上限 | 最稳范围（推荐） | 允许但不稳 |
| --- | --- | --- | --- |
| **主体图片** | 30 张（每张最高 4K，含首尾帧） | **1–8 个**不同主体 | 9–12 个主体 |
| **主体视频** | 10 段（合计最长 30 秒） | **1–5 个**主体（每段 5–10 秒） | 6–10 个主体 |
| **音频** | 10 段（合计最长 30 秒） | 仅放任务所需的声音/台词/环境/配乐 | 6–10 个主体 |
| **编辑用参考** | 1 段源视频 + 多张图 | 源视频 **<20 秒**，**1–5 张**图 | 6–8 张图 |

#### 2. 多参考提示词四步写法与六条避坑经验

- **四步**：① 命名并逐行绑定（`@image1 defines <Mara>...`）→ ② 按图/音/视类型分组 → ③ 为主角或主打产品建 `[Profile]` 固定特征块 → ④ 按 `[Scene 1]` / `[Scene 2]` 指定本幕用到的参考，而非全片硬塞。
- **六条避坑**：写清 **提取什么 + 忽略什么**（背景、路人、动作视频里的穿搭）；映射关系写在文本中，图片内手写文字标签无效；同一主体多视角须写明「同一个人且画面只出现 1 个实例」；**超过 5 个主体需多角度时，一角一图比多格拼图更稳**；参考视频已定死运镜动作时只写继承哪些属性，避免文字再述引起冲突。

> **示例 1：多参考分场景（12 秒，4 图 1 音）**
```text
@image1 defines <Mara>: face, hair and build. Ignore the background of the photo.
@image2 defines <Mara>'s outfit: rust wool coat, grey scarf.
@image3 defines the <kettle>: matte black body, wooden handle. Keep its proportions exact.
@image4 defines the location: a narrow galley kitchen. Use the layout only, not the people in it.
@audio1 is <Mara>'s voice.

[Profile: Mara]
One person only. Same face, coat and scarf in every shot.

[Scene 1, 0-6 seconds] Uses @image1, @image2, @image4.
<Mara> enters the kitchen, hangs her scarf on the door hook and switches on the light. Wide shot, static camera.

[Scene 2, 6-12 seconds] Uses @image1, @image2, @image3, @audio1.
Medium close-up. She fills the <kettle> and sets it on the hob.
Mara says in English: {Five minutes. Then we talk.}
<water running, kettle set down on metal>
No music.
```

#### 3. 图片三角色切忌混用 & Elements 命名规范

- **Start Frame**：仅定首帧构图、机位、光线与初始状态（**决定输出画幅比例**，首尾帧比例必须一致）。
- **Reference**：仅定主体身份、比例、厚度、压印与表面质感（设定图放这里，切忌拿开场静帧充当 Reference）。
- **End Frame**：仅当镜头必须精准停在指定终帧构图时才加。**不可在一句话里笼统写“两张图分别是首尾帧”，必须各自独立成句**。
- **Elements 全项目锁定**：使用 `char_`（人物）、`prop_`（物体）、`loc_`（地点）命名；同一物体不同状态分别建标签并声明同一性（见下例）；真人先练 `Soul ID` 再建 Element；粘贴后务必确认所有 `@标签` 已变成激活高亮状态，未激活的纯文本标签无效。

> **示例 2：带状态切换的 Elements（8 秒，4 个 Elements）**
```text
@char_mara walks into @loc_kitchen-day carrying @prop_kettle-closed. She sets it on the hob and lifts the lid.
HARD CUT.
Close-up of @prop_kettle-open, steam rising past the wooden handle.
@prop_kettle-closed and @prop_kettle-open are the same kettle in two states.
<lid lifted, soft hiss of steam> No music, no dialogue.
```

#### 4. 三类保险设定图标准

- **产品四视图**：单张中灰无缝柔光图上等距排布正面、前侧 ~40°、正侧面、后侧 ~45°，低透视畸变、统一比例。
- **角色设定图**：纯灰背景全身正面、全身背面 + 特写，并**从全身图裁剪出独立大头照加进参考用于锁脸**。
- **比例参考图**：双主体尺寸悬殊或需精准对齐时，预先合成一张「同框按真实尺寸站立」的图片作专门比例锚点。
- **分镜网格与预演**：分镜线稿网格最多 15 格并注明阅读顺序；精细预演（blockout）需先清掉路径线与摄影机图标并确保四肢动作完整。

---

### 能力 2：原生四层声音与口型同步

![原生中文/日文追逐场景配音与音效演示](../assets/images/09_video_demo_native_audio.jpg)

| 专用符号 | 用途 | 写法范式与要点 |
| --- | --- | --- |
| **`{ }`** | 台词 | 非中文必须先标语言；带口音按「语言 → 变体 → 语气 → 说话人 → `{台词}`」顺序 |
| **`< >`** | 音效与环境声 | 对齐时间段与动作，如 `<engine cuts out, rain on the roof>` |
| **`( )`** | 背景音乐 | 注明乐器、进场时间与低混音，不需要务必写 `No music.` |
| **`【 】`** | 画面文字/字幕 | 提示用；**精确字幕、价格与标题一律留到后期剪辑软件加** |

> **示例 3：苏格兰口音与语气（6 秒）**
```text
Close-up of <Ines> behind a bar, polishing a glass. She does not look up. Static camera, warm practical light.
Dialogue language: English. Variety: Scottish. Delivery: dry, quiet, almost amused. Speaker: <Ines>.
{You're late. Again.}
<glass set down on wood> No music.
```

> **示例 4：四层分轨声音（12 秒，16:9）**
```text
[Scene] Night, a parked car in the rain. <Dana> in the driver's seat, <Leo> beside her. Static two-shot through the windscreen, wipers off.

0-3 seconds: <Dana> switches off the engine. <engine cuts out, rain on the roof>
3-6 seconds: Dana says in English, quietly: {We're not going in yet.}
6-9 seconds: <Leo> turns to her. Leo says in English: {Then why are we here?}
9-12 seconds: She keeps watching the house. <a dog barks, far away>

(low sustained synth pad, barely audible)
No other speech. No radio. No subtitles.
```

> **示例 5：音轨参考 + 精确口型同步（5 秒，1 图 1 音）**
```text
@image1 defines the presenter: identity and wardrobe only. Ignore its background.
@audio1 is her voice. Her lips sync exactly to @audio1, and it is the only speech in the shot.

Selfie-style medium close-up. She sits on a sofa and talks to the camera with small, natural head movements. Soft lamp light, slight handheld sway.
At 0.5 seconds she starts speaking, lips in sync with @audio1.
<quiet room tone> No music.
```
- **音轨要点**：用零底噪单人干声；**每条 5 秒放 1–2 句短句**；在动作开始秒数处重复一次口型同步要求；开声音检查唇齿眨眼与最后 1 秒。

---

### 能力 3：导演级结构化分块提示词、运镜、情绪与转场

![三镜头硬切结构化动作提示词演示](../assets/images/10_video_demo_director_3shots.jpg)

#### 1. 结构化提示词标准示例（3 镜 15 秒，2 次硬切）

> **提示词篇幅经验**：一镜到底 41–208 词；3–6 镜紧凑结构化 170–342 词；完整精细库级 15–30 秒场景 816–1,236 词。建议先写紧凑版，哪一项失败再补哪个块。

```text
[GLOBAL STYLE] Naturalistic drama, late autumn. Muted palette: slate, rust, warm skin tones. Fine grain. No stylized glow, no lens flares.
[SCENE] A daughter returns to her father's boat workshop with a letter. Quiet and tense.
[CHARACTERS] <Tomas>, about 60, grey beard, navy work jacket. <Ada>, about 30, short dark hair, green raincoat. Two people only.
[LOCATION] A small boat workshop by a harbour. A wooden hull on trestles in the centre, a workbench along the left wall, open double doors at the back with grey daylight outside.
[FIRST FRAME AND BLOCKING] <Tomas> stands at the hull, frame left, sanding the keel. <Ada> is outside the doors, frame right, not yet visible.

SHOT 1, 0s to 5s. Wide shot from inside the workshop. <Tomas> sands in slow, even strokes. <Ada> steps into the doorway and stops.
HARD CUT.
SHOT 2, 5s to 10s. Medium close-up of <Tomas> at eye level. He hears her, stops sanding and turns his head toward the doors. His hand stays on the hull.
HARD CUT.
SHOT 3, 10s to 15s. Over the shoulder of <Tomas>, toward <Ada>. She takes one step inside and holds out a folded envelope.

[OPTICS] 35mm for Shot 1. 50mm for Shots 2 and 3, background soft.
[CAMERA] Shots 1 and 2 are locked off on a tripod. Shot 3 has one move: a slow push in on <Ada>.
[PHYSICS] Sawdust falls straight down and settles. The raincoat is wet and heavy, and drops fall from its hem.

[LIGHTING] Overcast daylight through the doors is the key. One warm work lamp above the bench, frame left. No other sources.
[AUDIO] <sandpaper on wood, then silence> <gulls, far away> No music.

[FORMAT MODE] Three shots, two hard cuts, 15 seconds. Real-time motion. No dialogue.
[ACTION TIMING] She stops in the doorway at 3s. He turns at 7s. The envelope appears at 13s.
[STILLNESS LOCK] The hull, the trestles and the tools do not move.
[POSITIVE LOCKS] Same two faces, same jacket, same raincoat in all three shots. The envelope appears only in Shot 3.
```

#### 2. 精确镜头词汇 & 把“情绪 / 转场”拍出来

- **景别**：`extreme wide` / `wide` / `medium` / `close-up` / `extreme close-up`
- **运镜（每镜最多 1 个，静止写 `static camera`）**：`push in` / `pull out` / `pan` / `tilt up` / `lateral move` / `follow` / `orbit` / `crane up` / `dolly out` / `handheld shake`
- **视角与技法**：`low angle` / `overhead` / `first-person` / `over the shoulder` / `eye level`；`one-take` / `dolly zoom` / `aerial` / `FPV` / `bullet time` / `speed ramp`
- **高级术语拆解法**：遇到如 `Rack focus` 等模型可能理解不稳的术语，写成「名称 + 观众实际看到的画面」：`focus starts on the glass in the foreground, then shifts to her face behind it`。

> **示例 6：四步可视化情绪变化（8 秒一镜到底）**：触发 → 第一反应（眼神停住、屏息）→ 渐进（皱眉、泪盈）→ 最终稳住的表情
```text
Single take, 8 seconds. Medium close-up of <Noor> at a train window. Static camera, 50mm, soft daylight from frame left.
0-2 seconds: she reads a message on her phone. Her face is neutral and her thumb is still.
2-4 seconds: her eyes stop moving. Her breath catches and her lips part slightly.
4-7 seconds: her brow tightens and her eyes fill. She presses the phone flat against her chest.
7-8 seconds: she looks out of the window and exhales with a small, unsteady smile. Hold on this expression.
<train hum, one soft exhale> No music. No dialogue. Real-time motion.
```

> **示例 7：六要素无剪辑运镜转场（8 秒，16:9）**：离开场景 → 触发 → 运镜 → 变形过渡 → 到达状态 → 声音切换
```text
One continuous shot, 8 seconds, no cuts.
Outgoing scene: a courier stands under a neon sign on a rainy night street. Camera at chest height.
Trigger: he flips a coin upward.
Camera move: the camera tilts up and follows the coin as it rises past the sign.
Transformation: behind the coin the dark sky brightens, the rain thins to nothing, and the neon glow gives way to low warm sun.
Arrival state: the coin drops into the open hand of the same courier, now on a rooftop at dawn. Medium shot. Hold for one second.
Audio shift: <rain and traffic> fade under the ring of the coin, then <wind, distant birds>. No music.
Real-time motion.
```

#### 3. 预防绝大多数失败的十二条铁律

1. 每镜 1 个主动作 · 2. 每镜 1 个运镜（静止写 `static camera`）· 3. 写清 `HARD CUT` 与各镜时间段 · 4. 用文字写出首帧站位与朝向 · 5. 每镜锁 1 个焦段，靠移动相机而非变焦改变景别 · 6. 写清背景人物/道具保持静止 · 7. 写明 `Real-time motion` · 8. 锁死人数与道具数 · 9. 指定有物理来源的光向并前后保持一致 · 10. 用短排除项（`No music / No glow`）代替堆砌描述 · 11. 让参考图而非纯文字承担人脸一致性 · 12. 每次迭代只改 1 个变量。

---

### 能力 4：4–30 秒单生成与双向 Extend

- **时长与内容规划**：4–6 秒（1 动作 1 运镜 / 1 句台词，草稿 12–18 / 1080p 64–96 积分）；8–10 秒（1 场景 1–2 句台词）；12–15 秒（3–4 镜或快切 8 微距）；20–30 秒（5–8 镜完整场或最多 24 节拍快蒙太奇，前提是每拍仅 1 个变化）。

> **示例 8：6 镜 30 秒完整叙事场（烘焙店开门，16:9）**
```text
[GLOBAL STYLE] Warm, observational commercial film. Natural morning light, gentle handheld, soft contrast, true-to-life colour. No text on screen.
[CHARACTERS] <Imani>, a baker in her 40s, flour-dusted apron over a grey shirt. She is alone until Shot 5.
[LOCATION] A small corner bakery before opening: steel counter, brick oven at the back, front window with the blinds half down.

SHOT 1, 0s to 4s. Exterior, wide. The dark shopfront at dawn. One window lights up. Static camera.
HARD CUT.
SHOT 2, 4s to 9s. Interior, medium. <Imani> ties her apron and dusts the counter with flour. Handheld, slight sway.
HARD CUT.
SHOT 3, 9s to 15s. Close-up on her hands folding dough, pressing and turning it twice. Slow push in.
HARD CUT.
SHOT 4, 15s to 20s. Low angle toward the brick oven. She slides a tray in and firelight flickers on her face. Static camera.
HARD CUT.
SHOT 5, 20s to 26s. Medium shot at the front door. She raises the blinds and daylight floods in. A first customer waits outside. She unlocks the door and smiles.
HARD CUT.
SHOT 6, 26s to 30s. Close-up of a loaf on the counter, steam rising, the open door soft in the background. Hold.

[OPTICS] 35mm for wides and mediums. 85mm for the two close-ups.
[PHYSICS] Flour hangs in the air for a moment and settles. Dough stretches and springs back. Steam rises straight up.
[LIGHTING] Shots 1 to 4: warm oven and lamp light. Shots 5 and 6: cool daylight from the window mixing with the warm interior.
[AUDIO] <apron fabric, flour brushed on steel, dough slapped down, oven door, blinds pulled up, door bell> (soft acoustic guitar from Shot 3, low in the mix) No dialogue.
[FORMAT MODE] Six shots, five hard cuts, 30 seconds. Real-time motion in every shot.
[POSITIVE LOCKS] Same baker, same apron, same bakery layout in all shots.
```

> **示例 9 & 10：Forward / Backward Extend（各加 5–30 秒，不可覆盖衔接帧）**
```text
Extend @video1 forward by 8 seconds.
Boundary state: <Ada> stands inside the workshop doors holding out an envelope. <Tomas> faces her with one hand on the hull. Overcast daylight from the doors, a warm lamp at frame left.
New event: <Tomas> wipes his hand on his jacket, crosses to her and takes the envelope. He turns it over without opening it.
Continuity: same two people, same clothes, same light, same 50mm look. The camera holds the over-the-shoulder angle and stops moving.
<slow footsteps on wood, paper handled> No music. No dialogue.
```
```text
Extend @video1 backward by 6 seconds.
End frame of the new segment: the first frame of @video1. A wide shot inside the boat workshop, <Tomas> at frame left with sandpaper resting on the keel, the double doors open at the back, nobody in the doorway.
New event before it: <Tomas> walks in from frame right carrying a coil of rope, drops it on the workbench, picks up a sheet of sandpaper and steps to the hull.
Continuity: same navy jacket, same overcast light through the doors, same locked-off wide shot. He finishes in the exact pose of the first frame.
<rope dropped on wood, footsteps> No music. No dialogue.
```

---

### 能力 5：局部 Edit（只改一处，保留整条）

![Edit 前后对比：滑雪者夹克由橙改黄而雪花与运镜零偏移](../assets/images/14_video_demo_edit_before_after.jpg)

- **三种编辑入口**：`Prompt Edit`（按物体名改）· `Draw to Edit`（涂抹框选区域改）· `Smart Clean Up`（无手动跟踪去灰尘/电线/路人）。源片限制最长 30 秒（推荐 **<20 秒 + 1–5 张参考图**），输出误差 ≤0.3s。
- **用 Edit 还是重新生成**：改相似尺寸标签/服装配色/材质/背景/多出路人/去配乐/换配音语言且保口型 → **用 Edit**；改动作表演/时长节奏/换成尺寸完全不同物体/新物理碰撞或全图多物联动 → **重新生成**。
- **编辑六行公式**：① `Goal`（一句话 1 处改动）→ ② `Source as master` → ③ `Reference role`（含排除项）→ ④ `Scope`（具体物体与时间段）→ ⑤ `Preserve`（不变清单）→ ⑥ `Timeline / Light`（继承遮挡、路径与曝光）。

> **示例 11：换瓶身标签（1 视 1 图）**
```text
Edit @video1. Goal: replace the label on the bottle with the design in @image1.
@video1 is the only master for composition, camera, timing, lighting and sound.
@image1 defines the new label only: artwork, colours and proportions. Ignore its background.
Scope: the label area of the bottle, in every frame where the bottle is visible.
Preserve: the bottle shape, the reflections in the glass, the hand holding it, the background, all motion and all audio.
Timeline: the new label follows the rotation of the bottle, is hidden by the fingers exactly where the old label was, and leaves the frame with the bottle at the same moment.
```

> **示例 12：移除时间段内元素（1 视）**
```text
Edit @video1. Goal: remove the cyclist who crosses the background between 4 and 7 seconds.
@video1 is the only master. Change nothing outside this time range.
Scope: the cyclist and the cyclist's shadow.
Fill: the wall and pavement that were behind the cyclist, with the same light and texture.
Preserve: both actors, their dialogue, the camera move and every other sound.
Remove the bicycle bell from the audio.
```

> **示例 13：替换演播室背景（1 视 1 图）**
```text
Edit @video1. Goal: replace the studio background with the location in @image1.
@video1 is the only master for the presenter, her movement, the framing and the audio.
@image1 defines the new background: a plant-filled loft with large windows. Use its layout and the direction of its light. Ignore any people in it.
Scope: everything behind the presenter. Keep her edges clean, including loose hair.
Preserve: her face, wardrobe, gestures, lip movement and voice.
Light: a soft match to the window light from frame left. The exposure on her face does not change.
```

> **示例 14：保留口型切换语种（1 视）**
```text
Edit @video1. Goal: change the spoken line from English to Spanish.
@video1 is the only master for picture, timing and performance.
The speaker says in Spanish, same voice and same delivery: {Cinco minutos. Luego hablamos.}
Keep the speaking times of the original line. Keep lip sync.
Preserve: all effects and ambience. No music.
```

---

### 能力 6：4K 质感锁定与多端画幅安全区

- 若同一镜头需兼顾横竖双版，直接生成 **4K 横版** 在后期剪辑重裁切。
- 4K 下必须描写表面微瑕并禁用光滑塑料感：

> **示例 15：4K 微距真实质感锁定（6 秒）**
```text
Extreme close-up of a ceramic cup on a linen cloth. Morning side light from frame left. 85mm macro look, shallow depth of field, static camera.
[TEXTURE AND REALISM] Matte glaze with fine speckles and one small chip on the rim. Visible linen weave with a few loose threads. Real skin on the hand that enters: pores, fine hairs, short unpolished nails. Natural film grain. No plastic smoothness, no added glow.
0-3 seconds: steam rises from the cup.
3-6 seconds: a hand enters from frame right and lifts the cup out of frame.
<ceramic lifted from cloth> No music. Real-time motion.
```

---

## 第二部分：六条可复用制片管线（含全部范例）

![六条标准制作管线演示总览](../assets/images/12_video_demo_6_pipelines.jpg)

### 管线 01：产品锁定（Product Lock）

![产品锁定管线实测：融化巧克力成形为带精确 HIGGS 压印巧克力块](../assets/images/13_video_demo_product_lock.jpg)

- **配置**：15s · 16:9 · 720p · High 码率（草稿 45 / 成片 105 积分）。
- **核心经验**：4 视图设 `Reference`，开场静帧设 `Start Frame`；给特效定唯一不可违背规则（如液体永不盖住 logo）；如简单动作变慢卡顿，**改短到 6 秒往往比 8 秒更自然**；15 秒也可跑 8 镜微距快切。

```text
@image1 is the Start Frame: a still pool of amber liquid on a dark stone surface.
@image2 is the Reference: a four-view sheet of the <flacon>. It defines shape, proportions, cap, embossing and finish. One flacon only.

SHOT 1, 0s to 3s. Macro, static camera. The surface of the liquid swells at the centre, slow and heavy.
SHOT 2, 3s to 7s. The swell rises into a column and takes on the rough volume of the <flacon>. The camera cranes up with it.
SHOT 3, 7s to 11s. Edges sharpen from the base upward: shoulders, cap, embossed logo. Liquid drains off the surfaces in thin sheets.
SHOT 4, 11s to 15s. The last liquid falls away. The finished <flacon> stands alone and dry on the stone. Hold for two seconds with no camera movement.

[PHYSICS] The liquid is viscous, like warm honey. It never splashes upward and never covers the logo once the logo has formed.
[LIGHTING] One soft key from frame left and one thin rim light from behind. Dark background.
[POSITIVE LOCKS] Proportions, cap and embossing match @image2 in every frame from Shot 3 on.
<low liquid movement, one soft glass chime on the hold> No music.
```

### 管线 02：口播种草广告（Performance Ad）与 9:16 安全区

- **配置**：10s · 9:16 · 1080p（草稿 30 / 成片 160 积分）。**固定结构**：参考 → 镜头设置 → 画面布局 → 带台词时间线 → 画面质感 → `AVOID`。
- **血泪踩坑**：**固定构图能保住 logo**，边走边自拍直接毁掉盒子和标签；必须把真实铰链朝向与打开方式写进提示词。
- **9:16 投放安全区**：**顶部 14% 留空**（账号/状态栏）、**底部 35% 留空**（文案/按钮/音频标签）、**左右各留 6%**；Reels 导出 `1440×2560`，TikTok ≥`540×960`；投流前检查 AI 披露标签、实价一致性与肖像/品牌授权。

```text
@image1 defines the product: the <earbuds case>, matte sand colour, hinge at the back, lid lifts upward. Keep the logo and proportions exact.
@image2 defines the presenter: face, hair, build and outfit. One person only.
@image3 defines the room: a bright bedroom with a window at frame left. Use the layout and ignore any people.

Shot setup: vertical 9:16. Selfie-style medium close-up, phone held at arm's length, static framing with a slight natural sway.
Frame layout: her face in the upper half, the <earbuds case> at chest height in the centre. Keep the bottom third free of important detail.

0-2 seconds: she looks into the lens and raises the case. She says in English: {Okay, these changed my commute.}
2-6 seconds: she opens the lid upward with her thumb, hinge at the back, and tilts the case toward the lens so both earbuds are visible.
6-10 seconds: she closes the lid with a soft click and smiles. She says in English: {Six hours on one charge.}

Look and finish: daylight from the window, real skin texture, natural phone-camera sharpness, no beauty filter.
<soft click of the lid, quiet room tone> No music.
AVOID: walking, fast camera moves, extra hands, text on screen, a second case, a warped logo.
```

### 管线 03：数字人口播（Talking Avatar，每条 5 秒一句）

- **配置**：每句 5s · 1080p（草稿 15 / 成片 80；30s = 钩子/痛点/产品/证明/优惠/CTA 共 6 条，草稿 90 / 1080p 480 积分）。源图须清晰正面、光线均匀、手远离面部、素净背景无杂字。

```text
@image1 defines the avatar: identity, hair and outfit. Use it for the person only and ignore its background.
@audio1 is the voice track. The avatar's lips sync exactly to @audio1. There is no other speech in the shot.

Medium shot at a night market, food stalls and string lights soft in the background. The avatar stands still and faces the camera with relaxed shoulders. Static camera at eye level, 50mm look.
0-0.5 seconds: a small breath in.
From 0.5 seconds: the avatar speaks, lips in sync with @audio1, with light hand gestures below the chin.
Last half second: mouth closed, a slight nod.
<market crowd, low and distant> No music.
```

### 管线 04：剧本成片（Elements + Meta-Prompt）

- **配置**：30s/次 · Elements · 1080p（草稿 90 / 成片 480）。先搭全剧 `char_`/`prop_`/`loc_` Elements，再用以下 Meta-Prompt 让 LLM 严格按标签清单出提示词：

```text
You are writing a Seedance 2.5 prompt for one 30-second request.
Use only these Element tags, spelled exactly: @char_maya, @char_oleg, @prop_case-closed, @prop_case-open, @loc_platform-night.
@prop_case-closed and @prop_case-open are the same case in two states. Say so in the prompt.
Write 6 shots with time ranges that add up to 30 seconds, separated by HARD CUT.
For each shot give: shot size, one camera move at most, the action with one main change, and the end state.
Then add OPTICS, LIGHTING and AUDIO blocks, a FORMAT MODE line with the shot count and total length, and a POSITIVE LOCKS line for faces and wardrobe.
Dialogue goes in curly brackets with the language named. Effects go in angle brackets. Music goes in round brackets.
Do not invent characters, props or locations that are not in the tag list.
Scene for this request: [paste the scene]
```

### 管线 05：实拍素材上的 VFX（换角 / 加生物）

- **配置**：每段 4–6 秒 · 16:9 · 4K。**严守七规**：源片作唯一主控；低于 4s 先定格末帧补长后再剪回；纯灰全身+大头裁剪；必给 1 张生物与实景参照物同框比例图；写明全部禁止改变的背景元素；留约 **1.5 秒停顿**作剪辑切点；若连续失败，改用该地点静帧重新生成而非死磕实拍底片。

```text
Edit @video1. Goal: add the creature from @image1 to the shot.
@video1 is the only master: a locked-off wide shot of a forest road at dusk. Keep its framing, light, grain and timing.
@image1 defines the <creature>: a moss-covered elk with a lantern-like glow under its ribs. Use its anatomy and surface only.
@image2 is a size reference: the <creature> standing beside the road sign. Keep this scale.

0-2 seconds: the road is empty, as in @video1.
2-5 seconds: the <creature> walks out of the trees at frame right, crosses the road at a slow, heavy pace and stops on the centre line.
5-6 seconds: it turns its head toward the camera and holds still.

Contact: its hooves press into the wet asphalt and leave a faint dark print. Its glow lights the road under its body only.
Do not change the trees, the sign, the sky or the road markings. Do not move the camera. Do not add fog, rain or other animals.
<heavy hoof steps on wet road, one low breath> No music.
```

### 管线 06：全生成电影感短片（一镜到底，剪辑里切）

- **配置**：12s 一镜到底 · 21:9 · 4K（草稿 36 / 成片 336）。**核心**：每条统一 `[FORMAT MODE]`（24 fps 质感、180° 快门、实时速度、无音乐、无字幕），环境声与音效留生成，配乐与精准剪切留给后期。

```text
[FORMAT MODE] 21:9. 24 fps look, 180-degree shutter, natural motion blur. One take, no cuts, 12 seconds. Real-time speed. No music. No subtitles.
@char_idris in @loc_salt-flat-dawn.

First frame: a wide shot of a white salt flat at dawn. @char_idris is a small figure at frame left, walking toward a stalled truck at frame right.
The camera tracks beside him at walking pace, low and steady, for the whole take.
0-5 seconds: he walks, boots breaking the salt crust, breath visible in the cold.
5-9 seconds: he reaches the truck, puts one hand on the hood and looks back the way he came.
9-12 seconds: he opens the door against a stiff hinge and climbs in. The camera stops with the truck filling the right half of the frame.

[OPTICS] 40mm anamorphic look, deep focus, a slight horizontal flare from the low sun.
[LIGHTING] The sun sits just above the horizon behind him. Long blue shadows, a warm rim on his shoulders.
<boots on salt crust, wind, a metal door hinge>
```
