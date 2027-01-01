"""Local, quote-based object checks. No model calls and no inference from image headers."""
from __future__ import annotations

import json
import re

TRAITS = ("轮廓", "比例", "色彩", "材质", "辨识特征")
KINDS = ("召唤物", "敌人", "武器", "特殊道具")
CHAINS = {
    "角色": ("支点或来势", "传力与接点", "反作用或改姿"),
    "武器": ("驱动或朝向", "路径或接触", "受阻或去向"),
    "特殊道具": ("起态", "触发", "变化"),
    "特效": ("出处与初形", "运动", "形变或余效"),
    "定姿": ("静止或被遮挡时的可见状态",),
    "承接": ("本镜接入的状态", "本镜交出的状态"),
}
CHAINS["敌人"] = CHAINS["召唤物"] = CHAINS["角色"]

# Localize suspicious phrases, including in old drafts without an inventory.
# A positive cue elsewhere in the window must never suppress one of these.
THIN = (
    ("武器", re.compile(r"(?:炮口|炮管|枪口|炮膛)(?:当即|瞬间|突然|立刻|直接|猛然|轰然|同时|开始|再次|随即)*(?:开火|发射|喷射)$"),
     "查开口形状、朝向与开火时的变化，另查离膛后的弹体"),
    ("特效", re.compile(r"(?:炮火|火焰|火球|火光|余焰|喷焰|炮击|剑气|剑光|雷电|闪电|电弧|冲击波|能量(?:炮|束|波)|水刃|水弹|爆炸)"
                       r"(?:仍|很强|强大|猛烈|剧烈|强烈|瞬间|轰然|突然|直接|威力巨大|绚丽|爆发|喷出|喷涌|迸发|炸开|爆炸|袭来|迎面而来|飞出|四射|四起|升起|出现|爆开|燃烧|释放|喷射|射出|闪烁|冲出|轰出|翻腾|耀眼|巨大|了){0,4}"
                       r"(?:(?:冲向|射向|扑向|打向|轰向|袭向|击中|命中|冲到|飞向|直奔|涌向|奔向|贴着|沿着).{1,12})?$|起火$"),
     "查这股特效本身的初形、走向和轮廓变化"),
    ("角色", re.compile(r"(?:发起攻击|发动攻击|强势反击|全力反击|奋力抵挡|展开反击|激烈厮杀|开始战斗|用力挥剑|奋力挥刀)$"),
     "查这个角色从支点到接触、再到卸力或失衡的过程"),
)
EFFECT_NAMES = re.compile(r"喷焰|火焰|火舌|余焰|电弧|闪电|雷电|冲击波|火球|剑气|水刃|炮火|炮芯")
SHAPE = re.compile(r"锥|菱|弧形|月牙|折线|尖瓣|分叉|燕尾|尖舌|扁带|尖梭|螺旋|刺状|环状|裂成|拉成|压扁|树枝|扇形|锯齿|火舌|尖角")


def _motif(prefix, tail):
    """A painted mark on a surface is not automatically an independent effect."""
    return (re.match(r"纹|图样|图案|刺绣|形的|状的|形状的|印花|花纹", tail) or
            re.search(r"(?:绣|印|绘|刻)(?:有|着|了|上)[^，,。；;！？\n]{0,12}$", prefix))


def local_hints(setup, units, warnings):
    found = []
    for label, body, _ in units:
        for clause in re.split(r"[，,。；;！!?？\n]", body):
            clause = clause.strip()
            for kind, pattern, advice in THIN:
                hit = pattern.search(clause)
                if not hit or re.search(r"(?:不|没|未|没有|禁止|不能|不再)$", clause[:hit.start()]):
                    continue
                if kind == "特效" and EFFECT_NAMES.fullmatch(hit[0]) and _motif(clause[:hit.start()], ""):
                    continue
                if kind == "特效" and hit[0] != "起火" and (
                        SHAPE.search(EFFECT_NAMES.split(clause[:hit.start()])[-1][-8:]) or SHAPE.search(hit[0]) or
                        (hit.start() and re.search(r"追|跟拍|特写|倒映|目送|映出|没有|不见|看见", clause[:hit.start()]))):
                    continue
                found.append((label, kind, hit[0]))
                warnings.append(f"{label} {kind}「{hit[0]}」{advice}。")
    for sentence in re.split(r"[。！？；\n]", setup + "\n" + "\n".join(u[1] for u in units)):
        if "召唤" not in sentence:
            continue
        names = re.search(r"召唤(?:出|了|一次|来|物|分别是|为|有|，|、|：)*"
                          r"([\w·]{1,10}(?:、[\w·]{1,10}?)+?)(?:一起作战|参战|现身|登场|出击|助战)?$", sentence)
        if names:
            for name in names[1].split("、"):
                if not any(name in line and "召唤" not in line and len(line) > len(name) + 8
                           for line in setup.splitlines()):
                    warnings.append(f"召唤物「{name}」疑似仅列名。核对首帧及首次显形前的轮廓、比例、色彩、材质、辨识特征。")
    return found


def _unique(pairs):
    row = {}
    for key, value in pairs:
        if key in row:
            raise ValueError(f"重复键「{key}」，不能覆盖同镜的另一项。")
        row[key] = value
    return row


def _word(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def _descriptions(text, mode, nine=None):
    if mode == "json":
        doc = json.loads(text)
        return "\n".join(json.dumps(doc.get(k), ensure_ascii=False) for k in ("characters", "world"))
    if nine:
        # Keep each declaration self-contained. Never splice traits from an
        # unrelated paragraph in another section onto the previous subject.
        return "\n\n".join(nine.get(k, "") for k in ("02", "03", "06"))
    before = text.partition("【时间码分镜")[0]
    role = re.search(r"【角色与空间[^】]*】([^【]*)", before)
    return role[1] if role else ""


# Positive hints, not a vocabulary requirement. Only reject clear contradictions
# or reciprocal field swaps. A novel term or a mixed description is still valid.
TRAIT_CUES = {
    "比例": re.compile(r"(?:长|宽|高|粗|大|厚|径)(?:约|为)?(?:及|过|到|如|抵|等于|齐)|掌心大|"
                     r"(?:半|[\d一二三四五六七八九十两]+)(?:个|只|倍)?(?:米|厘米|尺|寸|掌|臂|指|肩|拳|头高|人高|身长|头身|倍)|等宽|等长|等高"),
    "材质": re.compile(r"锻铁|铸铁|精钢|铸钢|金属|黄铜|青铜|陶瓷|白瓷|琉璃|玻璃|皮革|油纸|丝绸|木质|硬木|木纹|"
                     r"磨砂|拉丝|漆面|哑光|反着.{0,4}光|透光|半透明|质地|[金银铜铁钢木布石纸玉]制|^[金银铜铁钢木布石纸玉]$"),
    "色彩": re.compile(r"^(?:暗|明|深|浅|亮|淡|冷|暖|墨|宝|朱|靛|钴|冰|天|藏|湖|米|乳|银|金)?[青红黄橙绿蓝紫黑白灰粉]{1,3}色?$|^.{1,5}色$"),
    "轮廓": re.compile(r"轮廓|剪影|弯成|内弯|上窄下宽|上宽下窄|宽肩窄腰|窄腰宽肩|(?:菱|三角|方|圆|弧|锥|扇|钟|梭)形|扁圆"),
    "辨识特征": re.compile(r"独眼|独角|少一|缺[口角了一两三]|裂口|刀疤|伤疤|刻痕|[花水云鳞]纹|[左右].{1,6}(?:系|刻|缀|戴)"),
}


def _misplaced_traits(name, spec, errors):
    mismatch = {}
    for key, value in spec.items():
        if key not in TRAITS or not _word(value):
            continue
        hints = [field for field, pattern in TRAIT_CUES.items() if pattern.search(value)]
        if len(hints) == 1 and key != hints[0]:
            mismatch[key] = hints[0]
    for key, hint in mismatch.items():
        if mismatch.get(hint) == key:
            errors.append(f"{spec['类别']}「{name}」的{key}引文「{spec[key]}」更像{hint}，请核对字段归属。")


def _design_blocks(name, setup, aliases, first):
    """Assign preposed modifiers and following details to a single subject."""
    terms = set(first).union(*aliases.values())
    subjects = re.compile("|".join(map(re.escape, sorted(terms, key=len, reverse=True))))
    for paragraph in re.split(r"\n\s*\n", setup):
        hits = list(subjects.finditer(paragraph))
        starts = []
        for i, hit in enumerate(hits):
            # Reserve the next subject's whole opening clause, including modifiers.
            prefix = re.split(r"[，,。！？!?；;、：:\n]", paragraph[:hit.start()])[-1]
            left = hit.start() - len(prefix)
            if i and left < hits[i - 1].end():
                left = hit.start()  # Two names in one clause: don't borrow across them.
            starts.append(left)
        for i, hit in enumerate(hits):
            if hit[0] != name:
                continue
            stop = next((starts[j] for j in range(i + 1, len(hits))
                         if hits[j][0] not in aliases[name]), len(paragraph))
            # The name itself cannot supply a trait or join two partial quotes.
            yield paragraph[starts[i]:hit.start()] + "\0" + paragraph[hit.end():stop]


def _check_design(name, spec, setup, aliases, errors, first=()):
    """Five independent literal quotes within the subject's own setup, never later action."""
    if spec.get("类别") not in KINDS:
        errors.append(f"「{name}」须注明类别，限{'、'.join(KINDS)}。")
        return
    if set(spec) - {"类别", "简称", *TRAITS}:
        errors.append(f"「{name}」出现未知造型字段。")
    _misplaced_traits(name, spec, errors)
    fields = [spec.get(key) for key in TRAITS]
    block = max(_design_blocks(name, setup, aliases, first), default="",
                key=lambda s: sum(_word(v) and v in s for v in fields))
    used = set()
    for key, value in zip(TRAITS, fields):
        # Two repeated words can denote different facts only at separate positions.
        occurrences = () if not _word(value) or value in TRAITS else re.finditer(re.escape(value), block)
        for hit in occurrences:
            if used.isdisjoint(range(*hit.span())):
                used.update(range(*hit.span()))
                break
        else:
            errors.append(f"{spec['类别']}「{name}」首次显形前缺少独立的{key}原文。")


def _parts(label, body, rows, errors):
    """One clock window can include several actual shots. Split before validating quotes."""
    if isinstance(rows, dict):
        rows = [rows]
    if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) and r for r in rows):
        errors.append(f"{label} 缺逐对象检查。")
        return
    starts = [0]
    for row in rows[1:]:
        start = row.get("起句")
        if not _word(start) or body.count(start) != 1 or body.index(start) <= starts[-1]:
            errors.append(f"{label} 同窗换镜需按顺序标明唯一的「起句」。")
            return
        starts.append(body.index(start))
    for index, (row, left, right) in enumerate(zip(rows, starts, starts[1:] + [len(body)]), 1):
        shot = label if len(rows) == 1 else f"{label} 第{index}镜"
        yield shot, body[left:right], row


# Distinguish the projectile from flame, electricity and other separate effects.
# Variants like 火焰 → 火舌 can refer to the same evolving drawing.
FX_FAMILY = {word: group for group, terms in enumerate((
    ("喷焰", "火焰", "火舌", "余焰"), ("闪电", "电弧", "雷电"), ("炮芯", "炮火"),
)) for word in terms}


# Scan visible mentions independently of the manifest. A bare noun is not
# enough: require an appearance/use cue, or a separate setup naming it.
OBJECT_NOUN = re.compile(
    r"(?P<武器>匕首|刺刀|弯刀|钩刀|双刀|大刀|短刀|长刀|战刀|太刀|重剑|长剑|佩剑|短剑|细剑|"
    r"双剑|利剑|巨剑|长枪|短枪|手枪|步枪|长矛|长戟|战斧|巨斧|战锤|铁锤|重锤|链锤|"
    r"铁鞭|长鞭|长弓|短弓|弩弓|弓弩|弓箭|盾牌|圆盾|铁盾|法杖|长棍|铁棍|飞镖|火炮|巨炮|大炮)|"
    r"(?P<敌人>敌兵|敌将|敌军|刺客|黑骑士|巨魔|魔王|古神|恶龙|妖兽)|"
    r"(?P<召唤物>召唤兽|式神|契约兽|使魔|灵兽)|"
    r"(?P<特殊道具>护身符|符咒|魔方|法印|印章|令牌|铜铃|银铃|铃铛|怀表|罗盘|钥匙|卷轴|宝珠|水晶球)"
)
ENTRANCE = re.compile(r"(?:拔出|抽出|取出|掏出|亮出|出现|露出|掷出|拿起|举起|抡起|挥动|握住|手持|攥紧|扣住|"
                      r"启用|祭出|召唤|唤出|冲出|冒出|飞出|一[把柄枚根张只头名])[^，。]{0,6}$")
OBJECT_ACTION = re.compile(r"^(?:随|从|自|沿|向|压|坠|掠|飞|起|扑|刺|劈|砍|挥|砸|撞|冲|射|腾|转|旋|浮|悬|亮|弹|落|"
                           r"出鞘|现身|入画|登场|入场|破水|跳出|跃出|升起|挡住|被|滑出|滑入)")
# Explicit names supply open-ended vocabulary for authored summons and foes.
NAMED = re.compile(
    r"(?:(?:召唤物|敌人|武器|兵器|特殊道具)(?:名[为叫]|叫作|为|是|[：:])|召唤出|召出|唤出)"
    r"(?:一[只头名柄把枚具])?[「“]?([\u4e00-\u9fff·]{2,8}?)(?=[」”，。！？；、\n]|从|随|扑向|现身|$)"
)


def _visible(text, start, end):
    prefix = re.split(r"[，,。；;！!?？\n]", text[max(0, start - 14):start])[-1]
    return not (re.search(r"(?:没有|不见|并无|不再|不曾|不|未|无|禁用|禁止|别|如同|宛如|犹如|如|像|仿佛|好似).{0,7}$", prefix)
                or re.match(r"般|一样|似的|形的|状的|不出现|未出现|不入画|未入画", text[end:end+4]))


def _body_inventory(body, setup, first, aliases):
    """Resolve names at their actual positions, then scan for missing objects."""
    names = {term: name for name, terms in aliases.items() for term in terms}
    names.update({name: name for name in first})
    known = []
    if names:
        # A spearman's name covers its own word, not a spear later in the same line.
        words = sorted(names, key=len, reverse=True)
        known = [m for m in re.finditer("|".join(map(re.escape, words)), body) if _visible(body, *m.span())]
    missing = set()

    def require(hit):
        if not _visible(body, *hit.span()):
            return
        for word in known:
            if word.start() <= hit.start() and hit.end() <= word.end():
                return
            if hit.start() <= word.start() and hit.end() == word.end():
                return  # A named summon may be preceded by a colour or material.
        missing.add(hit[0])

    for hit in OBJECT_NOUN.finditer(body):
        if (hit[0] in setup or ENTRANCE.search(body[max(0, hit.start()-12):hit.start()])
                or OBJECT_ACTION.match(body[hit.end():hit.end()+4])):
            require(hit)
    for source in (setup, body):
        for hit in NAMED.finditer(source):
            term = hit[1]
            if not _visible(source, *hit.span()) or re.match(r"[一两二三四五六七八九十]?[道团股片场阵缕束]", term):
                continue
            for m in re.finditer(re.escape(term), body):
                require(m)
    return {names[m[0]] for m in known}, sorted(missing)


def _shared_contacts(shot, body, row, errors):
    """Remove local metadata before handing object chains to the brief checker."""
    if "共用接点" not in row:
        return {}
    declared = row.pop("共用接点")
    if not isinstance(declared, dict) or not declared:
        errors.append(f"{shot} 共用接点须按原文列出双方。")
        return {}
    contacts = {}
    for quote, pair in declared.items():
        if (_word(quote) and body.count(quote) == 1
                and isinstance(pair, list) and len(pair) == 2
                and all(_word(k) and not k.startswith(("定姿/", "承接/"))
                        and isinstance(row.get(k), list) and quote in row[k][1:-1] for k in pair)
                and pair[0].partition("/")[2] != pair[1].partition("/")[2]):
            contacts[quote] = set(pair)
        else:
            errors.append(f"{shot} 共用接点「{quote}」须在本镜唯一，双方各自引用前后的动作。")
    return contacts


def _relink(quote, options, body, cursor, peers):
    """Refresh only an unambiguous verb from this actor's original alternatives."""
    choices = {quote.replace(old, new, 1) for old in options if old in quote
               for new in options if old != new}
    hits = [s for s in choices if s in body]
    if len(hits) != 1 or body.count(hits[0]) != 1:
        return None
    replacement = hits[0]
    pos = body.index(replacement)
    if pos < cursor or any(peer in body[cursor:pos + len(replacement)] for peer in peers):
        return None
    if re.search(r"(?:没有|并未|不再|禁止|不要|未曾|不许|不得|未能|不)\s*$", body[:pos]):
        return None
    return replacement


def _check_shot(shot, body, row, first, new, aliases, seen, errors, warnings, setup, role_options):
    effects = set()
    evidence = {}
    listed = set()
    contacts = _shared_contacts(shot, body, row, errors)
    if set(row) <= {"起句"}:
        errors.append(f"{shot} 未列对象。")
    for key, quotes in row.items():
        if key == "起句":
            continue
        kind, _, name = key.partition("/")
        stage = kind
        if stage in ("定姿", "承接"):
            kind, _, name = name.partition("/")
        if kind not in (*KINDS, "角色", "特效") or not _word(name):
            errors.append(f"{shot} 对象需写成 类别/名称，收到「{key}」。")
            continue
        tag = f"{shot} {key}"
        if kind in KINDS and name not in first and name not in new:
            errors.append(f"{tag} 未核对首帧，也未提供新登场五项造型。")
        if name in new and new[name].get("类别") != kind:
            errors.append(f"{tag} 与新登场类别不符。")
        listed.add(name)
        # A single sentence can contain an entire action. Count only the
        # endpoints explicitly requested by a hand-off or still-pose record.
        expected = CHAINS[stage]
        if (not isinstance(quotes, list) or not quotes
                or (stage in ("定姿", "承接") and len(quotes) != len(expected))
                or not all(_word(q) for q in quotes) or len(set(quotes)) != len(quotes)):
            errors.append(f"{tag} 需用不重复的原文定位{'、'.join(expected)}。")
            continue
        if len(quotes) != len(expected):
            expected = [f"动作原文{i + 1}" for i in range(len(quotes))]
        if not any(term in quotes[0] for term in aliases.get(name, [name])):
            errors.append(f"{tag} 首条引文未指向本对象或其简称。")
        if len(quotes) == 1 and quotes[0] in aliases.get(name, [name]):
            errors.append(f"{tag} 请定位可见动作或状态，不能只列名称。")
        if kind == "特效":
            # Different names may depict one evolving stroke. Only credit
            # related forms in this effect's own evidence, never the whole shot.
            terms = EFFECT_NAMES.findall(" ".join([name, *quotes]))
            if terms:
                family = FX_FAMILY.get(terms[0], terms[0])
                effects.update(term for term in terms if FX_FAMILY.get(term, term) == family)
        if stage == "定姿" and re.search(r"扑向|冲向|刺入|劈向|蹬地|挥刀|喷射|开火|炸开|出膛", quotes[0]):
            errors.append(f"{tag} 定姿引文含主动出击，请核对本镜的发力与后果。")
        cursor = 0
        for index, (field, quote) in enumerate(zip(expected, quotes)):
            pos = body.find(quote, cursor)
            if pos == -1 and key in role_options and quote not in body and quote not in contacts:
                peers = {term for owner in row if owner != key and "/" in owner
                         for term in aliases.get(owner.split("/")[-1], [owner.split("/")[-1]])}
                replacement = _relink(quote, role_options[key], body, cursor, peers)
                if replacement:
                    warnings.append(f"{tag} 按分工备选将「{quote}」定位到「{replacement}」，请复读动作是否一致。")
                    quotes[index] = quote = replacement
                    pos = body.index(quote, cursor)
            if pos == -1:
                errors.append(f"{tag} 本镜未依次找到{field}「{quote}」。请先复读，若只是润色就更新引文。")
                continue
            span = (pos, pos + len(quote))
            for (left, right), owner in evidence.items():
                if owner == key or pos >= right or span[1] <= left:
                    continue
                if span == (left, right) and contacts.get(quote) == {key, owner}:
                    continue
                errors.append(f"{tag} 的{field}重复借用 {owner} 的「{quote}」。")
            evidence[span] = key
            cursor = span[1]
    # A decorative motif is not a second active effect. Check each mention
    # separately so an actual attack later in the same shot still needs evidence.
    active_fx = set()
    for match in EFFECT_NAMES.finditer(body):
        tail = body[match.end():match.end() + 12]
        if _motif(body[:match.start()], tail) and not OBJECT_ACTION.match(tail):
            continue
        if _visible(body, *match.span()) and not re.search(r"(?:不出现|不画)$", body[:match.start()]):
            active_fx.add(match[0])
    for term in sorted(active_fx):
        if term not in effects:
            errors.append(f"{shot} 特效「{term}」没有独立引文。")
    present, missing = _body_inventory(body, setup, first, aliases)
    for term in missing:
        errors.append(f"{shot} 正文出现未登记对象「{term}」，请核对首帧或补齐新登场造型及本镜引文。")
    seen.update(present.intersection(aliases))
    for name in sorted(present - listed):
        errors.append(f"{shot} 漏查{'首帧对象' if name in first else ''}「{name}」。")


def review(text, mode, source, units, path, errors, warnings, *, checked_shots=None,
           sections=None, nine=None, role_options=None):
    setup = _descriptions(text, mode, nine)
    hints = local_hints(setup, units, warnings)
    result = dict(requires_manual_review=True, inventory="未提供", local_hints=hints)
    if path is None:
        result["note"] = "只定位疑似抽象短句。未核对首帧对象、五项造型和每镜的独立引文。"
        return result
    start_errors = len(errors)
    try:
        plan = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique)
        if not isinstance(plan, dict) or set(plan) != {"首帧", "新登场", "分镜"}:
            raise ValueError("顶层应为首帧、新登场、分镜。")
        first, new, shots = plan["首帧"], plan["新登场"], plan["分镜"]
        if not isinstance(first, list) or not all(_word(n) for n in first) or len(set(first)) != len(first):
            raise ValueError("首帧应逐项列出互不重复的名称。")
        if first and source not in ("first", "pair"):
            raise ValueError("未指定首帧输入，不能以首帧豁免新登场造型。")
        if not isinstance(new, dict) or not isinstance(shots, dict) or not shots:
            raise ValueError("新登场和分镜须为对象，分镜不能为空。")
        if set(first).intersection(new):
            raise ValueError("首帧与新登场不得重复登记同一对象。")
        aliases = {}
        for name, spec in new.items():
            if not _word(name) or not isinstance(spec, dict) or not _word(spec.get("简称", name)):
                raise ValueError(f"新登场「{name}」的对象名、造型或简称格式不符。")
            aliases[name] = {name, spec.get("简称", name)}
        if len(set(first).union(*aliases.values())) != len(first) + sum(map(len, aliases.values())):
            raise ValueError("对象名称或简称有冲突。")
    except (ValueError, OSError) as exc:
        errors.append(f"--object-review 无法读取逐对象记录。{exc}")
        result["inventory"] = "无效"
        return result

    # With no separate declaration, a story may introduce the subject in
    # its first sentence. Do not supply missing traits from later sentences.
    if units and (mode == "story" or (mode not in ("json", "timed") and not setup and not nine)):
        declared = setup
        for terms in aliases.values():
            if any(t in declared for t in terms):
                continue
            for _, body, _ in units:
                sentence = next((s for s in re.split(r"[。！？\n]", body) if any(t in s for t in terms)), None)
                if sentence is not None:
                    setup += "\n\n" + sentence
                    break
    for name, spec in new.items():
        _check_design(name, spec, setup, aliases, errors, first)
    seen = set()
    checked = []
    parts = []
    for label, body, _ in units:
        for shot, section, row in _parts(label, body, shots.get(label), errors):
            _check_shot(shot, section, row, first, new, aliases, seen, errors, warnings, setup, role_options or {})
            parts.append((shot, section))
            checked.append(dict(shot=shot, objects=[k for k in row if k != "起句"]))
    for label in sorted(set(shots) - {u[0] for u in units}):
        errors.append(f"逐对象记录多出时间窗「{label}」。")
    for name in sorted(set(new) - seen):
        errors.append(f"未在分镜中定位新登场对象「{name}」或其简称。")
    result.update(inventory="引文有缺项" if len(errors) > start_errors else "已核对所列引文",
                  new_objects=list(new), shots=checked)
    if checked_shots is not None and len(errors) == start_errors:
        checked_shots.update(shots)
    if sections is not None and len(errors) == start_errors:
        sections.extend(parts)
    return result
