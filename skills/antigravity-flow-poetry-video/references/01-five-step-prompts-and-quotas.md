# 5 步完整提示词、Google Flow 点卡账单与古诗套用示范

---

## 一、Step 1：安装即梦 CLI 与定声音/节奏提示词

### 1.1 安装并授权免费即梦 CLI（发给 Antigravity）
```text
帮我检查一下电脑里有没有装即梦 CLI（支持配音和音乐生成的即梦画布 CLI / 官方即梦 CLI）。
没装的话按我现在的系统查一下官方最新方式，直接帮我装好并配好环境变量和 Skill。
装完发起登录授权，把链接或二维码发我，我用普通免费即梦账号登录完你帮我确认下是否成功。
```
> 提醒：装完务必在 Antigravity 里**新开一个对话**，新技能才能生效；普通免费即梦账号即可出配音与纯音乐，无需 VIP。

### 1.2 配音与纯音乐定长（含 0.92x + 留白技巧）
```text
请用即梦 CLI 处理下面这段逐字稿：【粘贴你的逐字稿】。
1. 从音色库里挑最贴合【你的风格，如古诗词意境 / 温暖治愈 / 故事旁白】的声音配音，要求有感情、有自然停顿；
2. 生成一首 70 秒左右的【纯乐器风格，如古琴洞箫 / 轻钢琴】纯音乐（不要带人声歌词）；
3. 如果直接念完语速太快，把语速微调到 0.92 倍保住原声质感，并在每段切换处垫出 1～2 秒安静留白，把总时长刚好控制在【1 分钟 05 秒】，全部下载到本地文件夹。
```

---

## 二、Step 2：6 版画风对比 & 中英文“自然电影感”万能生图提示词

![《春晓》5 种初始画风文字对比表](../assets/images/01-style-table.jpg)

![《春晓》同一瞬间 6 种画风实图对比盲选](../assets/images/02-6-styles-compare.jpg)

### 2.1 一句话生成 6 版画风让客户盲选
```text
我要做一个【你的主题】短片，请用同一个画面瞬间：【雨刚停，枝头两只小鸟，一只开口鸣叫，另一只侧头听】，帮我画 6 种不同画风给客户选：自然电影感、立体剪纸、透明水彩、二维动画电影、黑白木刻、新中式写意水墨。16:9 横屏，留出放字的空间，最后列一张表说明各版特点。
```

### 2.2 「自然电影感」中英双语万能提示词（替换主体词即出同款晨光+左侧留白）

- **中文版**：
```text
写实自然电影感摄影，16:9 横屏，35mm 电影镜头近景微距实拍。
《春晓》雨后初晴的江南清晨，一根挂满晶莹水珠的湿润粉白海棠花枝从画面右侧斜伸而出，两只黄绿色白眼圈绣眼鸟停在湿润枝头，右边一只仰头微张鸟喙清脆鸣叫，左边一只毛茸茸地侧头安静倾听。温暖柔和的金色晨光从左上方穿透带露嫩叶，照亮小鸟细腻绒羽边缘和水珠高光，背景是柔和的自然深绿虚化光斑。画面左侧预留大片干净的虚化留白，方便后期放竖排诗句。
自然纪录片级实拍质感，细腻自然光影与轻微胶片颗粒，无塑料感，无文字，无水印。
```

- **英文版（推荐，光影最稳）**：
```text
Photorealistic natural cinema still, 16:9 widescreen, shot on 35mm cinema macro lens with shallow depth of field. Early spring morning in Jiangnan right after rain stops. A dew-drenched pale pink crabapple blossom branch with wet green leaves and glistening raindrops extends diagonally from the right side of the frame. Two fluffy olive-green Japanese white-eye songbirds perch closely on the wet branch: the bird on the right lifts its head with beak open mid-chirp, while the bird on the left tilts its head gently listening. Soft warm golden morning sunlight filters from the upper left through wet foliage, rim-lighting the birds' delicate feathers and water droplets against a creamy deep-green natural bokeh background. Generous clean soft-focus negative space on the left side for vertical poetry text. Nature documentary realism, authentic optical bokeh, subtle film grain, no AI plastic gloss, no text, no watermark.
```

---

## 三、Step 3：5 幕 19 镜分镜骨架 & 防船只穿帮模板

- **第一幕《春晓》**：花瓣朝露微距 → 枝头双绣眼鸟特写 → 半开木窗中景 → 春晓庭院全景
- **第二幕《无题》**：深夜雨窗书房全景 → 窗边红烛半燃近景 → 红烛燃尽成灰微距
- **第三幕《月夜忆舍弟》**：湖畔秋芦白露近景 → 满月与黛瓦飞檐仰拍 → 老屋唯一暖灯木窗 → 故乡夜湖大远景
- **第四幕《雨霖铃》**：破晓垂柳岸与孤舟 → 岸边背影折柳送别、小舟离岸 → 晓风带露柳叶微距 → 岸边目送孤舟渐入青雾
- **第五幕《虞美人》**：烟雨临江古亭孤灯 → 古亭扶栏望水背影 → 贴水澎湃奔涌大江 → 高空万里春江大远景

```text
客户选了这张「自然电影感」风格。请你严格保持这张图的光影和写实质感，结合下面 5 段文案和配音时长，扩写成 19 张 16:9 写实分镜：
1. 每一幕内部要有微距、特写、中景、远景的景别切换，不要角度单一；
2. 保证连戏一致性（例如第 1/2/3/5 幕不要出现船，只有第 4 幕固定左岸同一艘旧木小舟）；
3. 画面预留干净留白，方便后期放字幕或诗句。
```

---

## 四、Step 4：Google Flow (`labs.google/fx/tools/flow`) 点卡表与批量出片技巧

![Google Flow Veo 3.1-Lite 设置面板](../assets/images/03-flow-settings.jpg)

![Google Flow 各会员等级点数与出片量对照](../assets/images/04-flow-quota-table.jpg)

| 会员等级 | 参考月费 | Flow 点数额度 | `Veo 3.1 - Lite` 单价 | 约可生成 8 秒视频量 |
| :--- | :---: | :--- | :---: | :--- |
| **免费版 (Free)** | `$0` | 每日 50 点数（次日清零） | `10 点 / 条` | **每天约 5 条** |
| **Google AI Plus** | `$4.99 / 月` | 每日 50 点 + 额外 `200 点/月` | `10 点 / 条` | 月额外约 `20` 条 |
| **Google AI Pro** | `$19.99 / 月` | 每日 50 点 + 额外 `1,000 点/月` | `10 点 / 条` | 月额外约 `100` 条 *(另享每日150张1K图)* |
| **Google AI Ultra (基础)** | `$99.99 / 月` | 每日 50 点 + 额外 `10,000 点/月` | **半价 `5 点 / 条`** | 月额外约 `2,000` 条 |
| **Google AI Ultra (高配)** | `$199.99 / 月` | 每日 50 点 + 额外 `25,000 点/月` | **半价 `5 点 / 条`** | 月额外约 `5,000` 条 |

![Google Flow 单首帧（只填开始、结束留空）设置截图](../assets/images/05-flow-single-start-frame.jpg)

![Google Flow 批量生成动态片段项目结果](../assets/images/06-flow-batch-results.jpg)

- **Flow 动态提示词示例（截图实录）**：`Static locked tripod 35mm film shot, willow twig waving gently in dawn breeze, wooden rowboat pushing smoothly off shore into misty river...`
- **批量运行指令**：
```text
分镜图已经拖进 Google Flow 的「上传的内容」了。请用 Veo 3.1 - Lite（16:9、720p、8 秒、x1）批量生成并下载到本地：
1. 优先只填「开始」单首帧、「结束」留空，只有极少数同机位简单推进或拉焦才用首尾帧；
2. 动作克制自然，不要满屏假花瓣雨、不要蜡烛冒浓烟、不要多飞进来无关生物；
3. 保留原生环境音。
```

---

## 五、换任何一首古诗：3 个现成改写套用示范

1. **换《枫桥夜泊》（婉约秋夜风）**：
   - 分镜：`岸边霜叶微距 → 乌篷船头渔火特写 → 寒山古寺与石桥中景 → 秋夜姑苏江面大远景`
   - 声音：删掉第 5 步鸟鸣加强轨，改为保留 Veo 原生江水声与隐约钟声；BGM 换低沉古琴或箫纯音乐。
2. **换《山居秋暝》（清幽山水风）**：
   - 分镜：`雨后青松水珠微距 → 清泉漫过溪石特写 → 月光穿过松林中景 → 暮色竹林山居远景`
   - 声音：改保留原生潺潺溪水声和松风声；BGM 换清亮古筝配竹笛纯音乐。
3. **换《望庐山瀑布》/《将进酒》（大气磅礴风）**：
   - 分镜：`峭壁水雾微距 → 奔流瀑布特写 → 云雾群山中景 → 高空俯拍千里山河大远景`
   - 声音：删鸟鸣轨，突出原生澎湃水声和山风；BGM 换带鼓点的国风纯器乐，镜头切换节奏略收紧。
