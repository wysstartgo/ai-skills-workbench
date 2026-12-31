# GPT Game 3D Studio 7.0.0

[中文说明](README.zh-CN.md) · [Install](#install-and-try-a-build) · [Skill guide](SKILL.md) · [Changelog](CHANGELOG.md)

Create original 3D games with GPT in Codex. Turn a story beat and a concept frame into a playable scene, replay player inputs and capture a gameplay trailer.

## TRACEBOUND · 拾迹之旅

**[▶ Play in your browser](https://tracebound.world/)**　　[12-second trailer excerpt · silent MP4](https://raw.githubusercontent.com/lhlGitHub/gpt-game-3d-studio/main/docs/tracebound/opening.mp4)　　[11 production studies](references/tracebound.md)

[![Play Tracebound. A girl in a tin boat rows beneath giant blossoms.](docs/tracebound/creek.jpg)](https://tracebound.world/)

<p align="center">
  <a href="docs/tracebound/depths.jpg"><img src="docs/tracebound/depths.jpg" width="32%" alt="Diving into the glass city"></a>
  <a href="docs/tracebound/encounter.jpg"><img src="docs/tracebound/encounter.jpg" width="32%" alt="Face to face with the giant crab"></a>
  <a href="docs/tracebound/town.jpg"><img src="docs/tracebound/town.jpg" width="32%" alt="Rowing home at dusk"></a>
</p>

*Tracebound is an independent game and the creative reference for this skill. Frames from the 40.9.1 gameplay trailer.*

## Try it in Codex

> Use $gpt-game-3d-studio to create an original 3D exploration game in a foggy harbor. The route appears in the water only when the player stops rowing. Start with a concept frame from the player's viewpoint. Build a scene where I can row, stop, take a wrong turn and find my way back. Refine the water and camera against the concept, then film a gameplay trailer.

## Install and try a build

Use Git, Python 3.9+ with venv, Node.js 18+, npm and a WebGL 2 capable browser. These commands target macOS and Linux. Setup downloads dependencies and Chromium. Set STUDIO_CHROME to reuse an existing Chromium executable.

```sh
S="${CODEX_HOME:-$HOME/.codex}/skills/gpt-game-3d-studio"
git clone --branch main --depth 1 https://github.com/lhlGitHub/gpt-game-3d-studio.git "$S"
mkdir -p "$HOME/game-studio-work"
cd "$HOME/game-studio-work"
python3 "$S/scripts/setup_studio.py" --install
. .studio-runtime/bin/activate
python3 "$S/scripts/factory.py" create ./demo --idea 'A mechanical moth must fold wings to fly through the clock.'
```

This command builds a three-chapter flight demo and a 36-second in-engine trailer. Follow `demo/candidate.json` to play `index.html` or watch `trailer.mp4`. For a custom game, GPT authors the world, rules, audio and tests. The local runner supports flight, three turn-based scenarios and custom decision graphs. Other mechanics require a project adapter.

Use Blender, procedural geometry, licensed models or optional Tripo MCP. For final delivery, both independent reviewers must give the weighted total and all seven visual categories at least 9.5/10.

[One-sentence workflow](references/director7.md) · [Build guide](references/factory.md) · [Assets](references/assets5.md) · [Visual comparison](references/cinematic.md) · [Review criteria](references/gate5.md) · [Tests](references/validation.md)

## License

Original skill code and documentation use the [MIT license](LICENSE). Keep the [third-party notices](assets/THREE-LICENSE.txt). The game, footage and stills remain subject to their own rights. The skill license grants no rights to reuse them in another project.
