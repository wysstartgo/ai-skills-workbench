# 中文 4 步 & 英文 3 步完整提示词与 Colab Agent 指令

![Nano Banana 3 定妆照对比](../assets/images/03_nano_banana3_casting_compare.jpg)

---

## 一、中文版 Step 1：Nano Banana 3 零积分定妆照模板

> 在 Google Flow 打开 **Nano Banana 3**（不扣积分），上传正面原图并粘贴以下 JSON（把眼镜/场景/上衣改成你自己的，切记闭嘴、手放画外、真实皮肤纹理）：

```text
Generate one image of the SAME real man as in the reference photo, strictly following this JSON spec. Keep his identity unmistakable (same face shape, eyes, nose, mouth, ears, hairline, black thin-frame glasses).
{"critical_constraints": [
 "IDENTITY: exactly the man in the reference photo, not a lookalike",
 "SKIN: real skin texture with visible pores, natural, mild under-eye shadow only, no heavy wrinkles emphasis",
 "TEXT: no text, captions, logos or app interface anywhere; plain black T-shirt without print",
 "PHONE: no phone, microphone, tripod or second device visible",
 "EXPRESSION: mouth closed, relaxed slight smile, calm eyes, intensity 4 of 10",
 "MEDIUM: must read as an unretouched phone video frame grab",
 "HANDS: both hands below frame, nothing covering the face or chin"],
"negative_prompt": ["8K, oversharpened, HDR, airbrushed, plastic skin, waxy, doll face", "motion blur, mouth open, hand in front of face, microphone", "text, captions, watermark"],
"scene": "living room in the evening, light grey sofa, warm soft key light from front-left, no harsh top light",
"camera": "vertical 9:16 phone front camera at eye level, about 60 cm away, medium close-up from mid-chest up"}
```

---

## 二、中文版 Step 2：Google Flow `Omni 1.2 Flash` 口播提示词

- 参数选择：首帧生视频 · **Omni 1.2 Flash** · `9:16` · **`720P`（`24` 积分，切勿用 `360P`）** · `8s` → 出片后**免费超分到 `1080P`**。
- 核心避坑：**场景/神态用英文，中文台词不加引号且 8 秒内能说完，结尾锁死 `no subtitles`**。

```text
Vertical 9:16 phone selfie talking-head video, one continuous shot. The man from the first frame sits on his sofa and talks directly to his phone's front camera like a casual Chinese creator vlog, relaxed and genuine, medium pace, with a small natural smile and one easy hand gesture rising into frame. Natural casual Mandarin Chinese male voice, warm, conversational, with tiny natural pauses between phrases. The person says exactly, in Mandarin Chinese: 会员每个月送的积分，其实能直接做数字人。今天我就用谷歌全家桶，给大家跑一遍。 The speaker says the line exactly once, word for word, nothing added, then smiles and holds still. Static phone framing with tiny natural micro-movements, real skin, no beauty filter, natural room sound only. Absolutely no text, no captions, no subtitles, no watermark, no background music.
```

---

## 三、中文版 Step 3–4：一键复制给 GPT-6.3 / Antigravity 调度 Colab

> 机器 `A100` 硬盘 `236 GB`；仅下所需文件、`24fps` 转 `25fps` 后跑 `LatentSync 1.6`、每分钟回传产物、结束跑 `colab stop` 防止发呆扣光单元！

```text
我有一个 Google AI Pro 会员，Colab 命令行已经登录。请在 Colab 上帮我完成数字人的"换声 + 对口型"：

输入：
- Flow 生成的数字人视频：<路径>（台词：<原文>）
- 我的原声 10 秒：<路径>

步骤：
1. 申请 A100（没有就 G4），被拒就每 30 秒重试，别用 T4。开机后每隔几分钟跑一行简单代码保活。
2. 只下载必要的模型文件，硬盘用到 85% 立刻停。
3. 用 IndexTTS 克隆我的声音，念出与视频完全相同的台词；停顿对齐视频里的说话节奏。
4. 用 LatentSync 1.6 按克隆声重画嘴型，视频先转 25 帧。
5. 自己验收：人脸相似度、对口型偏移、关键几秒嘴部截图拼图，不满意就调参数重跑，最多 3 轮。
6. 最终成片用原始克隆音轨封装，不要二次压缩。
7. 产物每分钟拉回本地；跑完立刻关机，确认 colab sessions 为空，把消耗的单元数记下来告诉我。

预算上限 10 个单元，禁止调用任何付费接口。
```

---

## 四、英文版 3 步快速出片（`360P→720P`，`8` 积分/条）

![Flow 角色创建](../assets/images/04_flow_create_avatar.jpg)
![扫码手机录制](../assets/images/05_flow_qr_scan.jpg)
![录制上传流程](../assets/images/06_phone_selfie_record.jpg)

1. 打开 Flow「角色」→ 点击「创建我的虚拟形象」→ 手机扫码对着镜头念数字录制几秒上传。
2. 叠加一张好看的 **Nano Banana 3** 定妆照（控制穿着/光线/皮肤气色，避免素颜直录显老）。
3. 选「我（虚拟形象）+ 参考照片」，`360P` `8s` 生成（`8` 积分），随后免费超分到 `720P`：

```text
... Natural casual male voice with a light Asian accent, warm, conversational ... The person says exactly, in English: Your Google AI Pro plan already gives you enough credits to make a digital human. Today I'll show you how. ...
```

> 注意：虚拟形象官方仅支持英语；若硬让其说中文，声纹会退化成无关声音；更换场景也必须喂场景参考照而非纯文字硬改。
