# 调用现有 Skill 与 MCP

## 先发现，再使用

本地执行 studio.py doctor 列出可用路径。运行时再查当前 Skill 列表与工具定义。优先从宿主加载指定技能，否则读取匹配目录的 SKILL.md，辅助文件相对该目录解析。避免混用同一技能的不同安装版本。发现、读取、调用、取得成品分别记账。独立安装时某些专项技能可能缺失，按本技能中的具体步骤继续可做的工作。无需自动安装一套插件。

| 任务 | 读取的专项 Skill | 落实与交接 |
|---|---|---|
| 大型 Three.js 开发 | threejs-game-director | 作为游戏工程负责人，遵循其阶段要求，复用 artifacts/game-progress.md 和交付证据。全局创意及宣传片留在本技能，避免来回转交 |
| 游戏规则、关卡、物理 | threejs-gameplay-systems | 新项目才考虑 create_threejs_game.py。先读 --help，已有工程直接沿用状态和输入接口 |
| 视觉与渲染 | threejs-aaa-graphics-builder | 用 visual-scorecard.md 和可用的校准图片判读游戏画面，用 technical-art.md 诊断渲染开销 |
| 真实建筑搭建动画 | threejs-architecture-effects | 只在确有结构生长、搭建或构造动画时用，记录每层承接关系及遮挡 |
| 操作界面 | threejs-game-ui-designer | 分开检验游玩、暂停、操作提示、失败重开及窄屏安全区 |
| 概念图 | threejs-image-generator | 借用构图、材质和输入规格，默认调用宿主 image_gen 生成和编辑。既有第三方生成器需要相应的用户选择 |
| 三维 | threejs-3d-generator | 取用 references/threejs-integration.md 的 GLB 导入、根运动和解码规则。按[模型来源](assets5.md)选择制作路径，支持本地完成全部建模 |
| 音频 | threejs-audio-generator | 借用循环、音量分组、解码和浏览器接入方式。按宿主规则选择生成工具 |
| 异常与慢帧 | threejs-debug-profiler | 区分加载、输入、CPU 提交、GPU 与帧回调。回放工具只测帧回调及就绪时间 |
| 构建和浏览器测试 | threejs-qa-release | 复用 inspect-threejs-canvas.mjs 做像素与渲染统计，配合 replay.mjs 跑输入。交付前用 director 的 check_evidence.py 校验证据 |

示例，QA 与 DIRECTOR 是 doctor 找到的两个技能根目录。先核对项目内 @playwright/test、pngjs 和浏览器，再选真实地址。命名状态依赖截图暂停及状态切换钩子，没有钩子时从默认入口测。

```sh
node "$QA/scripts/inspect-threejs-canvas.mjs" --url "$LOCAL_URL" --out artifacts/canvas-inspection --run-id dock-v2
python3 "$DIRECTOR/scripts/check_evidence.py" . --report artifacts/final-evidence.md
```

## 运行时连接

在当前工具目录按服务和动作查找，读取最新参数与授权条件再提交。不将密钥、固定账号或临时下载路径写进技能。浏览器测试和本地剪辑不依赖远程生成服务。

- **Tripo MCP（可选）**。仅在已选用此服务时查找 tripo_ai 下的 tripo_list_model_assets、tripo_get_model_task、tripo_image_to_model 等。按[资产流程](story-art.md)上传、提交、查回和导出。刚接手项目先核对任务和模型归属。服务断开时保留资产清单与任务键，按项目约定继续本地制作与验收。已有连接时无需另配 CLI。若选择了 Tripo CLI，读取 tripo-3d 与 tripo-game-asset，按它们的参数和费用流程执行，避免两次计费。
- **图像**。调用 image_gen 前查看现有目标图。保留用户指定的比例、材质、构图与一致性。生成结果进入资产清单，仅在选用外部建模服务并获得上传授权后发送所需单体图。
- **Sound**。先读取 audiogen:generate-audio，再按当前接口使用 sound_generate_audio、sound_get_audio_result。为环境、动作和原创配乐分别写用途、长度、强弱及转场位置。保留用户现有音乐创作方式。交互音效跟游戏事件，宣传片混音跟成片时间码。
- **Vercel**。只有请求含部署才读取相关 Vercel 技能与 MCP。核对项目归属、目标环境和静态包，按授权使用 create_deployment，查询 get_deployment 及事件。先验证预期地址的主入口、深链、缓存和资源。不得自行改生产域名或公开分享。
