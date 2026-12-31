# 图文、视频与 13 章教程附件全量资产索引

本索引汇总了 `@HaileyAILabs` 长文、内嵌 60 秒上线宣传片推文、`lhlGitHub/gpt-game-3d-studio` 仓库及 `tracebound-tutorial.zip`（v7.0.0）的全部影音与模板文件。

## 一、5 段实机 / 转台 / 宣传片 MP4 视频清单

| 序号 | 所属章节 / 来源 | 文件路径 | 时长与规格 | 体积 | 内容说明 |
| --- | --- | --- | --- | --- | --- |
| V0 | 上线推文 `2137744294421147965` | [`assets/videos/vid_00_tracebound_official_trailer_60s.mp4`](../assets/videos/vid_00_tracebound_official_trailer_60s.mp4) | 60.0s · 720p30 · 含 AAC 立体声 | 10.39 MB | 《拾迹之旅》官方 60 秒实机宣传片《乘浪》（14 版剪辑、37 镜、全 AI 实机架机位拍摄） |
| V1 | 第 05 章（正文内嵌视频 1） | [`assets/videos/vid_01_ch05_tripo_jar_turntable_8s.mp4`](../assets/videos/vid_01_ch05_tripo_jar_turntable_8s.mp4) | 8.0s · 720p30 · 静音 | 1.09 MB | Tripo MCP 生成的草莓糖罐小船 360° 转台检验录像 |
| V2 | 第 11 章（正文内嵌视频 2） | [`assets/videos/vid_02_ch11_silverfish_speedramp_audio_9s.mp4`](../assets/videos/vid_02_ch11_silverfish_speedramp_audio_9s.mp4) | 9.6s · 720p30 · 含 AAC 立体声 | 2.05 MB | 银鱼三镜变速 + 16.09s 声音先入 / 0.41s 后画面切入静湾的声画对点示范 |
| V3 | 第 11 章附件（银鱼逐帧机位配套） | [`tutorial/11 从回放拍到成片/银鱼三镜-无声节选.mp4`](../tutorial/11%20从回放拍到成片/银鱼三镜-无声节选.mp4) | 4.17s (125 帧) · 720p30 · 静音 | 0.92 MB | 精确对应 `银鱼三镜-逐帧机位.csv`（第 5 镜 54 帧 + 第 6 镜 41 帧 + 第 7 镜 30 帧） |
| V4 | 开源仓库内置预览 | [`docs/tracebound/opening.mp4`](../docs/tracebound/opening.mp4) | 12.0s · 960×424 · 30fps · 静音 | 3.89 MB | `lhlGitHub/gpt-game-3d-studio` 仓库内置《乘浪》12 秒开场无声预览 |

## 二、13 章配套模板、实测数据与 Playwright 脚本清单（`tutorial/`）

| 章节 | 目录 | 包含关键模板、脚本与实证样本 |
| --- | --- | --- |
| 总入口 | `tutorial/` | `13章实操手册.html`（一键复制网页手册）、`13章实操指令.md`、`先读我.txt`、`技术手记.txt`、`制作记录索引.txt`、`原话核对表.txt` |
| 01 | `tutorial/01 开工与授权/` | `PROJECT.md`、`开工检查.csv`、`指令.txt` |
| 02 | `tutorial/02 剧本与核心玩法/` | `三关故事简表.csv`、`指令.txt` |
| 03 | `tutorial/03 第一段玩法与回放/` | `回放格式示例.json`、`指令.txt` |
| 04 | `tutorial/04 从参考图到可行走的场景/` | `ART.md`、`花溪构图.json`、`Rue-正式模型补拍.jpg`、`指令.txt` |
| 05 | `tutorial/05 Tripo、模型和动作/` | `ASSETS.csv`、`动作怎么做.txt`、4 套道具高清设计定稿（草莓糖罐/萤火虫Lumi/榛木船桨/怀表镜片）、握桨对比（V31/V32）及 5 份模型面数与贴图实测 JSON |
| 06 | `tutorial/06 连续开发和跨关存档/` | `关卡交接表.csv`、`AGENTS-可选约定.md`、`灯街分路.jpg`、`指令.txt` |
| 07 | `tutorial/07 画面诊断和局部返工/` | `画面检查表.csv`、`实机对照/`（8 张多版本实机对比图：`gorge404-406`、`home-v404/407/408`、`ride-old/new`）、`指令.txt` |
| 08 | `tutorial/08 声音与音乐/` | `声音清单.csv`、`乘浪-混音记录.json`、`指令.txt` |
| 09 | `tutorial/09 浏览器自动测试/` | `验收表.csv`、`两敲一答-测试报告.png`、3 份 Playwright 复测脚本（`gorge-replay.spec.mjs`、`home-reply.spec.mjs`、`tracebound.spec.mjs` + `复测说明.md`）及 10 份历史实测 JSON |
| 10 | `tutorial/10 验收、返工与独立评审/` | `独立评审.csv`、`评审怎么填.txt`、`返工记录.csv`、`低氧读档与错选-原始记录.json`、`指令.txt` |
| 11 | `tutorial/11 从回放拍到成片/` | `分镜工作表.csv`、`乘浪-逐镜剪辑表.csv`（37 镜）、`银鱼三镜-逐帧机位.csv`（125 帧）、`镜头表怎么用.txt`、`银鱼三镜-无声节选.mp4`、`指令.txt` |
| 12 | `tutorial/12 构建、预览与发布/` | `上线检查表.csv`、`分块发布说明.txt`、`官网版本.txt`、`指令.txt` |
| 13 | `tutorial/13 安装与接手项目/` | `使用说明.txt`、`指令.txt`（注：原附件内的 `gpt-game-3d-studio-7.0.0-随文版.zip` 已直接完整展开至本 Skill 根目录，避免重复打包） |

## 三、21 张文章与宣传片配图完整图集（`assets/images/`）

### 封面 · 一个人 + GPT-6.3 从零做一款 3D 游戏：《拾迹之旅》实战教程（附完整 Skill）
![封面 · 一个人 + GPT-6.3 从零做一款 3D 游戏：《拾迹之旅》实战教程（附完整 Skill）](../assets/images/00_cover.jpg)

### 宣传片 · 《拾迹之旅》（TRACEBOUND）60 秒官方实机宣传片封面帧
![宣传片 · 《拾迹之旅》（TRACEBOUND）60 秒官方实机宣传片封面帧](../assets/images/fig_00_trailer_thumb.jpg)

### 总览 · 从一句创意到游戏上线：13 章实战路线图与每章交付产物
![总览 · 从一句创意到游戏上线：13 章实战路线图与每章交付产物](../assets/images/fig_01_13chapters_roadmap.jpg)

### 第 03 章 · 早期可玩原型：草莓糖罐船、水波与角色初版实机
![第 03 章 · 早期可玩原型：草莓糖罐船、水波与角色初版实机](../assets/images/fig_02_ch03_first_playable_prototype.jpg)

### 第 04 章 · 视觉定调参考图：红衣背影、草莓糖罐、巨叶水滴与青绿溪水
![第 04 章 · 视觉定调参考图：红衣背影、草莓糖罐、巨叶水滴与青绿溪水](../assets/images/fig_03_ch04_concept_style_target.jpg)

### 第 04 章 · Rue 角色三视图模型检查（40.9.1 正面 / 侧面 / 背面比例对照）
![第 04 章 · Rue 角色三视图模型检查（40.9.1 正面 / 侧面 / 背面比例对照）](../assets/images/fig_04_ch04_rue_character_3view.jpg)

### 第 05 章 · 道具定稿图：草莓糖罐小船（Fraises Bonbons）四视角参考
![第 05 章 · 道具定稿图：草莓糖罐小船（Fraises Bonbons）四视角参考](../assets/images/fig_05_ch05_candy_tin_boat_4view.jpg)

### 第 05 章 · Tripo MCP tripo_get_model_task 回查记录（01-Boat.glb, hd v3.5, 86 秒完成）
![第 05 章 · Tripo MCP tripo_get_model_task 回查记录（01-Boat.glb, hd v3.5, 86 秒完成）](../assets/images/fig_06_ch05_tripo_task_json.png)

### 第 05 章 · 骨骼与握桨 IK 修复对比（第 938 帧：V31 左手垂着 → V32 双手握桨）
![第 05 章 · 骨骼与握桨 IK 修复对比（第 938 帧：V31 左手垂着 → V32 双手握桨）](../assets/images/fig_07_ch05_paddle_grip_ik_v31_v32.jpg)

### 第 06 章 · 静湾入水与灯街出舱机位优化（第一轮舱底挡视线 → 调机位看到两岸灯街）
![第 06 章 · 静湾入水与灯街出舱机位优化（第一轮舱底挡视线 → 调机位看到两岸灯街）](../assets/images/fig_08_ch06_underwater_camera_framing.jpg)

### 第 06 章 · Codex 连续开发自测自修日志（捕获 ReferenceError、补查 44 网格、7,961 次采样）
![第 06 章 · Codex 连续开发自测自修日志（捕获 ReferenceError、补查 44 网格、7,961 次采样）](../assets/images/fig_09_ch06_codex_autofix_log.png)

### 第 07 章 · 微缩尺度校准（船占 16% 宽、巨花占 22% 宽，同时保住右前方航道出口）
![第 07 章 · 微缩尺度校准（船占 16% 宽、巨花占 22% 宽，同时保住右前方航道出口）](../assets/images/fig_10_ch07_scale_flower_channel.jpg)

### 第 07 章 · 树荫局部补光对比（V40.7 整片提亮发平 → V40.8 保留两岸暗度、单给红衣与船沿补光）
![第 07 章 · 树荫局部补光对比（V40.7 整片提亮发平 → V40.8 保留两岸暗度、单给红衣与船沿补光）](../assets/images/fig_11_ch07_shade_lighting_v407_v408.jpg)

### 第 07 章 · 峡谷速度感与景深层次演进（V40.4 终点一览无余 → V40.5 贴船尾夹瀑布 → V40.6 抬高远峰留雾）
![第 07 章 · 峡谷速度感与景深层次演进（V40.4 终点一览无余 → V40.5 贴船尾夹瀑布 → V40.6 抬高远峰留雾）](../assets/images/fig_12_ch07_gorge_depth_v404_v406.jpg)

### 第 07 章 · 去塑料感与遮挡排查（V38.5 vs V38.6 小鸭湿羽材质 + 抬高挡路莎草叶同刻复查）
![第 07 章 · 去塑料感与遮挡排查（V38.5 vs V38.6 小鸭湿羽材质 + 抬高挡路莎草叶同刻复查）](../assets/images/fig_13_ch07_duck_material_and_occlusion.jpg)

### 第 07 章 · 世界生命感注入：水下缆车乘客从铜架剪影升级为「孩子抬手指方向、大人转头看」
![第 07 章 · 世界生命感注入：水下缆车乘客从铜架剪影升级为「孩子抬手指方向、大人转头看」](../assets/images/fig_14_ch07_cablecar_passengers_life.jpg)

### 第 09 章 · Playwright 自动化确定性验证（A 按住 W 十秒 vs C 第 5 秒松手，飞瀑峡谷栈桥对照）
![第 09 章 · Playwright 自动化确定性验证（A 按住 W 十秒 vs C 第 5 秒松手，飞瀑峡谷栈桥对照）](../assets/images/fig_15_ch09_replay_determinism_ab.jpg)

### 第 10 章 · 0.54 秒极低氧读档边界测试（V40.2 十秒缺氧 5 次 → V40.3 降至 1 次、剩余 28.13 秒）
![第 10 章 · 0.54 秒极低氧读档边界测试（V40.2 十秒缺氧 5 次 → V40.3 降至 1 次、剩余 28.13 秒）](../assets/images/fig_16_ch10_low_oxygen_save_fix.jpg)

### 第 11 章 · 60 秒实机宣传片《乘浪》六段式剪辑结构（37 镜 / 30 fps / 14 版剪辑表）
![第 11 章 · 60 秒实机宣传片《乘浪》六段式剪辑结构（37 镜 / 30 fps / 14 版剪辑表）](../assets/images/fig_17_ch11_trailer_60s_structure.jpg)

### 第 11 章 · 银鱼三镜变速运镜设计（第 5 镜 54 帧原速 / 第 6 镜 41 帧 0.5x / 第 7 镜 30 帧 1.25x）
![第 11 章 · 银鱼三镜变速运镜设计（第 5 镜 54 帧原速 / 第 6 镜 41 帧 0.5x / 第 7 镜 30 帧 1.25x）](../assets/images/fig_18_ch11_silverfish_3shots_ramp.jpg)

### 第 13 章 · 《拾迹之旅》茶杯码头尾声实机画面（湖底先敲两下，按 J 轻轻回它一声）
![第 13 章 · 《拾迹之旅》茶杯码头尾声实机画面（湖底先敲两下，按 J 轻轻回它一声）](../assets/images/fig_19_ch13_ending_acorn_pier.jpg)
