# 7.0 技术验证

按[安装说明](../README.zh-CN.md)设置 S、准备依赖并激活环境。在工作目录运行以下命令。

```sh
OUT="$(mktemp -d)"
python3 -m unittest discover -s "$S/tests"
python3 "$S/tests/smoke.py" "$OUT" --genres slalom duel garden --game-only
python3 "$S/scripts/factory.py" create "$OUT/flight" --idea '机械蛾在天文钟里展翅接住星火，收翼穿过齿环，最后点燃太阳。'
python3 "$S/scripts/factory.py" create "$OUT/inverted" --idea '机械蛾惧光竞速，必须收翼避光。' --game-only
```

- 单元测试覆盖路线可解性、相反动作、输入歧义、事件时间、资源变更、评审隔离和分数边界。测试中的评分数据为合成样本。
- 已在 macOS Chromium 回放三种离散机制。飞行测试从正常入口检查键盘和暂停，另以可控时间步检查三章共 24 个目标、误操作、重试、章节恢复、结局与双指输入。对照项目切换到相反姿势规则并改变速度，再次通过路线检查。
- 飞行成片按 1920×1080、24 fps 输出 864 帧。制作时另加授权音频和美术目标图。上方命令生成静音技术样片。要生成逐章画面对照，先使用 init，放入 art-target.png 后再 run。
- 触摸与横竖屏使用模拟视口。帧间隔仅代表测试环境。检查结果不代表其他设备、题材或美术质量。独立评审见[交付要求](gate5.md)。
