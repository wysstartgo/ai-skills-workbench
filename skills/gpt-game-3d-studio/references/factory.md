# 7.0 本地生产线

## 谁做创意，谁执行

由当前 GPT 会话担任编剧与制作人，理解用户要求、编排关卡并改写所需代码。Python 不调用隐藏模型。它负责确定性生产和测试。支持[连续飞行与自定义决策图](director7.md)。同时保留[三种技术示例](scenarios.md)，分别覆盖快艇换道、回合对战和资源经营。其他操作机制应走[通用路径](director5.md)。

准备 Python 3.9+、Pillow 10+、NumPy、Node.js 18+、Playwright 与可运行的 Chromium。拍片需 FFmpeg，支持系统命令、STUDIO_FFMPEG 或 imageio-ffmpeg。Three.js 与 GLTFLoader、MeshoptDecoder、SkeletonUtils 已内嵌，正式游戏在支持 WebGL 2 的浏览器直接打开，无需服务端。doctor 与 replay 可按需设置 STUDIO_CHROME 和 STUDIO_PLAYWRIGHT。pilot 在 macOS 尝试本地 Playwright 浏览器缓存，默认请求 Metal。运行环境不支持时指定 STUDIO_METAL=0。

## 安装和诊断

使用用户已安装的技能目录作为 S。从同一工作目录执行所有操作。先运行 `python3 "$S/scripts/setup_studio.py"`。若缺依赖且允许下载，运行 `python3 "$S/scripts/setup_studio.py" --install` 在当前目录的 .studio-runtime 下安装 Python 依赖和 Playwright，并由 Playwright 安装 Chromium。指定 STUDIO_CHROME 时复用已有浏览器。之后在 macOS 或 Linux 使用 `. .studio-runtime/bin/activate`，或直接用脚本报告的 Python 路径。不要把 .studio-runtime 加入公开仓库。

- 离线环境可以使用现有虚拟环境和本地 Playwright。缺浏览器时配置 STUDIO_CHROME，缺模块时配置 STUDIO_PLAYWRIGHT 为模块入口路径。doctor 检查文件，真实 WebGL 能力用试跑验证。
- 缺 FFmpeg 时可运行 --game-only 先测玩法，补齐编码器后再做影片。缺少专用插件不影响程序化样例。付费工具不得自动降级成另一个收费接口。
- 失败时看 pipeline.json、候选目录下的 pilot.json 或 filming.json 与 failure.png。重试优先 run 现有项目；若脚本变更、输入改变或证据过期，重新构建。

## 正常使用

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/gpt-game-3d-studio"
python3 "$S/scripts/studio.py" doctor
python3 "$S/scripts/factory.py" init ./demo
```

制作正式作品时，先按[实机对照流程](cinematic.md)把目标图保存成 demo/art-target.png。改动该文件会引发重建。生成的 art-review.jpg 只进入本地验收与复核包。没有目标图时允许试跑，正式验收会拒绝该版本。

GPT 随后编辑 demo/brief.json，保留原始 idea，写独立标题、每幕冲突和反馈，按玩法编地图。模板默认三幕。把需要替换的文件从技能 assets/scenarios 复制到 demo/src，支持 scenario.html、scenario.js。不要直接改已安装的模板。按需把已授权原创音轨放在项目根目录 score.mp3，文件会随离线包传播。无音轨时预告静音。可另放仅用于成片的 trailer.mp3。由 Sound 创作时单独保留原音和续作文件，只将处理后的音乐放入包。素材见[外部模型](assets5.md)。

```sh
python3 "$S/scripts/factory.py" run ./demo
# 依照 gate5.md 完成首评与独立复核后再执行下列命令
python3 "$S/scripts/factory.py" approve ./demo
python3 "$S/scripts/factory.py" verify ./demo
python3 "$S/scripts/factory.py" status ./demo
```

无创意和类型参数时演示 garden。--idea 按动作词匹配 flight、slalom、duel 或 garden，保留原话，提取书名号内标题并生成路线。--genre 可显式指定。离散示例的 --chapters 支持 1 到 9 关。flight 为连续三章。--game-only 用于先测玩法，后续 run 去掉此项即可拍摄。

```sh
python3 "$S/scripts/factory.py" create ./variant --genre slalom --idea '《潮汐》穿过礁石寻找航道' --chapters 3 --game-only
```

## 关卡与模型

按[三种机制](scenarios.md)编写 sequence 和 goal。求解器必须找到成功与失败路径，无解时回到设计修改，避免放宽验收。seconds 取 3–120 秒，须容纳操作及尾帧。外部 GLB 用[与玩法匹配的插槽](assets5.md)接入。修改机制时同步更新独立 Python 预期状态、交互和拍摄逻辑。

## 运行、调优和交付

pipeline.json 跟踪 plan → build → playtest → vision → tune / film → package → review → delivery。budget.attempts 默认 2、最高 5，控制构建尝试次数。maxMinutes 限制单次运行启动测试和拍摄子进程的时间，不含所有 Python 检查。targetP95 以毫秒计。超过时自动下调渲染比例和阴影分辨率，全场异常偏亮或偏暗时调整曝光。每次重新构建、回放、复查。不可修复时读失败记录，修改项目输入后再跑。不要自动抬高预算。对其他创意问题由 GPT 查图、改设计并复验。

flight.mjs 的连续输入与拍摄见[飞行预告](director7.md)。以下为离散玩法。pilot.mjs 在独立浏览器上下文中用真实按键回放主路线、替代路线和失败分支，检查状态、暂停、重试、撤销、重开与触屏控件。differentInputs 仅表示操作序列不同。慢帧数据来自自动化环境，另需在目标设备上复测。

拍摄按求解路线固定 24 fps，取景点按得分和过关事件计算，机位含远景、跟拍和靠近。生成镜头表并复跑真实按键，隐藏 HUD，片尾展示标题。默认 filmHeight 为 1080，也可选 720。可选 trailer.mp3 用于独立混音，否则循环 score.mp3 并淡出。默认制作实机短片，不会自动混入全部游戏音效。检查 film.json 的切点、静帧和曝光警告，抽帧看主体，快动作逐帧复查。音乐节拍有要求时需按实际音轨调整镜头表或另剪。

输入带指纹。中断后在同一目录运行 run。拍摄阶段可校验 tested.json 复用已通过的构建，未完成测试会消耗新的构建尝试。完整版本用 manifest.json 校验。自动构建后 candidate.json 指向候选，只有通过[9.5 分验收](gate5.md)的版本才能更新 current.json，不覆盖旧版本。返回旧版用下列命令，ID 从 builds 取，历史目录必须仍完整。--fresh 开启新一轮尝试并重建，即使输入未变。

```sh
python3 "$S/scripts/factory.py" rollback ./demo --build "$PREVIOUS_ID"
```

交付 current.json 指向的 index.html、game.zip、trailer.mp4，按需要附 captures、pilot.json、visual.json、shots.json、film.json。不要公开整个工程或资产数据库。delivery 表示通过本地交付检查，仍需检查主观品质、授权和真实设备。用户明确要求网站部署时才执行 Vercel 流程。
