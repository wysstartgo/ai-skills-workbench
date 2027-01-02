#!/usr/bin/env python3
"""
去页游味游戏美术圣经 CLI（anti-webgame-art-styles-12）
整合 cookyecat (@myannli) 12 种顶级去页游味画风 + GOTY RANK 2026 视觉 10 选（88 组命名 HEX 色板）。
纯 Python 3 标准库 · 零第三方依赖 · 全命令支持 --json。
"""
from __future__ import annotations

import argparse
import json
import re
from typing import Any

STYLES: list[dict[str, Any]] = [
  {
    "id": "01",
    "cn": "冷雨焦墨武侠",
    "en": "Rain-Soaked Sumi-e Action",
    "camera": "2.5D 横版 / 3D 动作视角",
    "tagline": "八成低饱和压暗 + 单点杀气提示",
    "genres": [
      "横版武侠动作",
      "3D 武侠动作",
      "高速拼刀",
      "Boss 战"
    ],
    "benchmark": "《影之刃零》（Phantom Blade Zero · GOTY RANK 93.9 · 夯）",
    "image": "01_rain_soaked_sumie_wuxia.jpg",
    "palette": [
      [
        "青石夜雨",
        "#23333A"
      ],
      [
        "远竹雨雾",
        "#53676D"
      ],
      [
        "破风朱红",
        "#C94A3E"
      ],
      [
        "寒铁刃白",
        "#D5DCE0"
      ]
    ],
    "insight": "让 AI 画武侠，最容易画成满屏金光和五颜六色的绸缎。想做出冷冽的江湖味，先把八成以上的画面压进潮湿的青石灰和雨雾里，衣服只用粗麻暗色。整张图只留一处高纯度的朱红和刀锋白光，落在兵器相撞的那一下。哪怕动作再快，玩家凭眼角余光也能看清拼刀的时机。",
    "prompt_zh": "2.5D横版冷雨焦墨武侠动作游戏画面，江南深宅雨夜庭院与潮湿青石古桥，八成以上画面压在低饱和青灰石色、焦墨竹影与冷雨薄雾中，两名穿粗麻暗色劲装的剑客在桥面交锋，全场只留一抹高对比朱红剑轨与寒铁白光切开雨幕，前景人物剪影与远景雾气层次分明，保留粗粝水墨与湿石肌理。避免页游鎏金铠甲、发光翅膀、高饱和鲜艳布料、磨皮网红脸、大头小剑比例与UI文字。",
    "prompt_en": "2.5D side-view dark wuxia action game frame in a rain-drenched ancient courtyard on a slick bluestone bridge at dusk. 85% of the scene subdued in desaturated slate-blue wet stone, sumi-e ink bamboo silhouettes, and cold mist. Two swordsmen in dark coarse hemp robes clash mid-strike; only one razor-thin blazing vermilion sword arc and cold steel spark slice across the rain for instant parry readability. Matte ink and wet stone grain. Avoid gilded MMO armor, glowing wings, plastic doll skin, oversized heads with tiny blades, or UI text.",
    "negative_zh": "避免页游鎏金铠甲、发光翅膀、高饱和鲜艳布料、磨皮网红脸、大头小剑比例与UI文字。",
    "negative_en": "Avoid gilded MMO armor, glowing wings, plastic doll skin, oversized heads with tiny blades, or UI text."
  },
  {
    "id": "02",
    "cn": "微缩移轴箱庭",
    "en": "Tilt-Shift Miniature Diorama",
    "camera": "45° 等轴测战棋 / JRPG",
    "tagline": "实体木石模型感 + 移轴浅景深",
    "genres": [
      "战棋策略",
      "箱庭 RPG",
      "城镇建造",
      "HD-2D"
    ],
    "benchmark": "《失物招领有限公司》（Lost and Found Co. · GOTY RANK 93.3 · 夯）",
    "image": "02_tilt_shift_miniature_diorama.jpg",
    "palette": [
      [
        "湿苔板岩",
        "#3A434B"
      ],
      [
        "手雕橡木",
        "#6B5139"
      ],
      [
        "檐下暖灯",
        "#E48C3E"
      ],
      [
        "河岸青苔",
        "#6D7D69"
      ]
    ],
    "insight": "这类箱庭画面的讨喜之处，在于东西看着像真能伸手拿起来。把机位固定在 45 度俯视，加上微距镜头的景深虚化，远处的屋脊和近处的水面自然糊掉一点。木头要有木纹，石阶要有青苔，再用几盏暖黄色的檐灯把能走的楼梯和桥面照亮，高低路线不用箭头标也能看明白。",
    "prompt_zh": "45度等轴测微缩移轴箱庭游戏画面，手工搭建感的木石河道古镇沙盘模型，移轴微距浅景深镜头，远端屋脊与前景水面自然柔焦虚化，真实的雕刻木纹、青苔板岩瓦片与湿润鹅卵石阶梯，黄昏冷蓝天光下暖琥珀色街灯照亮石拱桥与高低错落的通行路线，两名披斗篷的小旅人走过桥面。避免光滑塑料3D建模、毫无层次的均匀打光与廉价卡通贴图。",
    "prompt_en": "45-degree isometric tactical RPG game frame of a multi-level riverside timber-and-cobblestone canal town at twilight, shot like a physical handcrafted miniature diorama with tilt-shift macro shallow depth of field. Carved balsa wood grain, mossy slate roof tiles, warm amber streetlamps illuminating wet stone stairs and an arched bridge crossed by two tiny caped travelers, clear elevation readability. Avoid glossy plastic CGI, flat uniform lighting, cheap mobile textures, or UI.",
    "negative_zh": "避免光滑塑料3D建模、毫无层次的均匀打光与廉价卡通贴图。",
    "negative_en": "Avoid glossy plastic CGI, flat uniform lighting, cheap mobile textures, or UI."
  },
  {
    "id": "03",
    "cn": "1930s 橡皮管赛璐璐",
    "en": "1930s Rubber-Hose Noir",
    "camera": "2D 横版射击 / Boss 战",
    "tagline": "水彩压暗底景 + 粗墨线胶片噪点",
    "genres": [
      "2D 横版射击",
      "平台跳跃",
      "复古怪诞动作",
      "复古 FPS"
    ],
    "benchmark": "《神探杰克鼠》（MOUSE: P.I. For Hire · GOTY RANK 91.1 · 顶级）",
    "image": "03_1930s_rubber_hose_noir.jpg",
    "palette": [
      [
        "煤烟暗巷",
        "#3E3631"
      ],
      [
        "旧铜号角",
        "#BA8F46"
      ],
      [
        "硝烟朱砂",
        "#C94E3E"
      ],
      [
        "赛璐璐纸",
        "#E7DEC9"
      ]
    ],
    "insight": "老式手绘动画放在横版射击里特别好用，关键是前后景不能用同一种画法。背景得是发暗、低对比度的旧水彩，老老实实往后退；前面的角色和 Boss 再用粗细不均的黑墨线、弯管一样的四肢和老式缺口黑眼仁画出来，最后盖一层老胶片的噪点。这样场面再热闹，子弹和角色也不会糊成一团。",
    "prompt_zh": "1930年代复古橡皮管手绘赛璐璐2D横版射击Boss战画面，背景用低饱和煤烟褐与暗灰水彩画旧街巷以退让焦点，前景左侧穿风衣的缺口圆眼卡通侦探鼠跃起开火，枪口喷出朱砂红与米白漫画烟团，右侧为夸张狞笑的黄铜留声机发条巨型Boss，弧形橡皮管肢体，粗细变化的手绘蘸水笔黑墨线，带轻微套色偏移与35mm老胶片颗粒。不要现代平滑矢量渐变、3D立体渲染与荧光数码色。",
    "prompt_en": "1930s hand-inked rubber-hose cel animation 2D side-scrolling boss battle game frame. Muted low-contrast sepia-and-charcoal gouache alley background receding behind the action; on the left, a trench-coated cartoon detective mouse with pie-cut eyes leaps firing crimson-and-cream comic smoke puffs at a towering grinning brass gramophone contraption boss on the right. Variable-width dip-pen black ink outlines, slight chromatic bleed, and 35mm vintage film grain. No smooth vector gradients, 3D shading, or neon colors.",
    "negative_zh": "不要现代平滑矢量渐变、3D立体渲染与荧光数码色。",
    "negative_en": "No smooth vector gradients, 3D shading, or neon colors."
  },
  {
    "id": "04",
    "cn": "法式清线派荒野",
    "en": "Ligne Claire Cel Exploration",
    "camera": "第三人称越肩攀岩 / 开放探索",
    "tagline": "等宽细墨线 + 零渐变平涂色块",
    "genres": [
      "开放世界探索",
      "攀岩模拟",
      "公路冒险",
      "徒步生存"
    ],
    "benchmark": "《孤山独影》（Cairn · GOTY RANK 93.2 · 夯）",
    "image": "04_ligne_claire_cel_exploration.jpg",
    "palette": [
      [
        "暖垩岩壁",
        "#F5DFC0"
      ],
      [
        "钴蓝折影",
        "#496A9B"
      ],
      [
        "攀岩锈红",
        "#C8543E"
      ],
      [
        "峡谷松石",
        "#63B5AD"
      ]
    ],
    "insight": "法比漫画里的“清线派”很适合拿来治 AI 那种油腻的立体光影。做法很干脆：全图墨线粗细一致，把柔和的渐变阴影全砍掉，只留干净的平涂色块。暖白的岩壁、钴蓝的背光面、锈红的外套，每一块转折都清清楚楚。拿来做攀岩或者野外探索，哪条石缝能抓、哪块台子能落脚，一眼就能认出来。",
    "prompt_zh": "第三人称越肩攀岩探索游戏画面，法比漫画清线派（Ligne Claire）风格，全图采用粗细一致的干净细黑墨线勾勒结构，无喷枪渐变的纯平涂色块：暖米白与赭石色垂直石灰岩壁，硬朗的钴蓝色几何折影，穿锈红外套的攀岩者正沿清晰的岩缝向上攀爬，下方是开阔的松石绿高山河谷与远方台地。避免写实摄影阴影、3D材质高光与柔焦发光滤镜。",
    "prompt_en": "Third-person over-the-shoulder climbing adventure game vista in authentic Franco-Belgian Ligne Claire comic style. Uniform crisp thin black ink contour lines of equal weight, pure flat unshaded color blocks with zero airbrush gradients: warm chalk-cream and ochre sheer limestone cliff with geometric cobalt-blue shadow planes, a lone climber in a rust-red jacket scaling a readable fissure above a turquoise alpine river valley. Avoid photorealistic shading, specular 3D highlights, bloom, or UI.",
    "negative_zh": "避免写实摄影阴影、3D材质高光与柔焦发光滤镜。",
    "negative_en": "Avoid photorealistic shading, specular 3D highlights, bloom, or UI."
  },
  {
    "id": "05",
    "cn": "表现主义厚涂油画",
    "en": "Expressionist Impasto RPG",
    "camera": "45° 等轴测侦探 CRPG",
    "tagline": "刮刀厚涂笔触 + 冷暖心理色块",
    "genres": [
      "等轴测侦探 RPG",
      "CRPG",
      "群像叙事",
      "年代悬疑"
    ],
    "benchmark": "《极乐迪斯科》表现主义油画脉络",
    "image": "05_expressionist_impasto_rpg.jpg",
    "palette": [
      [
        "普鲁士港",
        "#2A3B45"
      ],
      [
        "刮刀石灰",
        "#5A6E72"
      ],
      [
        "街灯镉橙",
        "#D9883B"
      ],
      [
        "铁锈砖褐",
        "#6E3E32"
      ]
    ],
    "insight": "俯视角 RPG 很容易被 AI 画成干净但寡淡的建筑效果图。换成画刀厚涂的油画笔触，味道就出来了。把湿冷的街道拆成一块块普鲁士蓝和铅灰色的粗笔触，保留画布底纹，只在街角留一盏暖橙色的煤气灯照着风衣和旧车。不用写台词，那种刚熬完通宵查案的疲惫感就已经在画面里了。",
    "prompt_zh": "45度等轴测侦探RPG游戏场景，黎明雨后湿冷的工业港口十字街角，表现主义油画刮刀厚涂质感，保留粗麻画布底纹与破碎厚重的笔触块面：大面积普鲁士冷蓝、铅灰与暗海绿湿石路面，街角唯一一盏煤气路灯投下温暖镉橙色光晕，照亮老式黑车旁穿旧风衣的调查员，街道行走动线清晰。避免平滑3D多边形、数码磨皮与二次元脸谱。",
    "prompt_en": "45-degree high-angle isometric detective CRPG game scene of a rain-slicked industrial harbor street corner at dawn, painted in bold expressionist oil impasto with visible palette-knife strokes and coarse canvas texture. Fractured planes of Prussian blue, slate gray, and murky sea-green cobblestones contrasted against a single warm cadmium-orange gaslamp illuminating a weary trench-coated investigator beside a vintage motorcar. Clear walkable street plane. Avoid smooth 3D polygons, digital airbrushing, or anime faces.",
    "negative_zh": "避免平滑3D多边形、数码磨皮与二次元脸谱。",
    "negative_en": "Avoid smooth 3D polygons, digital airbrushing, or anime faces."
  },
  {
    "id": "06",
    "cn": "1-Bit 复古抖动版画",
    "en": "1-Bit Bayer Dithered Mystery",
    "camera": "第一人称 3D 推理解谜",
    "tagline": "纯双色有序点阵抖动 + 极致空间剪影",
    "genres": [
      "第一人称推理解谜",
      "复古航海悬疑",
      "密室调查",
      "悬疑解谜"
    ],
    "benchmark": "《奥伯拉丁的回归》1-Bit 点阵脉络",
    "image": "06_1bit_bayer_dithered_mystery.jpg",
    "palette": [
      [
        "黑曜版墨",
        "#15171A"
      ],
      [
        "象牙船板",
        "#E8E2D0"
      ],
      [
        "密网暗部",
        "#3E4146"
      ],
      [
        "疏网灯晕",
        "#B5AFA0"
      ]
    ],
    "insight": "把颜色砍到只剩两种，反而最容易做出让人记住的画面。整张图除了黑墨色和象牙白，不准出现任何过渡灰。船舱的纵深、木梁的暗面、晃动的提灯光束，全靠早期黑白电脑那种疏密规律的像素网点排出来。只要把结构边缘的白线留干净，在纯双色的三维空间里找路和看线索一点都不费劲。",
    "prompt_zh": "第一人称3D推理解谜游戏画面，19世纪暴风夜木制帆船火炮甲板内部，严格采用纯双色1-Bit复古电脑有序点阵抖动（Bayer Dithering）渲染：全图仅由象牙白（#E8E2D0）与黑曜墨黑（#15171A）两种纯色像素点构成，不出现平滑灰阶，靠疏密网点矩阵表现摇晃提灯的光束、橡木船梁、缆绳与舱口拿怀表的剪影人物，结构边缘勾线锐利清晰。禁止抗锯齿柔化灰阶、彩色色调与UI界面。",
    "prompt_en": "First-person 3D mystery game frame aboard the wooden gun-deck of an 1800s sailing ship during a storm, rendered strictly in authentic two-color 1-Bit Macintosh Bayer ordered dithering: composed exclusively of bone-ivory (#E8E2D0) and obsidian-ink (#15171A) pixels with zero smooth gray gradients. Stippled dot matrices form swinging lantern rays, oak ribs, cannons, rigging ropes, and a silhouetted figure holding a pocket watch by the hatchway, with razor-sharp edge outlines for 3D navigation. No anti-aliased grays, color tints, or UI.",
    "negative_zh": "禁止抗锯齿柔化灰阶、彩色色调与UI界面。",
    "negative_en": "No anti-aliased grays, color tints, or UI."
  },
  {
    "id": "07",
    "cn": "手工毛毡与拼布箱庭",
    "en": "Hand-Stitched Felt & Patchwork",
    "camera": "3/4 俯视模拟经营",
    "tagline": "羊毛毡绒感、粗亚麻与外露平针缝线",
    "genres": [
      "工坊模拟经营",
      "生活物语",
      "箱庭收纳解谜",
      "慢生活治愈"
    ],
    "benchmark": "《针影裁梦》（Dressmaker · GOTY RANK 93.2 · 夯）",
    "image": "07_hand_stitched_felt_patchwork.jpg",
    "palette": [
      [
        "粗纺亚麻",
        "#E5DBC9"
      ],
      [
        "陶土毛毡",
        "#A94E38"
      ],
      [
        "鼠尾草绿",
        "#75846B"
      ],
      [
        "雾蓝线轴",
        "#62788C"
      ]
    ],
    "insight": "温馨向的模拟经营，一不小心就会跑出廉价手游的塑料玩具感。比较稳的做法是直接指定现实里的手工材料：墙面是带明线的粗亚麻拼布，小人是羊毛毡戳出来的，桌上是木头纽扣和棉布卷。再打一束窗户斜射进来的暖光，让羊毛表面浮出一层细碎的绒毛，画面一下子就有了手作的温度。",
    "prompt_zh": "3/4俯视箱庭模拟经营室内游戏画面，手工裁缝与杂货工坊，所有家具、墙壁与角色均由针毡羊毛、粗纺亚麻布、灯芯绒、木纽扣与外露米白手工缝线制成：羊毛毡小裁缝站在橡木桌旁整理鼠尾草绿、陶土红、雾蓝与燕麦色布卷，金色窗户侧逆光映出羊毛表面的细微绒毛与织物肌理。避免光滑塑料潮玩反光、平滑CGI质感与刺眼高饱和配色。",
    "prompt_en": "3/4 top-down cozy simulation game interior of an artisan tailor workshop where every wall, prop, and character is physically handmade from needle-felted wool, raw woven linen patchwork, corduroy, wooden buttons, and visible cream running-stitch threads. A tiny felt dressmaker doll sorts bolts of sage-green, terracotta, dusty blue, and oatmeal cloth under golden window side-light revealing fuzzy wool fibers. Avoid glossy plastic toy sheen, smooth CGI surfaces, or neon colors.",
    "negative_zh": "避免光滑塑料潮玩反光、平滑CGI质感与刺眼高饱和配色。",
    "negative_en": "Avoid glossy plastic toy sheen, smooth CGI surfaces, or neon colors."
  },
  {
    "id": "08",
    "cn": "孔版撞色街头涂鸦",
    "en": "Risograph Arcade Graffiti",
    "camera": "低机位第三人称高速街机",
    "tagline": "三色套印网点 + 漫画速度黑线",
    "genres": [
      "街机跑酷",
      "滑板与电车特技",
      "节奏动作",
      "极速街机"
    ],
    "benchmark": "《电车炫客》（Denshattack! · GOTY RANK 95.9 · 夯）",
    "image": "08_risograph_arcade_graffiti.jpg",
    "palette": [
      [
        "孔版电青",
        "#1B9EC2"
      ],
      [
        "荧光洋红",
        "#F03874"
      ],
      [
        "镉黄火花",
        "#F8C938"
      ],
      [
        "粗纹印纸",
        "#F2EEE2"
      ]
    ],
    "insight": "节奏很快的街机游戏，颜色一多就容易显脏。可以借用孔版印刷（Risograph）的套色规矩：天空留出带纸纹和浅网点的米白底子，全图只准用电青、荧光粉红和亮黄三种油墨叠印，允许边缘有一点点印刷错位，再用粗黑的漫画墨线和速度线把车体框住。画面够张扬，高速运动时主体也丢不了。",
    "prompt_zh": "低机位第三人称高速街机特技游戏画面，粗黑漫画勾线结合三色孔版印刷（Risograph）街头涂鸦风格：仅用电青蓝、荧光洋红与镉黄三色半色调网点油墨叠印在米白粗纹纸上，保留轻微套版错位感，涂满几何涂鸦的电车沿高架弯曲钢轨疾驰擦出火花，天空大面积干净留白并配漫画速度黑线。不要写实金属渲染、杂乱背景与任何文字Logo。",
    "prompt_en": "Low-angle third-person high-speed arcade trick action game frame combining bold cel-shaded comic black ink outlines with three-color Risograph printmaking aesthetics: electric cyan, fluorescent rose-magenta, and cadmium yellow halftone inks overprinted with slight registration offset on warm off-white paper grain. A geometric-graffiti train car grinds sparks along a curving elevated steel coaster rail against clean negative-space sky and comic speed lines. No photorealistic PBR metal, background clutter, or text logos.",
    "negative_zh": "不要写实金属渲染、杂乱背景与任何文字Logo。",
    "negative_en": "No photorealistic PBR metal, background clutter, or text logos."
  },
  {
    "id": "09",
    "cn": "东欧水彩绘本森林",
    "en": "Watercolor Folklore Adventure",
    "camera": "2D 横版点击解谜 / 叙事冒险",
    "tagline": "棉浆水彩晕染 + 纸白呼吸负空间",
    "genres": [
      "2D 点击解谜",
      "童话绘本冒险",
      "寻物叙事",
      "睡前治愈"
    ],
    "benchmark": "《图科尼：森林看护者》（Tukoni: Forest Keepers · GOTY RANK 95.4 · 夯）",
    "image": "09_watercolor_folklore_adventure.jpg",
    "palette": [
      [
        "棉浆留白",
        "#F5F0E1"
      ],
      [
        "苔藓橄榄",
        "#768254"
      ],
      [
        "熟褐秋叶",
        "#B67743"
      ],
      [
        "橡果灯珀",
        "#E8AD4B"
      ]
    ],
    "insight": "把手绘水彩做进 2D 游戏，最怕把整张纸涂满。看这张林间空地，水彩纸本身的留白其实就是雾气，也是前景、独木桥路径和远处白桦林之间的分界线。先用很淡的铅笔起稿，再薄薄罩一层透明的熟褐、苔藓绿和茶色水彩，看着透气，玩家找可交互的小物件时眼睛也不累。",
    "prompt_zh": "2D横版点击解谜冒险游戏画面，安静的秋日森林树洞空地，传统东欧绘本手绘水彩风格：冷压棉浆水彩纸纹理，轻淡的石墨铅笔手绘线稿，透明清澈的湿画法水彩晕染（熟褐秋叶、苔藓绿、白桦米白与暖茶琥珀色），披落叶斗篷的小精灵提着橡果灯走过青苔中空树干，树根洞里睡着一只獾，前中后景依靠自然纸白留白柔和分开。避免高饱和荧光色、3D立体光影与日系二次元大眼。",
    "prompt_en": "2D point-and-click puzzle adventure game screen in an autumn woodland hollow, hand-painted on cold-press cotton watercolor paper with delicate graphite pencil linework and transparent wet-on-wet washes of burnt sienna, moss olive, birch cream, and tea amber. A tiny leaf-cloaked forest spirit carrying an acorn lantern crosses a mossy hollow oak log past a sleeping badger in a root burrow, using unpainted paper-white mist to separate foreground and path. Avoid neon colors, 3D shading, or anime eyes.",
    "negative_zh": "避免高饱和荧光色、3D立体光影与日系二次元大眼。",
    "negative_en": "Avoid neon colors, 3D shading, or anime eyes."
  },
  {
    "id": "10",
    "cn": "粗野主义超自然几何",
    "en": "Brutalist Monochrome Sci-Fi",
    "camera": "第三人称越肩超自然动作",
    "tagline": "巨型清水混凝土体块 + 单一警报红顶光",
    "genres": [
      "第三人称超自然动作",
      "新怪谈惊悚",
      "空间解谜",
      "科幻动作"
    ],
    "benchmark": "《控制: 共振》（CONTROL Resonant · GOTY RANK 90.5 · 顶级）",
    "image": "10_brutalist_monochrome_scifi.jpg",
    "palette": [
      [
        "清水混凝土",
        "#3B4247"
      ],
      [
        "黑曜方尖碑",
        "#0E1114"
      ],
      [
        "警报体积红",
        "#E63E3A"
      ],
      [
        "冷钢回廊",
        "#68737A"
      ]
    ],
    "insight": "做科幻或超自然题材，不一定要堆满霓虹灯牌和电线管子。大面积裸露的清水混凝土巨构，严格的几何对称，先把人衬托得很渺小。全图只保留深黑和冷灰，再从头顶天窗劈下一道高纯度的警报红，刚好打在悬空的黑色巨石上。东西越少，空间里的异样感反而越重。",
    "prompt_zh": "第三人称越肩超自然动作惊悚游戏画面，巨型粗野主义清水混凝土中庭大厅，保留木模板印痕的冷灰几何悬挑建筑与对称透视，全场克制在深炭黑与冷灰单色秩序内，唯有一束警报绯红体积光从顶棚斜射而下，照亮中央悬浮的黑色黑曜石几何体，前景下方回廊站着穿深色风衣的渺小主角以拉开尺度反差。避免赛博朋克霓虹灯牌与杂乱机械管线堆砌。",
    "prompt_en": "Third-person over-the-shoulder supernatural action-thriller game vista inside a colossal brutalist board-formed concrete atrium. Monumental geometric cantilevers and stark architectural symmetry restricted to charcoal-and-slate monochrome values, pierced by a single volumetric crimson ceiling light illuminating a suspended black obsidian monolith, with a lone dark-coated protagonist on a lower walkway for scale contrast. Avoid cyberpunk neon signs, sci-fi greeble clutter, or UI.",
    "negative_zh": "避免赛博朋克霓虹灯牌与杂乱机械管线堆砌。",
    "negative_en": "Avoid cyberpunk neon signs, sci-fi greeble clutter, or UI."
  },
  {
    "id": "11",
    "cn": "暗黑童话微光剪影",
    "en": "Chiaroscuro Paper-Cut Metroidvania",
    "camera": "2D 横版类银河恶魔城",
    "tagline": "四层剪纸视差黑影 + 孢子与提灯轮廓光",
    "genres": [
      "2D 类银河恶魔城",
      "横版动作平台",
      "暗黑童话",
      "地下城探索"
    ],
    "benchmark": "《黯井微光》（Well Dweller · GOTY RANK 95.2 · 夯）",
    "image": "11_chiaroscuro_papercut_metroidvania.jpg",
    "palette": [
      [
        "荆棘剪影黑",
        "#0B0F14"
      ],
      [
        "幽窟石青",
        "#203742"
      ],
      [
        "孢子微光青",
        "#5AB4B0"
      ],
      [
        "提灯暖金",
        "#E5A94C"
      ]
    ],
    "insight": "地下城横版动作有个老难题：太亮了没气氛，太暗了玩家看不清脚下的台子。可以像皮影戏一样把画面切成四层深浅不同的剪纸：最前面一圈纯黑荆棘压住画框，中间要踩的石台用角色手里的暖黄提灯照出硬边，后方暗处飘一点冷青色的荧光孢子，刚好把远处巨兽的轮廓勾出来。层次分明，跳台子也不会踩空。",
    "prompt_zh": "2D横版类银河恶魔城游戏画面，幽深地下树根与石拱废墟洞窟，四层皮影剪纸视差结构：最前层为纯黑荆棘藤蔓剪影边框，中景可站立石台边缘锐利清晰，披斗篷的微小旅人提着暖琥珀色提灯照亮脚下石台，断桥对面立着长苍白鹿角的暗影巨兽剪影，暗处漂浮微弱青绿发光孢子勾出轮廓。避免发灰发脏的全局平光、3D塑料模型感与UI血条。",
    "prompt_en": "2D side-scrolling Metroidvania platformer screen deep inside an underground root-and-arch ruin cavern, structured in four shadow-theater paper-cut parallax layers: pitch-black thorny foreground frame, razor-clear playable mid-plane stone ledges illuminated by a tiny cloaked traveler's warm amber lantern, confronting a towering antlered shadow beast rim-lit by faint bioluminescent teal spores. Avoid muddy flat gray ambient lighting, 3D plastic models, or HUD bars.",
    "negative_zh": "避免发灰发脏的全局平光、3D塑料模型感与UI血条。",
    "negative_en": "Avoid muddy flat gray ambient lighting, 3D plastic models, or HUD bars."
  },
  {
    "id": "12",
    "cn": "中世纪羊皮纸木刻",
    "en": "Medieval Illuminated Woodcut",
    "camera": "斜俯视历史大战略 / 卡牌构筑",
    "tagline": "木刻排线 + 青金石与辰砂矿物彩",
    "genres": [
      "历史策略沙盘",
      "卡牌构筑",
      "中世纪叙事 RPG",
      "大战略"
    ],
    "benchmark": "《奥秘消退》（Esoteric Ebb · GOTY RANK 93.9 · 夯）",
    "image": "12_medieval_illuminated_woodcut.jpg",
    "palette": [
      [
        "旧羊皮纸",
        "#DFD1B4"
      ],
      [
        "青金石蓝",
        "#355C8A"
      ],
      [
        "辰砂红旗",
        "#B84E39"
      ],
      [
        "铜绿林丘",
        "#6A8055"
      ]
    ],
    "insight": "策略沙盘和卡牌游戏也是页游风的重灾区，稍微不注意就满屏发光金框。不如直接退回十五世纪的欧洲木刻版画和手抄本：底子是带纤维的旧羊皮纸，山坡和水波全用木版刀刻的黑色交叉排线来画，上色只挑古典矿物颜料里的青金石蓝、辰砂红和铜绿。不用任何立体渲染，整张地图就像刚从旧书卷里摊开一样耐看。",
    "prompt_zh": "斜俯视历史策略与卡牌游戏地图画面，15世纪欧洲木刻版画结合中世纪手抄本插画风格：带自然纤维纹理的旧羊皮纸底，手工木刻黑色交叉排线勾画山脉等高线与河水波纹，采用古典矿物颜料平涂（青金石蓝河流、辰砂红旗帜屋顶、铜绿树林与少量古旧金箔点缀），呈现山顶城堡、石桥村落、围城营帐与古典卷草窄边框。禁止3D地形渲染、页游金属浮雕发光金边与任何字母文字。",
    "prompt_en": "Oblique top-down historical grand-strategy and deckbuilder map rendered as a 15th-century European woodcut engraving and illuminated vellum manuscript. Fibrous aged parchment ground, crisp hand-carved black woodblock cross-hatching for terrain ridges and waves, flat historic mineral pigments (lapis lazuli blue river, cinnabar red banners and roofs, verdigris groves, subtle antique gold-leaf accents) showing a walled hilltop citadel, stone bridge hamlet, siege tents, and scroll border. No 3D terrain mesh, glowing webgame metallic bevels, or readable text.",
    "negative_zh": "禁止3D地形渲染、页游金属浮雕发光金边与任何字母文字。",
    "negative_en": "No 3D terrain mesh, glowing webgame metallic bevels, or readable text."
  }
]

GAMES_2026: list[dict[str, Any]] = [
  {
    "rank": "01",
    "cn": "神探杰克鼠",
    "en": "MOUSE: P.I. For Hire",
    "score": "91.1 (S 顶级)",
    "style_label": "黑白爵士橡皮管",
    "mapped_style": "03",
    "pillars": [
      "纸片三维透视",
      "橡皮管夸张受击",
      "老胶片颗粒噪点"
    ],
    "tags": "复古 FPS / 黑色侦探 / 手绘帧动画",
    "analysis": "将 1930 年代手绘赛璐璐纸片人直接塞进三维黑色侦探空间。去尽彩色杂讯后，夸张的橡皮管受击形变与枪口白光让高速第一人称射击保持极强准星可读性。",
    "palette": [
      [
        "油墨黑",
        "#171614"
      ],
      [
        "旧报米",
        "#F2EDE2"
      ],
      [
        "银盐灰",
        "#8C877E"
      ],
      [
        "警笛暗红",
        "#9E2A2B"
      ]
    ],
    "honors": "Steam 94% (17,896 评) · OpenCritic 81 · TGA 2026 最佳美术指导提名",
    "note": "高频黑白闪烁与胶片抖动较强，对 3D 眩晕敏感者建议先看实机片段。"
  },
  {
    "rank": "02",
    "cn": "影之刃零",
    "en": "Phantom Blade Zero",
    "score": "93.9 (S+ 夯)",
    "style_label": "冷雨功夫朋克",
    "mapped_style": "01",
    "pillars": [
      "低饱和雨夜留暗",
      "朱红杀气提示轨",
      "港式武指残影镜"
    ],
    "tags": "高速动作 / 中式武侠 / 拼刀演出",
    "analysis": "用极低饱和的潮湿青灰压暗整个江南雨夜背景，只把高纯度朱红与冷白留给杀气招式与刀锋残影。在极快节奏的连续拆招中，玩家凭一抹红白光轨就能预判攻防时机。",
    "palette": [
      [
        "青石夜雨",
        "#1B242C"
      ],
      [
        "杀气朱红",
        "#C93B3B"
      ],
      [
        "寒铁刃白",
        "#C7CDD1"
      ],
      [
        "残庙暗金",
        "#7D6647"
      ]
    ],
    "honors": "Steam 94% (163,885 评) · OpenCritic 88 · TGA 2026 最佳动作游戏获奖",
    "note": "重演出与快节奏拼刀，偏爱慢节奏开放世界闲逛的玩家慎入。"
  },
  {
    "rank": "03",
    "cn": "针影裁梦",
    "en": "Dressmaker",
    "score": "93.2 (S+ 夯)",
    "style_label": "手作拼布与针脚肌理",
    "mapped_style": "07",
    "pillars": [
      "真实织物经纬光",
      "纸样裁剪拼贴",
      "裙摆物理垂坠感"
    ],
    "tags": "手作模拟 / 自由打版 / 高口碑慢生活",
    "analysis": "把亚麻经纬、丝绒反光与手工虚线缝合痕迹放大到肉眼可触的尺度。不靠复杂 UI 数值框，布料的垂坠褶皱与针脚疏密本身就是玩家裁剪成败的直观反馈。",
    "palette": [
      [
        "茜草绒红",
        "#C85A53"
      ],
      [
        "原胚亚麻",
        "#E8D9C5"
      ],
      [
        "靛染灰青",
        "#5B7B7A"
      ],
      [
        "黄铜顶针",
        "#C89B54"
      ]
    ],
    "honors": "Steam 99% (34,095 评) · OpenCritic 82 · TGA 2026 最佳首发独立游戏提名",
    "note": "核心乐趣来自亲手排版缝纫，追求强剧情推进或目标驱动者可能觉得慢热。"
  },
  {
    "rank": "04",
    "cn": "图科尼：森林看护者",
    "en": "Tukoni: Forest Keepers",
    "score": "95.4 (S+ 夯)",
    "style_label": "东欧手绘水彩绘本",
    "mapped_style": "09",
    "pillars": [
      "湿水彩自然晕边",
      "纸本纤维留白层",
      "无字绘本式交互"
    ],
    "tags": "绘本解谜 / 无字叙事 / 睡前治愈",
    "analysis": "完整保留乌克兰插画师手绘水彩的湿画法晕染边缘与冷压纸纤维底纹。无文字的界面将解谜线索藏进蘑菇叶脉与小动物神态里，每一帧都能直接装框成册。",
    "palette": [
      [
        "苔藓嫩绿",
        "#5E8C4A"
      ],
      [
        "橡果暖褐",
        "#C98A3E"
      ],
      [
        "水彩粗纹纸",
        "#E8DFC8"
      ],
      [
        "松针墨绿",
        "#4A5844"
      ]
    ],
    "honors": "Steam 99% (1,233 评) · Metacritic 87",
    "note": "体量精悍的治愈短篇，不追求高难度烧脑谜题或长线重玩。"
  },
  {
    "rank": "05",
    "cn": "黯井微光",
    "en": "Well Dweller",
    "score": "95.2 (S+ 夯)",
    "style_label": "暗黑童话微光剪影",
    "mapped_style": "11",
    "pillars": [
      "纯黑负空间构图",
      "火柴暖圈照明半径",
      "哥特绘本怪诞线稿"
    ],
    "tags": "类银河恶魔城 / 怪诞童话 / 明暗对照",
    "analysis": "大面积纯黑直接吞没洞穴杂乱背景，仅凭主角手中一根火柴的暖金光晕照亮平台边缘与怪诞手绘角色。极简明暗对撞在类银河城地图里天然锁定了视觉重心。",
    "palette": [
      [
        "井底浓墨",
        "#0B0D11"
      ],
      [
        "火柴暖焰",
        "#E8A938"
      ],
      [
        "潮湿石青",
        "#4E6A75"
      ],
      [
        "童话暗红",
        "#A63D40"
      ]
    ],
    "honors": "Steam 98% (5,933 评) · OpenCritic 87",
    "note": "大段探索都在昏暗洞穴里，怕暗黑怪诞画风者建议先看实机。"
  },
  {
    "rank": "06",
    "cn": "电车炫客",
    "en": "Denshattack!",
    "score": "95.9 (S+ 夯)",
    "style_label": "高饱和街头涂鸦特技",
    "mapped_style": "08",
    "pillars": [
      "Y2K 撞色涂鸦车体",
      "磨轨电弧动态导引",
      "广角夸张速度畸变"
    ],
    "tags": "街机特技 / 街头涂鸦风 / 霓虹动线",
    "analysis": "把沉重的日式通勤电车扔进千禧年街头涂鸦高饱和色盘。铁轨摩擦的青蓝电弧与明黄指示牌在反乌托邦灰色都市里拉出醒目导引线，时速两百公里翻转也不丢方向。",
    "palette": [
      [
        "霓虹品红",
        "#FF3E7F"
      ],
      [
        "电弧青蓝",
        "#00D2FF"
      ],
      [
        "警戒明黄",
        "#FFD23F"
      ],
      [
        "沥青夜蓝",
        "#181A2E"
      ]
    ],
    "honors": "Steam 98% (4,109 评) · OpenCritic 87 · TGA 2026 最佳独立游戏提名",
    "note": "纯正高节奏街机闯关刷分体验，不追求拟真铁道驾驶模拟。"
  },
  {
    "rank": "07",
    "cn": "失物招领有限公司",
    "en": "Lost and Found Co.",
    "score": "93.3 (S+ 夯)",
    "style_label": "高密度暖色微缩插画",
    "mapped_style": "02",
    "pillars": [
      "百人同屏分区色块",
      "暖棕钢笔等宽勾线",
      "全交互彩蛋小剧场"
    ],
    "tags": "微缩寻物 / 细节控狂喜 / 群像插画",
    "analysis": "同屏塞满数百个鲜活动画小人与奇幻物件，却靠统一粗细的暖棕钢笔勾线与分区主色块维持秩序。放大每一处角落都有独立冷笑话小剧场，堪比会动的《威利在哪里》。",
    "palette": [
      [
        "柑橘暖橙",
        "#E06D3B"
      ],
      [
        "小黄鸭金",
        "#F4C95D"
      ],
      [
        "邮戳青绿",
        "#3F888F"
      ],
      [
        "钢笔棕黑",
        "#2C241D"
      ]
    ],
    "honors": "Steam 97% (3,799 评) · OpenCritic 90",
    "note": "同屏信息密度极高，小屏掌机上寻找细节较费眼，建议适当放大。"
  },
  {
    "rank": "08",
    "cn": "控制: 共振",
    "en": "CONTROL Resonant",
    "score": "90.5 (S 顶级)",
    "style_label": "粗野主义超自然几何",
    "mapped_style": "10",
    "pillars": [
      "折叠混凝土几何场",
      "猩红异变体积背光",
      "极简对称压迫构图"
    ],
    "tags": "新怪谈美学 / 建筑几何光影 / 空间错位",
    "analysis": "将冷酷对称的粗野主义清水混凝土建筑撕裂重组，悬浮进扭曲的曼哈顿街区。大块几何硬阴影与高警示度猩红体积光碰撞，不用一行文字就能传递新怪谈式的空间压迫感。",
    "palette": [
      [
        "希斯猩红",
        "#D92B2B"
      ],
      [
        "清水混凝土",
        "#6E7075"
      ],
      [
        "黑曜石暗影",
        "#121215"
      ],
      [
        "联邦档案金",
        "#D8C690"
      ]
    ],
    "honors": "Steam 92% (19,795 评) · OpenCritic 83 · TGA 2026 年度游戏提名",
    "note": "叙事留白较多且氛围冷峻压抑，偏好明亮直白剧情引导者需先了解前作基调。"
  },
  {
    "rank": "09",
    "cn": "孤山独影",
    "en": "Cairn",
    "score": "93.2 (S+ 夯)",
    "style_label": "法式清线派高山光影",
    "mapped_style": "04",
    "pillars": [
      "清线派岩缝折面",
      "无 UI 自然抓点辨识",
      "高海拔冷暖昼夜光"
    ],
    "tags": "硬核攀岩模拟 / 法漫清线风 / 无 UI 沉浸",
    "analysis": "借鉴法比清线派（Ligne Claire）漫画笔法，将杂乱破碎的岩壁概括成干净利落的折面线条与色块。不设浮夸发光提示条，玩家真的像攀岩者一样靠观察岩缝阴影找落脚点。",
    "palette": [
      [
        "冰川晴蓝",
        "#2F6F8F"
      ],
      [
        "花岗岩灰",
        "#9AA5A8"
      ],
      [
        "冲锋衣暖橙",
        "#D97941"
      ],
      [
        "雪线冷白",
        "#F4F7F7"
      ]
    ],
    "honors": "Steam 94% (22,959 评) · OpenCritic 86 · TGA 2026 最具影响力游戏提名",
    "note": "操作门槛与坠落惩罚真实，每次移动四肢都需耐心规划。"
  },
  {
    "rank": "10",
    "cn": "奥秘消退",
    "en": "Esoteric Ebb",
    "score": "93.9 (S+ 夯)",
    "style_label": "桌面奇幻粗墨线水彩",
    "mapped_style": "12",
    "pillars": [
      "蘸水笔手绘等距城",
      "跑团书页式立绘框",
      "荒诞水彩奇幻撞色"
    ],
    "tags": "跑团式 CRPG / 手绘欧美漫 / 脑内剧场",
    "analysis": "用豪放不羁的蘸水笔粗墨线框住等距视角街区，再泼上略带荒诞感的水彩淡彩。像直接翻开一本写满批注的复古桌上跑团模组书，把海量文字对话衬托得鲜活不枯燥。",
    "palette": [
      [
        "秘术暗紫",
        "#6E3F8C"
      ],
      [
        "羊皮烛黄",
        "#C97A36"
      ],
      [
        "哥布林苔绿",
        "#3B6E5C"
      ],
      [
        "蘸水笔浓墨",
        "#231E24"
      ]
    ],
    "honors": "Steam 95% (11,279 评) · OpenCritic 88 · TGA 2026 最佳首发独立游戏提名",
    "note": "文本阅读量极大且包含大量奇幻政治俚语，只想爽快刷怪打装备者慎入。"
  }
]

WEBGAME_TRAPS = [
    (
        "W01_saturation",
        ["超高饱和", "高饱和", "五彩斑斓", "鲜艳夺目", "满屏色彩", "hyper saturated", "neon rainbow", "vivid everywhere"],
        "全图高饱和撞色，缺乏 80% 低饱和退让区，动态玩法极易发糊",
        "将八成背景压入低饱和冷灰/纸白/暗调，全图仅留 1 个高对比动作或路径提示色。",
    ),
    (
        "W02_plastic_cgi",
        ["光滑皮肤", "皮肤光滑", "磨皮", "网红脸", "3d渲染", "塑料质感", "glossy skin", "airbrushed", "smooth cgi", "plastic"],
        "塑料感 CGI 与磨皮脸谱，典型廉价换皮手游质感",
        "指定物理媒介肌理（粗粝水墨/雕刻木纹/刮刀油画布/针毡羊毛/冷压水彩纸/木刻排线），并追加「避免塑料CGI与磨皮网红脸」。",
    ),
    (
        "W03_gilded_mmo",
        ["鎏金", "金光闪闪", "发光翅膀", "金边", "金属浮雕", "神装", "炫酷特效", "gilded armor", "glowing wings", "golden border"],
        "满屏鎏金铠甲、发光翅膀与金属金框，页游重灾区特征",
        "移除鎏金/发光翅膀描述，追加「避免页游鎏金铠甲、发光翅膀与金属浮雕金边」。",
    ),
    (
        "W04_flat_lighting",
        ["均匀打光", "全局平光", "到处明亮", "柔焦发光", "flat lighting", "bloom glow"],
        "全局平光或泛光滤镜导致立体层次与可通行路径模糊",
        "改为单一明确主光源或四层剪纸视差照明，用檐灯/提灯/红光划出玩法动线。",
    ),
    (
        "W05_ui_leak",
        ["血条", "ui界面", "技能栏", "小地图", "文字logo", "hud", "health bar", "ui overlay"],
        "提示词包含或未禁止 UI/血条，模型会生成残缺乱码 HUD",
        "删掉 UI 描述，末尾强制追加「无 UI 文字与血条 / no UI, HUD bars, or readable text」。",
    ),
]


def _emit(data: Any, as_json: bool, fmt) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(fmt(data))


def cmd_list(args: argparse.Namespace) -> None:
    rows = [
        {
            "id": s["id"],
            "cn": s["cn"],
            "en": s["en"],
            "camera": s["camera"],
            "genres": s["genres"],
            "benchmark": s["benchmark"],
            "palette_hex": [h for _, h in s["palette"]],
        }
        for s in STYLES
    ]
    payload = {"count": len(rows), "styles": rows}

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 12 种「去页游味」顶级游戏画风目录（共 {d['count']} 种）===\n"]
        for r in d["styles"]:
            lines.append(f"[{r['id']}] {r['cn']} ({r['en']})")
            lines.append(f"     机位：{r['camera']} | 品类：{' / '.join(r['genres'])}")
            lines.append(f"     色板：{' '.join(r['palette_hex'])} | 对标：{r['benchmark']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_show(args: argparse.Namespace) -> None:
    rec = next((s for s in STYLES if s["id"] == args.id), None)
    if not rec:
        raise SystemExit(f"Unknown style id: {args.id}")
    payload = dict(rec)
    payload["lang"] = args.lang

    def fmt(s: dict[str, Any]) -> str:
        sw = " · ".join(f"{n} {h}" for n, h in s["palette"])
        lines = [
            f"=== {s['id']}｜{s['cn']} ({s['en']}) ===",
            f"机位：{s['camera']} · {s['tagline']}",
            f"品类：{' / '.join(s['genres'])}",
            f"色板：{sw}",
            f"对标：{s['benchmark']}",
            f"样张：assets/images/{s['image']}",
            f"\n【视觉可读性解析】\n{s['insight']}",
        ]
        if args.lang in ("zh", "both"):
            lines.append(f"\n【中文完整提示词】\n{s['prompt_zh']}")
        if args.lang in ("en", "both"):
            lines.append(f"\n【英文底层 Prompt (Midjourney / Flux)】\n{s['prompt_en']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_match(args: argparse.Namespace) -> None:
    q = args.genre.strip().lower()
    tokens = [t for t in re.split(r"[\s,，/、]+", q) if t]
    scored = []
    for s in STYLES:
        hay = " ".join(
            [s["cn"], s["en"], s["camera"], s["tagline"], s["benchmark"], s["insight"]] + s["genres"]
        ).lower()
        score = sum(3 if tok in " ".join(s["genres"]).lower() else (2 if tok in hay else 0) for tok in tokens)
        # Extra synonym boosts
        syn = {
            "01": ["动作", "刀", "剑", "江湖", "国风", "soul", "wuxia", "action", "parry"],
            "02": ["策略", "srpg", "jrpg", "slg", "建造", "沙盘", "tactical", "isometric", "diorama"],
            "03": ["射击", "fps", "stg", "平台", "卡通", "cuphead", "shooter", "noir"],
            "04": ["开放", "探索", "冒险", "野外", "爬山", "climb", "open world", "cel"],
            "05": ["rpg", "crpg", "叙事", "悬疑", "刑侦", "disco", "detective"],
            "06": ["推理", "解谜", "密室", "航海", "黑白", "mystery", "puzzle", "1-bit"],
            "07": ["经营", "模拟", "种田", "治愈", "收纳", "cozy", "sim", "craft"],
            "08": ["跑酷", "音游", "节奏", "滑板", "赛车", "街机", "arcade", "graffiti"],
            "09": ["绘本", "童话", "寻物", "点击", "森林", "watercolor", "point-and-click"],
            "10": ["科幻", "怪谈", "惊悚", "恐怖", "建筑", "sci-fi", "brutalist", "control"],
            "11": ["银河", "恶魔城", "地下城", "地牢", "metroidvania", "platformer", "hollow"],
            "12": ["卡牌", "肉鸽", "roguelike", "战略", "历史", "中世纪", "card", "deckbuilder", "strategy"],
        }
        for tok in tokens:
            if any(tok in kw or kw in tok for kw in syn.get(s["id"], [])):
                score += 4
        if score > 0:
            scored.append((score, s))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    top = [s for _, s in scored[:4]] or STYLES[:3]
    matched_games = [g for g in GAMES_2026 if g["mapped_style"] in {s["id"] for s in top}]
    payload = {
        "query": args.genre,
        "recommended_styles": [{"id": s["id"], "cn": s["cn"], "en": s["en"], "camera": s["camera"], "benchmark": s["benchmark"]} for s in top],
        "benchmark_games_2026": [{"cn": g["cn"], "en": g["en"], "score": g["score"], "pillars": g["pillars"]} for g in matched_games],
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 品类画风推荐：{d['query']} ===\n"]
        for r in d["recommended_styles"]:
            lines.append(f"- [{r['id']}] {r['cn']} ({r['en']}) | {r['camera']}")
            lines.append(f"       对标：{r['benchmark']}")
        if d["benchmark_games_2026"]:
            lines.append("\n【2026 90+分实机对标作】")
            for g in d["benchmark_games_2026"]:
                lines.append(f"- {g['cn']} ({g['en']}) · {g['score']} | 视觉语法：{' / '.join(g['pillars'])}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_adapt(args: argparse.Namespace) -> None:
    s = next((x for x in STYLES if x["id"] == args.id), None)
    if not s:
        raise SystemExit(f"Unknown style id: {args.id}")
    sw_zh = "、".join(f"{n}（{h}）" for n, h in s["palette"])
    sw_en = ", ".join(f"{h}" for _, h in s["palette"])
    if args.lang == "zh":
        prompt = (
            f"{s['camera']}游戏实机画面，采用「{s['cn']}（{s['en']}）」视觉流派与{s['tagline']}。"
            f"场景设定：{args.scene.strip().rstrip('。')}；核心主体与动作：{args.subject.strip().rstrip('。')}。"
            f"严格限定色板：{sw_zh}，大面积环境压低饱和度以退让焦点，确保可通行路径与动作可读性。"
            f"{s['negative_zh']}"
        )
    else:
        base = (
            f"Gameplay frame in {s['en']} art direction ({s['camera']}), preserving {s['tagline']}. "
            f"Scene: {args.scene.strip().rstrip('.')}. Subject & action: {args.subject.strip().rstrip('.')}. "
            f"Strict restrained palette anchored on {sw_en}, subduing background value so silhouette, navigation, and combat readability pop cleanly. "
            f"{s['negative_en']}"
        )
        if args.target == "midjourney":
            prompt = f"{base} --ar 16:9 --stylize 250 --no UI, HUD, text, watermark, gilded MMO armor"
        else:
            prompt = base
    payload = {"style_id": s["id"], "style_cn": s["cn"], "lang": args.lang, "target": args.target, "prompt": prompt}

    def fmt(d: dict[str, Any]) -> str:
        return f"=== 改编后的去页游味实机 Prompt（基于流派 {d['style_id']} · {d['style_cn']}）===\n\n{d['prompt']}"

    _emit(payload, args.json, fmt)


def cmd_palettes(args: argparse.Namespace) -> None:
    items = []
    if args.source in ("styles", "all"):
        for s in STYLES:
            items.append({"group": f"流派 {s['id']} · {s['cn']}", "slug": f"style-{s['id']}", "swatches": s["palette"]})
    if args.source in ("games", "all"):
        for g in GAMES_2026:
            items.append({"group": f"2026实机 {g['rank']} · {g['cn']}", "slug": f"game-{g['rank']}", "swatches": g["palette"]})
    total_colors = sum(len(x["swatches"]) for x in items)
    payload = {"source": args.source, "groups": len(items), "total_swatches": total_colors, "palettes": items}

    def fmt(d: dict[str, Any]) -> str:
        if args.css:
            lines = [":root {"]
            for g in d["palettes"]:
                lines.append(f"  /* {g['group']} */")
                for i, (n, h) in enumerate(g["swatches"], start=1):
                    lines.append(f"  --{g['slug']}-c{i}: {h}; /* {n} */")
            lines.append("}")
            return "\n".join(lines)
        lines = [f"=== 游戏美学色板库（{d['groups']} 组 · 共 {d['total_swatches']} 个命名 HEX 色值）===\n"]
        for g in d["palettes"]:
            sw = " | ".join(f"{n} {h}" for n, h in g["swatches"])
            lines.append(f"- {g['group']}: {sw}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_audit(args: argparse.Namespace) -> None:
    low = args.prompt.lower()
    findings = []
    for code, kws, problem, fix in WEBGAME_TRAPS:
        hits = [kw for kw in kws if kw in low]
        if hits:
            findings.append({"code": code, "matched": hits, "problem": problem, "fix": fix})

    # Check missing camera lock
    cam_kws = ["横版", "等轴测", "俯视", "越肩", "第一人称", "第三人称", "2.5d", "2d", "isometric", "side-view", "side-scrolling", "first-person", "third-person", "top-down", "low-angle"]
    if not any(k in low for k in cam_kws):
        findings.append({
            "code": "W06_no_camera_lock",
            "matched": [],
            "problem": "未锁定具体游戏机位（如 2.5D 横版 / 45° 等轴测 / 第三人称越肩），AI 容易生成无法落地的静态概念壁纸",
            "fix": "在 Prompt 开头第一句明确写入真实游戏视角机位。",
        })

    # Check missing negative guardrails
    if not any(k in low for k in ("避免", "禁止", "不要", "avoid", "no ", "--no")):
        findings.append({
            "code": "W07_no_negative_guardrail",
            "matched": [],
            "problem": "缺少显式去页游味负向约束，模型极易默认滑向大众均值审美",
            "fix": "在末尾追加针对性负向防线（避免光滑塑料 CGI、鎏金铠甲、均匀平光、UI 文字与血条）。",
        })

    payload = {
        "issue_count": len(findings),
        "verdict": "PASS" if not findings else "NEEDS_ANTI_WEBGAME_FIX",
        "findings": findings,
    }

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== AI 游戏 Prompt「去页游味」审计报告（状态：{d['verdict']} · 检出 {d['issue_count']} 项）===\n"]
        if not d["findings"]:
            lines.append("未检出常见页游味病灶，已具备机位锁定与负向防线。")
        for i, f in enumerate(d["findings"], start=1):
            m = f"（命中：{', '.join(f['matched'])}）" if f["matched"] else ""
            lines.append(f"{i}. [{f['code']}]{m} {f['problem']}")
            lines.append(f"   → 修复建议：{f['fix']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="game_art_director.py",
        description="去页游味游戏美术圣经 CLI：12 种顶级画风、88 组 HEX 色板、中英双语提示词与页游味审计（纯 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p1 = sub.add_parser("list", help="列出全部 12 种去页游味顶级游戏画风")
    p1.add_argument("--json", action="store_true")
    p1.set_defaults(func=cmd_list)

    p2 = sub.add_parser("show", help="查看指定流派的 4 色 HEX、可读性解析与中英双语 Prompt")
    p2.add_argument("--id", required=True, choices=[f"{i:02d}" for i in range(1, 13)])
    p2.add_argument("--lang", choices=["zh", "en", "both"], default="both")
    p2.add_argument("--json", action="store_true")
    p2.set_defaults(func=cmd_show)

    p3 = sub.add_parser("match", help="按游戏品类或关键词推荐最匹配画风与 2026 高分实机对标作")
    p3.add_argument("--genre", required=True, help="如：武侠、战棋、攀岩、银河恶魔城、卡牌、模拟经营")
    p3.add_argument("--json", action="store_true")
    p3.set_defaults(func=cmd_match)

    p4 = sub.add_parser("adapt", help="锁定目标流派的机位/色板/防线，替换为你的游戏主体与场景")
    p4.add_argument("--id", required=True, choices=[f"{i:02d}" for i in range(1, 13)])
    p4.add_argument("--subject", required=True, help="你的主角、敌人或核心玩法动作")
    p4.add_argument("--scene", required=True, help="你的关卡或世界观场景")
    p4.add_argument("--lang", choices=["zh", "en"], default="zh")
    p4.add_argument("--target", choices=["midjourney", "flux", "generic"], default="generic")
    p4.add_argument("--json", action="store_true")
    p4.set_defaults(func=cmd_adapt)

    p5 = sub.add_parser("palettes", help="导出 48 流派色板与 40 真游戏色板（支持 CSS 变量与 JSON）")
    p5.add_argument("--source", choices=["styles", "games", "all"], default="all")
    p5.add_argument("--css", action="store_true", help="输出可直接粘贴进前端/引擎的 CSS :root 变量")
    p5.add_argument("--json", action="store_true")
    p5.set_defaults(func=cmd_palettes)

    p6 = sub.add_parser("audit", help="审计已有游戏画面 Prompt 是否包含 6 类 AI 页游味病灶")
    p6.add_argument("--prompt", required=True, help="待审计的中文或英文游戏提示词")
    p6.add_argument("--json", action="store_true")
    p6.set_defaults(func=cmd_audit)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
