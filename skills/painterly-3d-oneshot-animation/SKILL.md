---
name: painterly-3d-oneshot-animation
description: |
  电影级「三渲二油画厚涂」AI 动画短片与丝滑一镜到底全流程工作流（Painterly 2.5D/3D One-Shot Animation）。
  完整整合 @XinWEN2001（星星AI）爆款 46 秒短片《当世界不再刻薄 / Less Mean, More Light》（播放 193K+）全流程复盘、
  10 张高清制作图谱（6 种三渲二方向排雷、6 大生图模型同题横评、3:4 主角视觉锚点定妆、3×3 九宫格分镜板）、
  6 支实拍视频（完整 46 秒成片 + 5 段 Kling 4.5 Preview 运镜示范）与纯标准库导演提示词 CLI。
  涵盖：情绪内核与视觉隐喻设计、Midjourney 纯文字防塑料感 4 咒语、`--oref`/`--cref` 锁脸法、
  Kling 4.5「九宫格分镜板」变相多参法、三大跨场景一镜到底视觉锚点、四段式导演控制结构与冷暖色温镜像闭环。
---

# 电影级「三渲二」AI 动画与丝滑一镜到底全流程工作流 (Painterly 2.5D/3D One-Shot Animation)

> **核心创作心法**：工具与模型每天都在迭代，画风只是外衣。真正让一支 45 秒 AI 短片跨越语言收获 193K+ 播放与海内外观众泪目共鸣的底层杠杆，是 **「普世温暖内核 + 强情绪隐喻 + 电影级三渲二油画厚涂质感 + Kling 4.5 九宫格变相多参 + 三大视觉锚点一镜到底」**。

![《当世界不再刻薄 / Less Mean, More Light》电影级三渲二主视觉封面](assets/images/00_cover.jpg)

---

## 一、从 0 到 45 秒成片的 6 步导演流水线

| 阶段 | 核心动作 | 关键产出与防翻车铁律 | 核心资产参照 |
| :--- | :--- | :--- | :--- |
| **Step 01 · 内核与隐喻** | 先定普世价值观三幕（看见无声重量 $\rightarrow$ 温柔去魅 $\rightarrow$ 善意闭环），再映射实体视觉隐喻 | 不拍苦大仇深控诉片；把恶意具象化为**暗红巨石**、把放下具象化为**轻吹成灰**、把世界变好做成**冷青蓝 $\rightarrow$ 落日暖金**反转 | [全流程复盘手册](references/full-workflow-and-model-benchmark.md) |
| **Step 02 · 画风定调与模型选型** | 放弃易出戏的真人与廉价塑料 3D，锁定欧美电影级 **「三渲二油画厚涂风」**（《双城之战》/《平行宇宙》NPR 质感） | 同套 Prompt 实测 6 大生图模型，**Midjourney** 在极端仰角透视与 3D 体积 + 2D 厚涂笔触融合上断层第一 | [6 画风对比](assets/images/01_style_exploration_3x2.jpg) · [6 模型横评](assets/images/02_six_model_benchmark.jpg) |
| **Step 03 · 4 咒语防塑料感** | 用纯文字同时锁死骨架、面部切面、哑光厚涂肌理与极端冷暖边缘光 | 必写 `Stylized 2.5D painterly 3D animation film still` + `angular sculptural facial planes` + `rough oil and gouache impasto brushstrokes, expressive hand-painted matte texture` | [提示词与导演脚本](references/painterly-prompt-and-director-scripts.md) |
| **Step 04 · 3:4 主角视觉锚点** | 先出 3:4 竖屏全身比例 + 双情绪面部特写定妆，用**米白色宽松衬衫**充当天然反光板（吃红光也吃暖金光） | 后续每张 16:9 分镜图强制带 `--oref`（MJ V7）或 `--cref`（MJ V6.1）锁脸与锁穿搭 | [主角定妆三联图](assets/images/03_character_anchor_sheet.jpg) |
| **Step 05 · 九宫格变相多参** | 针对 Kling 4.5 Preview 仅支持文生视频/首尾帧的限制，把 `01`–`09` 核心分镜拼成 **3×3 九宫格分镜板** | 直接作为参考图/首帧输入并指令按编号顺序演进，实现物理外挂级“变相多参生视频”，大幅压低长镜中段漂移 | [3×3 九宫格分镜板](assets/images/04_nine_grid_storyboard.jpg) |
| **Step 06 · 丝滑一镜到底与做减法** | 在 Kling 4.5（最高支持 45 秒）里同时植入**三大视觉锚点** + **四段式导演控制结构** + **冷暖色温镜像闭环** | 拍摄阶段先做加法（连街角拂尘、暖金工位镜像都备齐），终剪阶段敢于做减法留最克制有力的主线 | [46s 完整成片](assets/videos/00_less_mean_more_light_46s_master.mp4) |

---

## 二、Kling 4.5 Preview「丝滑一镜到底」4 大核心锦囊

1. **锦囊一 · 3×3 九宫格分镜板破解单图限制**
   将全片 9 个关键情绪节点（`01 清晨出发` $\rightarrow$ `02 工位受挫` $\rightarrow$ `03 冷眼漩涡` $\rightarrow$ `04 背石狂奔` $\rightarrow$ `05 骤停凝视` $\rightarrow$ `06 一吹成灰` $\rightarrow$ `07 跨入暖阳` $\rightarrow$ `08 自由奔跑` $\rightarrow$ `09 善意传递`）编号拼板，一次喂给模型锚定美术与色温演变。
2. **锦囊二 · 跨场景不跳帧的「三大视觉锚点」**（见 [实拍 01](assets/videos/01_oneshot_void_transition.mp4)）
   - **公共空间锚点**：前半段所有局部场景（洗漱台、工位、长廊、倾斜大道）同处于同一片**深青蓝色失重虚空**，空气与底色不断裂；
   - **动势向量锚点**：绝不原地干站切场——主角俯冲跃出 + 摄影机高速螺旋拉远再俯冲推近，用连贯加速度锁死视线；
   - **粒子遮罩转场**：场景交界处刻意铺入飞溅牙膏泡沫、碎裂瓷砖、爆散白纸页或飞舞金色微尘，充当电影级动态遮罩。
3. **锦囊三 · 「情绪加速度曲线」四段式导演控制结构**（见 [实拍 02](assets/videos/02_emotional_accel_boulder_run.mp4) 与 [实拍 03](assets/videos/03_contrast_stillness_blow_ash.mp4)）
   - **① 质感护栏词（置顶）**：严守粗犷油画刮刀笔触、几何切面与高速笔触拖尾，明确声明**严禁转为光滑写实 3D**；
   - **② 镜头轨迹与焦段变化**：用具体空间动作词（超广角贴脸急推 $\rightarrow$ 360° 螺旋拉远甩出 $\rightarrow$ 低机位贴地仰拍跟拍 $\rightarrow$ 骤停留白 2 秒缓慢推轨眼部微距）；
   - **③ 物理与微表情联动**：把情绪落到肌肉与材质细节（紧绷肩膀彻底松弛 $\rightarrow$ 指尖轻触红石龟裂失重 $\rightarrow$ 一口气吹散成炽红轻烟与光尘 $\rightarrow$ 眼底由戒备转为清澈浅笑）；
   - **④ 视听节奏词暗埋剪辑拍点**：写入“节奏全面加速 / 压迫感层层堆叠 / 世界仿佛瞬间静音 / 如春风拂面般舒展轻快”，直接触发模型物理变速感。
4. **锦囊四 · 冷暖色温杠杆 + 场景镜像闭环**（见 [实拍 04](assets/videos/04_golden_hour_street_kindness.mp4) 与 [实拍 05](assets/videos/05_warm_workstation_mirror_cut.mp4)）
   用同一张办公桌在深青蓝冰冷砸文件 vs 落日暖金前辈耐心指教之间做镜像对照，并在街角加入“轻拂陌生人红石化作星尘”把自救升华为善意传递。

---

## 三、本地三渲二提示词与一镜到底导演脚本 CLI（纯标准库，支持 `--json`）

脚本路径：[scripts/painterly_oneshot_cli.py](scripts/painterly_oneshot_cli.py)

```bash
# 1. 生成带「4 防塑料感咒语」的 Midjourney 三渲二静帧提示词（支持冷压段 / 治愈暖金段）
python3 scripts/painterly_oneshot_cli.py still-prompt \
  --mood cold_tension \
  --subject "a 22-year-old East Asian young woman in a loose cream-white shirt" \
  --action "brushing her teeth energetically with white toothpaste foam around her mouth" \
  --environment "a floating partial tiled bathroom wall suspended in a deep hazy teal-blue surreal void" \
  --mj-version v7 --json

# 2. 一键生成 3:4 竖屏主角三联定妆照提示词（全身比例 + 冷红切面特写 + 坚韧微表情特写）
python3 scripts/painterly_oneshot_cli.py character-sheet \
  --character "22-year-old East Asian young woman with messy dark brown low ponytail" \
  --wardrobe "loose cream-white cotton shirt, dark straight trousers, canvas tote bag" --json

# 3. 输出 3×3 九宫格分镜板结构规划与 Kling 4.5 变相多参指令
python3 scripts/painterly_oneshot_cli.py grid-plan \
  --theme "普通人卸下他人强加的恶意，在温柔善意里轻盈前行" \
  --metaphor "暗红炽光巨石 → 轻吹成灰与金色星尘" --json

# 4. 组装 Kling 4.5 Preview「四段式导演控制结构 + 三大视觉锚点」一镜到底视频脚本
python3 scripts/painterly_oneshot_cli.py kling-script \
  --scene-from "悬浮深青蓝虚空中的洗漱台刷牙" \
  --scene-to "文件堆积崩塌的悬浮职场工位" \
  --particles "飞溅的白色牙膏泡沫、碎裂瓷砖与轰然爆散的白色纸页" \
  --pace-arc "accel_to_stillness" --json

# 5. 查询 6 大主流生图模型三渲二实测横评与选型建议
python3 scripts/painterly_oneshot_cli.py benchmark-model --goal cinematic_tension --json
```

---

## 四、深入参考文档与完整音视频图谱

- **全流程复盘、价值观内核与 6 大模型横评详解**：[references/full-workflow-and-model-benchmark.md](references/full-workflow-and-model-benchmark.md)
- **可复制英文三渲二 Prompt 模板与 Kling 4.5 四段式导演脚本指南**：[references/painterly-prompt-and-director-scripts.md](references/painterly-prompt-and-director-scripts.md)
- **10 张制作图谱 + 6 支成片/运镜实拍视频全索引**：[references/visual-and-video-assets-gallery.md](references/visual-and-video-assets-gallery.md)

---

## 原始出处

- **作者**：`@XinWEN2001`（星星AI）
- **教程主推文**：[x.com/XinWEN2001/status/2136802299020472450](https://x.com/XinWEN2001/status/2136802299020472450)
- **教程长文**：[做了一支 45 秒 AI 动画短片，意外爆了：我是怎么做出「电影级三渲二」与丝滑一镜到底的？（全流程复盘）](https://x.com/i/article/2136795637014564864)
- **爆款主片原推文（193K+ 播放）**：[《Less Mean, More Light》46 秒动画原帖](https://x.com/XinWEN2001/status/2136444926254563384)
