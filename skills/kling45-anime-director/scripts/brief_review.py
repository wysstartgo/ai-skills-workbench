"""Compare the writer's pre-draft commitments to checked text. Never scores image quality."""
from __future__ import annotations

import json
import re
from pathlib import Path


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"重复键「{key}」。")
        obj[key] = value
    return obj


def _options(group):
    words = [group] if isinstance(group, str) else group
    if (not isinstance(words, list) or not words
            or not all(isinstance(w, str) and w.strip() and w == w.strip() for w in words)):
        raise ValueError("每个核对项需为非空短语或一组非空同义短语。")
    return words


def _load(path):
    plan = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=_unique)
    if not isinstance(plan, dict) or not plan or set(plan) - {"分工", "首拍", "画风", "先后", "同镜", "声音", "战法", "交锋", "能力设计"}:
        raise ValueError("起稿依据至少列一项，限分工、首拍、画风、先后、同镜、声音、战法、交锋、能力设计。")
    for kind, items in plan.items():
        if kind in ("战法", "交锋", "能力设计"):
            continue  # combat_lint validates these against the final shot evidence.
        if kind == "同镜":
            if not isinstance(items, dict) or not items:
                raise ValueError("同镜须列出核对项名称和对应的短语组。")
            for name, groups in items.items():
                if not name.strip() or name.strip() != name or not isinstance(groups, list) or len(groups) < 2:
                    raise ValueError(f"同镜「{name}」需有效名称和至少两组短语。")
                try:
                    words = [word for group in groups for word in _options(group)]
                except ValueError as exc:
                    raise ValueError(f"同镜「{name}」{exc}") from exc
                if len(set(words)) != len(words):
                    raise ValueError(f"同镜「{name}」短语不得重复。")
        elif kind == "分工":
            if not isinstance(items, dict) or not items:
                raise ValueError("分工须列出类别/名称与备选动作短语。")
            for name, opts in items.items():
                if not re.fullmatch(r"(?:角色|敌人|召唤物|武器|特殊道具|特效)/[^/\s]+", name):
                    raise ValueError(f"分工名称「{name}」应为类别/名称。")
                if name.split("/", 1)[1] in _options(opts):
                    raise ValueError(f"分工「{name}」须标动作，名称本身不能当作动作。")
        else:
            if not isinstance(items, list) or len(items) < (2 if kind == "先后" else 1):
                raise ValueError(f"「{kind}」须为非空列表，先后至少需要两步。")
            for group in items:
                _options(group)
    return plan


def role_options(path):
    """Only the actor's previously supplied alternatives can relink an old quote."""
    try:
        return {owner: words for owner, words in _load(path).get("分工", {}).items()
                if isinstance(words, list) and len(words) > 1}
    except (OSError, ValueError):
        return {}  # review() reports the original read or schema error.


def _values(item):
    if isinstance(item, dict):
        return "\n".join(map(_values, item.values()))
    if isinstance(item, list):
        return "\n".join(map(_values, item))
    return item if isinstance(item, str) else ""


def _opening(action):
    # Framing declarations describe the initial setup. Never consume timed
    # holds, a moving camera clause or any other action as a preamble.
    action = re.sub(r"^(?:\s*(?:一镜到底|单一长镜头|固定机位|固定构图|全程锁定构图|镜头静止)"
                    r"[。！!，,、\s]+)+", "", action)
    # Any sound can be marked explicitly. Do not skip an arbitrary short
    # exclamation: it might be a separate attack before the requested one.
    action = re.sub(r"^\s*拟声[：:]?\s*(?:「[^」\n]+」|“[^”\n]+”)[！!。，,\s]*", "", action)
    action = re.sub(r"^\s*[「“]?(?:砰|轰|啪|铛|嗖|咔嚓|嘭|咚|唰|锵|叮|咣当)[！!。，,」”\s]+", "", action)
    # Keep synchronous starts and framing clauses, but don't let an explicitly
    # earlier attack in the same sentence lend its place to a later actor.
    prior = re.match(r"[^。！？，,]{0,14}(?:抢先|率先|先)(?:一步)?(?:射出|出手|挥拳|刺出|开火|击中|斩下|扑出)[^。！？，,]*[，,]", action)
    if prior and not re.search(r"同时|同步|同拍", action[:prior.end()+5]):
        return action[:prior.end()-1]
    return re.split(r"[。！？!?；;\n]|随后|紧接着|紧跟着|接着|然后|这才", action, maxsplit=1)[0]


def _areas(text, mode, units, nine=None):
    actions = "\n".join(body for _, body, _ in units)
    if mode == "json":
        obj = json.loads(text)
        return {"画风": _values([obj.get("world"), obj.get("meta")]),
                "首拍": _opening(_values(obj["shots"][0].get("action_chain"))),
                "声音": _values(obj.get("audio")),
                "先后": "\n".join(_values(s.get("action_chain")) for s in obj["shots"])}

    def area(title):
        match = re.search(r"(?m)^[^\S\n]*【" + title + r"[^】\n]*】([^【]*)", text)
        if match:
            return match[1]
        return "" if mode == "timed" or "【时间码分镜" in text else text

    # In the numbered format, colour and lighting are part of the style brief.
    # Never accept the effects plan, sound cues or prohibitions as on-screen action.
    style = "\n".join(nine.get(k, "") for k in ("01", "04")) if nine else area("全局画风")
    audio = nine.get("08", "") if nine else area("原生声效")
    if mode == "story":
        # Optional setup may be embedded in the events. Event bodies have
        # already been separated from titles and continuity notes.
        if not nine or not style.strip():
            style = actions
        if not nine or not audio.strip():
            audio = actions
    return {"画风": style, "声音": audio, "先后": actions,
            "首拍": _opening(units[0][1]) if units else ""}


def _first(options, body, start=0):
    # A prohibition in the brief can still match verbatim, e.g. “无配乐”.
    hits = []
    for word in options:
        pos = body.find(word, start)
        while pos >= 0:
            before = body[max(0, pos-8):pos]
            if not re.search(r"(?:禁用|禁止|不使用|不要|不画|去掉|不做|没有|不再|未能|未曾|不许|并未|不)\s*$", before):
                hits.append((pos, word))
                break
            pos = body.find(word, pos + 1)
    return min(hits, key=lambda hit: (hit[0], len(hit[1])), default=None)


def _roles(plan, quoted, result, errors):
    for name, group in plan.get("分工", {}).items():
        seen = []
        for time, parts in quoted.items():
            for row in parts if isinstance(parts, list) else [parts]:
                # A static pose, a different actor, or a skill name alone cannot supply a verb.
                quotes = row.get(name, row.get("承接/" + name, []))
                for line in quotes:
                    hit = _first(_options(group), line)
                    if hit:
                        seen.append([time, hit[1]])
                        break
        if not seen:
            errors.append(f"起稿分工「{name}」缺动作引文，回查{'、'.join(_options(group))}。若为同义改写，保持原意并更新定位。")
        result["分工"][name] = seen


def _same_shot(items, sections, errors, cut_offsets):
    # A plot window is not a shot. Partition only on explicit picture edits,
    # retaining the writer's labels for every trace.
    runs = []
    for label, body in sections:
        starts = [0]
        if cut_offsets:
            starts.extend(offset for offset in cut_offsets(body) if offset)
        runs.extend((label, body[a:b]) for a, b in zip(starts, starts[1:] + [len(body)]))
    found = {}
    for name, groups in items.items():
        matches = found[name] = []
        for label, body in runs:
            start, words = 0, []
            for group in groups:
                hit = _first(_options(group), body, start)
                if not hit:
                    break
                pos, word = hit
                words.append(word)
                start = pos + len(word)
            else:
                matches.append({"镜次": label, "短语": words})
        if not matches:
            expected = " → ".join(" / ".join(_options(group)) for group in groups)
            errors.append(f"同镜「{name}」未在同一镜内依次找到「{expected}」。核对切点、原意与最新引文。")
    return found


def review(text, mode, units, path, checked_shots, combat, errors, warnings, *,
           sections=None, commitments=None, nine=None, cut_offsets=None):
    result = {"requires_manual_review": True, "分工": {}, "首拍": [], "画风": [], "先后": [], "声音": []}
    try:
        plan = _load(path)
        if commitments is not None:
            commitments.update(plan)
        if combat and not checked_shots:
            errors.append("战斗或分工复核需要有效的 --object-review。未验证对象分工。")
        elif "分工" in plan and not checked_shots:
            result["待复读分工"] = plan["分工"]
            warnings.append("未验证对象分工。请对照原委托复读谁做了什么，需核实引文时可附 --object-review。")
        else:
            _roles(plan, checked_shots, result, errors)
        if "同镜" in plan:
            if sections is None and not combat and not checked_shots:
                sections = [(label, body) for label, body, _ in units]
                result["同镜范围"] = "只按动作段核对，未确认段内是否换镜。"
            if mode == "story":
                result["同镜范围"] = "只定位剧情中的动作段、显式切点及手动标注的分界。同段不能证明同镜，须人工核对。"
            if sections:
                result["同镜"] = _same_shot(plan["同镜"], sections, errors, cut_offsets)
            else:
                result["同镜范围"] = "镜次证据未就绪，未验证同镜。"
        for area, body in _areas(text, mode, units, nine).items():
            if area == "画风" and area in plan and re.search(
                    r"顾名思义|通俗地说|换句话说|所谓.{1,16}就是|这个术语|一词指的是", body):
                warnings.append("画风栏可能保留了术语解释。保留准确的画法和本片特有的限制，回看是否能删去释义。")
            start = 0
            for group in plan.get(area, []):
                hit = _first(_options(group), body, start)
                if not hit:
                    errors.append(f"起稿依据「{area}」未在对应原文位置找到「{' / '.join(_options(group))}」。先核对委托，若只是润色就更新定位。")
                    continue
                pos, word = hit
                if area == "先后":
                    start = pos + len(word)
                result[area].append(word)
    except (OSError, ValueError) as exc:
        errors.append(f"--brief 无法核对起稿依据。{exc}")
    # Locate passages for a second reading. A count never proves readability.
    loads = []
    for label, body, span in units:
        if not span:
            continue
        serial = len(re.findall(r"然后|接着|随后|这才|再度|紧接|随即|最后|之后|继而|紧跟着", body))
        rows = checked_shots.get(label, [])
        parts = rows if isinstance(rows, list) else [rows]
        active = {key for row in parts for key in row if key not in ("起句", "共用接点") and not key.startswith("定姿/")}
        duration = span[1] - span[0]
        if duration <= 1.5 and serial >= 3:
            warnings.append(f"{label} 短时间内多次交接。按实际格数核对前因、接点、结果能否依次看清。")
        if duration > 0 and (len(active) > 1 or serial):
            loads.append((len(active) / duration, serial, label, sorted(active)))
    if loads:
        _, serial, label, active = max(loads)
        result["建议空演"] = {"时段": label, "非定姿对象": active, "先后用词次数": serial,
                          "提示": "只定位值得重读的时段。逐一判断哪些动作要先后发生，哪些可以同时看清。"}
    return result
