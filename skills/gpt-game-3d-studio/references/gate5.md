# 细节打磨，9.5 分以上再返回

7.0 新构建使用 [六项实机观察](cinematic.md)。两份评审均需在 playtest 分别记录首次输入、错误、恢复、替代选择、结局操作和声音，逐项填写 cinematic，复核 art-review.jpg。两位评审各自的 style、model、material、lighting、depth、motion、life 每项都要达到 9.5。总分达标也不能抵消任一视觉短板。评审材料含目标图缩略图，提交前确认分享许可。

对于最终游戏，两位评审各自对[九项品质](quality.md)按 0–10 分填写实证。总分以十进制原始加权结果计算，采用两份总分中较低的一份。9.499 不通过。9 代表核心体验完整、细节仍有可定位缺陷。9.5 代表关键细节、运动与异常操作经过复核，符合本项目交付目标。10 仅适用于证据覆盖充分、未发现可见缺陷的维度。任何阻断都优先于总分。分数属于主观判断。

1. 运行后检查 candidate.json。查看该构建的游戏、每关操作前后帧、成功与失败画面、竖横屏、pilot.json、visual.json。有片时看 shots.json、film.json、实际成片和音轨。分清场景切换与错误跳变。发现缺项应补证据并重新构建。
2. 制作人或首位评审填 reviews/ID.json。第二位评审使用独立玩家、审阅者或获授权的独立模型会话。涉及委派时遵循宿主权限。不要向第二位评审透露首评结果或期望分数，不要自己换名重复填表。真实说明评审身份类型。没有独立评审可用时保留候选。脚本只能检查记录是否不同，无法证明身份或判断真实独立性。
3. 在项目目录外生成第二份材料。只提供 review 子目录和九项量表。需要 A/B 对照时传入同一工程的另一构建 ID。先只给 comparison/sheets，收回分项观察后再提供 review。comparison/key.json 留给组织者。对比图随机打乱左右位置，配对前检查地图与机位。避免向外部服务发送未获授权的项目内容。

```sh
python3 "$S/scripts/review_pack.py" ./demo ./peer-packet
# 有旧构建时，可改用全新的输出目录
python3 "$S/scripts/review_pack.py" ./demo ./peer-compare --baseline "$OLD_BUILD"
```

4. 第二位评审填写 review/review.json。把该文件存到项目 reviews/ID.independent.json。保留构建号、manifest 摘要及各项权重。两份表都要有 reviewer、playerExperience、deliveryChecked、blockers 和各项 score、observation、polish、evidence。有警告时写 warningReview。polish 写清已修复内容或剩余限制。使用构建下真实相对路径。evidence 仅填写 captures/ 中的图片、pilot.json、film.json、visual.json 或 trailer.mp4。art-review.jpg 由程序单独校验，不在各项中重复填写。美术项引用 PNG，反馈和稳定性引用 pilot.json，动作有片时引用 trailer.mp4。总证据需含开场和移动后截图。缺失需求、穿模、卡关、输入失效、未授权资产和进度损坏列为阻断。
5. 执行 `factory.py approve ./demo`。失败时按 reviews/ID.result.json 的原因或优先级，修正 brief.json 或 src，重新 run，再分别复核新版本。通过后执行 `factory.py verify ./demo`，核对 current.json 所指产物。历史 5.0 和 5.1 已放行证书沿用当时规则，新构建使用双评审。其他引擎也要收集等价证据，专用脚本不会自动支持外部工程。

测试、诊断、用户主动要求的原型和制作进度请如实标识。达到预算或外部条件受阻时记录原因，禁止用合成评审放行真实作品。
