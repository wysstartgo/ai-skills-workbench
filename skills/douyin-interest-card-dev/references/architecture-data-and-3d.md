# 架构原理、工程目录、数据契约、3D 与素材联动规范

本文档系统整理《抖音兴趣卡开发全流程》第 01–07 节的底层工程架构、云端沙箱机制、目录边界、接口契约、组件限制、`@open-dy/threejs` 3D 避坑、`reply` 素材流水线与卡面到落地页的无缝衔接方案。

![抖音兴趣卡开发全流程封面](../assets/images/02-cover-full-dev-workflow.jpg)

## 目录

- [一、兴趣卡四部分架构](#一兴趣卡四部分架构)
- [二、本地改代码 + 云端沙箱运行机制](#二本地改代码--云端沙箱运行机制)
- [三、真实工程目录结构与禁改红线](#三真实工程目录结构与禁改红线)
- [四、统一数据接口契约（/api/dy_card/data）](#四统一数据接口契约apidy_carddata)
- [五、卡面组件白名单、交互限制与审核聚焦点](#五卡面组件白名单交互限制与审核聚焦点)
- [六、接入 3D（@open-dy/threejs）的两个核心大坑](#六接入-3dopen-dythreejs的两个核心大坑)
- [七、平台素材流水线（reply）与 feed-card.json 外壳配置](#七平台素材流水线reply与-feed-cardjson-外壳配置)
- [八、卡面与落地页的连贯传参衔接](#八卡面与落地页的连贯传参衔接)

---

## 一、兴趣卡四部分架构

在抖音信息流刷到的一张完整兴趣卡，底层拆分为四个职责清晰的部分（实战项目核心业务代码合计约 1,900+ 行）：

![一张兴趣卡 = 外壳 + 卡面 + 落地页 + 服务端](../assets/images/09-arch-four-parts.jpg)

1. **外壳（`feed/feed-card.json`）**：顶部标题、底部按钮文案、9:16 背景图、背景音乐与落地页分享链接。全部由抖音原生绘制，开发者只能在配置文件里填字段。
2. **卡面（`opencard/`）**：信息流中间可点击的互动区域，运行约束最严格——**只能点、不能滚、不能拖**。
3. **落地页（`src/`）**：点底部按钮或卡内跳转按钮进入的抖音小程序；允许上下滑动、支持 Tailwind CSS，但按钮和输入框须使用平台 UI 组件库，且**必须接住卡面玩出的结果**。
4. **服务端（`server/`，NestJS）**：卡面和落地页共用后端，例如固定卡面接口 `/api/dy_card/data` 与落地页自定义接口 `/api/firewood/guide`，两者读取同一份服务端配置文件，保证数值、木头种类、配色与文案永远一致。

> **硬性要求**：卡面和落地页必须成对提交，缺一不可。对照实物界面的边界切分可回看 [V1 整卡外壳与卡面示例](../assets/images/06-v1-full-card-shell-vs-canvas.png)。

---

## 二、本地改代码 + 云端沙箱运行机制

这是抖音兴趣卡区别于常规前端项目的最大特征：**代码拉到本地编辑，但本地不装依赖、不起服务、不跑构建，所有依赖安装、服务启动、校验、截图与打包都在平台的云端沙箱执行。**

![代码在本地改，跑在云端沙箱里](../assets/images/10-cloud-sandbox-cli-loop.jpg)

本地改完代码后，通过 `push` 同步至云端沙箱：

```bash
interest-card-cli push --message "写入设计稿"
```

### 沙箱运行 4 个关键机制

1. **版本递增**：每次包含实质改动的 `push` 都会在沙箱沉淀一个新代码版本（`V1`、`V2`……直至提交时的 `V14` 等）。
2. **双向同步**：`push` 是**双向的**——平台 Agent 通过 `reply` 修改过的文件（如写入 `BgMusicUrl`、背景图或 `PageURL`），会在下一次 `push` 时自动拉回本地，务必核对 diff。
3. **自动休眠**：云端沙箱闲置约 **1 小时**会自动休眠，下一条命令唤醒时需要多等几十秒，属正常现象。
4. **统一指令闭环**：装依赖、重启服务、校验、截图全靠命令行发往沙箱执行，完整流水线如下：

```text
create --blank → pull → 改代码 → push → verify → browser 截图 → preview 真机 → publish check → publish submit
```

---

## 三、真实工程目录结构与禁改红线

技术栈固定为 **Taro + React（前端）+ NestJS（服务端）**。`pull` 下来的工程真实结构如下：

![雪夜劈柴真实工程目录树](../assets/images/11-project-directory-tree.jpg)

```text
雪夜劈柴/
├── opencard/                             # 卡面（Taro + React）
│   ├── src/pages/index/                  # 卡面首页（界面只写在 opencard/src/ 里）
│   ├── src/lib/firewood-scene.ts         # 3D 场景逻辑示例（959 行）
│   └── card-data/types.ts                # 卡片数据类型定义（必须最先写！）
├── src/                                  # 落地页（抖音小程序）
│   └── pages/index/index.tsx             # 落地页首页
├── server/                               # 服务端（NestJS，卡面与落地页共用）
│   ├── src/card-data/                    # 固定接口 /api/dy_card/data
│   └── src/firewood/firewood.config.ts   # 单一配置源：木头、配色、文案
├── feed/feed-card.json                   # 卡片外壳配置：标题、按钮、背景图、音乐、落地页链
├── DESIGN.md                             # 设计稿（视觉效果以它为准）
├── .dycard/                              # 【禁改】CLI 工具内部目录，截图与预览二维码落在此处
├── scripts/                              # 【禁改】打包与校验脚本，修改后 push 会被直接拒绝
└── .claude/ .cursor/ .trae/ ...          # 平台内置的各家 AI 开发规范 Skill（动工前先读）
```

> **开发前必读**：模板已为各主流 AI 工具目录（`.claude/`、`.cursor/`、`.trae/` 等）内置官方开发规范，明确了卡面写法、审核重点与 3D 接入约束；写任何业务代码前应先读取并严守规范，绝对不要修改 `scripts/` 或 `.dycard/`。

---

## 四、统一数据接口契约（`/api/dy_card/data`）

卡面的文案、配置、数值参数**不能在前端写死**，必须从服务端固定接口 `/api/dy_card/data` 获取。

### 接口响应结构

```ts
interface DyCardApiResponse {
  success: boolean;
  data: string;      // JSON.stringify(CardData)
  message?: string;
}
```

解析后的 `CardData` 包含三个核心字段：
1. `contractVersion`：数据契约版本号；
2. `displayMode`：初始展示视图；
3. `views`：所有视图所需数据——**包括用户点击后才弹出的结果或次级视图**。

### 开发顺序与单一配置源实践

- **严格开发顺序**：① 先写 `opencard/card-data/types.ts` 定义类型 → ② 服务端按类型组装 `/api/dy_card/data` → ③ 卡面使用模板自带数据读取方法消费（平台已提前注入则直读，未注入再走网络请求）。
- **卡面与落地页共享同一份服务端配置**（如 `server/src/firewood/firewood.config.ts`），确保两端的数值、配色、文案永远对得上。示例配置：

```ts
const WOOD_TYPES = [
  { id: 'pine',  name: '松木',   weight: 60, bark: '#8A5A36' /* ... */ },
  { id: 'birch', name: '桦木',   weight: 30, bark: '#E4DDD0' /* ... */ },
  { id: 'gold',  name: '金纹木', weight: 10, bark: '#B77A2A' /* ... */ },
];
```

### 四条强制数据规矩

1. **禁止多开读接口**：点击后才展示的内容也必须提前打进 `views`，不允许为卡面再开第二个 GET 取数接口。
2. **读写分离**：提交、保存等写入动作，必须走另外单独的 `POST` 接口。
3. **禁止失败兜底假数据**：接口异常时必须如实返回失败，绝不允许前端 Mock 假数据冒充成功。
4. **禁止调用外网公开接口**：只能请求自己工程内的服务端接口，天气、股票行情等外部公开 API 一律禁止。

---

## 五、卡面组件白名单、交互限制与审核聚焦点

### 组件与样式白/黑名单

- **仅允许导入**：`@tarojs/components` 白名单组件——`View`、`Text`、`Image`、`Button`、`Canvas`、`Swiper`。
- **明确禁用**：
  1. `ScrollView`、`WebView`、`iframe`；
  2. 任何原生 HTML 标签（`div`、`img`、`svg` 等）；
  3. `.svg` 矢量图片文件；
  4. 卡面内禁用 Tailwind CSS 与 `@media` 媒体查询（样式只能写在普通 CSS 文件里）。

### 交互与外壳边界限制

1. **只支持点击**：拖拽、滑动、手势跟随、长按全部禁止，连 `onTouchMove` 都不能写。
   - *实战替代思路*：参考原稿里原本设计「拖着木头转一圈再劈」，受限后改为**每劈一刀，木头自动旋转一个角度**。
2. **禁止竖向滚动**：内容放不下就做减法，或者改成分页/切视图/移入落地页。
3. **禁止重复造外壳**：顶部标题与底部主按钮由抖音原生绘制，卡面里不能自己再画一套。
4. **禁止自塞音频播放器**：背景音乐只能配在 `feed/feed-card.json`，卡面内不可自建音乐播放器。

### 审核重点盯防的 6 类问题

1. 点了没反应；
2. 标题/引导文案与实际体验不符；
3. 刚进入卡片就未经交互直接给出结果；
4. 图片拉伸变形；
5. 页面元素贴边或超出安全框；
6. 落地页内容与卡面交互结果对不上。

---

## 六、接入 3D（`@open-dy/threejs`）的两个核心大坑

实战第二版「雪夜劈柴」采用 3D 场景实现「点哪劈哪、木头顺落点裂成两半」的解压体验（[见 V2 3D 成品图](../assets/images/07-v2-3d-tap-to-split-card.png)）。

### 正确装包方式

必须使用平台专供的 `@open-dy/threejs`（基于 Three.js `0.160.1`），**绝不能装浏览器版 `three`**；通过 CLI 命令发给云端沙箱安装：

```bash
interest-card-cli deps add "@open-dy/threejs@latest" --target opencard
```

### 大坑 1：`<Canvas>` 必须从第 1 帧就存在于页面上

- **错误写法**：把 `<Canvas>` 放进「等数据加载完再渲染」的条件分支里，或用 `display: none` 隐藏。
- **后果**：底层查不到画布节点，3D 场景起不来，**且完全不报错，直接白屏**。
- **正确做法**：
  - `<Canvas>` 从第一帧就挂载渲染；加载中、报错提示做成**浮层覆盖在画布上方**。
  - 等 **3 个条件全部就绪**后再初始化 3D 场景：**① 页面 ready、② 拿到平台实例、③ 拿到卡片数据**。

### 大坑 2：触摸事件只转发 3 个，必须加 12px 防滑屏误触

- 平台向卡面 3D 画布仅转发 **`touchstart`**、**`touchend`**、**`touchcancel`** 三个事件，没有移动事件。
- 卡片嵌在上下滑的抖音视频流里，用户滑走视频同样会触发按下与抬起。必须用位移阈值过滤滑屏手势：

```ts
const TAP_SLOP_PX = 12;
if (dx * dx + dy * dy > TAP_SLOP_PX * TAP_SLOP_PX) return;
```

- 判定为有效点击后，直接用标准 Three.js `Raycaster` 计算点击落点与被击中木块。

### 程序化像素贴图技巧

树皮、年轮、底桩、雪地等材质贴图可以全部用代码现场计算像素生成，不依赖任何外部图片文件：
- 省去反复找平台上传/回填素材 URL 的等待耗时；
- 贴图主色直接读取服务端配置（如松木 `#8A5A36` / 桦木 `#E4DDD0` / 金纹木 `#B77A2A`），实现视觉与配置动态同步。
- 参考规模：完整 3D 场景逻辑单文件 `opencard/src/lib/firewood-scene.ts` 约 959 行。

---

## 七、平台素材流水线（`reply`）与 `feed-card.json` 外壳配置

卡面和外壳中用到的所有图片、音乐、音效与落地页链接，**必须使用抖音平台托管地址**；本地相对路径、外站链接、带时效参数的临时链接全部无效。

### 使用 `interest-card-cli reply` 调用平台 Agent

```bash
interest-card-cli reply "按配乐说明生成背景音乐，写进 BgMusicUrl，不要改别的" --json
```

真实返回结构如下：

![reply 命令生成背景音乐的真实 JSON 返回结果](../assets/images/12-reply-command-json-output.jpg)

```json
{
  "ok": true,
  "command": "card-reply",
  "data": {
    "status": "finished",
    "reply": "背景音乐「雪夜劈柴」已按配乐说明生成成功（纯器乐、无歌词），并已写入卡片配置的 BgMusicUrl 字段：\n- 曲名：雪夜劈柴\n- 音乐地址：https://lf-aihub.douyinvod.com/obj/.../xxx.mp3\n- 已回读确认：仅更新了 BgMusicUrl 一个字段，其余配置均保持原样"
  }
}
```

### 必须交由平台 Agent 完成的 4 类素材

1. **9:16 整卡背景图（`CardBackgroundUrl`）**：底部要被平台按钮压住，下半截必须平滑过渡为纯色。标准四步流程：**① 先出 16:9 横图 → ② 取主色 → ③ 拼接过渡为 9:16 竖图 → ④ 上传回填**（后三步必须交给平台跑）。
2. **背景音乐（`BgMusicUrl` + `BgmConfig`）**：按主题生成纯器乐（无歌词），写入配置并设定播放策略——自动播放、进入落地页暂停、卡内播放其他音效时压低 BGM 至 20% 音量。
3. **落地页分享链接（`ContentInfoList[].PageURL`）**：本地无法构造，必须让平台生成；该字段留空连 `verify` 都无法通过。
4. **图标与本地音效**：图标可直接让平台生成；本地制作好的音效（如 `chop.wav`、`miss.wav`）放进待传目录 `upload-assets/`，通过 `reply` 指令让平台上传并仅返回 https 地址。

### `reply` 防跑偏经验（必遵守）

- **一条 `reply` 只办一件事**（一次塞多个需求会让平台 Agent 空转很久；单次 `reply` 通常也需等几分钟）。
- 明确写清 **「不要改任何文件」** 或限定 **「仅写入 XX 一个字段，不要改别的」**，并约束完成后只回复哪几项。
- 平台在沙箱改完的文件，通过下一次双向 `push` 拉回本地后，**务必检查 diff 确认未误改其他代码或配置**。

### `feed/feed-card.json` 完整核心 Schema

![feed/feed-card.json 外壳核心配置字段](../assets/images/13-feed-card-json-schema.jpg)

```json
{
  "AppID": "ttxxxxxxxx",
  "CardBackgroundUrl": "https://lf-aihub.douyinpic.com/obj/.../xxx.png",
  "BgMusicUrl": "https://lf-aihub.douyinvod.com/obj/.../xxx.mp3",
  "BgmConfig": {
    "auto_play": true,
    "landing_behavior": "pause",
    "bgm_ducking_volume": 0.2
  },
  "Button": "看柴火垛",
  "RecommendReasonPrefix": "雪夜",
  "RecommendReasonSuffix": "点斧劈柴",
  "ContentInfoList": [
    {
      "PageIndex": "pages/index/index",
      "PageURL": "https://m.zjbyte.net/share/douyin/?token=xxx"
    }
  ]
}
```

- `RecommendReasonPrefix` + `RecommendReasonSuffix` 共同组成信息流卡片顶部的展示标题。
- `BgmConfig`：
  - `auto_play: true`：自动播放；
  - `landing_behavior: "pause"`：进入落地页自动暂停；
  - `bgm_ducking_volume: 0.2`：卡内有其他音效时自动将 BGM 压低到两成音量。

---

## 八、卡面与落地页的连贯传参衔接

审核明确要求：**落地页必须延续用户在卡面上的操作结果，不得让用户进入后重新开始。**

### 突破平台默认按钮无参限制的方案

平台外壳底部的默认按钮（`Button`）点击后只能跳转到落地页首页，**无法携带运行时参数**。标准工程解法是**在卡面内部额外做一个结果承接按钮**（例如「把这 4 块码进柴火垛」），点击时调用 `navigateToMiniProgram` 手动把本局数据拼进路径参数：

```ts
navigateToMiniProgram(taro, {
  path: `pages/index/index?n=${pieces}&k=${chops}&t=${sessionStart}`,
});
```

- `n`：本次砍下的柴火数；
- `k`：挥斧次数；
- `t`：本局开始时间戳（`sessionStart`）。

### 落地页三级渲染与幂等去重策略

1. **带参进入**：首屏立即展示本局战绩（[见落地页三屏效果](../assets/images/08-landing-page-3screens.jpg)），并用 `t`（开始时间戳）做幂等去重——**同一局反复点进落地页多次，也只计入一次历史记录**。
2. **无参进入**（例如用户直接点了平台底部默认按钮）：自动读取并展示手机本地最近一次游玩记录。
3. **无历史记录**：渲染清晰的空状态引导。

### 落地页存储与样式规范

- **本地存储 vs 数据库**：若只需轻量体验，记录可存手机本地并在界面诚实提示「记录只存在这台手机上」；代价是换机后记录丢失，如需跨设备同步则需接入服务端数据库。
- **样式与组件规范**：落地页与卡面采用两套规则——落地页**支持上下滚动、支持 Tailwind CSS**，但**按钮和输入框必须使用平台提供的 UI 组件库**。
