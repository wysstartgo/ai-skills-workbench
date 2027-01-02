---
name: summer-healing-anime-aesthetics
description: >
  授人以渔的夏日治愈系超级写实二次元 AI 绘画美学与 Prompt 工程系统，源自拥有二十余年油画与唐卡创作经验的艺术家 Zidan Cao（子丹 @Zidanstudio777）长文方法论。
  从绘画（60/30/10 色彩逻辑与 8 色 HEX 参考色卡、5 种夏日自然光与白色环境反光、3 层次体积积云）、摄影（14mm–85mm 焦段语言与 24mm/18mm 低机位广角透视、前中远三层空间景深）与电影镜头语言（人物 1/5 占比、统一风向动态暗示、明媚环境×孤独人物情绪反差）三大维度，拆解 11 模块积木式 Prompt 搭建法、3 组原版完整英文 Prompt、5 步出图纠错放大工作流与 5 大新手避坑指南。附纯 Python 3 标准库 CLI 工具，支持积木式拼装英文 Prompt、按 Midjourney/Flux/通用模型适配参数、以及对已有 Prompt/成片问题执行美学审计与修复。
  当用户想创作高质感夏日/青春/海边/车站/旅行治愈系二次元 AI 插画、系统学习绘画与摄影镜头语言写入 Prompt、调修过艳/发灰/扁平/构图失衡画面，或批量搭建风格一致的夏日二次元系列作品时触发。
---

# 夏日治愈系写实二次元美学引擎（Zidan 子丹方法论）

> 原始来源：[Zidan 子丹 `@Zidanstudio777` X 原帖](https://x.com/Zidanstudio777/status/2139187106576773456) · [X 长文原文《授人以鱼，不如授人以渔：如何用AI创作一张让人心动的夏日治愈系作品？》](https://x.com/i/article/2139180306527875072)
> 核心主张：**工具在不断变化，但绘画、摄影与电影镜头语言的基本原理永远相通。掌握视觉元素如何制造情绪，比背诵一条「神级 Prompt」更重要。**

![夏日治愈系写实二次元主视觉：海岸俯冲滑板](assets/images/00_cover_summer_skateboard_widescreen.jpg)

---

## 一、核心视觉定位：风格分工融合法则

很多 AI 绘画显得混乱，是因为把多种矛盾风格硬塞进同一句话里。本体系采用**分工明确的三重风格融合**：

| 画面层级 | 承担的艺术基因 | 核心视觉职责 |
|---|---|---|
| **人物主体** | **精致二次元动画（Japanese Anime）** | 干净线条、青春感五官、细腻发丝与服饰剪裁，避免照片人脸的僵硬感 |
| **场景环境** | **真实环境摄影（Environmental Photography）** | 真实建筑风化、铁轨碎石、海浪透视、自然广角镜头与光学眩光 |
| **云层与光影** | **传统油画绘画性（Fine-Art Oil Painting）** | 雕塑般的体积积云、冷暖光影交错、白色衣物的环境色反光与空气透视 |

---

## 二、令人心动的八大美学支柱

观众看到画面感受到的「夏天、青春、自由、治愈、淡淡忧伤」，由以下 **8 个可操控视觉变量** 共同构成：

1. **高明度与选择性高饱和度** — 遵守 `60% 冷色环境主色 + 30% 白灰过渡色 + 10% 暖色点缀`（见 [色彩、光影与云朵手册](references/color-lighting-clouds-manual.md)）
2. **大面积蓝色视觉留白** — 天空占据画面 **40%–60%**，让蓝天、云团与空气本身成为情绪载体
3. **强烈而清澈的自然光** — 拒绝空洞的 `beautiful lighting`，精确声明光源方向、斑驳树影、发丝轮廓光、体积光与蓝灰冷阴影
4. **极具纵深感的广角透视** — 常用 `24mm 广角 + 低机位 + 轻微仰拍`（旅行海岸/车站）或 `18mm 超广角 + 极低后跟拍 + 轻微荷兰角`（滑板运动）
5. **丰富的前、中、远景层次** — 虚化前景花草打破「平面装饰画感」，拉出沉浸式纵深
6. **电影感非对称构图** — 人物并非越大越好（全身可仅占画面高度 **1/5**），结合三分法、引导线、框架式与克制对角线构图
7. **静态画面中的动态暗示** — 不画风，而是画被风吹动的头发、裙摆、草叶、床单与花瓣，且严格遵守**单一物理风向一致性**
8. **明媚环境 × 孤独人物的情绪反差** — 灿烂夏日里独自旅行、等待、回眸或前行的人，用「叙事留白」唤起观众自己的夏日记忆

---

## 三、11 模块积木式 Prompt 搭建法

不必一开始就堆砌几百个词，按以下 **11 个独立可替换模块** 逐层搭建画面（完整对照与三组原版长 Prompt 见 [原版 Prompt 与实战工作流](references/master-prompts-and-workflow.md)）：

```text
[1 艺术风格] + [2 场景环境] + [3 人物设定] + [4 人物动作] + [5 构图方式]
+ [6 镜头语言] + [7 光影关系] + [8 色彩体系] + [9 动态细节] + [10 情绪氛围] + [11 画面限制]
```

| 顺序 | 模块 | 关键控制要点 |
|---|---|---|
| 01 | **艺术风格** | 明确「人物二次元 + 环境写实摄影 + 云光油画感」的分工 |
| 02 | **场景环境** | 季节、地貌、地标、水体/铁道/建筑细节（先写大环境，防 AI 自动切大头肖像） |
| 03 | **人物设定** | 发型、服饰配色（可承担 10% 暖色点缀如珊瑚红裙/棕黄皮包）、年龄与自然身材 |
| 04 | **人物动作** | 背影远行 / 车站抬头 / 突然回眸 / 低重心滑板；避免过度煽情表情 |
| 05 | **构图方式** | 三分法位置、人物画面占比（如 `one-fifth of image height`）、天空占比（`40%–60%`）、引导线与前景虚化 |
| 06 | **镜头语言** | 全画幅参考焦段（`14 / 18 / 24 / 35 / 50 / 85mm`）、机位高低、仰拍或低机位后跟拍 |
| 07 | **光影关系** | 直射强日光、冷蓝灰阴影、树叶斑驳光斑、轮廓光、体积光、白色衣物环境反光 |
| 08 | **色彩体系** | 深钴蓝 / 晴空蓝 / 绿松石蓝 / 暖象牙白 / 鼠尾草绿 / 深青灰 / 珊瑚橙 / 蜂蜜金 + 选择性饱和度 |
| 09 | **动态细节** | **显式锁死单一风向**（如 `blowing consistently from left to right`）+ 发丝/裙摆/草叶/花瓣/海鸥/运动模糊 |
| 10 | **情绪氛围** | `Quiet solitude` / `Bittersweet nostalgia` / `A subtle sense of longing` / `Melancholic yet comforting` |
| 11 | **画面限制** | 单人、正确解剖比例、自然透视防广角长腿畸变、`--no text, watermark, logo, crowds` |

---

## 四、五步出图实战工作流（拒绝无效抽卡）

执行创作时严格遵循以下顺序，每次只调少量变量：

1. **Step 1｜先决构图**：首轮只看 6 件事——人物位置、天空面积、视觉中心、前背景距离、光源统一、整体情绪；构图不对直接重抽，不纠结手指刺绣。
2. **Step 2｜定调色彩与光影**：选构图最佳稿微调：
   - 过艳俗 → 加 `Restrained colour grading, selective saturation, natural tonal transitions`
   - 发灰暗 → 加 `Brilliant summer daylight, luminous highlights, clean atmospheric clarity`
   - 缺立体感 → 加 `Strong directional lighting, defined cast shadows, layered atmospheric perspective`
3. **Step 3｜锁人物一致性**：拿到满意角色后用参考图延续创作，固定发型、肤色、服饰、年龄与比例，每次仅改场景或镜头变量。
4. **Step 4｜局部纠错（10 项体检）**：构图满意绝不因单手错误整张重抽，用局部重绘（Inpainting）逐项修掉多余手指、反穿脚、悬空脚感、发衣穿插、滑板轮轴畸变、建筑透视、文字乱码、逆向投影、路人杂物。
5. **Step 5｜最后高清放大**：**先修结构，后放大**——一只错误的手指放大到 8K 依然是错误的手指。

---

## 五、纯标准库 CLI 快速使用

本技能附带零依赖 Python 3 CLI 工具 [summer_art_studio.py](scripts/summer_art_studio.py)（全部子命令均支持 `--json` 输出）：

```bash
# 1. 查看 8 色夏日参考色卡（HEX / RGB / 60-30-10 比例 / 英文色彩词包）
python3 scripts/summer_art_studio.py palette

# 2. 查看 6 档全画幅焦段矩阵、9 组积云中英词库与 5 组孤独治愈情绪词
python3 scripts/summer_art_studio.py lenses

# 3. 提取子丹原版 3 组完整英文 Prompt（自动适配 midjourney / flux / generic）
python3 scripts/summer_art_studio.py presets --id 01 --target midjourney
python3 scripts/summer_art_studio.py presets --id 03 --target flux

# 4. 按 11 模块积木法生成自定义夏日治愈系完整英文 Prompt（自动锁死物理一致风向）
python3 scripts/summer_art_studio.py compose \
  --scene "a quiet coastal overpass overlooking shimmering turquoise sea and red vending machine" \
  --character "a young East Asian woman with shoulder-length black hair in a white linen shirt, light denim skirt and warm coral canvas tote bag" \
  --action "leaning lightly on the weathered railing, turning slightly back towards the camera" \
  --lens 24 --composition leading --lighting rim --wind left-to-right --mood nostalgia --target flux

# 5. 对已有 Prompt 做美学漏洞审计，或按症状输出子丹原版修复词与 10 项局部重绘清单
python3 scripts/summer_art_studio.py diagnose --prompt "beautiful girl, detailed face, blue sky, white clouds, cinematic lighting, 8K, masterpiece"
python3 scripts/summer_art_studio.py diagnose --issue oversaturated
```

---

## 六、参考资料与全量视觉画廊索引

- **[色彩、光影与天空云朵技术手册](references/color-lighting-clouds-manual.md)**：8 色 HEX 参考色卡、60/30/10 配色法、5 类夏日自然光与白色反光原理、9 组积云专业词库与三段体积明暗法则。
- **[构图、摄影镜头、空间层次与动态情绪手册](references/composition-camera-motion-emotion.md)**：1/5 人物比例法则、5 大构图技巧、6 档全画幅焦段矩阵、广角比例畸变防线、前中远三层空间分离、8 类风动暗示与物理风向锁、夏日忧伤叙事留白词库。
- **[原版完整英文 Prompt、五步工作流与避坑指南](references/master-prompts-and-workflow.md)**：11 模块示例表、3 组原版完整英文 Prompt（蓝色花海灯塔 / 盛夏海边车站 / 冲向大海的滑板女孩）、5 步实战出图法、3 套诊断修复词、10 项局部纠错清单与 5 大新手误区。
- **[10 张高清作品视觉画廊与原文溯源](references/visual-gallery-and-sources.md)**：完整收录原帖与 X 长文全部 10 张原分辨率作品，并逐张标注构图、焦段、冷暖点缀与对应章节。
