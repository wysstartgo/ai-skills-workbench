#!/usr/bin/env python3
"""Validate the project’s single-line MJ v9 format and explicitly requested traits."""

from __future__ import annotations

import argparse
from functools import lru_cache
import re
from pathlib import Path

DEPRECATED_MJ_PATTERNS = [
    (r"(?:^|\s)--(?:quality|q)(?:\s|$|=)", "本包的 MJ v9 首帧词不使用 --quality / --q 参数，请移除。"),
    (r"(?:^|\s)--(?:cref|oref)(?:\s|$|=)", "本包的 MJ v9 首帧词不使用 --cref / --oref 参数，请移除。"),
    (r"::\s*-?\d", "本包的 MJ v9 首帧词不使用 :: 多重提示词权重语法，请用具象视觉语言描述替代。"),
]

# A tool, medium or production technique does not imply photorealism.
PHOTOREAL_RE = re.compile(r"(?i)3d写实(?:材质|渲染|人物)?|pbr写实|写实3d渲染")
ADMIN_ROLE_SPEAK_RE = re.compile(r"(?:负责|governs\s+|is\s+responsible\s+for)\s*(?:画风|人设|作画|动画制作|线稿|构图|人物设计|色彩设计|(?:the\s+)?(?:art style|character design|line art))", re.I)


def has_affirmative_3d(body: str) -> str | None:
    for m in PHOTOREAL_RE.finditer(body):
        prefix = re.split(r"[。！？；,，!\?;\n]", body[max(0, m.start() - 20) : m.start()])[-1]
        if not re.search(r"(?i)(严禁|不要|禁止|拒绝|无|避免|零|不采用|不用|不做|no\s+|without\s+|zero\s+)", prefix):
            return m.group(0)
    return None


STYLE_KEYS = ("A", "A-en")


@lru_cache(maxsize=1)
def styles() -> dict[str, str]:
    """The recommended verbatim passage and its English translation have one canonical source."""
    ref = Path(__file__).resolve().parents[1] / "references/mj-style-lock.md"
    pairs = re.findall(r"(?m)^### (A|A-en)\n\n```text\n([^\n]+)\n```$", ref.read_text(encoding="utf-8"))
    if tuple(key for key, _ in pairs) != STYLE_KEYS:
        raise ValueError("MJ 推荐画风库缺项或重复，请核对 mj-style-lock.md。")
    return dict(pairs)


def scene_content(prompt: str) -> tuple[str, str]:
    """Exclude the common style block and parameter tail from scene matching."""
    body = re.split(r"(?:^|\s)--[a-zA-Z]", prompt.strip(), maxsplit=1)[0].strip()
    for key, prefix in styles().items():
        if body.startswith(prefix):
            return key, body[len(prefix):].strip()
    return "custom", body


def compose(scene: str, key: str = "A", aspect: str = "16:9") -> str:
    if key not in STYLE_KEYS or not re.fullmatch(r"[1-9]\d*:[1-9]\d*", aspect):
        raise ValueError("请选择固定画风与正整数宽高比。")
    if re.search(r"(?:^|\s)--[a-zA-Z]", scene):
        raise ValueError("组装输入只放具体画面，参数由组装器追加。")
    return f"{styles()[key]} {scene.strip()} --ar {aspect} --raw --v 9"


def check(prompt: str, traits: list[str] | None = None, allow_legacy_version: bool = False,
          mj_style: str = "auto") -> list[str]:
    stripped = prompt.strip()
    if not stripped or len(stripped.splitlines()) != 1:
        return ["请只检查单行 Midjourney 直投正文，不带多行说明、标题或视频正文。"]

    parts = re.split(r"((?:^|\s)--[a-zA-Z][\w-]*)", stripped, maxsplit=1)
    body = parts[0].strip()
    param_tail = "".join(parts[1:]).strip() if len(parts) > 1 else ""

    if not body:
        return ["未检测到 Midjourney 画面描述正文。"]

    errors: list[str] = []

    key, scene = scene_content(stripped)
    if mj_style != "custom":
        if key == "custom":
            errors.append("首帧默认应以完整推荐画风前缀（A 或 A-en）开头，再接具体画面；若使用自定画风请传 --mj-style custom。")
        elif mj_style not in ("auto", key):
            errors.append(f"首帧画风应为 {mj_style}，实际为 {key}。")
        if any(prefix in scene for prefix in styles().values()):
            errors.append("画风段只能选一段并放在首位，不得叠加或重复。")
        if not re.search(r"[A-Za-z\u4e00-\u9fff]", scene) or re.fullmatch(
                r"[\[【<（(]*\s*(?:画面|具体画面|画面内容|画面描述|scene|scene description)\s*[\]】>）)]*[。.]?", scene, re.I):
            errors.append("固定画风之后缺少具体画面。")

    if not allow_legacy_version:
        if not re.search(r"(?:^|\s)--v\s+9(?:\.\d+)?(?:\s|$)", param_tail):
            errors.append("首帧默认必须使用 Midjourney v9：未在末尾参数检测到 `--v 9`。")
        if re.search(r"(?:^|\s)--niji(?:\s|$)", param_tail):
            errors.append("检测到 `--niji` 参数；首帧统一使用 Midjourney v9（`--v 9`）配合具象视觉语言描述。")

    for pat, msg in DEPRECATED_MJ_PATTERNS:
        if re.search(pat, stripped, flags=re.I):
            errors.append(msg)

    polluted = has_affirmative_3d(body)
    if polluted:
        errors.append(f"本包的二维首帧设计请改用线条、体积与明暗描述，检测到写实渲染词 '{polluted}'。")

    if ADMIN_ROLE_SPEAK_RE.search(body):
        errors.append("检测到“负责 / governs”等行政分工句式；请将融合画风直接转化为真实可理解的线条、色彩与光影视觉描述。")

    # Required visual anchors must be in the actual scene.
    for t in traits or []:
        if not t.strip() or t not in scene:
            errors.append(f"首帧正文未包含指定视觉特征「{t}」。")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="存有单行 MJ v9 首帧直投提示词的文本文件")
    parser.add_argument(
        "--trait",
        action="append",
        default=[],
        metavar="具象视觉特征",
        help="可选：核验正文中必须出现的具象视觉特征或角色锚点",
    )
    parser.add_argument(
        "--allow-legacy-version",
        action="store_true",
        help="仅在用户明确指定非 v9 版本时放行版本参数检查",
    )
    parser.add_argument("--mj-style", choices=("auto", *STYLE_KEYS, "custom"), default="auto",
                        help="默认核对固定前缀，custom 仅供旧词或明确自定画风。")
    parser.add_argument("--compose", action="store_true", help="用画面内容文件组装单行词并打印。默认 A。")
    parser.add_argument("--aspect", help="组装时使用的画幅，默认 16:9")
    args = parser.parse_args()
    if args.aspect and not args.compose:
        parser.error("--aspect 只用于 --compose。")
    try:
        text = args.file.read_text(encoding="utf-8-sig")
        if args.compose:
            text = compose(text, "A" if args.mj_style == "auto" else args.mj_style, args.aspect or "16:9")
        errors = check(text, args.trait, args.allow_legacy_version, args.mj_style)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if errors:
        parser.exit(1, "\n".join(errors) + "\n")
    print(text if args.compose else "PASS  已核对单行格式、画风选项、项目参数与画面原词。未验证出图效果。")


if __name__ == "__main__":
    main()
