# 源文章资料、对标账号分析与 v1→v2→v3 迭代复盘

## 1. 原帖与关联资产索引

- **原 X 帖文**：[https://x.com/AI_DVD6/status/2132098753955778947](https://x.com/AI_DVD6/status/2132098753955778947)
- **X 长文直达**：[https://x.com/i/article/2131853090361856001](https://x.com/i/article/2131853090361856001)
- **作者主页**：[大卫｜AI抄作业 (@AI_DVD6)](https://x.com/AI_DVD6)
- **对标爆款账号**：[Instagram @engineeredwithin1](https://www.instagram.com/engineeredwithin1/)（仅发 8 条视频斩获 10.6 万粉丝，最高电钻条 610 万播放、理发器 560 万播放、电动牙刷 170 万播放）
- **本地留档多媒体**：
  - 对标电钻原片（15s，720×1280 @ 60fps）：[01_ref_drill_engineeredwithin1_15s.mp4](../assets/videos/01_ref_drill_engineeredwithin1_15s.mp4)
  - 作者实测飞机圆窗 v3 成片（15s，1080×1920 @ 60fps）：[02_output_airplane_window_v3_15s.mp4](../assets/videos/02_output_airplane_window_v3_15s.mp4)

![对标账号 @engineeredwithin1 数据概览](../assets/images/01_ref_account_engineeredwithin1.jpg)

---

## 2. 9 张爆款代表帧拆解矩阵

AI 从 @engineeredwithin1 的 3 条代表爆款（电钻 / 电动牙刷 / 汽车发动机）中各挑出 3 张关键帧存入 `style-refs/`，展示出一致的视觉模板与物理可视化规律：

![AI 从 3 条爆款中抽出的 9 张代表帧](../assets/images/05_step03_9_style_ref_frames.jpg)

| 案例视频 | 代表帧 1（Hook） | 代表帧 2（慢放剖面） | 代表帧 3（联动/高潮） |
|---|---|---|---|
| **ref-1 电钻（15,360 RPM）** | `ref1-01-hook`：钻头高速工作配火花、`REAL SPEED` + `15,360 RPM: FASTER THAN F1` | `ref1-02-cutaway-dither`：外壳剖开、`512x SLOW`、`WHAT SPINS IT?`，红蓝 N/S 磁极 + 折线 `□` 标注 `MAGNET` | `ref1-03-xray-exploded`：`4x SLOWER` 半透明 X 光透视外壳，内部串联电池组与触发开关同时连线 |
| **ref-2 电动牙刷（7,680 STROKES）** | `ref2-01-hook`：`REAL SPEED` 高频震动配合飞溅粒子、`128 STROKES EVERY SECOND` | `ref2-02-mechanism-labels`：`64x SLOWER` 特写偏心齿轮连杆，`WHEEL` 旋转路径高亮发光 | `ref2-03-gauge-xray`：`8x SLOWER` 半透明机身露 `1.2V` 电池，左上方叠加模拟表盘读数 |
| **ref-3 汽车发动机（5,400 RPM）** | `ref3-01-hook-sunset`：黄昏海滨公路像素跑车飞驰，底部带迈速表 `200 KM/H` | `ref3-02-single-cylinder`：切入黑夜深蓝底单缸剖面，`SLOW-MO 1/168` 展示 `SUCK/SQUEEZE/BANG/BLOW` 四冲程点亮标签 | `ref3-03-4cyl-motion`：`1-3-4-2` 四缸并联协同压缩点燃、`THE FIRE HITS 2,000°C` 橘红热浪爆发 |

![电钻参考片 512x 慢放帧细节](../assets/images/11_frame_ref_drill_magnet_512x.jpg)

---

## 3. 飞机圆窗案例 `v1 → v2 → v3` 演进全复盘

> **事实核查底座**：客机高空巡航时需对机舱加压（内压与外压形成约 `8.2 PSI` 压差，每平方米承受约 5 吨推力）。方窗的 90° 尖角会产生应力集中导致金属疲劳裂纹（参考 FAA 事故教训库 1954 年英国「彗星」客机 `Comet G-ALYV` 案例），改成圆角环框可使应力沿弧线均匀分散。片中发光力线属于**可视化原理示意**。

![v1、v2、v3 三版跨时间点逐秒画面对比](../assets/images/08_step06_v1_v2_v3_comparison.jpg)

### 迭代演变对照表

1. **第一版 `v1`（AI 自主首稿）问题暴露**：
   - 第 1 秒用扁平 2D 飞机侧面剪影 + 锯齿波假云海；
   - 第 3 秒 `CABIN AIR` 锚点指在空玻璃上，红色膨压箭头藏在肋条后面看不清；
   - 第 6→10 秒方窗直接白闪突变圆窗，缺乏圆角变形与沿蒙皮流动的因果表现。
2. **第二版 `v2`（AI 审片员按 `P1/P2/P3` 自检修复后）**：
   - **P1 叙事修补**：增加内外压差副标题 `OUTSIDE AIR IS ONLY 3.5 PSI`，重构应力粒子流曲线趋势，云海改为层云曲面；
   - **P2 动作加强**：修正飞机尾部喷流与航行灯；
   - **P3 风格对齐**：补齐 **Normal 法线描边通道**让肋条接缝锐利，消除背景星空 `fract(sin(...))` 斜纹，加粗主标题像素笔画。
   - **遗留盲区**：开头和结尾依然保留着扁平 2D 飞机剪影，5–10 秒仍偏平面板块感。
3. **第三版 `v3`（人类锁定 `2–4s` & `11–13s` 为最佳质量标准后重做）**：
   - **第 1 秒开头重制**：删除扁平剪影，改为 3D 镜头沿弧形铝合金蒙皮推进到带铆钉、厚窗框与高光玻璃的真实圆角舷窗特写（见下图）；
   - **第 6–10 秒 3D 立体化**：方窗与圆窗全部长在弯曲三维机身上，镜头斜 45° 绕行；红色高温发光 3D 管道力线在 90° 尖角堆积报错 `CORNER STRESS 300%`，随后窗框圆角半径连续平滑变形，力线转为青蓝色沿着弧形流畅绕行 `100% EVEN LOAD`；
   - **第 12–15 秒无缝回环**：`ALL TOGETHER` 伴随应力表盘归绿，镜头丝滑退回并无缝对接第 0 帧，构成 60fps 无限循环。

| v3 开头 3D 推进特写（第 1 秒） | v3 圆角平滑导流特写（第 10 秒） |
|---|---|
| ![v3 开头特写](../assets/images/12_frame_v3_window_hook.jpg) | ![v3 圆角应力均匀流动](../assets/images/13_frame_v3_round_edge_stress.jpg) |

---

## 4. 作者关联实战参考（原文文末推荐）

- [用 Grok 搭建 7 个求职助手（全套指令）](https://x.com/AI_DVD6/status/2129952944938209561)
- [一人做出 Netflix 风纪录片：提示词和 Skill](https://x.com/AI_DVD6/status/2129042883579642026)
- [Google Pro 订阅联动 Opus 5.5 工作流](https://x.com/AI_DVD6/status/2128121096226349517)
- [6 个门外汉做《持械入宋》方法拆解+复刻](https://x.com/AI_DVD6/status/2122672539814019530)
- [0 元复刻高播放动画（附中文母指令）](https://x.com/AI_DVD6/status/2120881401276817426)
- [用 Google Flow 0 元 1 小时 6 步做 AI 网红](https://x.com/AI_DVD6/status/2119286114754187551)
- [“纯小白”快速做出 35 秒中文短剧](https://x.com/AI_DVD6/status/2103444180861178199)
- [英文长视频自动剪成中文 90 秒精华](https://x.com/AI_DVD6/status/2102562340151378351)
