#!/usr/bin/env python3
"""Seedance 2.5 制片预算核算、结构化提示词脚手架与生成前 14 项安检工具（Python 3 标准库）。

子命令：
  budget     计算 Draft 480p vs 直出高清（720p / 1080p / 4K）的积分对比与回本门槛
  scaffold   生成各管线/类型标准结构化提示词模板
  preflight  对照「生成前 14 项检查」和「12 条防失败规则」自动体检提示词文本
"""
import argparse
import pathlib
import re
import sys

RATES_PER_SEC = {
    "480p": 3,
    "720p": 7,
    "1080p": 16,
    "4k": 28,
}

TEMPLATES = {
    "structured": """[GLOBAL STYLE] {style} Aspect ratio {ratio}. Natural film grain. No stylized glow, no lens flares, no text on screen.
[SCENE] {scene}
[CHARACTERS] <CharA>, <description>. One person only. (If 2+ people, list exact headcount & left-to-right seating/standing order.)
[LOCATION] <Place description separated from characters and props.>
[FIRST FRAME AND BLOCKING] <CharA> stands at frame left facing right.

{shots_block}
[OPTICS] 35mm for wides and mediums. 50mm or 85mm for close-ups.
[CAMERA] State one move per shot (or "static camera"). No orbit, no zoom.
[PHYSICS] Describe material, weight, forces and loose objects (hair, bag, fabric, liquid) separately.
[LIGHTING] Motivated key light source and exact direction. No other sources.
[AUDIO] <ambient sound, action effects> No music. No dialogue. (Or use Dialogue language: ... {{line}} and (low music))

[FORMAT MODE] {shots} shots, {cuts} hard cuts, {seconds} seconds. Real-time motion in every shot.
[ACTION TIMING] Pin key beats to exact timestamps.
[STILLNESS LOCK] List background people and props that stay still.
[POSITIVE LOCKS] Same face, same wardrobe, same props and exact headcount in every frame.
""",
    "single-take": """[FORMAT MODE] {ratio}. 24 fps look, 180-degree shutter, natural motion blur. One take, no cuts, {seconds} seconds. Real-time speed. No music. No subtitles.
@char_lead in @loc_main.

First frame: <wide shot setup, initial pose and sightline>.
The camera tracks steadily for the whole take (one camera path only).
0-{mid} seconds: <initial action and environmental interaction>.
{mid}-{seconds} seconds: <climax beat and arrival>. Hold on the final stable frame for 1 second.

[OPTICS] 40mm anamorphic look, deep focus.
[LIGHTING] <motivated natural source and direction>.
<footsteps, wind, tactile prop sound>
""",
    "ugc-ad": """@image1 defines the product: <product_name>, exact colour, hinge/mechanism and proportions. Keep the logo exact.
@image2 defines the presenter: face, hair, build and outfit. One person only.
@image3 defines the room: layout and natural light direction only. Ignore any people in it.

Shot setup: vertical 9:16. Selfie-style medium close-up, phone propped on a steady surface, static framing with slight natural sway.
Frame layout: face in upper half, <product_name> at chest height in centre. Keep top 14%, bottom 35% and 6% sides clear for platform UI/captions.

0-3 seconds: presenter looks at lens and holds up <product_name>. Presenter says in English, natural tone: {{Short hook line (1 sentence).}}
3-7 seconds: presenter demonstrates the exact physical mechanism clearly.
7-{seconds} seconds: presenter finishes the demo and smiles. Presenter says in English: {{Short payoff line.}}

Look and finish: window daylight from frame left, real skin texture, phone-camera sharpness, no beauty filter.
<tactile click/mechanism sound, quiet room tone> No music.
AVOID: walking, zooms, extra fingers, warped logo, spilled liquid, text on screen, second product copy.
""",
    "avatar": """@image1 defines the avatar: crisp front-facing identity, hair and outfit. Use it for the person only and ignore its background.
@audio1 is the voice track. The avatar's lips sync exactly to @audio1, and it is the only speech in the shot.

Medium shot in <clean setting>. The avatar stands still and faces the camera with relaxed shoulders. Static camera at eye level, 50mm look.
0-0.5 seconds: a small natural breath in.
From 0.5 seconds: the avatar speaks (1-2 short sentences fitting {seconds}s at 2-3 words/sec), lips in sync with @audio1, light hand gestures below chest.
Last 0.5 seconds: mouth closed cleanly, slight nod.
<quiet room tone> No music.
""",
    "edit": """Edit @video1. Goal: <state exact single change, e.g. replace the label / remove cyclist between 4-7s / replace background with @image1>.
@video1 is the only master for composition, camera, timing, lighting and sound.
@image1 defines <new element only: artwork, colours and proportions>. Ignore its background.
Scope: <exact object or area, and exact time range/frames>.
Preserve: <list everything that must stay untouched: face, wardrobe, reflections, hands, all motion and other audio>.
Timeline: <new element follows exact rotation, occlusion and exit frame>.
""",
    "extend-forward": """Extend @video1 forward by {seconds} seconds.
Boundary state (last frame of @video1): <describe exact position, pose, props, light direction and framing>.
New event: <single clear action advancing from that exact pose>.
Continuity: same character(s), same wardrobe, same light source, same focal length look. <camera move or "stops moving">.
<matching ambient and action effects> No music. No dialogue.
""",
    "extend-backward": """Extend @video1 backward by {seconds} seconds.
End frame of the new segment (must match first frame of @video1): <exact wide/medium framing, character position, props and light>.
New event before it: <character enters/acts prior to first frame and lands in the exact opening pose>.
Continuity: same wardrobe, same light direction, same camera lens look. Finishes in the exact pose of @video1's first frame.
<matching ambient and action effects> No music. No dialogue.
""",
    "script-meta": """You are writing a Seedance 2.5 prompt for one {seconds}-second request.
Use only these Element tags, spelled exactly: @char_main, @prop_item-closed, @prop_item-open, @loc_scene.
@prop_item-closed and @prop_item-open are the same object in two states. State this explicitly in the prompt.
Write {shots} shots with consecutive time ranges that add up to {seconds} seconds, separated by HARD CUT.
For each shot give: shot size, one camera move at most (or "static camera"), the action with one main change, and the end state.
Then add OPTICS, LIGHTING and AUDIO blocks, a FORMAT MODE line with shot count, total length, and "Real-time motion", and a POSITIVE LOCKS line for faces, wardrobe and exact headcount.
Dialogue goes in curly brackets {{}} with the language named. Effects go in angle brackets <>. Music goes in round brackets ().
Do not invent characters, props or locations that are not in the tag list.
Scene for this request: [paste scene description]
""",
}


def cmd_budget(args):
    sec = args.seconds
    q_key = args.quality.lower()
    if q_key not in ("720p", "1080p", "4k"):
        sys.exit("错误：终稿画质 --quality 仅支持 720p、1080p 或 4k。")
    if sec < 4 or sec > 30:
        print(f"[提示] 单次生成原生时长范围为 4–30 秒（当前传入 {sec} 秒，将按线性单价估算）。", file=sys.stderr)

    draft_rate = RATES_PER_SEC["480p"]
    final_rate = RATES_PER_SEC[q_key]
    draft_unit = draft_rate * sec
    final_unit = final_rate * sec

    takes = max(1, args.takes)
    keepers = max(1, min(args.keepers, takes))

    straight_total = takes * final_unit
    draft_first_total = takes * draft_unit + keepers * final_unit
    diff = straight_total - draft_first_total
    pct = (diff / straight_total * 100.0) if straight_total else 0.0
    threshold = (1.0 - draft_rate / final_rate) * 100.0
    keep_rate = (keepers / takes) * 100.0

    print(f"=== Seedance 2.5 积分账本对比（{sec} 秒 · 目标终稿 {args.quality.upper()}）===")
    print(f"  单条草稿 (480p, 3 积分/秒)：{draft_unit} 积分")
    print(f"  单条终稿 ({args.quality.upper()}, {final_rate} 积分/秒)：{final_unit} 积分")
    print(f"  方案配置：共试跑 {takes} 次，最终保留 {keepers} 条成片（保留率 {keep_rate:.1f}%）")
    print("-" * 58)
    print(f"  ① 全程直出 {args.quality.upper()}：{straight_total:,} 积分")
    print(f"  ② 先 480p 草稿再转 {args.quality.upper()}：{draft_first_total:,} 积分")
    if diff > 0:
        extra_drafts = diff // draft_unit
        print(f"  结论：先出草稿【立省 {diff:,} 积分（省 {pct:.1f}%）】，省下的积分可多试 {extra_drafts} 条创意！")
    elif diff == 0:
        print("  结论：两种方案花费持平（若考虑风险隔离，仍建议草稿）。")
    else:
        print(f"  结论：本次保留率 ({keep_rate:.1f}%) 高于回本阈值 ({threshold:.1f}%)，草稿多花 {-diff:,} 积分。")
    print(f"  回本法则：对于 {args.quality.upper()} 成片，只要保留率低于 {threshold:.1f}%，Draft 模式永远更划算。")


def cmd_scaffold(args):
    sec = args.seconds
    shots = max(1, args.shots)
    cuts = max(0, shots - 1)
    tpl = TEMPLATES[args.type]

    # Build consecutive shot skeleton
    step = sec // shots
    rem = sec % shots
    cur = 0
    shot_lines = []
    for i in range(1, shots + 1):
        dur = step + (1 if i <= rem else 0)
        nxt = cur + dur
        shot_lines.append(
            f"SHOT {i}, {cur}s to {nxt}s. <Shot size, e.g. Wide / Medium / Close-up>. "
            f"<One main action and end state>. Static camera."
        )
        if i < shots:
            shot_lines.append("HARD CUT.")
        cur = nxt

    rendered = tpl.format(
        style=args.style or "Naturalistic cinematic drama.",
        scene=args.scene or "One concise sentence describing what happens, where, and mood.",
        ratio=args.ratio,
        seconds=sec,
        shots=shots,
        cuts=cuts,
        mid=sec // 2,
        shots_block="\n".join(shot_lines) + "\n",
    )
    print(rendered.strip())


def parse_time_ranges(text):
    ranges = []
    for m in re.finditer(r"\b(\d+(?:\.\d+)?)\s*(?:s\s*)?(?:to|-|–)\s*(\d+(?:\.\d+)?)\s*(?:s|seconds?)\b", text, re.I):
        a, b = float(m.group(1)), float(m.group(2))
        if b > a:
            ranges.append((a, b))
    return ranges


def cmd_preflight(args):
    if args.file:
        text = pathlib.Path(args.file).read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()

    raw = text.strip()
    words = len(re.findall(r"\S+", raw))
    issues = []
    warnings = []
    passed = []

    is_edit = bool(re.match(r"^\s*Edit\s+@video", raw, re.I))
    is_extend = bool(re.match(r"^\s*Extend\s+@video", raw, re.I))

    # 1. File reference mapping & exclusions
    refs = sorted(set(re.findall(r"@(?:image|video|audio)\d+\b", raw)))
    if refs:
        passed.append(f"检测到文件引用：{', '.join(refs)}")
        if not re.search(r"\b(ignore|only|not the people|use the layout|defines)\b", raw, re.I):
            warnings.append("[Check #2 排除项] 引用了外部素材，但未见明确排除项（如 Ignore its background / use layout only）")
        else:
            passed.append("[Check #2] 已包含参考边界/排除说明")

    # 2. Elements check
    elems = sorted(set(re.findall(r"@(?:char|prop|loc)_[A-Za-z0-9_-]+", raw)))
    if elems:
        passed.append(f"检测到 Element 标签 ({len(elems)} 个)：{', '.join(elems)}（粘贴后请确认均已变成高亮激活态）")

    # 3. Keyframe role wording trap
    if re.search(r"first and last frames|start and end frames", raw, re.I):
        issues.append("[Check #3 关键帧混写] 请分别用独立句子指定 Start Frame 与 End Frame，不要在一句话里合写 'first and last frames'")

    # 4. Multi-shot HARD CUT & time ranges continuity
    shot_headers = re.findall(r"\bSHOT\s+\d+\b", raw, re.I)
    hard_cuts = len(re.findall(r"\bHARD\s+CUT\b", raw, re.I))
    if len(shot_headers) > 1:
        if hard_cuts < len(shot_headers) - 1:
            issues.append(f"[Check #9 硬切标记缺失] 检测到 {len(shot_headers)} 个 SHOT，但仅有 {hard_cuts} 个 HARD CUT（建议每两镜之间独立一行写 HARD CUT.）")
        else:
            passed.append(f"[Check #9] {len(shot_headers)} 个镜头与 {hard_cuts} 个 HARD CUT 匹配")

    tr = parse_time_ranges(raw)
    if tr and not is_edit and not is_extend:
        # Check continuity for top-level sequential ranges starting from 0
        seq = sorted(tr, key=lambda x: (x[0], x[1]))
        gaps = []
        overlaps = []
        for idx in range(1, len(seq)):
            prev_end = seq[idx - 1][1]
            cur_start = seq[idx][0]
            if cur_start > prev_end + 1e-6:
                gaps.append(f"{prev_end:g}s→{cur_start:g}s")
            elif cur_start < prev_end - 1e-6:
                overlaps.append(f"{cur_start:g}s<{prev_end:g}s")
        max_end = max(b for _, b in seq)
        if gaps:
            warnings.append(f"[Check #8 时间段有空档] 检测到时间断档：{', '.join(gaps)}")
        if overlaps:
            warnings.append(f"[Check #8 时间段有重叠] 检测到重叠：{', '.join(overlaps)}")
        if args.seconds and abs(max_end - args.seconds) > 0.5:
            issues.append(f"[Check #8 总时长不匹配] 时间段终点为 {max_end:g}s，与设定片长 {args.seconds}s 不一致")
        elif not gaps and not overlaps:
            passed.append(f"[Check #8] 时间段连续（终点 {max_end:g}s）")

    # 5. Camera & real-time motion
    if not is_edit:
        if re.search(r"static camera|push in|pull out|dolly|crane|pan|tilt|handheld|tracking|tracks|follow|orbit", raw, re.I):
            passed.append("[Check #7] 已写明具体运镜或 static camera")
        else:
            warnings.append("[Check #7 运镜缺失] 未检测到明确运镜词或 static camera，镜头可能随机飘移")

        if re.search(r"real-time\s*(?:motion|speed)", raw, re.I):
            passed.append("[Check #10] 已锁定 real-time motion 防意外慢动作")
        else:
            warnings.append("[Check #10 速度缺失] 未见 real-time motion / real-time speed，模型可能自动放慢动作")

    # 6. Sound layer boundaries
    has_dialogue = "{" in raw and "}" in raw
    has_music_rule = bool(re.search(r"no music", raw, re.I) or re.search(r"\([^)]+\)", raw))
    if has_dialogue and not re.search(r"\b(English|Chinese|Mandarin|Spanish|Japanese|Korean|French|German|Dialogue language)\b", raw, re.I):
        warnings.append("[Check #11 台词语种缺失] 使用了 { } 台词标记，非中文台词请务必在前面声明语言（如 says in English:）")
    if has_music_rule:
        passed.append("[Check #11] 已明确音乐开启或 No music 边界")
    else:
        warnings.append("[Check #11 声音边界缺失] 未写 'No music' 或 (音乐) 层，模型可能凭空加入不想要的配乐")

    # 7. Exact screen text warning
    if re.search(r"【[^】]+】|subtitle|text on screen:\s*['\"]", raw, re.I) and not re.search(r"no text|no subtitles", raw, re.I):
        warnings.append("[Check #12 屏幕文字提醒] 精确字幕、价格与标题易在视频模型中乱码，建议移除并改为在后期剪辑软件添加")

    print(f"=== Seedance 2.5 生成前 14 项预检报告（共 {words} 词）===")
    for p in passed:
        print(f"  [PASS] {p}")
    for w in warnings:
        print(f"  [WARN] {w}")
    for err in issues:
        print(f"  [FAIL] {err}")
    if not is_edit and not is_extend:
        print("  [TIP] 记得先跑 480p Draft（3 积分/秒）确认构图/动作/声音后再渲染 1080p/4K 成片！")
    sys.exit(0 if not issues else 1)


def main():
    parser = argparse.ArgumentParser(
        description="Seedance 2.5 预算核算、提示词脚手架与生成前 14 项安检工具。"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("budget", help="计算 Draft 480p 与直出高清的积分对比及省钱比例")
    p_b.add_argument("--seconds", type=int, default=10, help="单条片长（4–30 秒，默认 10）")
    p_b.add_argument("--quality", default="1080p", choices=["720p", "1080p", "4k", "4K"], help="目标成片画质")
    p_b.add_argument("--takes", type=int, default=5, help="总试跑次数（默认 5）")
    p_b.add_argument("--keepers", type=int, default=1, help="最终保留转高清条数（默认 1）")

    p_s = sub.add_parser("scaffold", help="生成各类型标准提示词结构模板")
    p_s.add_argument("--type", required=True, choices=list(TEMPLATES.keys()), help="模板类型")
    p_s.add_argument("--seconds", type=int, default=15, help="总时长秒数（默认 15）")
    p_s.add_argument("--shots", type=int, default=3, help="镜头数（仅 structured / script-meta 生效，默认 3）")
    p_s.add_argument("--ratio", default="16:9", choices=["21:9", "16:9", "4:3", "1:1", "3:4", "9:16"], help="画幅比例")
    p_s.add_argument("--style", default="", help="可选：全局风格描述")
    p_s.add_argument("--scene", default="", help="可选：一句话场景事件")

    p_p = sub.add_parser("preflight", help="对照 14 项检查单审计提示词文本")
    p_p.add_argument("--file", default="", help="提示词文件（不传则读 --text 或 stdin）")
    p_p.add_argument("--text", default="", help="直接传入提示词文本")
    p_p.add_argument("--seconds", type=int, default=0, help="可选：预期总片长（用于校验时间段求和）")

    args = parser.parse_args()
    {"budget": cmd_budget, "scaffold": cmd_scaffold, "preflight": cmd_preflight}[args.cmd](args)


if __name__ == "__main__":
    main()
