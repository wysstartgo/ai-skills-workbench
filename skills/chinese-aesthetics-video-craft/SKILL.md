---
name: chinese-aesthetics-video-craft
description: |
  怎么用 AI 做出让老外也惊叹的中式美学视频（Chinese Aesthetics AI Video Craft Workflow）。
  整合 @HaileyAILabs 完整实操教程、两套成熟画风系统（「中式水墨淡彩动画《江南四时》6 镜×6s」与
  「宋画工笔矿物青绿《诗词里的人间》6 镜×8s」）、19 张高清对比图/分镜首帧与 4 支完整成片视频（共 171.5 秒）。
  涵盖：画风逆向提取 Prompt、双图锁定重绘防漂移技法、3%–6% 小点景人物比例与“不洗白朦胧感”控制、
  全景锁定 I2V 物理参照锚定、Grok Bot 01–06 批量合成协议、剪映/CapCut 视觉落点无痕转场与竖排古诗留白题字法。
---

# 中式美学 AI 视频全流程：水墨淡彩 × 宋画工笔制作工作流 (Chinese Aesthetics Video Craft)

> **核心避坑心法**：做中式意境视频最难向 AI 说清的一句话——**「我要的是朦胧感，不是把整张图洗白。」** 真正的东方画意来自**远景雾化 + 近处实色 + 3%–6% 点景人物 + 战略留白 + 固定全景克制微动**，而非浓艳滤镜或乱晃运镜。

![中式美学视频制作封面](assets/images/00_cover.jpg)

---

## 一、决定东方画意质感的 5 个核心视觉杠杆

| 维度 | 黄金数值 / 控制原则 | 常见翻车反例 |
| :--- | :--- | :--- |
| **1. 人物比例** | 站立人物仅占画面高度 **`3%–6%`**，以衣色/发髻/姿态交代动作，**严禁刻画五官** | 第一眼看清李白的脸或人物特写 $\rightarrow$ 瞬间破功变廉价古装剧 |
| **2. 三层空间** | 前景花枝框景 $\rightarrow$ 中景粉墙黛瓦/街巷/人物 $\rightarrow$ 远景层叠屋脊隐入烟青薄雾 | 房子太大占满半张画（如第一版），失去长卷呼吸感 |
| **3. 克制配色** | 大面积灰白墙、黛青瓦、青瓷水作底，大胆保留**局部季节亮色**（金黄银杏、靛蓝染布、胭脂桃花、暖橙鱼灯） | 整体过饱和变塑料 3D，或为追“朦胧”把局部亮色全洗灰发白 |
| **4. 战略留白** | 细节再多也必须留出一整面干净白墙、大片水面或留白天际，供视线与后期竖排题字呼吸 | 角落全塞满元素，画面窒息无处放诗句 |
| **5. 分级朦胧** | 近处竹帘可见纹理 $\rightarrow$ 隔壁屋顶收成几笔 $\rightarrow$ 再远一排只留轮廓 | 远近同等锐利写实摄影感，或全局加一层均匀白雾滤镜 |

---

## 二、全链路 6 步制作工作流（生图 $\rightarrow$ I2V $\rightarrow$ 剪辑合成）

1. **Step 01 · 画风逆向提取**：截几帧心仪参考发给模型，强制要求**区分「可直接观察的画面特征」与「推测的画风名称」**，抽取通用构图、留白与笔触规律，场景内容保持完全原创。
2. **Step 02 · 首帧定调 & 双图改稿法**：第一张图定下全片画风母本；若需把图 A 改成图 B 的笔触/雾光，发两张图并点名**「图 1 保留视距/构图/人物动作，图 2 只借雾光与笔触，禁止把图 2 的桥/建筑/人物画进来」**。
3. **Step 03 · 批量单张生图（防“旅游照”陷阱）**：首张满意后，后续每镜带上首张作画风参考、**每次只单张生成**；统一画风、建筑与人物比例，但**主动让每镜人物与生活动作多样化**，别让同一对母子走遍全村。
4. **Step 04 · 锁定全景 I2V 与物理参照锚定**：
   - 全程**锁定全景固定机位**（不推拉、不摇移、不切镜、不新增路人）；
   - **每镜只设 1 个主动作**，多动作必须先后错开，末 0.5 秒放缓；
   - 给 AI **具体物理参照物**（如写「6 秒内向左移动约 1/3 船长」，而非模糊的「小船缓缓划过」）；
   - 若交接动作易出现多指或物体复制，让动作停在「递出与抬手快接到」的位置。
5. **Step 05 · Grok Bot 01–06 批量合成**：先将 6 张首帧严格重命名为 `01`–`06`（避免多张带船的画面指代混乱），随通用视频 Prompt + 6 条分镜 Prompt 一次喂入，先验收第 1 段再生成其余段落并分别保留独立片段与合成版（`1920×1080 / 24fps`）。
6. **Step 06 · 剪映/CapCut 5 步无痕转场与竖排题字**：
   - **视觉落点预埋**：生图时便对齐接缝位置（如花市右下粉芍药 $\rightarrow$ 荷塘右下粉荷花；先放一片黄叶入荷塘 $\rightarrow$ 切金黄银杏）；
   - **静音看切点**：落点对得上直接硬切，不套花哨特效；
   - **秋冬短叠化**：雪景叠秋景 50% 透明度对齐墙脚/树干，恢复不透明后按 `24fps` 从 **8 帧叠化**试起（注意 5 个 0.4s 叠化会吃掉 2 秒总时长）；
   - **声音先行**：雨声比石桥画面早一点进，雪夜收轻环境音；
   - **竖排古诗题字**：先出无字干净片，后期加两列**从右往左读**的竖排诗句，字随每镜留白走，绝不固定死位置或压住主体/山脊。

---

## 三、两套完整实测画风对比（12 镜全套 Prompt + 4 支成片）

| 画风体系 | 代表成片 | 规格 | 核心审美基因 | 实测样片 |
| :--- | :--- | :---: | :--- | :--- |
| **Style A · 水墨淡彩动画** | 《江南四时》 | 6 镜 × 6s = **36s** | 传统界画建筑 + 没骨花木 + 现代东方手绘雾光；春/初夏/盛夏/秋/冬雪循环 | [demo_01_jiangnan_4seasons_36s.mp4](assets/videos/demo_01_jiangnan_4seasons_36s.mp4) |
| **Style B · 宋画工笔青绿** | 《诗词里的人间》 | 6 镜 × 8s = **48s** | 宋画细线勾勒 + 矿物青绿透明水彩 + 绢本底色 + 少量印象派哑光光影；适配古诗题字 | [demo_02_poetry_human_world_48s.mp4](assets/videos/demo_02_poetry_human_world_48s.mp4) |
| **拓展成片参考** | 长安万家灯火 / 春日花市红枫古渡 | 42s / 45s | 盛唐紫雾灯火夜景 + 烟雨山寺古渡长卷运镜实证 | [demo_03](assets/videos/demo_03_changan_jiangnan_42s.mp4) · [demo_04](assets/videos/demo_04_spring_flower_autumn_ferry_45s.mp4) |

---

## 四、本地提示词组装与时间线计算 CLI（纯标准库，支持 `--json`）

脚本路径：[scripts/chinese_aesthetics_cli.py](scripts/chinese_aesthetics_cli.py)

```bash
# 1. 列出两套中式美学画风与全部 12 个经典分镜目录
python3 scripts/chinese_aesthetics_cli.py styles --json

# 2. 一键拼装「通用画风 + 指定分镜」完整生图 & I2V 视频提示词（直接复制用）
python3 scripts/chinese_aesthetics_cli.py compose --style jiangnan_ink --shot 4 --json
python3 scripts/chinese_aesthetics_cli.py compose --style song_poetry --shot 3 --json

# 3. 为任意新场景套用中式水墨淡彩或宋画工笔模板生成提示词
python3 scripts/chinese_aesthetics_cli.py compose \
  --style jiangnan_ink \
  --custom-scene "秋雨古镇石桥畔，乌篷船停泊在桂花树下，青衣茶客在临水木窗内煮茶" \
  --custom-motion "微风吹落几朵金桂飘入水面荡起细纹，茶壶轻冒一缕白气，船身在系绳内微微轻晃" --json

# 4. 生成「双图锁定画风重绘」防串图提示词
python3 scripts/chinese_aesthetics_cli.py dual-edit \
  --keep "石阶递枇杷动作、视距、白墙留白与木舟位置" \
  --borrow "石桥那张的烟青薄雾、柔和水彩笔触与人物比例" \
  --forbid "石桥、油纸伞和桥下船夫" --json

# 5. 计算剪映/CapCut 24fps 时间线与叠化损耗时长（防止 36s 变 34s）
python3 scripts/chinese_aesthetics_cli.py timeline --shots 6 --shot-sec 6 --dissolve-frames 8 --fps 24 --json

# 6. 生成古诗竖排题字避让指南
python3 scripts/chinese_aesthetics_cli.py poetry-layout --poem "明月松间照，清泉石上流。" --safe-zone "右上方暗竹林（用浅色字）" --json
```

### 深度参考文档与完整视听素材库
- **完整图文教程原文（含全部对比图与 4 支视频锚点）**：[references/chinese-aesthetics-full-tutorial.md](references/chinese-aesthetics-full-tutorial.md)
- **可复制全套 Prompt 库（提取 / 双图改稿 / Grok Bot / 12 镜生图与视频）**：[references/prompt-library-jiangnan-and-poetry.md](references/prompt-library-jiangnan-and-poetry.md)
- **19 张高清对比/首帧图 + 4 支完整 MP4 成片画廊**：[references/visual-and-video-gallery.md](references/visual-and-video-gallery.md)
