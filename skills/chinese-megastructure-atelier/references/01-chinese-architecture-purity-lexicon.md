# 中式古建形制正名库、三道纯度闸与巨构营造法度

本手册以北宋李诫《营造法式》（1103）、清工部《工程做法则例》（1734）、梁思成《清式营造则例》与《图像中国建筑史》、郭熙《林泉高致》、计成《园冶》及清代样式雷图学为学术底座，帮助 AI 在静态大模型生图中彻底锁定纯正东方骨相。

---

## 一、中式纯度三道闸（防欧式/日式/霓虹串味）

### 第一道闸：正面形制颗粒度写死

禁止使用泛称「中式建筑 / 古代宫殿 / Chinese palace」。每组提示词必须在**屋顶、斗栱大木、台基石作、装修彩画**四个维度各至少落一个具体正名术语——形制词写实写满后，模型自然没有自由漂移成西方城堡的空间。

### 第二道闸：负向总闸（默认内控自查，SD 或用户要求时才输出）

以下元素严禁进入构思与正向提示词：
- 现代玻璃幕墙、西式尖塔/哥特尖顶/城堡、满屏霓虹灯牌与雨夜广告峡谷
- 赛博义体近景特写、无任何尺度参照的空景堆砌
- 涉及檐部特写时额外禁用：西式金属落水管、现代玻璃雨棚

### 第三道闸：中日古建精确判别

| 维度 | 纯正中式（采用） | 日式串味（严禁） |
| --- | --- | --- |
| **屋顶形制** | 庑殿顶、歇山顶、攒尖顶，翼角起翘舒展，举折/举架凹曲屋面 | 唐破风（karahafu）、千鸟破风、直线坡面切妻 |
| **色彩与质感** | 朱红柱网、金碧/青绿彩画、金琉璃瓦或青瓦剪边、汉白玉须弥座 | 素木原色 + 灰黑素瓦 + 枯山水白砂纹 + 极简侘寂 |
| **空间气质** | 宏伟壮丽、礼制轴线或层叠递进、飞动之势 | 幽寂枯淡的日式庭院氛围 |
| **英文黑名单** | 须使用 `Ming-style pagoda` / `dense-eave tower`、`paifang`、`lingxing gate` | 严禁 `wabi-sabi`、`zen garden`、`torii`、`ryokan`、裸用 `pagoda` |

---

## 二、中西 / 现代构图基因转译表（参考图入口必查）

向模型输入西式教堂、哥特古堡或科幻摩天楼参考图时，**只提取机位、画幅比例、视觉动线与体量分布**，主体一律按此表翻成中式对应构件：

| 原图非中式元素 | 纯正中式对应构件 | 建议英文专名 |
| --- | --- | --- |
| 哥特尖塔 / 教堂钟楼 | 密檐塔 / 阙楼 / 重檐楼阁 | dense-eave tower / que gate-tower / double-eaved pavilion |
| 飞扶壁（Flying Buttress） | 斗栱层层出跳 / 平坐挑台 | tier upon tier of cantilevered dougong brackets / pingzuo gallery |
| 玫瑰窗 / 彩绘玻璃 | 斗八藻井 / 隔扇棂花 | octagonal zaojing caisson ceiling / latticed geshan panels |
| 玻璃幕墙 / 现代高层 | 逐层收分的重檐楼身 + 隔扇窗 | receding multi-storey timber-frame hall with geshan lattice windows |
| 钢桁架 / 现代悬索桥 | 梁枋铺作 / 木石廊桥 / 复道飞虹 | timber-beam bracketing / covered timber-and-stone corridor bridge |
| 摩天楼天际线 | 十二楼五城纵深宫城群 | receding imperial palace complex of twelve towers and five citadels |
| 日式鸟居 / 唐破风 | 牌坊 / 棂星门 / 庑殿抱厦 | ceremonial paifang archway / lingxing gate / wudian hip-roof baosha porch |
| 罗马柱式 / 穹顶 | 朱红楠木柱网 / 攒尖宝顶 | vermilion nanmu column grid / pyramidal cuanjian roof with finial |

---

## 三、核心古建构件中英正名速查表

### 1. 屋顶、瓦作与檐沟三件套

| 中文正名 | 建筑等级 / 要点 | 英文专名 |
| --- | --- | --- |
| 重檐庑殿顶（宋称四阿） | 最高皇室等级，推山曲脊 | double-eaved wudian hip roof with softened tuishan hip ridges |
| 重檐歇山顶（宋称九脊殿） | 次高等级，收山两坡九脊 | double-eaved xieshan hip-and-gable roof |
| 攒尖顶（宋称斗尖） | 亭、阁、宝塔顶 | pyramidal cuanjian roof with gilded finial |
| 举折（宋）/ 举架（清） | 屋面柔和凹曲曲线，出檐深远 | gentle concave roof curve (juzhe / jujia), deep overhanging eaves |
| 翼角起翘 / 反宇 | 如鸟斯革、如翚斯飞 | upturned wing-like corner eaves (fanyu) |
| 鸱吻 / 仙人走兽 | 正脊两端兽尾与檐角可数脊兽队列 | chiwen dragon-tail finials, countable immortal-and-beast ridge procession |
| **檐沟三件套（檐部必齐）** | 滴水瓦当 + 金属雨水链 + 铜铎 | dripping-water end tiles (dishui / wadang) + metal rain chains + bronze duo bells |

### 2. 大木作与斗栱铺作

| 中文正名 | 要点 | 英文专名 |
| --- | --- | --- |
| 斗栱 / 铺作（宋）/ 斗科（清） | 佛光寺式「斗栱雄大」，三踩至十一踩 / 最高八铺作 | monumental dougong bracket sets (puzuo), tier upon cantilevered tier |
| 昂 | 斜插檐下的翘杆构件 | slanted ang cantilever levers piercing the eaves |
| 侧脚 / 生起 | 柱头微内倾、檐柱向角逐间升高 | subtly battered columns (cejiao), corner columns rising bay by bay (shengqi) |
| 平坐朱栏 / 副阶周匝 | 层间挑台回廊、殿身环廊 | pingzuo cantilevered galleries with vermilion railings / surrounding veranda |

### 3. 台基石作、装修与彩画

| 中文正名 | 要点 | 英文专名 |
| --- | --- | --- |
| 三层汉白玉须弥座台基 | 太和殿式崇高基座 | triple white-marble xumizuo terraced platform |
| 螭首吐水（千龙吐水） | 栏板望柱下排布雕龙排水口 | carved chishou dragon-head water spouts along marble balustrades |
| 雕龙御路 / 踏跺 | 轴线中央陛石与石阶 | carved imperial dragon ramp (yulu) flanked by marble stair treads |
| 斗八藻井 / 平棊 | 顶部八角层叠穹窿天花 | tiered octagonal zaojing caisson / pingqi coffered ceiling |
| 隔扇棂花（菱花/步步锦/冰裂纹） | 门窗细密几何木格 | geshan lattice doors with lozenge, bubujin, or ice-crackle muntins |
| 金龙和玺彩画 / 旋子彩画 / 青绿叠晕 | 梁枋三段式（箍头-藻头-枋心）高饱和传统矿物色 | gold-dragon hexi polychrome / xuanzi medallions / layered mineral blue-green |

### 4. 真实建筑母本（仅锁形制颗粒度，不锁写实气质）

- **唐风雄大**：五台山佛光寺东大殿（斗栱雄大、出檐深远）
- **辽宋通高楼阁**：蓟州独乐寺观音阁（逐层收分、平坐暗层）
- **清官式最高礼制**：北京故宫太和殿（重檐庑殿 + 三层汉白玉台基 + 金龙和玺）
- **高台崖壁/文学母本**：悬空寺、应县木塔、黄鹤楼、滕王阁

---

## 四、巨构化三算子、15% 破格律与疏密三档

### 1. 巨构化三算子（防画面缩成桌面盆景）

1. **烟霞锁腰**（郭熙：「山欲高，尽出之则不高，烟霞锁其腰则高矣」）：用厚重云雾或岚气横截建筑中段，只露出高耸飞檐与底部台基，愈藏愈高。
2. **三大比例链**（郭熙「山大于木，木大于人」推衍为 **城大于楼 → 楼大于人**）：末端放一名极小古装背影（无人物时换飞鸟群、孤舟、石狮、古松或宫灯）。
3. **百尺为形，千尺为势**：近中景刻画斗栱瓦垄的清晰形制，远景用层叠屋脊剪影与云海拉出千尺大势。

### 2. 超现实异象 + 15% 破格律（打破官式建筑呆板感）

每组密/均档成稿默认「构件必真，世界必幻」：织入至少 1 条**超现实异象**（山城/树城共生、浮岛露岩底、瀑布自殿身流出、高调玉白或苍苔墨绿限色统调），再精准注入 **约 15% 分量的破格元素**（按需可降至 5% 或升至 30%，**尺度只破一处，形制不破**）：

| 破格类别 | 典型意象 | 视觉案例参考 |
| --- | --- | --- |
| **共生之象** | 荧光脉络参天建木与重檐宫阁长成一体、崖壁巨像肩扛殿宇 | 见图 4 赛博建木神城 |
| **器物巨构** | 山岳级青铜鼎/香炉作殿基涌出云海、编钟成塔、巨罗盘广场 | — |
| **神话生物** | 机械风化石龟/巨鳌背负朱柱宫城穿行盐原、鲲鹏穿云、龙脊化廊 | 见图 3 机械巨鳌驮城 |
| **反重力 / 歪斜错层** | 倒悬之城、云瀑逆流、仙岛微倾、首尾闭合的不可能廊桥 | — |
| **元素错位 / 善恶对峙** | 云海化星河、雨滴悬停、半白玉雕花桥与半熔岩黑铁魔桥交汇 | 见图 2 仙魔一念之间 |

### 3. 三远法机位、样式雷五样与疏密三档

- **三远法主轴**：**高远**（自下仰望楼巅，势突兀，适合 `9:16` 立轴）· **深远**（穿门过殿层叠后退，意重叠）· **平远**（云海平视横展，冲融缥缈，适合 `16:9` 手卷）· 辅助搭配《园冶》**借景 / 框景（月洞门）/ 漏景（隔棂花窗）/ 夹景（双阙夹道）**。
- **工程图学五样（用户指定「出设计图 / 图学风」时启用）**：地盘样（平面柱网）、立样（台基-柱额-铺作-屋面四段立面）、侧样（草架剖面）、大样（檐口三件套与斗栱分件详图）、烫样（屋顶可揭开的微缩立体模型）。
- **密 / 均 / 疏三档同场景互补**（借鉴邓石如「疏处可以走马，密处不使透风，常计白以当黑」）：
  - **密档**：全量构件 + 异象 + 15% 破格，视觉冲击拉满；
  - **均档**：单主体立住，异象与破格克制，留两成呼吸；
  - **疏档**：**60%+ 留白**，主体退成一角或剪影，全画只留一鹤/一灯/一人/一铎点睛，高级感来自敢于不写。

### 实测成图解析（4 组经典构图与破格法度印证）

![水月洞天：溶洞借景、疏密留白与石板汀步古装背影](../assets/images/01_water_moon_grotto.jpg)

![仙魔一念之间：白玉雕花桥与黑铁魔桥熔岩天幕交汇](../assets/images/02_immortal_demon_bridge.jpg)

![机械巨鳌驮城：破格律与共生之象结合](../assets/images/03_mechanical_giant_turtle_city.jpg)

![赛博建木神城：发光脉络古树与云海重檐楼阁共生](../assets/images/04_cyber_jianmu_tree_city.jpg)
