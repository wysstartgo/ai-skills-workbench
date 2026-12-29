# 三渲二纯文字 Prompt 公式与 Kling 4.5 一镜到底导演脚本指南

本手册完整保留 `@XinWEN2001` 原文实战验证的纯文字生图公式、4 个防塑料感核心词、Kling 4.5 Preview 九宫格分镜板变相多参玩法及「四段式导演控制结构」。

---

## 一、Midjourney 纯文字「三渲二厚涂」Prompt 模板（16:9 横屏直接可抄）

### 模板 1 · 冷压高张力段（深青蓝虚空 + 炽烈红光对撞）

```text
Stylized 2.5D painterly 3D animation film still, extreme wide-angle dynamic close-up of a 22-year-old East Asian young woman in a loose cream-white shirt brushing her teeth energetically with white toothpaste foam around her mouth, eyes wide and bright with morning determination, standing at a floating partial tiled bathroom wall and ceramic sink suspended inside a vast deep hazy teal-blue surreal void with faint drifting silhouettes of city furniture in the background, angular sculptural facial planes, dramatic vivid crimson-orange rim light on her shoulder and messy dark hair, rough oil and gouache impasto brushstrokes, expressive hand-painted matte texture, subtle film grain --ar 16:9
```

### 模板 2 · 治愈大反转段（高饱和落日暖金 + 琥珀体积光）

```text
Stylized 2.5D painterly 3D animation film still, joyful fluid medium tracking shot along a wide open golden-hour sunlit city boulevard lined with glowing autumn-gold trees and swaying wild yellow flowers in the grass, the young East Asian woman in her fluttering cream-white shirt walks and lightly jogs forward at her own relaxed happy pace, shoulders completely unburdened, smiling brightly with her hair blowing in the warm sunset breeze, radiant golden-hour backlighting, dreamy amber volumetric god rays and soft glowing halation, visible thick oil paint and palette knife brushstrokes --ar 16:9
```

### 4 个「防塑料感」核心咒语拆解

| 模块 | 英文核心关键词 | 视觉控制作用 |
| :--- | :--- | :--- |
| **1. 画风骨架** | `Stylized 2.5D painterly 3D animation film still` | 一开始锁死三渲二动画电影剧照基调，避免滑向写实摄影或纯平 2D |
| **2. 几何切面** | `angular sculptural facial planes` | 赋予脸部雕塑感折面，彻底告别甜腻网红脸与廉价平滑 CG 脸 |
| **3. 哑光厚涂肌理** | `rough oil and gouache impasto brushstrokes, expressive hand-painted matte texture, subtle film grain` | 把光滑塑料反射表面彻底替换成粗犷油画/水粉厚涂与刮刀哑光肌理 |
| **4. 极端冷暖光影** | `dramatic vivid crimson-orange rim light` / `radiant golden-hour backlighting, dreamy amber volumetric god rays` | 用边缘光与体积光直接拉动全片的情绪冷暖切换开关 |

> **一致性锁脸参数**：在 Midjourney 生成后续所有 16:9 分镜图时，将 3:4 定妆图绑定为 `--oref <定妆图URL>`（MJ V7）或 `--cref <定妆图URL>`（MJ V6.1）。

---

## 二、Kling 4.5 Preview 锦囊一：3×3「九宫格分镜板」变相多参法

![3×3 九宫格分镜板](../assets/images/04_nine_grid_storyboard.jpg)

- **解决痛点**：Kling 4.5 Preview 支持最长 45 秒长镜头与强物理动势，但目前仅支持文生视频与首尾帧，不支持直接塞入多张“全能参考图”。
- **操作方案**：
  1. 按叙事顺序为 9 张核心关键帧清晰编号（`01 清晨出发` $\rightarrow$ `02 工位受挫` $\rightarrow$ `03 冷眼漩涡` $\rightarrow$ `04 背石狂奔` $\rightarrow$ `05 骤停凝视` $\rightarrow$ `06 一吹成灰` $\rightarrow$ `07 跨入暖阳` $\rightarrow$ `08 自由奔跑` $\rightarrow$ `09 善意传递`）；
  2. 拼成一张高清晰度 **3×3 九宫格分镜板** 作为参考图/首帧输入；
  3. 在视频提示词中明确指令模型**严格遵循分镜板中的角色穿搭、油画厚涂美术设定与色调演变，按编号顺序连贯演进**。

---

## 三、Kling 4.5 Preview 锦囊二：跨场景「一镜到底」三大视觉锚点

避免首尾帧生硬溶解变形（morphing），每段跨场景转场必须埋齐三个锚点：

1. **公共空间锚点**：前后多个局部微场景（洗漱台、工位、长廊、倾斜大道）都悬浮在同一片 **深青蓝色失重虚空** 里，保证空间空气感与底色不断裂。
2. **动势向量锚点**：绝不让角色原地站桩切场——主角必须具备连续前冲/俯冲/奔跑的动势向量，摄影机同步做高速旋转拉远或俯冲跟拍，以运动加速度锁死观众视线。
3. **粒子遮罩转场**：在两个场景交界帧主动塞入高密度动态粒子（飞溅牙膏泡沫、碎裂瓷砖、轰然爆散的白色纸页、漫天金色微尘），形成自然无缝的电影级动态遮罩。

---

## 四、Kling 4.5 Preview 锦囊三：「四段式导演控制结构」模板

将视频提示词拆成以下固定 4 段，可稳定激活 Kling 4.5 的电影级镜头语言与变速节奏感：

```text
[1. 质感护栏词（放最开头，防中段滑回光滑 3D）]
电影级三渲二油画厚涂动画一镜到底长镜头，全程严守粗犷油画与刮刀笔触肌理、雕塑感几何切面与高反差冷暖边缘光，高速运动边缘呈现飞散的油画笔触拖尾，严禁转为光滑写实 3D。

[2. 镜头轨迹与焦段变化（写清摄影机空间飞行路径）]
超广角贴脸急推 → 360度螺旋拉远甩出 → 低机位广角仰拍高速贴地跟拍；
（情绪转折处骤然切换）镜头近乎静止留白 2 秒 → 极其缓慢平稳地推轨绕移至眼部微距特写。

[3. 物理与微表情联动（把情绪落到肌肉与材质细节）]
她原本紧绷微微起伏的肩膀彻底松弛，指尖轻触红石表面的一刹那，坚硬暗沉的岩石从触点处迅速龟裂失去重力，伴随轻柔的一口气息，崩解成无数毫无重量的炽红轻烟与细碎光尘向画面右侧轻盈飘散，眼底从疲惫戒备转为清澈释然的浅笑。

[4. 视听节奏词引导（给模型暗埋“剪辑拍点”与变速曲线）]
前半段节奏全面加速、压迫感层层堆叠；转折瞬间世界仿佛瞬间静音、呼吸放缓；后半段如春风拂面般舒展轻快、沐浴暖金微风。
```

---

## 五、Kling 4.5 Preview 锦囊四：冷暖色温杠杆与镜像闭环设计

- **善意升华镜头（自救 $\rightarrow$ 接住他人）**：在暖金夕阳街角遇见另一位被暗红巨石压弯腰的陌生年轻人，主角不讲大道理，只是微笑伸手轻轻一拂，红石瞬间化作金色星尘消散，两人相视而笑。
- **场景镜像闭环（同场景冷暖双照）**：前半段深青蓝冰冷工位（冷脸转身 + 砸下文件山） $\leftrightarrow$ 后半段暖金夕阳同款工位（戴眼镜前辈俯身耐心指着屏幕教新人，新人豁然开朗低头记笔记）。无需说教台词，画面对照自带直击人心的后劲。
