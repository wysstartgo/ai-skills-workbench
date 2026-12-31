# 实机画面检查与盲评

需要 Python 3.9+、Pillow 10+、NumPy。视频检查另需 STUDIO_FFMPEG、系统 FFmpeg 或 imageio-ffmpeg。S 取实际技能目录，在游戏工程根目录运行。

## 验证画面响应

```sh
python3 "$S/scripts/vision5.py" assess captures > visual.json
python3 "$S/scripts/vision5.py" video trailer.mp4 > motion.json
python3 "$S/scripts/vision5.py" evidence captures/level-0.png visual.json motion.json pilot.json
```

- captures 放每关真实操作前后的 level-0.png、moved-0.png，之后编号递增。要求至少一对，分辨率相同，建议固定视角、同一 UI 状态、同一光照。不要将菜单与实机组成一对。每一关还需对照游戏关卡表核对实际覆盖。
- assess 采样后忽略上下各 1/8、左右各 1/16，降低 HUD 干扰。画面无法解码、缺配对、空白、极少边缘、严重曝光溢出或内容几乎不变会写入 issues 并返回非零。changed 是中心区域 RGB 最大通道变化达到 12/255 的像素占比，低于 0.04% 视为无有效变化。mean 表示平均亮度或配对像素差，contrast 为亮度标准差，dark、bright 记录极暗和极亮像素占比。warnings 提醒复查曝光、重复截图、微动和镜头跳变。
- video 以每秒 4 帧检查前 120 秒，报告超过约一秒的静止、快速变化和空帧时间点。采样全为空白或整段静止会阻断。标题定格、剪辑和高速运动也会触发提醒，逐一对照镜头表。需检查单帧异常和帧率时再用 film.py audit 与原片逐帧复查。
- evidence 限当前项目内的非空文件。会检查图片解码、视频采样、5.x 画面诊断和 pilot 报告，以及兼容的旧回放、性能或视频审核 JSON 结构。拒绝 HTML、占位文本、伪装成图片的损坏文件及缺少所需字段的 JSON。按评审维度给证据，材料和光影至少要有实机截图，动作要有连续画面。元数据和报告结构不能证明来源真实性或评分合理性。

**边界**　环境动画和镜头运动可以改变像素，即使角色完全没动。结合位置、任务、碰撞和暂停断言再判断交互。对极简场景或刻意低光的关卡复核误报，保留原始结果。技术通过不代表美术通过。

## 同机位匿名 A/B

```sh
python3 "$S/scripts/vision5.py" blind baseline candidate review-01
```

输入两个对应截图文件，或两组含相同 level-N / moved-N 文件名的目录。使用尚不存在的输出目录。每对截图独立随机分配 A/B 并打乱评审顺序，仅向评审展示 review-01/sheets/，保管者保留 key.json。先排除含明显版本水印的画面。

逐对记录可读性、轮廓、材质、引导、遮挡变化，写明倾向 A、B、相当或无法判定，以及选择依据。锁定结论后再通过 key.json 还原版本。合并相同场景的动静帧观察，复查改变是否影响正常操作。配对盲评只表示当前机位的偏好，不能取代真实玩家测试和九项评审。
