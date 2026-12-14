# 双路线制作角色 IP：三图矢量纸偶 vs 整图高保真纸偶

纸上剧场提供两条成熟的角色制作路线——**路线 A（三图切分描矢量，兼容全部 5 种画风）**适合安徒生宇宙及通用彩纸 IP；**路线 B（整图保细节 + 独立手臂 + 换脸表情）**适合日系 Q 版立绘等光泽/渐变丰富、要求与原画一模一样的专属 IP（如「鲸鱼娘」）。

## 前置准备
- `codex` CLI 已安装并在 `PATH` 中（使用模型 `gpt-6-astra`）；
- 本地 `5183` 与 `5184` 服务运行中（`npm start`）；
- 先在 `universe/briefs/<id>.md` 写好角色文字描述。

---

## 路线 A：三图矢量纸偶（支持 5 种画风切换）

![小美人鱼三张图生成流程：参考图、零件图、六表情图](../assets/images/03-mermaid-three-sheets.jpg)

### 第 1 步：用模板生成三张图
从 `references/prompts/` 复制对应模板，替换 `{{...}}` 占位符后存为 `refs/<id>-1.md`、`-2.md`、`-3.md`，在 `refs/` 目录调用 Codex 执行：

```sh
cd refs
codex exec -C . --skip-git-repo-check --approve-for-me -m gpt-6-astra -o last-message.md [-i 附图] - < <id>-1.md
```

1. **参考图 `refs/<id>-ref.png`**（模板：[prompts/1-reference.md](prompts/1-reference.md)）
   - 尺寸约 `1024×1536`，暖米色纯底 `#efe6d3`，正面全身站直、淡淡微笑（不要哭或受伤态）。
   - 要和库里已有角色像“一家人”时，填充 `{{同一套画法}}` 并通过 `-i refs/mermaid-g-ref.png` 或 `-i refs/prince-g-ref.png` 附上老角色参考图。
2. **零件图 `refs/<id>-parts.png`**（人形模板：[prompts/2-parts-humanoid.md](prompts/2-parts-humanoid.md) ｜ 鱼尾模板：[prompts/2-parts-fishtail.md](prompts/2-parts-fishtail.md)）
   - 尺寸约 `1536×1024`，`-i <id>-ref.png`。
   - 零件必须**整齐两排、互不接触（间隔 ≥50px）、被遮挡的圆肩头和光头额头必须画完整**；无头饰时删掉 `{{头饰}}` 行并顺延编号。
3. **表情图 `refs/<id>-faces.png`**（模板：[prompts/3-faces.md](prompts/3-faces.md)）
   - `-i <id>-parts.png`，两行三列共 **6 个光头**（平常、开心、惊讶 / 难过、害羞、闭眼），间距 ≥60px，除五官外尺寸、轮廓、肤色必须完全一致。

**每张图必用读图工具逐项验收**（不符则改请求重发，**同图最多重发 2 次**）：
- 参考图：逐条核对文字描述；
- 零件图：件数对不对、是否整齐两排、是否粘连、遮挡处是否补全、有无刘海；
- 表情图：是否两行三列六个头、除表情外是否完全一致。

### 第 2 步：自动切分、矢量描边与骨骼装配

```sh
node tools/import-character.mjs <id> \
  --parts refs/<id>-parts.png \
  --faces refs/<id>-faces.png \
  --name <中文名> \
  --skeleton humanoid|fishtail \
  [--no-back-hair]
```

- 零件图没有后发时加 `--no-back-hair`；
- 生成 `tools/paper/cast/<id>.mjs` 与切块校验图 `shots/import-<id>.png`。

### 第 3 步：生成设定图并用 `NUDGE` 精调（最多改两轮）

```sh
node tools/sheet.mjs <id>
```

打开 `shots/sheet-<id>-paper.png` 对照参考图。默认只做通用对齐，微调只需编辑角色文件中的 `NUDGE` 常量（重跑 `import-character` 时该行会自动保留）：

```js
const NUDGE = {
  headpiece: { at: [88, 64], scale: 0.62, turn: -12 },
  // 可选 about: [x, y] 指定旋转/缩放中心；scale 可传单数或 [横, 竖]
};
```

- **可用零件名**：`headpiece`、`hairFront`、`hairBack`、`head`（对 `head` 的调整同步作用于 6 张表情）、`torso`、`upperBack`、`foreBack`（画面左侧手臂）、`upperFront`、`foreFront`（画面右侧手臂）；人形腿为 `thighBack`、`shinBack`、`thighFront`、`shinFront`；鱼尾为 `tail1`、`tail2`、`fin`。
- **最常见必调项**：刘海盖住眼睛时，调小 `hairFront.at[1]` 往上挪（必要时略缩小 `scale`），直到两只眼睛完整露出。

![《冰雪女王》4个新角色设定图：格尔达、加伊、冰雪女王、强盗小姑娘](../assets/images/05-snow-queen-4-sheets.jpg)

### 第 4 步：10 秒试戏验证
照 `universe/films/gen-test.mjs` 写 `universe/films/<id>-test.mjs`（一个场景约 10 秒：出场、挥手、切换 2–3 个表情；标准大小不写 `scale` 默认 `0.64`，约 570 单位高），抽帧检查比例与动作：

```sh
node tools/stills.mjs <id>-test paper <id>-test 2 5 8
```

---

## 路线 B：整图高保真 IP 纸偶（如「鲸鱼娘」）

当原画包含细腻渐变、高光或日系 Q 版立绘质感（描成纯色矢量会丢神韵）时，改用整图路线：**保留参考图本身作身体，只单独拆出可动双臂，并在同一张原图上局部改出 5 个表情**。特点：长相 100% 还原原画，手臂/表情/跳/晃/走位全可演（头与腿不单独动），固定彩纸画风；同时同一套 IP 设定可两用——**动漫版做头像/海报/周边，纸偶版进剧场演故事**。

![原创整图 IP 设定图：鲸鱼娘（整图·生成、独立双臂与6表情）](../assets/images/08-whale-girl-picture-ip.jpg)

### 4 步落地流程
1. **做好最终参考图**：`refs/<id>-ref.png`（可先画日系 Q 版立绘定造型，再转画彩纸版作为剧场参考图）。
2. **用 3 套模板在 `refs/` 下依次生图**：
   - 去手臂身体图（模板：[prompts/4-picture-noarms.md](prompts/4-picture-noarms.md)，`-i <id>-ref.png`）→ `refs/<id>-noarms.png`；
   - 四段手臂零件图（模板：[prompts/5-picture-arms.md](prompts/5-picture-arms.md)，`-i <id>-ref.png -i <id>-noarms.png`）→ `refs/<id>-arms.png`；
   - 五张表情图（模板：[prompts/6-picture-face.md](prompts/6-picture-face.md)，`-i <id>-noarms.png`）→ 分别生成 `happy`、`surprised`、`sad`、`shy`、`closed` 五张 `refs/<id>-face-<表情>.png`。
3. **在 `noarms` 图上量取 3 组像素坐标并写入 `refs/<id>-picture.json`**：
   - `shoulders`：左右肩中心坐标 `[[lx, ly], [rx, ry]]`；
   - `arm_length`：肩到指尖像素长度；
   - `face`：包裹双眼的脸部椭圆 `[cx, cy, rx, ry]`。
   ```json
   {
     "id": "whale-girl-g",
     "name": "鲸鱼娘",
     "body": "refs/whale-girl-g-noarms.png",
     "arms": "refs/whale-girl-g-arms.png",
     "faces": {
       "happy": "refs/whale-girl-g-face-happy.png",
       "surprised": "refs/whale-girl-g-face-surprised.png",
       "sad": "refs/whale-girl-g-face-sad.png",
       "shy": "refs/whale-girl-g-face-shy.png",
       "closed": "refs/whale-girl-g-face-closed.png"
     },
     "shoulders": [[360, 790], [664, 790]],
     "arm_length": 280,
     "face": [512, 560, 220, 140]
   }
   ```
4. **一键生成并验收**：
   ```sh
   python3 tools/picture-character.py refs/<id>-picture.json
   node tools/sheet.mjs <id>
   ```
   脚本会自动将 5 张表情图与身体对齐再裁剪换脸并打印偏移量。手臂偏短或偏里改 `shoulders`/`arm_length` 重跑；需自然微张手臂时用 `NUDGE` 给上臂与前臂加相同 `turn` 并设 `about` 为肩膀转轴。

### 角色制作红线
- 绝不手写 SVG 替代生成路线，不改 `tools/import-character.mjs`、播放器或导演程序；
- 除路线 B 整图做法外，角色 `.mjs` 文件内禁止嵌入位图，只能存纯形状与颜色。
