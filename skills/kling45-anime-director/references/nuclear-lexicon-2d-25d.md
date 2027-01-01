# 2D 与 2.5D 作画词库

> 按[逐招特效择优](fx-selection.md)决定画法。需要时可参考本库与[特效作画库](effects-animation.md)，也可直接用其他专业手法。
>
> 用途。先查[原画、摄影与空间](staging-and-animation.md)确定本镜的动作目的，从人物、受力和材料直接设计画法。词库帮助辨认与精确命名，合适就用，也可跨条目重组或写出这里没有的画法。中文、外语和作者名称可供检索，直投正文写清用在哪里、怎样变化、何时停止。无需堆叠多语或达到词数。示例的镜头焦距、秒数、帧率和变速比只是演出参考。纯手绘按平面线条、透视、遮挡和视差描述，只有选用 2.5D 时才使用混合渲染词。
>
> Timing 决定事件占用的时间，Spacing 决定相邻姿势的位移。无影平涂决定阴影层数，涂抹决定中间形状，液化是可选的形体变化。三者独立。

## 一、2.5D 动漫与三渲二跨次元混合架构（2.5D Hybrid & Stylized NPR）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **三渲二非真实感着色** | `Stylized 3D-to-2D cel-shaded NPR (Non-Photorealistic Rendering)` | トゥーンレンダリング | 三维立体几何骨骼承载空间运动，表面完全剥离物理渐变高光，强制映射为二维硬边色阶与手绘轮廓线 |
| **3D 纵深相机 × 2D 手绘角色合成** | `2D hand-drawn cel characters integrated into 3D CG camera-mapped environments` | 3D背景・2D作画ハイブリッド | 现代剧场版 2.5D 纵深合成架构：场景建筑采用三维透视网格高速绕飞穿梭，人物保持纯正二维手绘线稿与形变张力 |
| **多平面视差景深** | `2.5D multi-plane parallax camera depth` | マルチプレーン・パララックス | 前景遮挡层、中景人物层与远景绘景层以明显不同的速率横向/纵向滑移，拉出强烈的二维纸雕立体纵深 |
| **3D 雕塑体块 × 手绘厚涂笔触贴图** | `3D sculptural geometry with visible hand-painted gouache/oil brush-stroke textures and painted-on lighting` | ペイントテクスチャ2.5D | 《双城之战》式 2.5D：拥有三维空间运镜与真实头骨体积，但皮肤、衣褶和暗部全由肉眼可见的手绘油画/水粉块面笔触直接涂刷成形 |
| **定格抽帧格斗三渲二** | `Stepped-frame 2.5D anime cel-CG, custom hand-edited facial normals, zero 3D motion blur` | リミテッド3DCG（ArcSys式） | 《罪恶装备》式 2.5D：省去三维运动模糊，例如按一拍二或一拍三跳帧卡点，并手工修正面部法线使任意机位角度均呈干净二维切面 |
| **漫改网点套印跨次元** | `Comic-book 2.5D hybrid animation, Ben-Day halftone shadow dots, CMYK chromatic offset, hand-inked contour lines over 3D forms` | コミック・ハーフトーン2.5D | 《蜘蛛侠：纵横宇宙》式 2.5D：三维立体镜头运动中叠加印刷半调圆点阴影、排线暗部、红青色版微错位与动态手绘折痕墨线 |
| **高弹性骨骼缩放三渲二** | `Hyper-elastic 2.5D anime rig with exaggerated squash-and-stretch bone scaling and faux-2D smear meshes` | 伸縮ボーン変形2.5D | 高弹性动作三渲二 2.5D：打破三维刚性骨骼限制，出招与急停时模型肢体沿镜头轴线大幅拉伸、放大拳脚并挂载实体化二维扇形刀光残影网格 |
| **相机投射绘景** | `2.5D camera projection mapping over hand-painted anime matte background` | カメラプロジェクション背景 | 将手绘水粉/厚涂背景投射至简模几何体上，使镜头在做三维推拉摇移时既具真实空间透视变化，又完整保留二维手绘笔触 |
| **三维空间叠二维手绘特效** | `3D spatial camera tracking overlaid with flat 2D hand-drawn flipbook FX, smoke plumes, and ink impact lines` | 3D空間＋2D手描きエフェクト | 摄影机在三维空间自由穿梭，火焰、浓烟、闪电与刀弧可分别用二维手绘序列帧叠加，用拍随各自动势变化 |
| **面部法线球面化与硬阶裁切** | `Sphericalized face normals with razor-sharp stepped toon ramp shader` | 法線転写・階調シェーダー | 消除三维模型鼻翼与眼窝的灰脏过渡影，确保角色脸部在强戏剧光下依然呈现清爽利落的二次元大片明暗切割 |
| **反转外壳动态描边墨线** | `Inverted-hull variable-width ink outline with internal crease ink lines` | 背面法アウトライン・内部線 | 角色外轮廓与衣褶内部自动生成随镜头距离和受力程度发生粗细变化的仿钢笔/毛笔黑墨描边 |
| **异质混合帧率同框** | `24fps smooth 3D virtual camera gliding around 12fps stepped-animation characters` | 異フレームレート合成 | 虚拟摄影机以每秒 24 帧丝滑高速环绕，而画面主体角色保持每秒 8–12 帧的硬朗抽帧顿挫感，制造强烈跨次元视觉冲击 |
| **屏幕空间平面纹样映射** | `Screen-space unlit washi/ukiyo-e pattern mapping (Mononoke style)` | テクスチャ固定貼り（浮世絵・和紙） | 《怪化猫》/《岩窟王》式 2.5D：服饰或火焰上的和纸金箔纹样锁定在二维屏幕平面上不随透视变形，角色移动时呈奇幻剪纸滑移感 |
| **三维手绘蜡笔实时覆绘** | `2.5D Grease-Pencil hand-drawn linework overpaint on 3D motion` | グリースペンシル加筆 | 在三维角色与镜头运动顶峰帧上，直接覆绘狂野的二维手绘飞白排线、夸张阴影块与破格轮廓线 |

---

## 二、形变、拉伸与夸张作画动力学（Deformation, Smear & Exaggerated Physics）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **极限挤压与拉伸** | `Exaggerated squash and stretch deformation` | 潰しと伸ばし | 蓄力时躯干与双膝极度下压折叠成团，蹬地爆发瞬间身体沿运动轴线像绷紧的橡皮筋般超常拉长 |
| **鬼影涂抹帧 / 拉伸中间帧** | `Obake smear frames` / `Wide motion smear deformation` | オバケ（お化け中割り） | 超高速挥击或转身中间帧彻底舍弃人体解剖细节，将肢体与兵器直接画成一片宽幅扇形色块或扭曲流体流线 |
| **多重残肢扇形重影** | `Multi-limb motion smear` / `High-density afterimage trails` | 多重ブレ / 残像 | 极速连打或闪避时，同一画面内沿路径画出疏密变化的半透明残像，出手末端露出实拳与握点 |
| **破格弹性作画** | `Off-model dynamic deformation` / `Rubber-band anatomy` | デフォルメ破格作画 | 为追求极致动势与力量宣泄，故意打破角色标准头身比与骨骼刚性，使躯干反弓折弯、五官与四肢出现狂野弹性扭曲 |
| **蓄势与瞬发（压弹簧节奏）** | `Extreme Tame-and-Tsume (coil-and-snap timing)` | タメとツメ | 出招前将反方向拧身蓄力定格拉满（タメ），释放瞬间直接抽掉匀速中间帧，一步闪现至命中终态（ツメ） |
| **命中顿帧** | `hit-stop` | ヒットストップ | 接触点短暂咬住。可让鞋底、碎片或衣带继续移动，回到正常节奏时交代受力结果。也可采用有意的全画面停顿 |
| **刚体武器满弓弹性弯曲** | `Elastic bow-like weapon shaft bending under extreme force` | 武器のしなり変形 | 原本坚硬的钢铁长枪、大剑或球棒在巨力横扫下，在涂抹帧里呈现出如满弓般的超现实弧形弯曲与回弹震颤 |
| **次级惯性滞后与残置** | `Overlapping follow-through` / `Extreme hair and cloth drag` | フォロースルー・残し | 主体高速急刹停稳后，披风、长发、飘带因巨大惯性继续向前狂甩拉直，再呈波浪状逐节回落 |
| **过冲与弹性回弹定势** | `Overshoot and elastic settle bounce` | オーバーシュート | 挥砍或落地停止时先超越目标位置多压低/多挥出半尺，再迅速回弹锁死到最终标准定势，消除机械急停感 |
| **无骨骼流体化潜影变形** | `Boneless liquid-shadow morphing` | 液体・影モーフ変形 | 角色彻底失去刚性体积，化作粘稠沸腾的墨影、流体或电浆贴着地面、墙壁裂缝与树影极速拉长游走再暴起 |
| **拳风/风压皮肉涟漪震颤** | `Shockwave facial skin ripple & cheek distortion` | 風圧による顔の歪み | 极高风速或重拳擦脸掠过时，脸颊皮肉、嘴唇与发际被气浪吹得向后剧烈凹陷波动 |
| **Z 字折线瞬移光轨** | `High-speed zig-zag instant teleportation streak` | 高速ジグザグ移動軌跡 | 角色高速连续变向机动时化作一道锐利的折角“之字形”彩色光刃或黑墨折线在战场弹射 |
| **重心沉降与犁地制动** | `Deep center-of-gravity drop & ground-plowing skid brake` | 重心沈み込み・地面削り制動 | 受重击后双足或刀尖深深插入岩石地面，向后滑行数十米犁出两条翻卷碎石与浓烟的深沟才止住退势 |
| **鞭梢动能传递链** | `Kinetic whip-chain force transfer (foot-hip-shoulder-fist)` | 運動連鎖（鞭のしなり） | 看力如何沿身体逐节加速。例如脚掌蹬地，膝胯拧转，脊柱弓弹，肩肘甩出，拳刃末端最后赶上。悬空时从牵引点或原有旋转接力 |
| **金田跳 / 关节脆性卡点** | `Kanada-style angular mid-air pose snap` | 金田飛び・関節キメ | 腾空时不呈软绵抛物线，而是在空中摆出极具几何折角张力的外八字/弓身硬派剪影定格 |
| **强剪影可读关键原画** | `High-readability silhouette key pose (Genga Kime-pose)` | 原画キメポーズ | 即使把角色填成纯黑剪影，其四肢张开角度、武器延长线与负空间也能一眼读出攻击方向与爆发张力 |

---

## 三、动漫与 2.5D 虚拟摄影（Virtual Camera & Extreme Perspective）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **金田透视（极端近大远小）** | `Kanada perspective` / `Extreme wide-angle foreshortening (12mm–16mm)` | 金田パース | 12mm 超广角零距离贴近攻击端：前景拳头、刀尖或脚底巨幅夸张放大占据大半屏幕，后方躯干急剧向纵深收缩 |
| **曲面鱼眼空间扭曲** | `Curvilinear fisheye lens distortion (8mm–14mm)` / `Warped horizon` | 魚眼パース・曲面透視 | 画边原来笔直的门柱向外鼓弯，穿过画心的直轴仍直。主体掠近时，弯曲的边缘像要把人包住 |
| **全手绘背景旋转动画** | `Full hand-drawn background animation (Haikei Douga)` | 背景動画 | 彻底拒绝人物在死背景贴图前平移；整座街道、鸟居、峡谷的透视网格随镜头高速环绕而全手绘逐帧旋转倾斜 |
| **板野马戏（立体弹幕翻滚）** | `Itano Circus 3D missile/beam swarm tracking` | 板野サーカス | 数十上百道导弹、飞剑或激光拉出立体螺旋尾迹，虚拟相机在密集交错的弹幕缝隙间 360 度超高速翻滚追焦 |
| **2.5D 立体机动无束缚长镜** | `Unconstrained 2.5D ODM-gear style 3D spatial chase one-take` | 立体機動カメラワーク | 虚拟相机如高速穿越机般贴着角色后背穿过狭窄巷道、擦过屋檐、绕柱急转再垂直拉升冲天，一镜贯通三维高低差 |
| **贴刃/贴弹道 Z 轴第一人称** | `Blade-cam / Projectile-cam Z-axis FPV tracking` | 刀身・弾道追従カメラ | 机位死锁在飞射而出的箭簇、能量球或挥斩刀背正后方半尺处，带着满屏放射速度线沿纵深 Z 轴直撞目标面门 |
| **暴力贴脸急推 / 瞬冲微距** | `Aggressive crash push-in / Snap zoom to extreme close-up (ECU)` | 急激な寄り（超クローズアップ） | 镜头在 0.4 秒内从全身全景直线暴力突进至角色震颤的瞳孔或咬碎的牙关微距，瞬间引爆情绪临界点 |
| **推拉对冲眩晕变焦** | `Dolly zoom / Hitchcock Vertigo Zolly effect` | ドリーズーム（めまい効果） | 相机物理后拉同时镜头焦距急推（或反之），保持角色主体在画面中大小不变，而身后背景空间剧烈坍缩或膨胀 |
| **狂野急甩闪切** | `Violent whip-pan with directional motion-blur streak` | ホイップパン | 碰撞瞬间相机向受击方向猛烈急甩，背景拉成横向色带模糊并在甩镜落点直接捕捉下一处交锋 |
| **前景黑影遮挡暗切** | `Foreground silhouette wipe transition` | ナメ・黒影ワイプ切り替え | 借一掠而过的飘扬披风、粗大树干、崩飞巨石或浓烟扫满画框的 2 帧黑场，无缝衔接进入完全不同的新机位 |
| **光轴 360 度倒置滚转** | `360-degree optical-axis Dutch roll tracking` | カメラロール回転 | 随角色空中旋身劈砍或失重坠落，摄影机绕镜头中心光轴做 180°–360° 天旋地转滚转，颠覆上下重力参照系 |
| **离地 10cm 擦地极低大仰拍** | `Ground-scraping worm's-eye extreme low-angle shot` | 超ローアングル（煽り構図） | 相机紧贴碎石草叶地面以 45°–60° 向上仰拍，前景碎石飞溅掠镜，将上方蓄力或跃起的角色衬托得如神魔般高大 |
| **大倾角荷兰角失衡构图** | `Extreme 35-degree Dutch angle tilted horizon` | ダッチアングル（斜め構図） | 地平线大幅倾斜 30°–45° 破坏水平稳定感，可表现暴走失控、绝境压迫与超高速折线突进 |
| **双焦点远近同清构图** | `Split-diopter deep-focus foreground-and-background tension` | パンフォーカス対峙構図 | 贴近镜头左下角的带血刀刃微距与二十米外远景中心的敌人全身同时保持刀锋般锐利清晰，拉满对峙张力 |
| **穿隙/穿孔虚拟穿梭运镜** | `Virtual camera fly-through narrow blade gap / shattered wall hole` | 隙間すり抜けカメラ | 虚拟镜头直接从两把交叉锁死的刀刃缝隙、破碎的墙洞或敌人胯下高速穿出并顺势反打跟拍 |
| **受击高频画框震颤** | `High-frequency camera impact shake & micro frame judder` | 画面振動（カメラシェイク） | 巨力砸地或能量核爆瞬间，整个画框产生短促剧烈的高频物理震颤，将冲击力直接传导给观众眼球 |

---

## 四、帧率节奏、时间调制与冲击帧（Framerate, Timewarping & Impact Frames）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **一拍一满帧丝滑作画** | `Animated on ones (24fps fluid full-sakuga)` | 1コマ打ち（フルアニメ） | 每秒 24 张全独立手绘画面零重复帧，用于最高潮贴身肉搏、流体烟火与高速绕飞背景，呈现极致绵密丝滑感 |
| **一拍二 / 一拍三硬朗抽帧** | `Snappy limited animation on twos and threes (12fps / 8fps)` | 2コマ・3コマ打ち | 每张画停留 2 至 3 帧，故意剥离粘腻的平滑插值，打出日式手绘动画与三渲二特有的凌厉卡点与顿挫打击感 |
| **变拍混打（帧率反差）** | `Dynamic framerate modulation (on-threes buildup into on-ones explosion)` | 作画枚数緩急（変則コマ打ち） | 蓄力与走位采用一拍三冷峻克制卡点，出刀对撞瞬间突然拉满一拍一满帧狂飙，用帧率差制造感官爆炸 |
| **纯黑白正反交替反转冲击帧** | `Stark black-and-white inverted sumi-ink impact frames (2-4 frames)` | 白黒反転インパクトフレーム | 致命命中刹那剥离全场全部色彩，连续爆闪 2–4 帧白底黑墨剪影与黑底刺白放射裂纹正反交替的纯手绘冲击帧 |
| **霓虹高饱和频闪冲击帧** | `Strobing monochrome and hyper-neon chromatic impact frames` | ネオン色彩反転フラッシュ | 扳机社/现代MV风：在黑白冲击帧之间穿插高饱和荧光品红×青绿纯色剪影闪帧，极具赛博与超能暴走刺激感 |
| **原画铅笔草稿线裸露闪帧** | `Raw sketchy Genga pencil-line flash frames` | 原画ラフ線露出フラッシュ | 能量超载顶点短暂闪现带蓝色/红色作画阴影指定线与狂乱铅笔排线的未清稿原画帧，展现纯粹手绘生命力 |
| **核爆前死寂负片蓄力帧** | `0.3-second negative-film dead-silence pre-blast freeze frame` | 爆発前ネガ静止コマ | 毁灭大招炸开前先切入 0.3–0.5 秒反色负片画面定格并抽空全部声音，把下一帧爆炸的视听动态范围拉到极限 |
| **同镜连续变速坡道** | `Intra-shot speed ramping (blistering sprint → 0.2x micro slow-mo → snap release)` | スピードランプ（同カット緩急） | 同一连续镜头内极速冲刺逼近，在刃口撕裂护甲的 0.5 秒骤降为 0.2 倍微慢放看清形变细节，随即瞬间恢复全速轰飞 |
| **2.5D 子弹时间静止环绕** | `2.5D bullet-time frozen world with high-speed 3D camera orbit` | バレットタイム立体回り込み | 漫天雨滴、弹壳与爆炸碎石完全静止悬停半空，唯有三维虚拟摄影机高速环绕静止的角色切入新攻击角度再恢复时间 |
| **中心放射集中线** | `High-density radial concentration speed lines` | 集中線 | 迎面突刺或怒吼特写时，画面四周向视觉焦点射出密集凌厉的手绘黑白放射尖线，强行锁死视线中心 |
| **抽象高速流线背动** | `Abstract kinetic action-streak background (Ryuusen)` | 流線背動 | 角色极速狂飙时彻底抽离具象环境，整个背景化作横向或斜向疯狂撕扯的高饱和色带与速度流线风暴 |
| **动作匹配瞬切 / 跳切** | `Graphic match-on-action smash cut & kinetic jump cut` | アクションつなぎ・ジャンプカット | 例如全景起手，切刃口极特写，再从大仰角看斩落。按需要保留切点，沿同一刀路接住去势 |

---

## 五、线条工程与边缘造型语言（Lineart & Contour Engineering）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **G 笔锐利干净赛璐璐线** | `Crisp clean G-pen hand-drawn cel lineart` | Gペン清書実線 | 线条收尖利落、边缘干净紧实，适合高完成度剧场版、机甲结构与精致五官微表情刻画 |
| **荒暴枯笔飞白毛笔墨线** | `Rough variable-weight dry-brush sumi-ink calligraphy lineart` | 荒々しい筆致・かすれ墨線 | 龟田祥伦/《雾山五行》式线条：随发力程度剧烈改变粗细，爆发与受击部位炸出狂野毛笔枯墨飞白毛刺 |
| **无影平涂** | `Kagenashi / shadowless flat cel` | 影なし作画 | 省去角色表面的明暗分层，用轮廓和固有色区分体块。身体可保持原比例，若要拉伸或涂抹，单独描述部位和恢复时机 |
| **色指定彩色描线** | `Iro-trace colored edge lineart matching light sources` | 色トレス | 将受火光、魔法光或阳光直射一侧的黑色线稿替换为深红、暖金或冰蓝色描线，使二维角色与绚烂光影无缝融合 |
| **外粗内细层级轮廓线** | `Bold thick outer silhouette lines with delicate thin inner facial lines` | 強弱アウトライン（外太内細） | 扳机社/三渲二美漫标志：角色与外部空间交界处采用粗黑浓重轮廓线稳住剪影，面部五官内部采用极细锐线保颜值 |
| **铅笔炭粉颗粒原画线** | `Textured graphite pencil-grain Genga lineart` | 鉛筆粒子タッチ線画 | 保留手工铅笔在动画纸上摩擦的细微炭粉颗粒感与轻微叠线痕迹，消除数码矢量线的冰冷平滑感 |
| **高频蓄力震颤双线** | `High-frequency vibrating double/triple contour lines` | 震え線・多重輪郭 | 承受巨力压制或极限蓄力时，角色身体边缘高频抖动分裂出双层微错位手绘轮廓线，外化肌肉紧绷张力 |
| **剧画风硬派交叉排线** | `Gritty Gekiga-style cross-hatching shadow lines` | 劇画タッチ・カケアミ線 | 在颧骨、肌肉凹陷与暗部叠加高密度手绘钢笔交叉排线，塑造沉重宿命感与硬汉战损质感 |
| **迎风边缘碎裂能量线** | `Dissolving / splintering contour lines bleeding into sparks or ink wisps` | 輪郭線の粒子崩壊 | 能量过载冲刺时，角色迎风侧或发梢末端的手绘黑线不再闭合，直接撕裂逸散为飞舞的墨丝或火屑 |
| **无描边色块平面构成** | `Lineless flat graphic color-block silhouette (vector/ukiyo-e style)` | 主線なし色面構成 | 彻底去除黑色描边线，纯粹依靠高对比冷暖色块与几何剪影边缘切割出人物与空间层次 |

---

## 六、着色色阶、色盘与表面材质（Shading, Color Ramps & Surface Textures）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **二阶/三阶刀切硬边赛璐璐** | `Crisp two-tone / three-tone hard-edge cel shading (Paki-nuri)` | パキ塗り（1号影・2号影） | 固有色、一号阴影与二号深暗影之间呈刀切般锋利分界，在转折处保留硬边，立体感干脆凌厉 |
| **90s 胶片手工赛璐璐与水粉绘景** | `1990s retro OVA analog cel paint over multi-layered gouache watercolor background` | 90年代セル画＋水彩美術背景 | 角色具手工赛璐璐片油墨厚重感，背景呈现浓郁手绘水粉笔触与丰富纸本肌理 |
| **大面积死黑负空间硬影** | `Stark chiaroscuro pitch-black negative-space ink shadows` | 黒ベタハイコントラスト影 | 川尻善昭式布光：将角色背光侧与环境暗部直接填成一整块深邃纯黑负空间，仅留锐利亮部切面 |
| **2.5D 块面化手绘厚涂笔触** | `Faceted hand-painted impasto/gouache brushwork shading` | 面割り厚塗りタッチ | 按面部与躯干转折块面直接保留硬朗画笔涂刷痕迹，兼顾立体结构厚度与纯手工艺术插画肌理 |
| **高饱和无渐变波普撞色** | `Unshaded posterized hyper-saturated pop color-blocking` | ポスタリゼーション極彩色 | 扳机社《普罗米亚/边缘行者》色盘：松石青绿、荧光品红、柠檬黄撞深紫暗部，阴影本身也采用高纯度冷色而非黑灰 |
| **霓虹棱镜炫彩边缘反光** | `Iridescent holographic prism rim-lighting & chromatic cel speculars` | プリズム虹彩リムライト | 在深色赛璐璐角色边缘切出流淌紫罗兰、青蓝、洋红与流金的多色高饱和棱镜反光切面 |
| **赛璐璐几何条带金属高光** | `Razor-sharp geometric band metallic cel highlights` | 金属ハイライト塗り | 刀剑刃口、铠甲与机甲表面用高对比纯白与深炭黑平行折角几何色带直接切出镜面金属质感 |
| **二次元边缘透光散射** | `Anime subsurface rim translucency on ears, fingertips, and hair strands` | 透過光・逆光エッジ透け | 强逆光下在发丝末端、耳廓与薄纱边缘叠加一层温暖半透明绯红或琥珀金发光色阶 |
| **水彩晕染与宣纸/和纸肌理** | `Bleeding watercolor wash over rough washi/xuan paper fiber texture` | 水彩にじみ・和紙テクスチャ | 画面全局或特效层带有真实天然纸张粗糙纤维、水渍边缘沉淀线与东方矿物颜料颗粒感 |
| **手绘战损焦痕与泼墨血灰** | `Hand-drawn battle scuff lines, scorched soot patches, and ink splatters` | ダメージ描き込み・煤汚れ | 激战后皮肤与护甲表面增加密集手绘平行擦伤细黑线、干笔焦灰块与飞溅墨点 |

---

## 七、2D & 2.5D 标志性特效形态学（Stylized Anime FX Morphology）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **中村丰立体几何方块碎石** | `Yutaka Nakamura style cubic and polyhedral rock debris` | 中村豊キューブ破片 | 大地或建筑崩裂时，用正方体或多面体概括翻飞的大块碎岩，细尘晚一步从断面散开 |
| **金田光与硬折角锯齿闪电** | `Kanada light flashes & jagged angular geometric lightning bolts` | 金田光・折れ線稲妻 | 硬朗的直线光刺突然转折，锯齿状主弧沿转折点跳开，细支脉衬出主弧的锐度 |
| **无渐变平面三角形几何火焰** | `Promare-style flat unshaded triangular and polygonal geometric cel fire` | プロメア風幾何学炎 | 火焰完全由高饱和无渐变的平面三角形、菱形色块翻滚拼接而成，极具现代平面构成先锋感 |
| **多层元素飘带刀轨** | `Multi-layered elemental ribbon blade trails with ukiyo-e motifs` | 多層属性エフェクト斬撃軌跡 | 挥刀轨迹拉出立体螺旋缠绕的扁平水浪纹、风带或红莲火带，表层伴随细密发光微粒飘散 |
| **赛璐璐分层团块爆炸白烟** | `Billowing stylized cel-shaded cauliflower smoke plumes` | 作画煙（塊感のある積層煙） | 爆炸与落地烟尘画成外轮廓如雕塑云团般层层鼓起、明暗两阶硬边分明的手绘团块浓烟，绝非半透明 3D 雾气 |
| **四角 / 八角十字星芒闪爆** | `Crisp 4-point and 8-point cross-star specular impact flares` | 十字キラリ・クロスフレア | 刀锋交击、枪口开火或瞳孔觉醒瞬间，接触核心爆开极其锐利对称的纯白/金色长尖刺十字四角星芒 |
| **多层同心圆压缩激波环** | `Concentric supersonic air-compression rings & circular ground shockwave` | 同心円衝撃波リング | 超音速出拳或突进瞬间，拳峰与脚底炸开数道半透明同心圆空气压缩白环，地表草木积雪呈完美正圆向外掀翻 |
| **扁平飘带状流体/墨浪飞溅** | `Stylized flat ribbon-like liquid, ink, and flame arcs` | リボン状液体・墨しぶき | 水流、毒液、鲜血或黑墨在空中拉成富有书法韵律的宽窄变化扁平飘带弧线，末端分裂为圆润液滴 |
| **2.5D 立体多层旋转几何法阵** | `2.5D multi-plane rotating glowing geometric magic/sci-fi sigil rings` | 立体多層幾何学魔法陣 | 三维透视空间中多层同轴反向旋转的高精度发光几何符文圆环或全息锁定准星框 |
| **次元镜面多面体碎玻璃特效** | `Shattering dimensional glass shards reflecting prismatic colors` | 次元ガラス破砕エフェクト | 极强能量轰击虚空时，空间本身像钢化彩色镜面玻璃般裂开蛛网纹并炸飞无数折射霓虹光的多面体碎片 |
| **半空震停无重力雨滴与浮石** | `Zero-gravity suspended raindrops and levitating pebbles vibrating mid-air` | 静止雨粒・浮遊小石 | 角色霸气或灵压爆发瞬间，漫天倾盆雨滴与脚下碎石违背重力悬停在半空高频震颤，随即被气浪一扫而空 |
| **狂草飞白泼墨气浪与金烬** | `Wild cursive sumi-ink splash shockwave with floating gold-foil embers` | 飛白潑墨気浪・金粉余燼 | 东方武侠/仙侠高燃特效：内力与刀气化作带干笔飞白的浓墨狂澜席卷画面，夹杂飘散的暖金火烬 |

### 光束作画与远近交锋

先确定观众要看清什么，再选词和镜头。下面的术语和英文描述用于美术沟通，均非平台参数。每次选用时写出运动方向、可见变化和参照物。以本片的场景、色盘和媒介替换示例细节。

| 表现目标 | 专业词或描述 | 可直接融入提示词的可见变化 |
| --- | --- | --- |
| 冲击炮的聚能与释放 | 光束作画 Beam Animation / ビーム作画 | 周围光粒逆向收拢，缩成针尖，下一拍展开为一束边缘锐利的青光。脉冲有前后间隙，连续光束则保持束芯相连。 |
| 区分亮芯和外晕 | 透过光 透過光 / T光 | 炽白束芯两侧透出青晕，掠过人物时只点亮迎光的半张脸，保留眼睛和轮廓线。 |
| 能量波向外扩散 | 同心激波环 Concentric Shockwave Rings | 一个个薄环从交点向外撑开，近环越过镜头，远环依次推歪三层云。 |
| 能量沿途逸散 | 飘带拖尾 Ribbon Trails | 光带从束身两侧剥离，主束直行，细带向后旋卷，末梢落在前景。 |
| 停止后的消散 | 粒子消散 Particle Dissipation | 束芯先熄，残留的细带断成大小不一的光屑，越飘越稀，最后露出后方景物。 |
| 热浪与余波 | 热扰动 Heat Distortion | 光束经过后，远塔的直边隔着热浪弯曲，波纹过去塔身重新变直。 |
| 雾中显出光路 | 体积光束 Volumetric Light Shafts | 云隙里漏出楔形亮带，前后两层雾依次被照亮。纯二维用分层平涂和留白。 |
| 拉开纵深 | 空气透视 Atmospheric Perspective | 近礁浓黑，中段塔身降饱和，远岸隐入浅蓝。光束依次照亮三层地标。 |
| 显出跨越尺度 | 极远景 Extreme Long Shot | 侧面固定机位，双方缩成两点同框，保留中间地标，交点先越过塔尖又被推回。 |
| 显出传播时差 | 延迟冲击 Delayed Impact（节奏描述） | 远云先翻成环，水墙从远至近逐段隆起，最后前景衣角掀起、低频声抵达。无声片用水面和衣角传递时差。 |
| 高速折返 | Z 字折线光轨 Zig-zag Streak | 俯拍主体左右虚晃、急停反折。每个折点留一蓬水，前一段残影未散，真身已到下一处。 |
| 从位移切回近战 | 甩镜 Whip Pan / 画框震颤 Frame Judder | 镜头追空半拍，人物从画边反向闯入。接触时短震，随即稳住，让挤压和回弹都看得清。 |

**组合方法**

- 远距冲击炮的形态随用途改变。炮芯若已离膛，直接画它越过沿途参照的速度。需要交代距离时，可以保留近中远地标，也可以让同一道影子掠过整排桥墩。若出现逸散，分清主束、剥离物与残光怎样分开。
- 双方远近交锋时，先问距离为何改变，两人各自怎样利用这次变化。例如近身碰撞迫使双方分离，远景显示光束交点越过塔尖，俯拍交代折返路径，再跟到近战接点。也可以始终同向追拍，让塔尖从两人之间滑到身后，以遮挡和尺度变化看出谁在逼近。路径抖动属于角色，短震属于机位。
- 让每次交锋改变下一次动作的空间条件。例如余波推起水墙，人物沿新形成的斜面回冲。只写用户需要的环节，短稿不必铺满全过程。单幅首帧只写定格可见的束芯、残光形状和纵深分层。

**来源与验证范围**

[泉津井陽一《もっとアニメを知るための撮影講座》第五回](https://animestyle.jp/2016/03/07/9837/)与[第六回](https://animestyle.jp/2016/03/15/9891/)介绍透過光、粒子和折射表现。WEBアニメスタイル，动画摄影从业者专栏，C 级经验资料，2026-12-16 查阅。表中镜头组合为创作示例，尚未以可灵生成结果验证。

---

## 八、后期摄影合成与胶片光学层（Anime Satsuei / Digital Compositing & Optics）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **二次元柔光漫射溢光** | `Anime Satsuei para-glow & soft highlight diffusion bloom` | パラ処理・ディフュージョン発光 | 日本动画“撮影”核心工序：对受光白边、天空与能量高光做柔和二次叠光漫射，令二维平涂画面瞬间拥有剧场版通透空气感 |
| **90s 赛璐璐红晕溢色与胶片颗粒** | `90s OVA analog cel red halation, 35mm film grain, subtle gate weave` | セル画ハレーション・フィルム粒子 | 强高光与深黑交界边缘泛出迷人的复古胶片微红光晕溢色，配合细腻物理银盐颗粒，彻底抹除数码生硬感 |
| **画面边缘冲击色散分离** | `RGB chromatic aberration split at frame edges on heavy impact` | 色収差（RGBエッジずれ） | 重击碰撞或能量过载瞬间，画面四周边缘的红、绿、蓝通道产生轻微错位分离，强化镜头光学震荡感 |
| **变形宽银幕横向拉丝眩光** | `Anamorphic horizontal cyan/amber lens flare streak` | アナモルフィック水平フレア | 刀刃反光或魔法核心亮起时，横向拉出一道贯穿画面的锐利冰蓝或琥珀金光学眩光细线 |
| **丁达尔体积光束与前景虚焦散景** | `Tyndall volumetric god-rays with shallow-DOF foreground bokeh ash/sparks` | チンダル現象斜光＋前ボケ粒子 | 斜射光柱穿透林间或废墟尘雾，镜头极近处漂浮大颗虚焦半透明火星、飞雪或花瓣，瞬间拉开立体景深 |
| **镜内极浅景深高速移焦** | `Shallow depth-of-field rack focus from foreground blade to background eyes` | ラックフォーカス（フォーカス送り） | 焦点在 0.5 秒内从贴脸虚化的带血刀尖极速滑移至后景骤然清晰锐利的敌人双瞳 |
| **爆炸前全局压暗防护曝光** | `Dramatic global exposure dip (pre-blast darkening) into blinding overexposure` | 暗落ち→白飛び露出変化 | 高亮能量球炸裂前先将全局背景曝光猛压暗两档突出发光核心，爆炸刹那再冲上刺白过曝，制造瞳孔收缩冲击 |
| **空气透视层雾与逆光轮廓分离** | `Multi-layered atmospheric haze separating dark foreground and rim-lit subject` | 空気遠近フォグ・逆光分離 | 在中景角色与远景建筑之间垫入一层薄青灰/暖金空气雾，配合角色边缘强轮廓光，彻底杜绝前后景粘连 |

---

## 九、动漫角色微表演与高张力颜艺编码（Facial Acting & Expressive Coding）

| 中文专业术语 | 英文检索词 | 日文 / 行业原词 | 画面物理机制与提示词直投描述 |
| :--- | :--- | :--- | :--- |
| **针尖收缩瞳孔与高频高光震颤** | `Pinpoint contracted pupils with rapidly trembling specular eye highlights` | 収縮瞳孔・ハイライト微振動 | 杀意觉醒或极度震惊瞬间，虹膜扩张、瞳孔骤缩为针尖黑点，眼内白色高光点发生高频细微抖动 |
| **高速眼部荧光残像光轨** | `Glowing neon/prismatic light trails streaking from the eyes during dash` | 眼光トレイル（目の残像光軌） | 角色在暗处或高速折线冲刺时，双瞳拉出两道锐利滞留空中的高饱和荧光拖尾轨迹 |
| **上半脸垂直黑影遮眼** | `Stark vertical shadow hatching across upper face obscuring the eyes` | 顔上部の黒影落ち | 额头至鼻梁覆满死黑阴影或密集垂直排线遮住双眼，下一瞬在黑影深处骤然亮起一点炽烈寒光 |
| **少年漫狂气咬牙野性狞笑** | `Feral wide sakuga grin with gritted teeth and tense jaw tendons` | 狂気ニヤリ笑い・歯食いしばり | 绝境反扑时嘴角夸张咧至耳根、上下牙关死死咬合露出犬齿，脖颈与下颌筋线暴起 |
| **黑巩膜亮色竖瞳异化** | `Pitch-black sclera with glowing vertical slit demon pupils` | 黒白目・発光縦瞳孔 | 妖化或魔神觉醒瞬间，眼白彻底染为纯黑，中央亮起如野兽或熔金般的锐利发光竖瞳 |
| **鱼眼贴脸极端崩坏颜艺** | `12mm fisheye close-up unhinged Kao-gei facial breakdown with bulging veins` | 顔芸（超広角歪み表情） | 12mm 超广角怼在鼻尖 5 厘米处，额头巨大、下巴收缩、血管暴起、表情极度癫狂失控的张力演出 |
| **极特写冷汗滑落与微抽眉梢** | `Single bead of cold sweat sliding down cheek & micro brow-twitch in ECU` | 冷や汗・眉ピク微演技 | 静态对峙极特写中全脸纹丝不动，仅靠一滴冷汗滑过下颌线与眉梢一次轻微抽动撑满窒息悬念 |
| **低温/收招可见呼气白雾** | `Soft visible white breath plume exhaled into cold air` | 白い吐息エフェクト | 激战收势或严寒夜色特写中，唇齿微张缓缓吐出一团细腻手绘半透明白色雾气随风消散 |
| **2.5D 抽帧瞬切表情跳变** | `2.5D stepped-frame instant expression snap without smooth 3D morphing` | コマ飛ばし表情切り替え | 三渲二角色在做剧烈情绪切换时跳过平滑面部骨骼插值，一帧直接跳切到位，保持关键五官的平面轮廓 |
