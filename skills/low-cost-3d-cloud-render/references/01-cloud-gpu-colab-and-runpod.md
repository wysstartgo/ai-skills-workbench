# 招数 1 & 2 全解：Colab (`google-colab-cli`) 与 RunPod / Vast.ai 云显卡实战

![老电脑渲染瓶颈：CPU 与 GPU 并发差距图解](../assets/images/01-old-mac-bottleneck.jpg)

![CPU vs GPU 算力对比漫画](../assets/images/02-cpu-vs-gpu-concept.jpg)

---

## 一、Google AI 会员 Colab 权益速算与选卡策略

1. **会员额度账单**（2026 年 9 月起 Google AI 会员内置 Colab Compute Units，无需单独开通）：
   - **Pro (`$20/月`)**：每月送 **200 个单元**（按量包单买 `$9.99 / 100 单元`，基本等同白送一张显卡包月）；
   - **Ultra（5x / 20x）**：每月分别送约 **1000 / 2000 个单元**；
   - **积攒与资格规则**：单元不会月底清零，社区实测有效期约 **90 天**，Pro 账上可攒到近 `600` 单元上限（作者实测积攒到 `598` 个）。**注意：免费试用、家庭组成员（仅主订阅人有）以及韩国区 Ultra 不含 Colab 单元。**

2. **显卡档位与实测单价**（Pro 账号 CLI 实测参考）：

| GPU 型号 | 显存 | 每小时消耗参考 | 适用场景与结论 |
| :--- | :---: | :---: | :--- |
| **L4** | **24 GB** | `2.3 ~ 2.7` 单元 | **Blender 渲染与量化开源视频模型绝对主力**，200 单元可跑 `70+` 小时（`< ¥2/小时`）。**维港 144 帧实测：每帧 4s、10 分钟 `0.40` 单元（比 T4 便宜 3 倍）** |
| **T4** | 15 GB | `~1.2` 单元 | 几乎秒开，只用于保底起跑、语音转写与轻量预览（同一维港镜头每帧 25s、耗 `1.24` 单元） |
| **A100** | 40 GB | `~8` 单元 | 速度极快，晚高峰难抢，北京时间上午/下午错峰易抢；**总硬盘仅 236 GB** |
| **G4** | 96 GB | `~12` 单元 | 最难抢；用 G4 渲 Blender 需把降噪切换为 **OIDN** |
| **H100** | — | — | **Pro 账号无权申请**（4 秒返回无配额），别浪费重试时间 |

3. **错峰抢卡时间窗 & 报错码字典**：
   - **好抢时段（北京时间）**：`06:00 - 11:00` 与 `14:00 - 20:00`（美国半夜）；
   - **`503`**：当前型号暂无空卡；**`412`**：同账号已占一台同型号卡（不同型号可并行）；**无配额**：超出当前会员权限。
   - **Agent 自动保底转主力抢卡循环**：
```bash
while true; do
  for gpu in L4 A100 G4; do
    if COLAB_CLI_ASSIGN_RETRIES=0 colab new -s fast --gpu "$gpu"; then
      echo "抢到 $gpu"; break 2
    fi
  done
  sleep 30
done
```

---

## 二、`google-colab-cli` 全常用命令与安全花钱规则

- 安装与首次鉴权（务必选择**已订阅 AI 会员的 Google 账号**）：
```bash
uv tool install google-colab-cli
colab usage
```
- **人手必记 3 条防烧钱指令**：`colab usage`（余额与小时费率）｜`colab sessions`（查漏关会话）｜`colab stop`（停机，关机前发呆也在扣单元，且扣费显示略有延迟）。
- **Agent 常用命令**：`colab new --gpu L4` · `colab upload` / `colab download` · `colab exec`（跑单条 Python，含心跳保活）· `colab ssh` · `colab run` · **`colab log -o 任务名.ipynb`（每次任务结束必导出 `.ipynb`，防止停机后环境与脚本全清零）**。
- **多 Agent 防互相误杀**：每个独立 Agent 任务使用独立本地会话状态目录，避免多个任务覆盖会话记录误关他人 GPU。

---

## 三、Colab 血泪三大坑与“低清本机预览 + 云端出片 + AI 实拍化”闭环

![本机 640x360 低采样预览](../assets/images/04-local-lowres-preview.jpg)

![Colab 渲染底子 vs Omni AI 实拍化维港大片对比](../assets/images/05-colab-vs-omni-victoria-harbour.jpg)

### 1. Colab 三大暗坑复盘
1. **满载也能被闲置踢下线**：SSH 后台挂机让 GPU 跑满 2 小时，只要笔记本内核无交互仍会被回收 → **每 8 分钟用 `colab exec` 执行一次最轻量 Python 心跳**。
2. **A100 236G 硬盘写满直接崩盘（删文件救不回）**：实测跑 `LongCat-Avatar` 整库拉了基座 66G + 权重 73G 直接占满 100%，1 分钟后删掉 80G 运行时依然被谷歌销毁回收 → **只拉必需子目录（如 `vae`、`text_encoder`），脚本写入“硬盘超 `85%` 立即急刹停下”**。
3. **Google Drive 挂载连败 & SSH `403`**：挂载云盘不要做唯一依赖，**开 Blender 断点续渲 + 每分钟脚本把已出帧拉回本地**。

### 2. Antigravity + Colab 维港穿越机 FPV 完整实战链（可直抄）
> 对照发现：纯文字脚本模型看不了参考视频动态，写出的 Blender 运镜“平且慢像监控”；改用原生视频理解模型（如 Gemini 4 Neon / Antigravity）逐秒拆解对标爆款运镜参数，再交 Colab L4 10 分钟渲染毛坯 + 视频模型实拍化：
- **Blender FPV 反推相机参数**：`16mm` 超广角 + 四元数局部前向轴叠加 `±20°~28°` 侧倾滚转 + `motion_blur_shutter=0.35`，贴水面 `4.5m` 侧倾狂飙 → 甩尾拔升 `250m` 俯瞰维港；完成后自动 `colab stop`。
- **Omni 实拍化提示词**：
```text
Transform this 3D FPV drone previsualization into hyper-realistic cinema FPV drone footage skimming just 4 meters above the dark rippling water of Hong Kong's Victoria Harbour at high speed, then banking hard and rocketing vertically 250 meters into the night sky before slowing down to reveal the entire glittering skyline. Keep the exact low-water skimming path, sudden vertical climb, banked roll, and skyline silhouettes — only replace the look with ultra-real glowing Hong Kong skyscrapers (Two IFC, Bank of China Tower), colorful neon water reflections, illuminated ferries, deep midnight sky. Shot on cinema FPV drone, 24fps, no text, no watermark. Ambient sound: rushing water-skimming wind whoosh, thrilling upward surge, serene high-altitude night hum.
```

---

## 四、招数 2：RunPod / Vast.ai 按秒租卡避坑与一键指令

- **12 月单价基准（按秒计费、不会被抢回收）**：
  - **RunPod**：L4 `$0.69/h`（~¥5）｜RTX 4090 `$0.89/h`（社区节点 `$0.34/h`）｜RTX 5090 `$1.39/h`（~¥10）｜A100 `$2.19/h`（~¥15）；
  - **Vast.ai**：闲置散户 4090 约 **`$0.30/h`**（需自己筛稳定性）；
  - 推友 `@r0ck3t23` 用法：无显卡云 Bot 遇 328 帧金字塔 Blender 镜头（原机器需 30h）按分钟租卡 **1 小时、~$1 搞定**。
- **RunPod 四坑必防**：
  1. 停机清空系统盘，**只有 `/workspace` 持久化** → 把安装步骤写成 `/workspace/setup.sh`；
  2. 重开机可能被迁移换卡，必须依赖 `setup.sh` 秒级恢复；
  3. RunPod SSH 常用 `scp` 极易卡死失败 → **本机只传小清单，云端自己 `wget/curl` 拉素材**；
  4. 控制台显示 CPU `0%`、GPU 空闲不代表死机，请看程序自身日志。
