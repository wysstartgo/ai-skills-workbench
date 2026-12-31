# GPT Game 3D Studio

## 7.0.0

- 将[《拾迹之旅》的制作经验](references/tracebound.md)转成动作、接触、恢复和结局测试。新增连续飞行、自定义决策图求解和逐章画面对照。
- 飞行预告支持按接触点剪辑及事件混音。双评审增加首次操作、失误、恢复、路线选择、结局与声音的独立记录。

Flight adds articulated animation, continuous controls, checkpoint recovery and event-timed filming. A decision graph adapter, chapter-by-chapter art comparisons and playtest observations extend the production workflow.

## 6.0.1

- [《拾迹之旅》](https://tracebound.world/)为唯一参考作品。分发包保留三种技术示例，外部 GLB 可直接接入快艇、对战角色和风车。
- Tracebound is the sole featured reference. Three technical starters support offline GLB imports.

## 6.0.0 · Cinematic Edition

- 以[《拾迹之旅》](https://tracebound.world/)为品质参考。首页提供试玩入口、实机预览和岸坡修复前后对照。基础场景移到技术示例。
- 正式交付新增美术目标图、六项实机观察和七个视觉分项门槛。两位评审各项均须达到 9.5，原有总分和阻断检查同时生效。技术试跑可省略目标图。旧版已批准证书沿用旧规则。
- 项目 art-target.png 参与构建指纹。自动生成 art-review.jpg 供本地对照，游戏 ZIP 不含评审材料。Tripo 继续作为可选集成。

[Play Tracebound](https://tracebound.world/) and explore the production studies. New final builds require an art target, six independent observations per reviewer and a 9.5 floor for each of seven visual categories alongside the weighted score. Prototype runs still work without an art target.

## 5.1.0 · 2026-12-29

### 中文

- 增加快艇绕礁、回合对战和果园经营。各模板都能生成操作路线，使用 Chromium 回放、检查结果并录制预告。新模板覆盖失败与恢复，支持 1 至 9 关。超过三关时需另设计关卡，避免重复基础布局。
- 按实际输入计划生成镜头表，记录事件、预估接触帧和各镜头的相机参数。支持 720p 与 1080p、游戏音乐和预告独立混音。
- 增加隔离安装脚本及 Tripo 生成、导出与 GLB 文件交接检查。外部服务由宿主调用，保留费用和授权确认。
- 正式交付采用双评审。九项评分取两份加权总分的较低值，至少 9.5 分且无阻断。新增独立复核材料与对照图流程。旧的已批准构建仍按原证书复验。
- 补充中英文使用说明、实机截图、[复现步骤与限制](references/validation.md)。原创代码与文档采用 MIT 许可。

### English

- Added turn-based slalom, arena and orchard starters with independent route planning, failure recovery tests and gameplay capture.
- Tied camera parameters and estimated contact frames to the action timeline. Added workspace setup, Tripo handoff validation and evidence packets for independent review.
- New candidates need two reviews, both at least 9.5/10 with no blockers. Existing 5.0 approvals keep their original certificate checks.
- Added bilingual installation guides, sample captures, reproducible tests and an MIT license for the original code and documentation.

## 5.0.0-beta.1

First public beta with local builds, route replay, trailer recording and evidence-based review.
