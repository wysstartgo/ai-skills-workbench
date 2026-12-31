# GPT Game 3D Studio 7.0.0

[English](README.md) · [安装](#安装和试跑) · [制作手册](SKILL.md) · [更新记录](CHANGELOG.md)

用 GPT 和 Codex 制作原创 3D 游戏。从剧本和概念图出发，搭建可玩场景，回放玩家操作，录制实机预告。

## 拾迹之旅 · 湖底的回声

**[▶ 立即试玩](https://tracebound.world/)**　　[《乘浪》12 秒无声预览](https://raw.githubusercontent.com/lhlGitHub/gpt-game-3d-studio/main/docs/tracebound/opening.mp4)　　[11 项制作实验](references/tracebound.md)

[![红衣女孩乘着罐头小船穿过花溪，点击试玩《拾迹之旅》](docs/tracebound/creek.jpg)](https://tracebound.world/)

<p align="center">
  <a href="docs/tracebound/depths.jpg"><img src="docs/tracebound/depths.jpg" width="32%" alt="潜入湖底的玻璃城"></a>
  <a href="docs/tracebound/encounter.jpg"><img src="docs/tracebound/encounter.jpg" width="32%" alt="女孩与巨钳相遇"></a>
  <a href="docs/tracebound/town.jpg"><img src="docs/tracebound/town.jpg" width="32%" alt="黄昏划船归港"></a>
</p>

*画面选自《拾迹之旅》40.9.1 实机宣传片。这款独立开发的游戏为本 Skill 提供品质参考。*

## 在 Codex 中试试

> 用 $gpt-game-3d-studio 做一款原创 3D 探索游戏。玩家划船穿过雾港，只有停桨后，倒影才会显出航道。先画出玩家视角，再做一段能划船、停桨、走错路又能折返的场景。对照概念图打磨水面和镜头，最后拍一支实机预告。

## 安装和试跑

需要 Git、Python 3.9+（含 venv）、Node.js 18+、npm 和支持 WebGL 2 的 Chromium。以下命令用于 macOS 或 Linux。首次安装需联网下载依赖和浏览器。指定 STUDIO_CHROME 可复用现有 Chromium。

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/gpt-game-3d-studio"
git clone --branch main --depth 1 https://github.com/lhlGitHub/gpt-game-3d-studio.git "$S"
mkdir -p "$HOME/game-studio-work"
cd "$HOME/game-studio-work"
python3 "$S/scripts/setup_studio.py" --install
. .studio-runtime/bin/activate
python3 "$S/scripts/factory.py" create ./demo --idea '机械蛾展翅接住星火，收翼穿过天文钟的齿环。'
```

这条命令生成三章飞行示例和 36 秒实机预告。打开 `demo/candidate.json` 所指目录，试玩 `index.html` 或查看 `trailer.mp4`。定制作品由 GPT 创作世界、机制、音频与测试。内置执行器支持飞行、三种离散玩法和自定义决策图，其他机制由 GPT 编写适配。

建模可用 Blender、程序化几何体、授权素材或可选的 Tripo MCP。正式交付需两份独立评审，加权总分和七项视觉分数均须达到 9.5/10。

[一句创意启动](references/director7.md) · [工作流程](references/factory.md) · [模型导入](references/assets5.md) · [画面对照](references/cinematic.md) · [验收标准](references/gate5.md) · [测试记录](references/validation.md)

## 许可

原创 Skill 代码与文档采用 [MIT](LICENSE)，请保留[第三方声明](assets/THREE-LICENSE.txt)。游戏、影片和实机截图的权利单独保留，Skill 的许可不涵盖这些媒体的再使用。
