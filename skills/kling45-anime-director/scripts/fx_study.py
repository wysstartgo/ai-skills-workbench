"""Optionally look up techniques and compare selected drawings against the draft."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

# Run from an arbitrary cwd, including under python -I.
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from brief_review import _first, _unique
from check_kling45_anime_prompt import PROMPT_MODES, canonical_mode, combat_units, extract_prompt_body, story_parts
from fx_library import lookup
from object_review import _parts


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique)


NO_LOOKUP = object()


def read_hits(path):
    return NO_LOOKUP if path == Path("-") else read(path)


def nonempty(s):
    return isinstance(s, str) and bool(s.strip()) and s == s.strip()


def mapping(value, name):
    if not isinstance(value, dict) or not value or not all(map(nonempty, value)):
        raise ValueError(f"{name}需要非空映射，逐项命名。")
    return value


def phrases(value, name, minimum=2):
    if (not isinstance(value, list) or len(value) < minimum or not all(map(nonempty, value))
            or len(set(value)) != len(value)):
        requirement = "至少写两个不同的非空短语" if minimum == 2 else "请列出一个或多个不重复的有效短语"
        raise ValueError(f"{name}{requirement}。")
    return value


def search(moves, *, literal=False):
    results = {}
    for name, terms in mapping(moves, "主技能清单").items():
        matches = lookup(phrases(terms, name, minimum=1), literal=literal)
        results[name] = {"检索词": terms, "出处": matches}
    return results


def shots(prompt, mode, objects):
    text = extract_prompt_body(prompt, mode)
    if mode == "json":
        doc = json.loads(text, object_pairs_hook=_unique)
        if (not isinstance(doc, dict) or not isinstance(doc.get("shots"), list) or not doc["shots"]
                or not all(isinstance(item, dict) for item in doc["shots"])):
            raise ValueError("JSON 稿需要 shots 数组。")
    boundaries = mapping(objects.get("分镜"), "逐对象分镜") if isinstance(objects, dict) else None
    if objects is not None and boundaries is None:
        raise ValueError("逐对象记录格式错误。")
    sections, errors = {}, []
    if mode == "story":
        story_parts(text, errors)
        if errors:
            raise ValueError(" ".join(errors))
    for label, body, _ in combat_units(text, mode):
        parts = _parts(label, body, boundaries.get(label), errors) if boundaries else [(label, body, {})]
        for shot, part, _row in parts:
            if shot in sections:
                raise ValueError(f"重复镜次 {shot}")
            sections[shot] = part
    if errors:
        raise ValueError(" ".join(errors))
    return sections


def contains(text, words):
    pos = 0
    for word in words:
        hit = _first([word], text, pos)
        if hit is None:
            return False
        pos = hit[0] + len(word)
    return True


def check(hits, studies, sections):
    mapping(studies, "试写")
    if hits is not NO_LOOKUP:
        mapping(hits, "检索结果")
        if hits.keys() != studies.keys():
            raise ValueError("检索和试写清单不符，请核对 " + "、".join(sorted(hits.keys() ^ studies.keys())))
        for name, entry in hits.items():
            saved = mapping(entry, name)
            query = {name: saved.get("检索词")}
            # Older reports ranked by literal spelling. Verify the entire record either way.
            if saved != search(query)[name]:
                legacy = search(query, literal=True)[name]
                if saved != legacy or not all(legacy["出处"].values()):
                    raise ValueError(f"{name} 检索记录与本版资料不符，请重新查库。")
    result = {}
    for name, row in studies.items():
        mapping(row, name)
        variants = mapping(row.get("试写"), name + "试写")
        if not all(map(nonempty, variants.values())):
            raise ValueError(f"{name} 每案应为动作短稿。")
        drawings = {re.sub(r"[\W_]", "", s).casefold() for s in variants.values()}
        if len(drawings) < 2 or len(drawings) != len(variants) or "" in drawings:
            raise ValueError(f"{name} 需要至少两份不同的动作短稿，不能重复。")
        if not nonempty(row.get("入选")) or row["入选"] not in variants:
            raise ValueError(f"{name} 的入选编号没有对应短稿。")
        if "自创" in row and (not nonempty(row["自创"]) or row["自创"] not in variants):
            raise ValueError(f"{name} 的自创编号没有对应短稿。")
        choice = row["入选"]
        marks = mapping(row.get("落点"), name + "落点")
        for label, words in marks.items():
            phrases(words, name + " " + label, minimum=1)
            if not contains(variants[choice], words):
                raise ValueError(f"{name} {label} 的短语在入选案中缺失或倒序。")
            if label not in sections or not contains(sections[label], words):
                raise ValueError(f"{name} {label} 的入选画法未在对应动作原文中依次找到。")
        for key, draft in variants.items():
            if key != choice and all(contains(draft, terms) for terms in marks.values()):
                raise ValueError(f"{name} 落点不能区分入选案与{key}，请标出独有变化。")
        result[name] = {"方案数": len(variants), "入选": choice, "落点": marks}
    return {"逐招": result, "需人工复核": "清单是否全、画法差异与实际效果、取舍和景别可读性。按委托核对参考或原创要求。"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    fetch = actions.add_parser("lookup", help="从两本技法库逐招检索")
    fetch.add_argument("moves", type=Path)
    fetch.add_argument("--out", type=Path, help="写入新的临时文件，同时输出检索内容")
    audit = actions.add_parser("check", help="对照每招候选、入选动作与稿件")
    audit.add_argument("hits", type=Path, help="检索记录路径，未检索用 -")
    audit.add_argument("studies", type=Path)
    audit.add_argument("prompt", type=Path)
    audit.add_argument("--mode", required=True, type=canonical_mode, choices=PROMPT_MODES)
    audit.add_argument("--object-review", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "lookup":
            result = search(read(args.moves))
        else:
            objects = mapping(read(args.object_review), "逐对象记录") if args.object_review else None
            units = shots(args.prompt.read_text(encoding="utf-8-sig"), args.mode, objects)
            result = check(read_hits(args.hits), read(args.studies), units)
        text = json.dumps(result, ensure_ascii=False, indent=2)
        if args.action == "lookup" and args.out:
            with args.out.open("x", encoding="utf-8") as out:
                out.write(text + "\n")
        print(text)
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
