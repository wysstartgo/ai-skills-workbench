#!/usr/bin/env python3
"""python3 -IB scripts/combat_regression.py 盲测目录

只读复核预登记、封稿、时间轴与逐项引文，按两位评审的原始分等权相加。
评审 1 用封稿顺序，评审 2 交换甲乙。无法证明评审独立性或判断创作质量。
"""
import hashlib
import json
import re
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

DIMENSIONS = ("技能设计", "连续攻防", "二维作画", "极限运镜", "打击反馈")
SIDES = ("甲", "乙")
HEADERS = (
    "01｜全局画风锁定", "02｜角色与素材锁定", "03｜场景与空间锁定",
    "04｜色彩与光影设计", "05｜动作与战斗演出", "06｜特效美术设计",
    "07｜分镜时间轴", "08｜声音设计", "09｜连续性与负面约束",
)
CUT = re.compile(r"CUT ([0-9]{2,})｜([0-9]{2}(?:\.[0-9]+)?)–([0-9]{2}(?:\.[0-9]+)?)s(?:｜[^｜]+)?")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and value.strip()


def read(path, digest=None):
    raw = path.read_bytes()
    if digest is not None:
        require(hashlib.sha256(raw).hexdigest() == digest, f"摘要不符 {path.name}")
    return raw.decode("utf-8-sig")


def parse(text):
    def unique(pairs):
        obj = dict(pairs)
        require(len(pairs) == len(obj), "重复 JSON 键")
        return obj

    value = json.loads(text, object_pairs_hook=unique)
    require(isinstance(value, dict), "需要 JSON 对象")
    return value


def timeline(text, name):
    parts = re.split(r"(?m)^[ \t]*【([^】\n]+)】[ \t]*$", text.replace("\r\n", "\n"))
    sections = parts[2::2]
    require(not parts[0].strip() and tuple(parts[1::2]) == HEADERS and
            all(part.strip() for part in sections), f"{name} 九段不完整或乱序")
    axis = sections[6]
    require(len(re.findall(r"(?m)^[ \t]*CUT", text)) == len(re.findall(r"(?m)^[ \t]*CUT", axis)),
            f"{name} 07 以外出现 CUT")
    shots = {}
    end = Decimal(0)
    for line in axis.strip().splitlines():
        if line.strip().startswith("CUT"):
            match = CUT.fullmatch(line.strip())
            require(match and match[1] == f"{len(shots)+1:02d}", f"{name} CUT 格式或编号错误")
            number, start, stop = match.groups()
            require(Decimal(start) == end < Decimal(stop), f"{name} CUT {number} 时间不连续")
            end = Decimal(stop)
            shots[number] = []
        else:
            require(shots, f"{name} 首镜前有正文")
            shots[number].append(line)
    bodies = {number: "\n".join(body).strip() for number, body in shots.items()}
    require(end == 45 and all(bodies.values()), f"{name} 终点非 45 秒或镜头正文为空")
    return bodies


def winner(scores):
    a, b = scores
    if scores[a] == scores[b]:
        return "平"
    return max(scores, key=scores.get)


def panel(path, order, shots):
    raw = parse(read(path))
    require(set(raw) == set(SIDES), f"{path.name} 需要甲乙两稿")
    scores = {}
    for side, version in order.items():
        require(set(raw[side]) == set(DIMENSIONS), f"{path.name} {side} 需要五项评分")
        scores[version] = {}
        for dim, row in raw[side].items():
            label = f"{path.name} {side} {dim}"
            value, quote = row["分"], row["原文"]
            require(type(value) is int and 0 <= value <= 10, f"{label} 分数须为 0–10 整数")
            require(nonempty(quote) and quote in shots[version].get(row["镜号"], ""),
                    f"{label} 镜号或引文不符")
            require(nonempty(row["判断"]), f"{label} 缺少判断")
            scores[version][dim] = value
    sums = {v: sum(s.values()) for v, s in scores.items()}
    return dict(original_order=order, scores=scores, total=sums, winner=winner(sums))


def recount(root):
    setup, drafts, reviews = (root / sub for sub in ("01_测试设计", "02_匿名稿", "04_盲评"))
    registry = parse(read(setup / "预登记.json"))
    required = {"三道委托.json", "源包摘要.json", "作者条件.txt", "盲评标准.md", "key.json"}
    require(required <= registry.keys(), "预登记不完整")
    inputs = {}
    for name, digest in registry.items():
        require(Path(name).name == name and nonempty(digest), f"预登记条目无效 {name}")
        inputs[name] = read((reviews if name == "key.json" else setup) / name, digest)
        require(inputs[name].strip(), f"预登记文件为空 {name}")
    tasks = parse(inputs["三道委托.json"])
    sources = parse(inputs["源包摘要.json"])
    versions = tuple(sources)
    mapping = parse(inputs["key.json"])["tasks"]
    seals = parse(read(setup / "封稿摘要.json"))
    require(len(versions) == 2 and all(nonempty(v) and v != "平" and sources[v] for v in versions),
            "需要两个版本的源包摘要")
    require(len(tasks) >= 3 and tasks.keys() == mapping.keys() == seals.keys(), "至少三题且题号须一致")
    expected = {f"{t}-评审{i}.json" for t in tasks for i in (1, 2)}
    require(expected == {p.name for p in reviews.glob("*-评审*.json")}, "每题须有两份原始评分")
    total = {v: Counter() for v in versions}
    cases, disagreement = {}, []
    votes, by_case = Counter(), Counter()
    for task, brief in tasks.items():
        require(re.fullmatch(r"[0-9]+", task) and nonempty(brief["title"]) and nonempty(brief["body"]),
                f"委托不完整 {task}")
        require(set(mapping[task]) == set(versions), f"{task} 版本不符")
        order = {info["side"]: v for v, info in mapping[task].items()}
        require(set(order) == set(seals[task]) == set(SIDES), f"{task} 甲乙映射或封稿缺失")
        shots = {}
        for side, v in order.items():
            path = drafts / f"{task}-{side}.txt"
            digest = seals[task][side]
            require(nonempty(digest), f"{path.name} 封稿摘要为空")
            shots[v] = timeline(read(path, digest), path.name)
        reverse = {"甲": order["乙"], "乙": order["甲"]}
        panels = [panel(reviews / f"{task}-评审{i}.json", display, shots)
                  for i, display in enumerate((order, reverse), 1)]
        dims = {v: {d: sum(p["scores"][v][d] for p in panels) for d in DIMENSIONS}
                for v in versions}
        for v in versions:
            total[v].update(dims[v])
        sums = {v: sum(dims[v].values()) for v in versions}
        votes.update(p["winner"] for p in panels)
        by_case[winner(sums)] += 1
        if panels[0]["winner"] != panels[1]["winner"]:
            disagreement.append(task)
        split = [d for d in DIMENSIONS if len({
            winner({v: p["scores"][v][d] for v in versions}) for p in panels
        }) > 1]
        cases[task] = dict(title=brief["title"], versions=order, panels=panels,
                           cuts={v: len(shots[v]) for v in versions}, dimensions=dims,
                           sums=sums, winner=winner(sums), dimension_disagreement=split)
    grand = {v: sum(total[v].values()) for v in versions}
    return dict(ok=True, scope="文字盲评复算，未验证成片或评审独立性", cases=cases,
                total=total, grand=grand, maximum=len(tasks)*100, winner=winner(grand),
                by_case=by_case, votes=votes, disagreement=disagreement, checked=len(tasks)*20)


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2, "用法 python3 -IB scripts/combat_regression.py 盲测目录")
        result = recount(Path(sys.argv[1]))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        result = dict(ok=False, error=str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["ok"] else 1)
