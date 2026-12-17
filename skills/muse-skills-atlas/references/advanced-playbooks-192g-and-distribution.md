# Muse 4 大进阶玩法与 5 天落地路线指南

---

## 玩法一：192G 免费算力 —— 手机端跑通 ComfyUI 短剧管线

- **算力来源**：AMD + 魔搭（ModelScope）提供的 **Instinct MI300X**（**192GB 显存 / 240GB 内存**），配合安卓手机浏览器即可控制 `ComfyUI + Qwen-Image + Wan2.2` 图生视频流程。
- **申请与配置顺序**：
  1. 注册魔搭 ModelScope $\rightarrow$ 绑定阿里云账号 $\rightarrow$ 注册 AMD Developer Program。
  2. 前往 [ModelScope Event 247](https://modelscope.cn/events/247) 领取 **100 小时** MI300X 免费算力（报名截止：`2026-12-31`）。
  3. **省时关键**：先在长期免费的 CPU 环境（`8 核 32GB`）中，将 ComfyUI 本体及权重全部下载备好在 `/mnt/workspace`。
  4. **错峰启动 MI300X**：切勿直接 `pip install -r requirements.txt` 安装官方依赖，**会把预装的 ROCm 版 PyTorch 冲掉导致显卡不可用**；应逐个补齐缺失且不覆盖 `torch` 的依赖包。
- **三条运行硬规矩**：
  1. 单次运行最长 **10 小时**；
  2. 闲置 **1 小时**自动关机；
  3. **文件必须存在 `/mnt/workspace`**，重启或切换实例后才不会丢失。
- **安卓手机端防断连**：把手机浏览器电池策略设为「无限制」，并在多任务界面给浏览器加后台锁。

---

## 玩法二：自动化矩阵 —— 云端生产 + 免费中转 + 本地住宅网络分发

### 为什么必须「云端做、本地发」？
Muse 运行在云端独立虚拟机，出口为机房 IP；若在云端直接登录小红书、抖音、微信视频号等强风控平台，极易触发账号限流或封控；同时云端文件传回本地也很繁琐。

### 推荐组件
- **云端中转站**：[Cloudflare R2 FileShare](https://github.com/ravhirizaldi/cloudflare-r2-fileshare) —— 支持 HTTP API 上传、生成直链、到期自动销毁。（注：网传很广的 `Drop` Workers 版并非全免费且部分功能收费。）
- **本地多平台分发**：[PostFlow](https://github.com/jefftko/PostFlow) —— 在本地家庭住宅网络环境下一键分发至**抖音、小红书、视频号、B站、TikTok**，自动填写标题、话题、封面并勾选 AI 声明。

### 四步部署流水线
1. **搭中转站**：部署 Cloudflare R2 FileShare，绑定 R2 存储桶与 KV，配置上传鉴权 Token，开启 **24 小时自动清理**防止账单积累。
2. **云端定时生产**：给 Muse 下达每日定时任务，产出三档尺寸短视频、封面与同名 JSON/Markdown 配置，打包通过 HTTP API 推至 R2 中转站。
3. **本地拉取**：本地计算机运行定时脚本，比发布窗口**提前 5 分钟**将成品包拉回本地目录。
4. **本地错峰分发**：调用 PostFlow 在本地住宅网络发布，**不同平台之间错开 10–15 分钟**，模拟自然真人节奏。

### 三条风控红线
- ❌ **红线 1**：国内强风控平台**绝不在云端机房浏览器登录**（云端只负责生产，本地只负责发布）。
- 🔄 **红线 2**：视频号等弱持久化登录态通常仅维持 **1 天多**，每隔 1–2 天需重新扫码续期。
- 🔑 **红线 3**：第三方工具统一配置最小权限 **API Token**，绝不把主账号明文密码写入脚本。

---

## 玩法三：把 Muse 接入聊天软件与终端

- **[MuseConnect](https://github.com/znc15/MuseConnect)**：跨端网关，用一个 Docker 镜像把 Muse 接入 **QQ、飞书、钉钉、Telegram、Discord**。
- **[muse-cli](https://github.com/nikships/muse-cli)**：命令行引擎，在终端直接驱动复杂推理与文件操作，便于嵌入本地自动化脚本与 cron 任务。
- **安全警告**：两者均为调用账号凭证的非官方第三方接入方案——**务必先拿备用小号隔离测试**，确认稳定无风控风险后再考虑主力接入。

---

## 玩法四：「懒人一键安全适配口令」

把原文完整列表发给任意 AI Agent / Muse 时，附加这段带安全门禁的指令：

```text
深度读取以上 134 条开源 skill 和 21 个开源插件的 SKILL.md 与脚本逻辑，严格排查安全与密钥风险，把依赖 Codex CLI 或本地终端的功能全部无缝适配为你自身的工具和沙盒环境，按需安装并完成全套验收测试！
```

---

## 五、5 天渐进式上手路线 (5-Day Roadmap)

| 天数 | 当日目标 | 核心交付物 | 涉及核心工具/资源 |
| :--- | :--- | :--- | :--- |
| **Day 1** | 打好规则与基础工具 | 导入首批视频 Skill、编写 `AGENTS.md` 抓取规则、接通 Gemini 能力 | 视频类 Skills、[AGENTS.md](https://agents.md/)、[gemini-api-cli](https://github.com/google-gemini/gemini-api-cli) |
| **Day 2** | 打通信息采集与中文日常 | 配通全网页动态抓取与高频中文生活工具包 | [Scrapling](https://github.com/D4Vinci/Scrapling)、[国内生活技能包](https://github.com/jasonbitsmith/muse-skills) |
| **Day 3** | 跑通第一条 10 秒成品短视频 | 按「视频工具表」组合分镜/配音/剪辑/字幕，导出一支 10s 短片 | `muse-video-skill` / `speech` / `WhisperX` / `FFmpeg` / `Concat` |
| **Day 4** | 手机遥控 192G 算力跑短剧 | 完成魔搭 247 申请与 CPU `/mnt/workspace` 预装，用 MI300X 跑通 ComfyUI | [ModelScope 247](https://modelscope.cn/events/247)、ROCm ComfyUI + Wan2.2 |
| **Day 5** | 建成全自动发布矩阵 | 完成 Cloudflare R2 中转部署 + 本地拉取脚本 + PostFlow 错峰发布 | [R2 FileShare](https://github.com/ravhirizaldi/cloudflare-r2-fileshare)、[PostFlow](https://github.com/jefftko/PostFlow) |
