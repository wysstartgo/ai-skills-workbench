# Midjourney v9 首帧实战经验与推荐画风前缀

无现成首帧图、且需要配套产出首帧提示词时，**使用 Midjourney v9（`--raw --v 9`）搭配高规格二维剧场版手绘质感前缀，是经大量可灵 4.5 Preview 实测验证的经验之谈**：它能在保持人物纯正二维手绘线稿与硬边赛璐璐切面的同时，建立足够扎实的三维空间纵深与动态交互光影，减少视频生成阶段转 3D 塑料感或背景崩塌的概率。

已指定首帧图时直接承接图片，不重出首帧词；纯文生或用户声明“只要视频词”时不另出首帧词；用户明确指定其他生图工具、版本或全新画风时，始终以用户要求优先。

## 直接组装

1. 采用下方推荐画风前缀 A（不绑定任何特定动画公司或商业作品专名），题材、角色、能力、天气、环境和色彩均由本镜具体画面决定。
2. 将所选中文前缀**原样置于开头**，不改写、删减、拼接或重复。只有用户明确要求英文直投时才换成下方对应的英文译文 `A-en`。整条只交单行，不写代号、标题、引号外壳或额外说明。
3. 空一格，紧接具体画面。先锁角色身份、可见造型、动作支点、是否持物和危险离身体还有多远。画清机位、遮挡、近远尺寸差、视线与环境反光。战斗选择首个可动瞬间能接上交锋的那一幅。静戏选择动作将要改变的可见一刻。
4. 参数放在同一行末尾，经验推荐默认 `--ar 16:9 --raw --v 9`，按委托替换画幅。示例中的人、服装、招式和地点不能自动带到别的片子。不要把首帧词、参数或版本标记塞进视频九段正文。

## 推荐中文前缀

以下独立代码块同时供本地检查器和组装器读取。

### A

```text
高规格日本剧场版2D手绘动画正片质感，精细锐利的手绘动画线稿，清晰富有粗细变化的轮廓线，传统赛璐璐平涂上色，明确的硬边分层阴影与克制的局部渐变，保持人物二维平面造型。高精度写实数字背景美术，严谨的立体空间透视与深远的空气透视，电影化构图，深邃低明度环境色与高纯度局部光源形成强烈对比，明确的动态交互光照、冷暖双色边缘光、细腻环境反射光，风格化手绘二维特效作画，清晰的特效轮廓与多层嵌套色块，明亮能量核心、受控辉光、体积烟尘、立体粒子层次，高精度数字摄影合成，暗部保留色彩层次，高光通透锐利不过度扩散，兼具手绘动画美感与真实空间光影。
```

## 仅在明确要求英文时使用

### A-en

```text
A frame from a high-end Japanese theatrical 2D hand-drawn animated feature. Precise, sharp hand-drawn lines with clear variations in contour weight, traditional flat cel colors, hard-edged shadow tiers and restrained local gradients preserve the flat 2D character design. Meticulously painted realistic digital backgrounds, rigorous spatial perspective and deep atmospheric perspective, cinematic framing. Saturated local light sources stand out against deep low-value surroundings, with interactive lighting, warm and cool rim lights and delicate reflected light. Stylized hand-drawn 2D effects with crisp silhouettes, nested color shapes, brilliant energy cores, controlled bloom, volumetric smoke and dust, and particles layered in depth. Precise digital compositing preserves rich color separation in shadows and clear, sharp highlights with minimal spill, combining the beauty of drawn animation with believable light and space.
```

## 画面怎么接

例如角色指定抱臂迎敌时，画面部分可以写“黑衣守山人立在画面左三分线，双脚踩实黑岩，双臂交叠。右方一节石像拳骨大过整个人，拳背越出右下画边，拳峰和袖口之间只剩一道亮缝。低机位从缝里看清琥珀色瞳孔，衣尾向左拉直，远处月下的巨臂淡入青紫薄雾。”这段只示范场面信息，实际交付须先放完整前缀。写英文时，画面部分也用英文。

## 本地校验

用 `scripts/check_mj_first_frame.py` 检查单行。可以把具体画面单独写入 `scene.txt`，再用以下方式拼出准确的前缀，避免手工重抄。组装只打印文字，不提交生成。

```sh
python3 -B scripts/check_mj_first_frame.py scene.txt --compose --mj-style A --aspect 16:9 > first.txt
python3 -B scripts/check_mj_first_frame.py first.txt --mj-style A --trait 守山人
```

默认校验接受推荐前缀 `A` 及英文版 `A-en`。除格式规则外，确认前缀后有实际画面，画面锚点不能由公共画风段、负面词或参数代替。检查用户明确指定的全新自定义画风时传 `--mj-style custom`，指定其他 MJ 版本时可附加 `--allow-legacy-version`。
