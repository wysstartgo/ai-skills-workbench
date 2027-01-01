"""Final combat text checks. Reuse the independently checked object quotations."""
from __future__ import annotations

import re
from collections import defaultdict

_ACTORS = ("角色/", "敌人/", "召唤物/")
_GENERIC = re.compile(r"(?:优雅|狂暴|冷静|俏皮|威严|诡异|高燃|激烈|迅速|猛烈|帅气|华丽|特效|水系|攻击|出招|行动|动作|反击|格挡|战斗|爆发|出现|通过|完成|已检查|同上|无|是|否|[一二三]拍[一二三])")
# These only nominate passages for a second reading, never a quality score.
_RISK = (
    (r"下一[格帧]|(?:只|仅)[留占]?[1一][帧格]", "极短差别是否承担了观众第一次必须看懂的信息？"),
    (r"遮满|遮住|吞没|爆闪|闪白|擦[过]?镜|涂抹|抽掉|省去|跳切", "遮住前后能否接回方向、接触或刻意隐藏的结果？"),
    (r"切回|回到.{0,8}(?:角度|机位|构图)|反打|越轴", "换视点是否改了谁先动、命中或落空，或把一次动作演了两次？"),
)


def _phrase(value, tag):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{tag}需要非空原文短语。")
    if _GENERIC.fullmatch(value):
        raise ValueError(f"{tag}只有「{value}」，请改用具体可见的变化。")
    return value


def _locate(items, words, first, tag):
    """Each item is a checked quotation or one action section. Do not concatenate cuts."""
    index = offset = 0
    hits = []
    for word in words:
        _phrase(word, tag)
        while index < len(items):
            label, source = items[index]
            hit = first([word], source, offset)
            if hit:
                offset = hit[0] + len(word)
                hits.append([label, word])
                break
            index += 1
            offset = 0
        else:
            raise ValueError(f"{tag}未在对应动作原文依次找到「{word}」，检查归属、顺序或否定。")
    return hits


def _inventory(checked, sections):
    by_label = {}
    for label, group in checked.items():
        rows = group if isinstance(group, list) else [group]
        for i, item in enumerate(rows, 1):
            by_label[label if len(rows) == 1 else f"{label} 第{i}镜"] = item
    if not by_label or len(by_label) != len(sections) or set(by_label) != {s[0] for s in sections}:
        raise ValueError("逐镜记录不完整，不能判断战法。")
    quotes = defaultdict(list)
    for label, body in sections:
        row = by_label[label]
        for owner, texts in row.items():
            if owner in ("起句", "共用接点") or owner.startswith("定姿/"):
                continue
            owner = owner.removeprefix("承接/")
            # Reuse the literal positions previously validated by object_review.
            start = 0
            for phrase in texts:
                pos = body.index(phrase, start)
                start = pos + len(phrase)
                # Keep a negation just outside a quotation from reversing its meaning.
                if not re.search(r"(?:没有|并未|不再|禁止|不要|未曾|不许|不得|未能|不)$", body[:pos]):
                    quotes[owner].append((label, phrase))
    return quotes


def _contrast(words, names):
    text = "".join(words)
    for name in sorted(names, key=len, reverse=True):
        text = text.replace(name, "")
    return re.sub(r"(?:鲜红|深蓝|浅蓝|暗红|金黄|雪白|靛蓝|[红蓝紫白黑金黄青绿橙银])色?|[\W_]", "", text)


DIMENSIONS = ("能力来源", "发动条件", "生成位置", "运动方式", "攻击范围",
              "作用机制", "视觉形态", "环境影响", "使用代价", "克制关系")
_EMPTY = re.compile(r"(?:同上|无|暂无|不详|未知|略|已检查|通过|不适用|未定|待定|待补|是|否|无关|无所谓|无要求|n/?a|tbd|[-—…？?]+)", re.I)


def _abilities(designs, moves, studies, sections, quotes, first, exchanges, errors):
    """Distinguish design-only facts from visible evidence, using existing cast and take bindings."""
    if not isinstance(designs, dict) or designs.keys() != moves.keys():
        keys = set(designs) if isinstance(designs, dict) else set()
        diff = "、".join(sorted(keys ^ moves.keys()))
        errors.append(f"能力设计须逐项对应战法里的主技。核对「{diff}」。")
        return {}
    output = {}
    for name, sources in moves.items():
        spec = designs[name]
        tag = f"能力设计「{name}」"
        # A move must have a visible effect (including being blocked or missing).
        # The other dimensions are useful questions, not a quota of filler notes.
        if not isinstance(spec, dict) or "作用机制" not in spec:
            errors.append(f"{tag}缺少作用机制，定位这一招生效、受阻或落空的原文。")
            continue
        extra = set(spec) - set(DIMENSIONS)
        if extra:
            errors.append(f"{tag}十维有未知字段，请核对" + "、".join(sorted(extra)))
            continue
        marks = studies[name]["落点"] if studies is not None else None
        owner_quotes = [(label, q) for source in sources for label, q in quotes[source]]
        visible, backstage = {}, {}
        for dim in DIMENSIONS:
            if dim not in spec:
                continue
            item = spec[dim]
            try:
                if isinstance(item, dict) and set(item) == {"设定"}:
                    if dim == "作用机制":
                        raise ValueError("需写作用、生效受阻或落空的可见证据。")
                    value = item["设定"]
                    if (not isinstance(value, str) or not value.strip()
                            or _EMPTY.fullmatch(value.strip()) or value.strip() in DIMENSIONS):
                        raise ValueError("请写具体依据或本场未表现的原因。")
                    backstage[dim] = value
                    continue
                word = _phrase(item, dim)
                if (word in DIMENSIONS or word == name or _EMPTY.fullmatch(word)
                        or (dim == "作用机制" and any(word == s.partition("/")[2] for s in sources))):
                    raise ValueError("不能以维度名、招名或占位词代替动作。")
                # A delayed effect, a cost or a counter can be in another shot.
                hits = [label for label, text in sections if first([word], text)]
                if not hits:
                    raise ValueError(f"未在动作区找到「{word}」，检查改稿或否定。")
                visible[dim] = {"原文": word, "镜次": hits}
            except ValueError as exc:
                errors.append(f"{tag}{dim}，{exc}")
        if len(visible) + len(backstage) != len(spec):
            continue
        # With no comparison draft, bind the actual move directly to its actor or prop.
        # Shared material or location alone cannot identify the caster in a fight.
        linked, labels = [], set()
        for dim, evidence in visible.items():
            if marks is None and dim not in ("发动条件", "运动方式", "作用机制"):
                continue
            word = evidence["原文"]
            anchors = {label for label, q in owner_quotes
                       if label in evidence["镜次"] and (word in q or q in word)
                       and (marks is None or any(word in mark or mark in word for mark in marks.get(label, [])))}
            if anchors:
                linked.append(dim)
                labels.update(anchors)
        if marks is not None:
            labels = set(marks)
        if len(spec) == len(DIMENSIONS) and len({v["原文"] for v in visible.values()} | set(backstage.values())) == 1:
            errors.append(f"{tag}十项都引用了同一句，无法区分。")
        # The victim can show the outcome. Avoid borrowing another move as the only mechanism.
        impact = visible["作用机制"]
        related = {loc for loc, q in owner_quotes}
        if not related.intersection(impact["镜次"]):
            # A delayed outcome can be on the target alone, even after the actor leaves.
            if not any(loc in impact["镜次"] and (word in impact["原文"] or impact["原文"] in word)
                       and any(earlier in labels for earlier, _ in chain[:i])
                       for chain in exchanges.values() for i, (loc, word) in enumerate(chain)):
                errors.append(f"{tag}作用机制不在本招参与者或效果所在镜，延迟结果需用交锋接回本招落点。")
        if not linked:
            subject = "入选落点" if marks is not None else "发动、运动或作用机制"
            errors.append(f"{tag}的{subject}没有对应本人的动作、特效或借物引文。")
        output[name] = {"使用者": sources[0], "动作区": visible, "仅设定": backstage, "落点对应": linked}
    return output


def review(plan, checked, sections, first, errors, warnings, fx, study_paths):
    report = {"战法": {}, "交锋": {}, "回读": [], "requires_manual_review": True}
    styles, beats = plan.get("战法"), plan.get("交锋")
    if not isinstance(styles, dict) or not styles:
        errors.append("--brief 缺少逐人「战法」，请核对角色的取舍、身法与本场实际特效。")
    if not isinstance(beats, dict) or not beats:
        errors.append("--brief 缺少「交锋」，请标出关键动作的来势、变化与后果。")
    if errors:
        return report
    quotes = _inventory(checked, sections)
    actors = {owner for owner in quotes if owner.startswith(_ACTORS)}
    proxies = {k for k in quotes if k.startswith(("武器/", "特效/", "特殊道具/"))}
    # A bow can represent an off-screen archer even if a defender is visible.
    if not actors:
        actors = proxies
    effects = {owner for owner in quotes if owner.startswith("特效/")}
    claimed, moves, signatures = set(), {}, {}
    names = {k.split("/", 1)[-1] for k in quotes}
    for missing in sorted(actors - styles.keys()):
        errors.append(f"战法漏查「{missing}」。核对该角色在这场戏里实际做出的动作。")
    for owner, spec in styles.items():
        tag = f"战法「{owner}」"
        try:
            if owner not in actors | proxies or not isinstance(spec, dict):
                raise ValueError(tag + "没有对应的活动对象或记录格式不对。")
            if set(spec) - {"性格", "身法", "取舍", "特效", "主技", "借物"}:
                raise ValueError(tag + "有未知字段。")
            persona = spec.get("性格")
            if not isinstance(persona, str) or not persona.strip():
                raise ValueError(tag + "缺性格或当场行为倾向，机械可写运动规则。")
            body, choice = (_phrase(spec.get(k), tag + k) for k in ("身法", "取舍"))
            if body == choice or body in names or choice in names:
                raise ValueError(tag + "身法和取舍需要两处独立动作，不能只填名称。")
            entry = {"性格": persona}
            # Either order is valid, but even a partial overlap is not independent evidence.
            try:
                motion, decision = _locate(quotes[owner], [body, choice], first, tag)
            except ValueError:
                try:
                    decision, motion = _locate(quotes[owner], [choice, body], first, tag)
                except ValueError as exc:
                    raise ValueError(f"{tag}身法「{body}」与取舍「{choice}」需要本人的两处独立动作。") from exc
            entry.update(身法=motion, 取舍=decision)
            entry["特效"] = {}
            fx_map = spec.get("特效", {})
            if not isinstance(fx_map, dict):
                raise ValueError(tag + "特效须按实际名称列起形与运动。")
            for key, pair in fx_map.items():
                if key not in effects or not isinstance(pair, list) or len(pair) != 2:
                    raise ValueError(tag + f"「{key}」须有对应特效并列出两处变化。")
                if pair[0] == pair[1] or any(isinstance(x, str) and x in names for x in pair):
                    raise ValueError(tag + f"「{key}」需要不同的起形、运动或受阻依据。")
                entry["特效"][key] = _locate(quotes[key], pair, first, tag + key)
                claimed.add(key)
            if "主技" not in spec or not isinstance(spec["主技"], list):
                raise ValueError(tag + "请列出主技名，无主技用空数组。")
            tools = spec.get("借物", [])
            if not isinstance(tools, list) or not all(
                    isinstance(k, str) and k.startswith(("武器/", "特殊道具/")) and k in quotes
                    for k in tools):
                raise ValueError(tag + "借物须指向有动作的武器或特殊道具。")
            for move in spec["主技"]:
                if not isinstance(move, str) or not move.strip() or move in moves:
                    raise ValueError(tag + "主技名为空或重名，同名招加施力者区分。")
                moves[move] = (owner, *fx_map, *tools)
            report["战法"][owner] = entry
            for kind, words in (("身法与取舍", [body, choice]), ("特效", sum(fx_map.values(), []))):
                sig = _contrast(words, names)
                if sig and (kind, sig) in signatures:
                    warnings.append(f"{owner} 与 {signatures[kind, sig]} 的{kind}去名去色后相同。复核是否有意同招、模仿或共享。")
                signatures[kind, sig] = owner
        except ValueError as exc:
            errors.append(str(exc))
    for key in sorted(effects - claimed):
        errors.append(f"「{key}」未对应到使用、引起或承受它的角色。")
    for name, words in beats.items():
        try:
            if not name.strip() or not isinstance(words, list) or len(words) < 2:
                raise ValueError("交锋需命名，每项至少两处可见变化。")
            if not all(isinstance(x, str) for x in words) or len(set(words)) != len(words):
                raise ValueError(f"交锋「{name}」须列不同原文，不能重复报同一动作。")
            if any(x in names for x in words):
                raise ValueError(f"交锋「{name}」需要动作，不能只列对象名。")
            hits = _locate(sections, words, first, f"交锋「{name}」")
            anchored = [(label, word) for label, word in hits
                        if any(loc == label and (word in q or q in word)
                               for lines in quotes.values() for loc, q in lines)]
            if len(anchored) < 2:
                raise ValueError(f"交锋「{name}」至少两处原文须落在相应镜次的活动对象引文里。")
            report["交锋"][name] = hits
        except ValueError as exc:
            errors.append(str(exc))
    studies = None
    if study_paths:
        hits, studies = fx.read_hits(study_paths[0]), fx.read(study_paths[1])
        if not isinstance(studies, dict) or studies.keys() != moves.keys():
            raise ValueError("战法所列主技与逐招试写清单不一致。")
        result = fx.check(hits, studies, dict(sections))
        for name, sources in moves.items():
            for label, words in studies[name]["落点"].items():
                if not any(loc == label and any(word in q or q in word for word in words)
                           for source in sources for loc, q in quotes[source]):
                    errors.append(f"主技「{name}」{label} 的落点没有与本人的身法或对应特效引文相交。")
        report["逐招"] = result["逐招"]
    if moves:
        report["能力设计"] = _abilities(plan.get("能力设计"), moves, studies, sections,
                                         quotes, first, report["交锋"], errors)
        if studies is None:
            report["逐招"] = {name: {"使用者": row["使用者"], "落点对应": row["落点对应"]}
                            for name, row in report["能力设计"].items()}
    elif "能力设计" in plan and plan["能力设计"] != {}:
        errors.append("有能力设计却未在战法中登记相应主技。")
    for label, body in sections:
        for pattern, question in _RISK:
            hit = re.search(pattern, body)
            if hit:
                report["回读"].append([label, hit[0], question])
    return report
