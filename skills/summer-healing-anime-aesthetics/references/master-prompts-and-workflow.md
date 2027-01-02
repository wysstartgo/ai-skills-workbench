# 原版完整英文 Prompt、五步实战工作流与避坑指南

> 对应原长文：第十章《如何搭建一条完整的Prompt？》、第十一章《完整英文Prompt分享》、第十二章《如何实际生成一张满意的作品？》、第十三章《新手最容易犯的五个错误》与结语。
> 版权说明：原作者 Zidan Cao（子丹）在文末明确声明「文中所有提示词，大家尽管拿去使用，无须署名」。

---

## 一、11 模块积木式 Prompt 结构对照表

| 模块 | 示例 |
|---|---|
| 艺术风格 | 超级写实二次元、电影感手绘背景 |
| 场景 | 盛夏、海边、蓝色花海、白色灯塔 |
| 人物 | 黑色长发、蓝白色洛丽塔裙 |
| 动作 | 背对镜头，独自走向远方 |
| 构图 | 人物位于中景右侧，天空占据一半 |
| 镜头 | 24mm广角、低机位 |
| 光影 | 强烈日照、冷色阴影、轮廓光 |
| 色彩 | 钴蓝、象牙白、绿松石蓝 |
| 动态 | 海风、发丝、裙摆、草叶 |
| 情绪 | 青春、自由、孤独、治愈 |
| 限制 | 单人、自然比例、无文字、无水印 |

---

## 二、三组原版完整英文 Prompt（可直接复制或通过 CLI 按模型输出）

> 参数适配说明：末尾 `--ar 9:16 --stylize ... --chaos 5 --no ...` 为 Midjourney 起步参考参数。若使用 Flux、即梦、可灵、Nano Banana 等其他模型，去掉末尾 Midjourney 参数并在界面选择 `9:16` 画幅即可。

### 01｜蓝色花海与海岸灯塔（The Summer We Never Forgot）
对应成片：`../assets/images/01_nemophila_coast_lighthouse.jpg`

```text
An extraordinarily beautiful hyperrealistic anime-style cinematic illustration, blending delicate hand-painted Japanese animation aesthetics, realistic environmental photography and fine-art landscape painting.

A breathtaking summer coastline covered in endless fields of delicate blue nemophila flowers, lush green grass and scattered ivory-white wildflowers. A narrow winding footpath leads towards a solitary white lighthouse overlooking a crystal-clear turquoise ocean.

A young East Asian woman with long flowing raven-black hair, wearing an elegant powder-blue and ivory-white classic Lolita dress with delicate lace, embroidered fabric, layered ruffles and a small ribbon in her hair.

Full-body rear view, walking naturally away from the viewer, positioned in the right third of the midground, occupying approximately one-fifth of the image height. A small solitary human figure surrounded by an immense landscape.

A vast cobalt-blue sky occupying nearly half of the composition, magnificent towering summer cumulus clouds, luminous white cloud edges, distant islands and sparkling ocean waves.

24mm wide-angle lens, low camera position, expansive environmental composition, strong leading lines, layered atmospheric perspective, softly blurred foreground flowers and grass.

Intense summer sunlight, warm ivory highlights, cool blue-grey shadows, delicate rim lighting, selective saturation, harmonious blue and green colour palette.

A gentle sea breeze blowing through her hair, dress and surrounding wildflowers.

Quiet solitude, youthful innocence, bittersweet nostalgia, poetic freedom, a subtle sense of longing, deeply comforting summer atmosphere.

Intricate natural textures, refined painterly details, cinematic visual storytelling, anatomically accurate proportions.

--ar 9:16 --stylize 350 --chaos 5 --no text, watermark, logo, crowds
```

### 02｜盛夏的海边车站（Waiting for a Train That Never Came）
对应成片：`../assets/images/03_seaside_station_train.jpg`

```text
A breathtaking hyperrealistic anime cinematic illustration, combining delicate hand-drawn character design, realistic architectural textures, painterly Japanese animation backgrounds and nostalgic summer photography.

A beautiful young East Asian woman with a short black bob haircut sitting quietly on an old wooden bench at a remote rural seaside railway station.

She wears a loosely fitted ivory cotton shirt, faded light-blue jeans, white vintage high-top trainers and a weathered brown canvas shoulder bag. An antique leather suitcase rests beside her feet.

Her head is slightly raised towards the brilliant summer sky, with a peaceful expression and a subtle trace of melancholy.

A vintage blue-green local train with a faded orange stripe stands alongside the opposite side of the platform. Weathered wooden architecture, overhead railway wires, distant mountains, scattered wildflowers and delicate flowering branches.

Low-angle 24mm wide-angle photography, subject positioned on the right third of the composition, railway tracks and platform roof creating powerful leading lines towards a distant vanishing point.

Deep azure sky, enormous sculptural white summer clouds, intense directional sunlight, intricate dappled shadows falling across her hair, shirt and denim jeans, warm highlights and cool atmospheric shadows.

Softly blurred foreground flowers, a gentle breeze, a few drifting petals, subtle optical lens flare.

A quiet summer afternoon, nostalgic solitude, unspoken emotions, the fleeting beauty of youth, cinematic stillness, extraordinary environmental detail.

--ar 9:16 --stylize 300 --chaos 5 --no text, watermark, logo, crowds
```

### 03｜冲向大海的滑板女孩（Run Towards the Sea）
对应成片：`../assets/images/06_coastal_longboard_18mm.jpg`（横版变体：`../assets/images/00_cover_summer_skateboard_widescreen.jpg`）

```text
An extraordinary hyperrealistic anime-style cinematic action illustration, blending sophisticated Japanese animation aesthetics, realistic landscape photography and dynamic sports cinematography.

A young East Asian woman with short windblown black hair riding a longboard downhill along a steep coastal road overlooking a breathtaking crescent-shaped turquoise bay.

She wears an oversized ivory-white T-shirt, faded denim shorts and vintage high-top skateboard shoes.

Full-body rear view, naturally athletic posture, knees slightly bent, arms extended effortlessly for balance, both feet firmly planted on a single longboard, believable weight distribution and realistic body mechanics.

Extremely low rear tracking perspective, 18mm ultra-wide-angle lens, camera positioned close to the asphalt behind the skateboard, dynamic diagonal composition, subtle Dutch angle, dramatic spatial depth and powerful leading lines.

A magnificent coastal city stretching into the distance, sparkling turquoise ocean, curved sandy beaches, lush roadside vegetation and an enormous deep cobalt-blue sky filled with towering sunlit cumulus clouds.

Intense summer sunlight, luminous cloud edges, brilliant ocean reflections, warm skin highlights, crisp directional shadows, delicate optical lens flare.

Strong directional motion blur across the road and surrounding vegetation, sharp character and skateboard, windblown hair and fluttering clothing, exhilarating acceleration and cinematic sense of speed.

Youth, freedom, adventure, summer nostalgia, the extraordinary beauty of an ordinary moment.

A single solitary skateboarder on an empty road, anatomically accurate limbs, realistic skateboard geometry, physically believable perspective.

--ar 9:16 --stylize 300 --chaos 5 --no pedestrians, traffic, crowds, text, watermark, logo
```

---

## 三、五步实战出图工作流

### 第一步：先解决构图（过关 6 问）
第一轮出图忽略五官、手指与刺绣细节，只验收以下 6 项——不满意立刻重抽：
1. 人物的位置是否合适？
2. 天空的面积是否足够（40%–60%）？
3. 画面的视觉中心在哪里？
4. 前景与背景是否有足够的距离感？
5. 光源方向是否统一？
6. 画面能否传递出想要的情绪？

### 第二步：确定色彩与光影（3 套精准急救词）

| 常见画面病症 | 立即追加的英文修复词 |
|---|---|
| **过于艳丽 / 艳俗溢出** | `Restrained colour grading, selective saturation, natural tonal transitions.` |
| **过于灰暗 / 缺乏夏日通透感** | `Brilliant summer daylight, luminous highlights, clean atmospheric clarity.` |
| **发平 / 缺乏三维立体感** | `Strong directional lighting, defined cast shadows, layered atmospheric perspective.` |

### 第三步：控制人物一致性（控制变量法）
拿到满意形象后，使用**参考图（Image/Character Reference）**继续系列创作：锁定发型、肤色、服饰、年龄、身体比例与面部主特征，每次只改动少量变量（如只换场景或只换机位），方便精准归因。

### 第四步：修正局部错误（10 项局部重绘检查清单）
构图满意时**切忌因为一只手出错就推倒重抽整张图**，用局部重绘 / 图像编辑逐项修复以下 10 类高频 AI 瑕疵：
1. 多余的手指和肢体
2. 不自然的关节弯曲
3. 左右脚方向颠倒错误
4. 人物与地面缺乏接触阴影（脚底发飘）
5. 头发与衣服相互穿插穿模
6. 滑板轮子数量和板面几何结构错误
7. 建筑透视消失点错乱
8. 招牌与路牌文字乱码
9. 不符合主光源方向的矛盾投影
10. 莫名其妙乱入的路人与杂物

### 第五步：最后进行高清放大
**铁律：放大之前，先修完所有结构错误。** 一只畸形手指即便放大到 8K，依然是一只畸形手指。

---

## 四、新手最容易犯的五个错误

1. **过度迷信所谓「神级 Prompt」**：提示词只能帮你复制出一张漂亮图，无法替代你的审美判断与改图决策力。
2. **所有地方都要求极致细节**：绘画讲究虚实、疏密、主次；处处同等锐利复杂，观众眼睛会失去落脚点。
3. **过度提高饱和度**：克制饱和度、用 10% 暖色点缀激活 60% 冷色环境，才显高级。
4. **混合过多互相矛盾的艺术风格**：多风格融合必须分工清晰（如本体系：人物=二次元、环境=摄影、云光=油画）。
5. **忽略画面背后的情绪**：技术让图「漂亮」，情绪才让人愿意停下来多看几秒。

---

## 五、审美训练法：看电影暂停思考四问
即使暂时不动笔，也可以通过「拉片」快速提升 AI 创作审美——在任何让你心动的电影画面按下暂停键，问自己四个问题：
1. **为什么导演要把人物放在这个位置？**（构图与比例）
2. **为什么摄影机要放得这么低？**（镜头语言与透视）
3. **为什么这里大面积使用蓝色？**（色彩与冷暖反差）
4. **为什么这一束光恰好落在人物的脸上？**（光影与叙事焦点）
