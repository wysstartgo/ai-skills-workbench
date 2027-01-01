# 开源实战文章与 7 支实测成片归档（@nanyuan0412 南鸢）

> **原帖出处**：[@nanyuan0412 南鸢 nuyoah](https://x.com/nanyuan0412/status/2136693407183487265)（发布于 2026-12-26 · 23.16 万浏览 / 2,080 点赞 / 2,931 收藏）
> **开源仓库**：[github.com/nuyoah-ai-works/kling45-anime-director](https://github.com/nuyoah-ai-works/kling45-anime-director)（v4.2.0 · MIT License）
> **核心理念**：“**80% 放权，20% 精雕**” · “**保住想象力最远的那一步**” · 默认无 BGM，用环境音、拟音和停顿带节奏。

![Kling 4.5 Preview 动漫导演 Skill 开源](../assets/images/00_cover.png)

---

## 一、7 支实测样片全景拆解（附高清剧照与本地离线 MP4 预览）

### 1.《终帧加冕》（2 分 25 秒原创跨画风长片）
- **创作背景**：测试可灵 4.5 Preview 跨多种画风长打戏能力（火柴人红黑原画 → 蓝漆泼墨 → 胶片格拆分 → 几何火焰 → 核爆 → 星空加冕）；复杂长片靠多轮抽卡迭代与连续导演规则串联，而非手搓几万字空模板。
- **本地预览视频**：[01_final_frame_coronation_145s.mp4](../assets/videos/01_final_frame_coronation_145s.mp4)（145.7s）

| 《终帧加冕》首帧原画 | 《终帧加冕》16 格跨画风分镜总览 |
|---|---|
| ![终帧加冕封面](../assets/images/01_final_frame_coronation_145s_poster.jpg) | ![终帧加冕16格总览](../assets/images/02_final_frame_coronation_16grid.jpg) |

---

### 2.《海笑了》（45 秒纯二维海上体术格斗 · 196 字无时间码极限范例）
- **为什么不到 200 字反而从头打到尾不滑 3D**：践行“**80% 放权，20% 精雕**”——常规追逐挥拳交给可灵 4.5 自主拆解，仅把最出彩的 20% 手绘形变与空间拉扯钉死。
- **本地预览视频**：[03_the_sea_smiled_45s.mp4](../assets/videos/03_the_sea_smiled_45s.mp4)（45.0s）

![海笑了封面](../assets/images/03_the_sea_smiled_45s_poster.jpg)

**实际投递的 196 字原版提示词（一字不差）**：
```text
剧场版级纯正日式2D手绘极限高能作画（2D Anime Sakuga），融合《乒乓》鱼眼透视、《灵能百分百》枯墨形变、《普罗米亚》几何色块。开场白衣男子一拳打歪黑衣女子的笑，脸颊挤扁回弹，四肢甩出扇形涂抹帧。两个人超级无敌巨帅的厮杀，有远程，有近战，不收尾，最后一秒也在战斗。贴身狂斗 → 震飞千米 → 隔海对轰 → Z 字闪现 → 零距离厮杀 → 再次拉开 → 毁灭斩 → 冲入爆炸继续死斗
```

---

### 3.《芙宁娜守护枫丹》（56 秒单首帧召唤物群战）
- **一句话自然委托示例**：
  ```text
  使用 $kling45-anime-director，用这张图做首帧拍 45 秒二维手绘战斗：灭城炮第一秒就轰到眼前，芙宁娜把时间按停一秒反挑回去，召唤孤心沙龙三小只合击反杀海上古神，不要 BGM，全片只要一句中文台词“安可！”。
  ```
- **导演破局点**：防止群战糊成一团蓝光水球——Skill 自动将孤心沙龙三位成员拆成**三种完全不同的传统二维画水方法**，并用 1 号九段精准分镜锁死接力切点与停时 1 秒反差。
- **本地预览视频**：[04_furina_fontaine_56s.mp4](../assets/videos/04_furina_fontaine_56s.mp4)（56.6s）

![芙宁娜守护枫丹封面](../assets/images/04_furina_fontaine_56s_poster.jpg)

---

### 4.《灰烬归炉 · 烈日连斩》（44 秒 30 镜 · 战损因果伏笔）
- **核心法则**：拒绝回合制放烟花——**“写打戏时，你自己就是摄影机；上一击留下的破损和痕迹，必须真正改变下一招的走向。”**
- **实测精度**：前半场玛薇卡护腕崩裂、驰轮车在魔龙肩头压出弯月金边胎印 → 后半场胎印翻起重铸无人灰车撞肩破防 → 终剑前切四格反色负片抽干杂音 → 回彩一记实音刺核；**前 21 个镜头的实际切点与提示词设计误差不超过 2 帧**。
- **本地预览视频**：[05_mavuika_obsidian_dragon_44s.mp4](../assets/videos/05_mavuika_obsidian_dragon_44s.mp4)（44.2s）

![灰烬归炉封面](../assets/images/05_mavuika_obsidian_dragon_44s_poster.jpg)

---

### 5.《纳西妲与魇虎 · 看这里哦》（45 秒 25 镜 · 顺着角色体态设计动作）
- **核心法则**：绝不让小女孩变莽夫硬碰硬。全程守住纳西妲约四头半的孩童体态，从秋千上够得着的小动作起笔，用植物生长的“生命覆写”化解黑晶巨兽蛮力。
- **本地预览视频**：[07_nahida_tiger_45s.mp4](../assets/videos/07_nahida_tiger_45s.mp4)（45.1s）

| 开场对角线险境首帧原图 | 45 秒成片定格 |
|---|---|
| ![纳西妲与魇虎首帧](../assets/images/06_nahida_tiger_first_frame.jpg) | ![纳西妲与魇虎成片](../assets/images/07_nahida_tiger_45s_poster.jpg) |

---

### 6.《宝可梦生死战》（40 秒幽暗岩窟非站桩野生搏杀）
- **核心法则**：拿掉回合制等待，走**立体纵深穿梭叠二维手绘特效**路线拍野生生物本能搏杀。注：公开仓库已彻底剥离所有私人 IP 与特定动画厂牌偏好，作为纯通用动漫导演底座不串味。
- **本地预览视频**：[08_pokemon_underground_40s.mp4](../assets/videos/08_pokemon_underground_40s.mp4)（40.2s）

![宝可梦生死战封面](../assets/images/08_pokemon_underground_40s_poster.jpg)

---

### 7.《让红》（45 秒老上美影风格木版年画小喜剧）
- **核心法则**：**能把打戏拍热闹是本事，能在该安静的地方忍住不塞东西，才算懂镜头。** Skill 默认不塞 BGM，靠环境音、器物拟音与停顿撑出幽默与诗意。
- **本地预览视频**：[09_yielding_red_woodblock_45s.mp4](../assets/videos/09_yielding_red_woodblock_45s.mp4)（45.0s）

![让红木版年画封面](../assets/images/09_yielding_red_woodblock_45s_poster.jpg)

---

## 二、文章精选 8 个可灵 4.5 Preview 高响应作画技法词

| 技法名称 | 英文专业术语 | 画面效果与适用时机 |
|---|---|---|
| **鬼影涂抹帧** | `Obake smear frames` | 中间帧舍弃解剖细节，将肢体兵器拉成宽幅扇形色块或流体弧线，极速挥击不僵硬 |
| **命中顿帧** | `hit-stop` | 接触点短暂咬住两帧，让碎石/衣带因惯性继续前冲，回速再炸开后果，拳拳到肉 |
| **金田透视** | `Kanada perspective 12mm–16mm` | 超广角贴近攻击端，前景拳峰/刀尖夸张占满半屏，后方躯干急剧收缩 |
| **全手绘背景旋转** | `Full hand-drawn background animation / Haikei Douga` | 整座街道、鸟居或石柱走廊的透视网格随高速环绕镜头逐帧旋转倾斜，告别死背景平移 |
| **纯黑白正反反转冲击帧** | `Stark black-and-white inverted sumi-ink impact frames` | 致命一击刹那剥离全部色彩，爆闪 2–4 帧白底黑墨剪影与黑底刺白放射裂纹 |
| **核爆前死寂负片帧** | `0.3s negative-film dead-silence freeze frame` | 爆发前切 0.3 秒反色负片定格并抽空全部声音，把下一帧爆炸的视听反差拉满 |
| **屏幕空间平面纹样映射** | `Screen-space unlit washi/ukiyo-e pattern mapping` | 服饰或火焰上的和纸金箔纹样锁在二维平面不随透视变形，移动时呈浮世绘/剪纸滑移感 |
| **异质混合帧率同框** | `24fps 3D camera gliding around 12fps stepped characters` | 虚拟摄影机 24fps 丝滑高速环绕，主体角色保持一拍二/一拍三硬朗抽帧顿挫感 |

---

## 三、配套速查：15 秒纯文生剧本故事流范例《旧绸伞铺》与 MJ v9 剧场版前缀

- **九段精准分镜完整规范**：见 [九段与 CUT](nine-sections.md)
- **剧本故事流完整规范与《旧绸伞铺》**：见 [统一故事流](story-flow.md)
- **Midjourney v9 (`--raw --v 9`) 剧场版首帧推荐前缀**：见 [推荐首帧画风前缀](mj-style-lock.md)，配合本地组装与单检脚本 `scripts/check_mj_first_frame.py`。

---

## 四、片场实测边界提示（避免踩坑）

1. **选对赛道**：当前可灵 4.5 Preview 最强项在**二维手绘、2.5D 跨媒介美术片与高张力动作戏**；在缺乏多张人物参考图锁脸与干声参考的前提下，**避免硬撞真人近景细腻微表情室内对手戏**。
2. **仅编译与校验，不代生成扣费**：本 Skill 及 12 支 `scripts/*.py` 工具全部离线纯标准库运行，不会联网提交生成任务或消耗积分。
3. **复杂长片工作流**：超过 45 秒的宏大短片（如《终帧加冕》）需拆段并结合多轮抽卡与 `scripts/check_kling45_anime_prompt.py` 校验迭代。
