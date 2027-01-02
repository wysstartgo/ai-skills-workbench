# 色彩、光影与天空云朵技术手册

> 对应原长文：第二章《色彩美学》、第三章《光影美学》、第七章《天空与云朵，是这组作品的灵魂》

---

## 一、色彩美学｜Colour Palette

### 1.1 八色夏日参考色卡（近似参考色，非逐像素采样）

| 色彩 | 英文名称 | 参考色值（HEX） | 主要用途 | 比例定位 |
|---|---|---|---|---|
| **深钴蓝** | Cobalt Blue | `#20578F` | 高空、深海 | 60% 冷色环境主色 |
| **晴空蓝** | Azure Blue | `#559EDD` | 天空主体 | 60% 冷色环境主色 |
| **绿松石蓝** | Turquoise | `#48B8BD` | 浅海、海浪、清透海岸 | 60% 冷色环境主色 |
| **暖象牙白** | Warm Ivory | `#FFF5DF` | 云朵受光面、衣物、高光 | 30% 白灰自然过渡色 |
| **鼠尾草绿** | Sage Green | `#91A878` | 植被、草地、山坡 | 30% 自然过渡色 |
| **深青灰** | Deep Blue Grey | `#344957` | 阴影、建筑暗部、铁道阴影 | 30% 过渡/压暗锚点 |
| **珊瑚橙** | Coral Orange | `#ED8060` | 花卉、服饰、列车饰带点缀 | 10% 暖色视觉点缀 |
| **蜂蜜金** | Honey Gold | `#E8BD75` | 阳光、草叶高光、暖色反光 | 10% 暖色视觉点缀 |

### 1.2 「60 / 30 / 10」选择性高饱和配色铁律
一张色彩鲜艳的作品，**绝不意味着画面中的每一种颜色都需要鲜艳**。鲜艳与艳俗之间，只隔着几处没有被克制住的饱和度。初期练习建议严格按以下面积比例组织画面：

- **60% 冷色系环境主色**：钴蓝、晴空蓝、绿松石蓝建立辽阔通透的夏日底盘。
- **30% 白色、灰色及自然过渡色**：暖象牙白、鼠尾草绿、深青灰承担呼吸感与素描骨架。
- **10% 暖色系视觉点缀**：在冷色海洋中制造心跳节奏——
  - **案例 A（红裙铁轨）**：大面积深蓝天空与冷灰巨构建筑中，一袭**珊瑚红碎花长裙**形成极致冷暖视觉焦点（见 `../assets/images/02_coral_dress_sky_railway.jpg`）。
  - **案例 B（海边车站）**：蓝绿色旧电车车身横贯一条**褪色橙色装饰带**，瞬间激活冷色画面的节奏（见 `../assets/images/03_seaside_station_train.jpg`）。
  - **案例 C（峡谷车站）**：幽暗冷青色车站阴影里，女孩肩上那只**棕黄色皮包**巧妙平衡了全图冷暖关系（见 `../assets/images/04_canyon_station_volumetric_light.jpg`）。

### 1.3 推荐色彩英文 Prompt 模块
```text
Luminous cobalt blue skies, crystal-clear turquoise ocean, warm ivory whites, natural sage green vegetation, subtle coral orange accents, delicate honey-gold highlights, sophisticated warm and cool colour contrast, selective saturation, clean and harmonious colour grading.
```

---

## 二、光影美学｜Lighting

### 2.1 告别空洞修饰词
新手习惯写 `Beautiful lighting, cinematic lighting, masterpiece, 8K`——这些词并未告诉模型光源在哪、有多强、阴影是什么颜色。按传统油画方法，**必须明确光源的位置、方向、强度以及受光面/背光面的色彩关系**。

### 2.2 夏日治愈系五大核心光影技法

| 编号 | 技法 | 英文关键词 | 视觉作用与实操要点 |
|---|---|---|---|
| 1 | **强烈夏日直射光** | `Strong summer sunlight` / `Intense summer sunlight` | 阳光越强，投影越明确干脆。白色衣裙高光、建筑硬影、地面清晰投影是「夏日温度感」的物理证据 |
| 2 | **树叶斑驳光影** | `Dappled sunlight filtering through leaves` | 落在头发、衬衫与牛仔裤上的不规则光斑，能让人物与周围环境真正融为一体（而非贴图） |
| 3 | **侧逆光轮廓光** | `Delicate rim lighting around the hair` | 阳光从侧后方勾亮发丝、肩线与衣缘，使人物从复杂背景中自然「跳」出来 |
| 4 | **空气透视与体积光** | `Atmospheric perspective and volumetric light` | 阳光穿透高处茂密植被照进幽暗车站内部，巨大明暗反差赋予超现实空间以「神圣感」 |
| 5 | **冷暖光影与白衣反光** | `Warm sunlit highlights, cool blue-grey shadows, subtle reflected light` | 受光偏暖、背光偏蓝灰；**白色衣物绝不是纯白块**，暗部应映射天空的蓝紫、植被的淡青与地面的暖黄 |

### 2.3 推荐光影英文 Prompt 模块
```text
Intense summer sunlight, crisp directional shadows, warm sunlit highlights, cool blue-grey shadows, delicate rim lighting around the hair, dappled sunlight filtering through leaves, subtle reflected light, luminous atmospheric perspective, natural optical lens flare, preserved highlight details.
```

---

## 三、天空与云朵：画面的灵魂

### 3.1 从 `Blue sky, white clouds` 升级为专业气象雕塑词库

| 英文专业词 | 中文含义 | 控制维度 |
|---|---|---|
| `Towering cumulus clouds` | 高耸的积云 | 决定夏日史诗纵深感 |
| `Cumulus congestus` | 浓积云 | 强立体堆叠团块 |
| `Cumulonimbus clouds` | 积雨云 | 盛夏雷阵雨前后的戏剧张力 |
| `Sunlit cloud edges` | 阳光照亮的云层边缘 | 增强逆光/侧光通透度 |
| `Voluminous cloud formations` | 富有体积感的云团 | 防止云朵变平变糊 |
| `Deep blue sky gradient` | 深蓝色渐变天空 | 从天顶深钴蓝过渡到地平线淡晴空 |
| `Translucent cloud edges` | 半透明的云层边缘 | 模拟薄云透光质感 |
| `Silver lining` | 云层边缘的银色亮光 | 增强云层戏剧高光 |
| `Atmospheric scattering` | 大气散射 | 拉开高空通透清澈的雨后空气感 |

### 3.2 油画级云朵「三段体积明暗法则」
云是有体积的立体雕塑，拥有受光面、明暗交界线、背光面与环境反光。切忌整朵纯白：
1. **顶部受光面**：温暖的**象牙白**（`luminous ivory-white highlights`）
2. **中段过渡面**：极其微妙的**浅灰紫色**（`subtle lavender midtones`）
3. **底部背光面**：冷冽的**蓝灰色**（`cool blue-grey cloud shadows`）

### 3.3 推荐天空与云朵英文 Prompt 模块
```text
A vast deep cobalt-blue summer sky filled with towering sunlit cumulus clouds, magnificent sculptural cloud formations, luminous ivory-white highlights, subtle lavender midtones, cool blue-grey cloud shadows, translucent glowing edges, extraordinary atmospheric depth, brilliant clarity after summer rain.
```
