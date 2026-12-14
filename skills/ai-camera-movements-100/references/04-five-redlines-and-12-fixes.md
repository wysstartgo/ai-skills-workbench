# 五条避坑红线与 12 招偏离修正大全（通过率 50% → 92.2%）

![特效与转场示例](../assets/images/06_img_2132304951854686208.jpg)

## 一、五大通用避坑红线

1. 红线 1｜前景遮挡必须压在 1 秒内 ◦ 翻车教训：#15 前景遮挡横移 开头柱子挡黑 2 秒、#32 垂直降落 过桌沿暗影 1.5 秒，观众会以为黑屏卡死了。 ◦ 正确写法：起幅只留遮挡物占画面 1/3，并明确写 clears completely within 0.8 seconds, zero blackout（实测 #05 穿门推镜、#53 擦镜转场、#58 暗部遮挡入画 全部丝滑过关）。
2. 红线 2｜城市/夜景千万别写文字招牌 ◦ 翻车教训：#91 子弹时间、#99 雨夜抽格跟拍 只要背景出现招牌看板，极易冒出模糊乱码字破坏电影感。 ◦ 正确写法：用彩色无字灯管、玻璃反光、路灯散景替代霓虹招牌，并显式加上 zero text, no signboards, no lettering anywhere。
3. 红线 3｜大环绕优先单主体，或挂参考图锁人锁景 ◦ 翻车教训：#24 双人战斗 360° 环绕 纯文生跑大弧度时，双角色容易衣物串色、武器漂移，且机位来回摆转不完整。 ◦ 正确写法：单主体居中 + strictly unidirectional clockwise 360-degree orbit without reversing；只要涉及固定人物或双人互动，务必挂参考图锁定外观（实测 #21/#22/#27/#30 全稳）。
4. 红线 4｜甩镜只在同一光区单向甩一次 ◦ 翻车教训：#51 高速横甩 6 秒内跨亮暗两个光区来回甩两次，模型容易偷懒生成生硬切镜。 ◦ 正确写法：同一光区内单向高速甩一次，写出 single unidirectional whip pan/tilt with 0.6s continuous motion blur smear（实测 #52 纵甩 一镜丝滑无硬切）。
5. 红线 5｜侧面平行跟拍别放窄巷，换宽街写死 90° 侧影 ◦ 翻车教训：#46 低机位奔跑冲刺 放在窄巷里，模型会被强纵深透视吸成正后方追拍，失去横跟视差。 ◦ 正确写法：换成海岸公路、宽阔柱廊或开阔墙面，显式写 strict 90-degree side profile parallel tracking, never drifting behind the subject（实测 #14/#18/#43/#48/#68 全部严格保住正侧面）。

## 二、全部 12 条偏离镜头的实测原委与修正改法

### #15 前景遮挡横移（Parallax Truck Reveal）
- **实测表现**：横移揭秘准确，但初版测试开头前景木柱遮黑约2秒（按红线压缩遮挡至1秒内可修）
- **偏离原因**：开头前景木柱遮挡发黑约 2 秒（超 1 秒红线），虽然后半段横移揭示准确，但开头显得黑屏偏长。
- **修正改法**：把起幅构图改为前景柱缘仅占画面 1/3，并明确写「foreground pillar clears completely within 0.0–0.8 seconds, zero blackout」（同类穿门/擦镜镜头实测有效）。

### #16 弧形横移（Arc Slide）
- **实测表现**：玉炉青烟质感好，但水平弧度偏小（仅微移约15-20度，未达60度弧形滑轨幅度）
- **偏离原因**：主体质感很稳，但水平弧线位移偏小（约 15°–20°），没拉开 60° 弧形滑轨应有的透视变化。
- **修正改法**：加大弧线半径并在提示词中显式写明「wide 90-degree curved arc track around [主体], background landmarks sweep completely across the frame」。

### #23 45° 微弧摇移（Subtle 45° Arc）
- **实测表现**：人物和光影极稳，但实际环绕弧度偏小（背景廊柱位移约10-15度，未达45度视角变化）
- **偏离原因**：人物与光影非常稳，但实际环绕弧度只有约 10°–15°，接近微动而非 45° 视角切换。
- **修正改法**：明确写出背景参照物（柱子/窗户/背景建筑）在画幅内横向位移至少半屏，防止模型为了锁人把微弧压成静态。

### #24 高速战斗360°环绕（High-Speed 360° Combat Orbit）
- **实测表现**：初版双人纯文生打斗后半段衣物串色/双剑漂移，且仅90-180度摆转
- **偏离原因**：纯文生双人高速打斗在后半段出现衣物串色与兵器漂移，且机位只做了约 90°–180° 摆转。
- **修正改法**：改单主体或挂参考图锁死人物造型与场景；6 秒单镜内改写「strictly unidirectional 180-degree half-arc orbit without reversing」（参考 #21/#22 实测 100% 稳定）。

### #32 垂直降落（Pedestal Down）
- **实测表现**：由烛台书桌垂直降落揭示桌底橘猫的方向准确，但过桌沿暗部遮挡约1.5秒（2.4s-3.7s偏黑，超1秒上限）
- **偏离原因**：垂直降落揭示桌底目标的方向准确，但经过厚木桌沿时的暗部遮挡约 1.5 秒（2.4s–3.7s 偏黑），超过 1 秒红线。
- **修正改法**：换薄桌沿或玻璃桌面，并在提示词写明「passes the table edge briskly in under 0.6 seconds with zero dark frame」。

### #46 低机位奔跑冲刺跟拍（Low-Angle Sprint Pursuit Track）
- **实测表现**：初版测试窄巷吸成正后追拍未保侧面平行（按红线换宽街立面写清90°侧影可修）
- **偏离原因**：放在窄巷里跑侧面冲刺跟拍，模型很容易被纵深透视吸偏成正后方追拍，丢失正侧面构图。
- **修正改法**：换成宽街、海岸公路或开阔墙面，并在提示词显式声明「strict 90-degree side profile parallel tracking, never drifting behind the runner」（参考 #14/#43 实测完全稳住）。

### #49 过肩行进对话跟拍（Over-the-Shoulder Walk-and-Talk）
- **实测表现**：双角色过肩构图稳、零换脸，但2.2s后人物基本站定交谈，缺少持续行进中的纵深跟拍位移
- **偏离原因**：双人过肩构图与人物一致性极稳，但 2.2 秒后两人基本停步交谈，缺少持续行走的纵深跟拍感。
- **修正改法**：删掉对话停顿类描写，改写为「both walk briskly forward without stopping from 0.0 s to 5.6 s as repeating background columns stream continuously backward」。

### #51 高速横甩揭示（Whip Pan Reveal）
- **实测表现**：初版测试6秒跨双光区往返两甩走成硬切感（按红线改单光区单向甩一次可修）
- **偏离原因**：6 秒内跨亮暗两个光区来回横甩两次，模型容易把第二甩生成生硬切镜感。
- **修正改法**：限定在同一光区单向甩一次，并明确写「single unidirectional whip pan with 0.6 s continuous horizontal motion blur smear, never whipping back」（参考 #52 单向纵甩实测无缝）。

### #57 动作顺势匹配切（Match-on-Action Move）
- **实测表现**：单人白衣舞棍动作连贯无穿帮，但机位基本停在原地广角，未做出贴身顺势甩跟/匹配动势
- **偏离原因**：单人动作连贯无穿帮，但机位停在原地广角观察，没有贴身顺着动作势能甩跟。
- **修正改法**：去掉广角全景词，改用「tight 50mm dynamic camera following the weapon/body arc closely into a matching kinetic push-in」。

### #83 无人机贴地掠飞（Low-Altitude Skim Flyover）
- **实测表现**：晨霞雪山与镜面湖光影极美，但贴水面高速掠飞的前进位移太弱，观感接近缓慢微推
- **偏离原因**：湖面与远山光影很美，但纯空旷水面缺少近景参照物，前进速度显得偏慢，观感接近缓慢微推。
- **修正改法**：在贴水前景加入低空掠过的芦苇、浮木、礁石或水花飞溅作为强流速参照，明确写「foreground reeds and water ripples blur rapidly past bottom frame」。

### #91 子弹时间凝滞环绕（Bullet-Time Frozen Orbit）
- **实测表现**：180度环绕与悬空雨滴极佳，但初版测试背景霓虹招牌现乱码字（按红线加禁字招牌词可修）
- **偏离原因**：180° 凝滞环绕与悬空雨滴效果惊艳，但背景都市霓虹招牌出现了乱码字。
- **修正改法**：删掉所有招牌/看板词，改写为无字彩色霓虹灯管、反光玻璃幕墙与雨滴光斑，并在提示词显式加上「zero text, no signboards, no lettering anywhere」。

### #99 低帧抽格情绪跟拍（Step-Printed Stutter Track）
- **实测表现**：王家卫式冷暖光雨夜情绪跟拍氛围极佳，但0-1.2s背景绿色店招偶现模糊乱码字且抽格拖影偏轻
- **偏离原因**：雨夜冷暖光氛围极佳，但 0–1.2s 背景绿色店招偶现模糊乱码字，且低帧抽格的拖影感偏轻。
- **修正改法**：将街景店招替换为纯色灯管、雨伞与车灯散景并加「zero text, no shop signs」，同时强化抽格描述为「heavy 6fps step-printed shutter drag with vivid trailing light streaks」。
