#!/usr/bin/env python3
"""Vary the creative brief, screen four short treatments, and recall a selected one.

Only the search directions and display order vary. No scores, no network, no
automatic winner. The export contains short pieces of creative writing only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import re
import secrets
import sys
import unicodedata


# Each list suggests a different kind of departure. No stock scenario or answer.
QUESTIONS = {
    "action": (
        (
            "让通常较晚得手的一方先成功。对手从这个成功里读到了什么？",
            "允许对手按自己的意图把动作做完。那样，主角刚好还能完成什么？",
            "让真正受威胁的目标在交手前就开始改变。谁最先为此放弃了优势？",
            "尝试让看起来最有力的一招主动落空，落空留下的东西有何用途？",
            "最想先抢到的东西如果必须让给对方，谁反而能改变局势？",
        ),
        (
            "换掉第一处接触的高度、来向和能施力的一侧，试到最后一次脱离。",
            "把会移动和不动的东西分开，找两条轨迹只相逢一次的时刻。",
            "让一个动作从拦截变成承重、导向或卸力，人物因此怎样改走另一条路？",
            "让同一股力不经停顿连续传到另一个地方，结果在哪里才看得出来？",
            "让本来足够的距离、净空或接触时间先失效。能否借现有条件跨过这道限制？",
        ),
        (
            "让观众先看懂危险，角色迟半拍才看懂。他还能做出什么独有选择？",
            "让镜头被一次可信的假动作带错，回头时让观众发现真正目标早已在场。",
            "从对方最怕发生的那幅画开始构想，倒推他会主动采取的防范和代价。",
            "把最大动势留给被影响的东西。哪个看似很小的决定值得观众屏气？",
            "把观众注意力放在一件即将错过的事情上。哪一次干预使它造成意外后果？",
        ),
    ),
    "drama": (
        (
            "让承受消息的人先有准备。谁意识到得最晚，结局里失去了什么？",
            "让一方先实现一个很小的愿望，却得不到原来期待的反应。",
            "从最不愿被看穿的人开始。哪件日常小事暴露了他的真正偏爱？",
            "把主动权交给原本只会接受的人。谁必须临时放弃一种礼貌？",
            "让双方都做对了一件事，彼此的理解却互相错开。何时相遇？",
        ),
        (
            "让本来应该发生的动作缺席。先拍到观众为何会等它发生。",
            "交换一次谁配合谁的日常分工。前后两个人分别多做或少做了什么？",
            "让前一拍造成的痕迹成为后一拍必须处理的现实，换一个结局动作。",
            "让两件原本各做各的事互相牵制，谁先停下手里的事？",
            "设想人物想恢复原样，却悄悄保留了一个差别。让差别引发行动。",
        ),
        (
            "试着让观众和人物在不同时间看懂同一件事，改写最先能看见的证据。",
            "把原来当作背景的动作移到前景，谁留在画面边缘，做了违背预期的事？",
            "让一个节奏先变得熟悉，再被另一个人接走。节奏变化怎样改写关系？",
            "换掉揭晓真相的证据，试用一次没能掩住的反应改变结局。",
            "把最郑重的选择藏在最普通的动作里，留一个能回头认出的后果。",
        ),
    ),
    "visual": (
        (
            "第一眼以为看的是什么？改变尺度或范围，让同一事物承担新用途。",
            "从最安静的结局倒推，哪一个很小的变化需要很久才能到达？",
            "让原本属于边角的对象决定画面最后停在哪里。",
            "取一处本来一直在发生的事，让它独立推动两次变化。",
        ),
        (
            "交换承载物与被承载物的作用，保留能辨认它们的特征。",
            "换一种因果顺序，先看见痕迹，再从另一个位置看见原因。",
            "让一个变化受限于表面的软硬、形状或张力，代价最后留在哪里？",
            "从消失处开始，借被遮住、被挤开或被照亮的东西读出过程。",
        ),
        (
            "让明暗或负空间完成一次视线交接，新焦点改变了什么？",
            "用同一构图里的快慢差制造预期，决定性变化交给慢的一层。",
            "让观众误认运动的来源。再给一个可对照的固定参照。",
            "让结尾回到一个相似轮廓，只改变决定含义的那处关系。",
        ),
    ),
}

LABELS = ("A", "B", "C", "D")


def draw(kind: str, seed: int) -> dict:
    rng = random.Random(seed)
    return {"seed": seed, "kind": kind, "directions": [rng.choice(g) for g in QUESTIONS[kind]]}


def crossing(early: list[str], late: list[str], seed: int) -> list[dict[str, str]]:
    for pair in (early, late):
        if len(pair) != 2 or not all(compact(x) for x in pair) or compact(pair[0]) == compact(pair[1]):
            raise ValueError("每个分歧需要两个不同且非空的创作条件。")
    combinations = [{"early": a.strip(), "late": b.strip()} for a in early for b in late]
    random.Random(seed ^ 0x517).shuffle(combinations)
    return combinations


def compact(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def screen(raw: str, seed: int) -> dict:
    lines = [s.strip() for s in raw.splitlines() if s.strip()]
    if len(lines) != 4:
        raise ValueError("请给四条短稿，各一行。")
    items = []
    for i, line in enumerate(lines, 1):
        fields = [part.strip() for part in re.split(r"[|｜]", line)]
        if len(fields) != 3 or not all(compact(part) for part in fields):
            raise ValueError(f"第 {i} 条应有三个非空部分，以竖线隔开。")
        items.append("｜".join(fields))
    if len({compact(part) for part in items}) != 4:
        raise ValueError("有重复短稿。用不同的具体动作重写其中一条。")
    # Lexical overlap is a reminder to inspect, never a quality or novelty score.
    original = items[:]
    rng = random.Random(seed)
    rng.shuffle(items)
    if items == original:
        items.append(items.pop(0))
    warning = []
    for index, label in enumerate(("开头", "转变", "落幅")):
        values = [compact(line.split("｜")[index]) for line in items]
        if len(set(values)) < len(items):
            warning.append(f"有相同的{label}。核对它是指定条件，还是可以换掉的决定。")
    sizes = [len(compact(item)) for item in items]
    if max(sizes) > min(sizes) * 2:
        warning.append("有短稿长出一倍以上。先把可见动作补到同等清晰再比较。")
    return {"takes": dict(zip(LABELS, items)), "checks": warning}


def pick(doc: dict, label: str) -> dict:
    takes = doc.get("takes") if isinstance(doc, dict) else None
    if not isinstance(takes, dict) or set(takes) != set(LABELS) or label not in takes:
        raise ValueError("需要本次 screen 的完整四条短稿及对应字母。")
    if not all(isinstance(x, str) and len(x.split("｜")) == 3 for x in takes.values()):
        raise ValueError("短稿格式已改变，请重新 screen。")
    return {"selected": label, "treatment": takes[label]}


def finalists(doc: dict, text: str, seed: int) -> dict:
    """Shuffle two authored scene excerpts. Do not score or select."""
    excerpts = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        fields = [s.strip() for s in re.split(r"[|｜]", line, maxsplit=1)]
        if len(fields) != 2 or fields[0] not in LABELS or not compact(fields[1]):
            raise ValueError("每行写原短稿字母、竖线、一段可独立阅读的演出。")
        label, scene = fields
        pick(doc, label)
        if label in excerpts:
            raise ValueError("决选应来自两条不同的短稿。")
        excerpts[label] = scene
    if len(excerpts) != 2 or len({compact(v) for v in excerpts.values()}) != 2:
        raise ValueError("需要两个不同的演出片段。")
    keys = list(excerpts)
    random.Random(seed).shuffle(keys)
    return {"takes": doc["takes"], "finalists": {k: excerpts[k] for k in keys}}


def read(source: str) -> str:
    return sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8-sig")


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    for name in ("draw", "screen", "duel", "pick"):
        p = sub.add_parser(name)
        if name != "pick":
            p.add_argument("--seed", type=int, help="复现某次探索或排列，仅供本地复核")
        if name == "draw":
            p.add_argument("kind", choices=tuple(QUESTIONS))
            p.add_argument("--early", nargs=2, metavar=("E1", "E2"), help="早段两种互斥的选择")
            p.add_argument("--late", nargs=2, metavar=("L1", "L2"), help="两种抵达结果的手段")
        elif name == "duel":
            p.add_argument("screen", type=Path)
            p.add_argument("file", nargs="?", default="-", help="两个演出片段，每行以原字母和竖线开头")
        elif name == "screen":
            p.add_argument("file", nargs="?", default="-", help="四行短稿，省略则读标准输入")
        else:
            p.add_argument("file")
            p.add_argument("label", choices=LABELS)
        p.add_argument("--out", type=Path, help="另存到新文件，已有文件不覆盖")
    args = cli.parse_args()
    try:
        if args.command == "pick":
            doc = json.loads(read(args.file))
            result = pick(doc, args.label)
            if "finalists" in doc:
                options = doc["finalists"]
                if not isinstance(options, dict) or args.label not in options or len(options) != 2:
                    raise ValueError("入选字母不在两份决选作品内。")
                checked = []
                for k, v in options.items():
                    if k not in LABELS or not isinstance(v, str) or not compact(v):
                        raise ValueError("决选作品数据损坏。")
                    checked.append(compact(v))
                if checked[0] == checked[1]:
                    raise ValueError("决选作品不应完全相同。")
                result["finalists"] = options
        else:
            seed = args.seed if args.seed is not None else secrets.randbits(48)
            if args.command == "duel":
                result = finalists(json.loads(read(str(args.screen))), read(args.file), seed)
            elif args.command == "draw":
                result = draw(args.kind, seed)
            else:
                result = screen(read(args.file), seed)
        if args.command == "draw" and (args.early or args.late):
            if not (args.early and args.late):
                raise ValueError("请同时提供 --early 与 --late，或均省略以只读问题。")
            result["pairs"] = crossing(args.early, args.late, seed)
        value = json.dumps(result, ensure_ascii=False, indent=2)
        if args.out:
            with args.out.open("x", encoding="utf-8") as dest:
                dest.write(value + "\n")
        print(value)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
