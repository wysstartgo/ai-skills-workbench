"""Parse dramatic events without inferring camera cuts or counting headings as action."""
import re

CUT_HEADER = re.compile(r"(?im)^[ \t]*[【\[#>*\- \t]*(?:CUT(?:\b(?![- ]out\b)|\d)|(?:镜头?|分镜)[ \t]*\d+(?=[\s｜|：:】.]|$))")
_ACT = re.compile(r"(?m)^[ \t]*第[一二三四五六七八九十百零〇两\d]+[幕段][ \t]*[｜|](.*)$")
_CLOCK = r"(?:\d+[:：])?\d+(?:\.\d+)?"
_RANGE = re.compile(rf"({_CLOCK})[ \t]*(?:[sS]|秒)?[ \t]*[-–—~至][ \t]*({_CLOCK})[ \t]*(?:[sS]|秒)?")
_EVENT = re.compile(rf"(?m)^[ \t]*(?={_RANGE.pattern}[ \t]*(?:[｜|]|$)|"
                    rf"{_CLOCK}[ \t]*(?:[sS]|秒)?[ \t]*[-–—~至][ \t]*{_CLOCK}(?:[sS]|秒|[ \t]))[^\n]*$")


def _seconds(value):
    minutes, colon, seconds = value.replace("：", ":").partition(":")
    if not colon:
        return float(value)
    if float(seconds) >= 60:
        raise ValueError("分秒时间码的秒数应小于 60。")
    return float(minutes) * 60 + float(seconds)


def _heading(line, act=False):
    clock, *titles = re.split("[｜|]", line.strip(), maxsplit=1)
    match = _RANGE.fullmatch(clock.strip())
    if not match:
        if act and clock.strip() and not titles and not re.match(r"\d+[:：]", clock):
            return None, clock.strip()
        raise ValueError("时段标题示例：00:00—00:03.5｜开门。")
    span = tuple(map(_seconds, match.groups()))
    if span[1] <= span[0]:
        raise ValueError("时段结束须晚于开始。")
    if not (act and not titles) and (not titles or not titles[0].strip()):
        raise ValueError("时段标题不可为空。")
    return span, titles[0].strip() if titles else ""


def parse_events(story, errors):
    """Return act ranges, action texts and event ranges. The caller checks total duration."""
    acts, events, spans = [], [], []
    story = story.strip().replace("\r\n", "\n")
    if CUT_HEADER.search(story):
        errors.append("剧本故事流按事件分段，不写编号 CUT 或逐镜标题。")
    headers = list(_ACT.finditer(story))
    if headers and story[:headers[0].start()].strip():
        errors.append("分幕时须从大段标题开始。")
    try:
        for i, header in enumerate(headers or [None]):
            act = None
            body = story
            if header:
                act, title = _heading(header[1], act=True)
                end = headers[i+1].start() if i+1 < len(headers) else len(story)
                body = story[header.end():end].strip()
                if acts and (act is None) != (acts[-1] is None):
                    raise ValueError("大段时间须全部标明或全部省略。")
                if acts and act and act[0] < acts[-1][1]:
                    raise ValueError("大段时间不能倒序或重叠。")
                acts.append(act)
                # An untitled range can have a standalone theme before its first event.
                if not title and not _EVENT.match(body):
                    body = body.partition("\n")[2].strip()
            if not body:
                raise ValueError("每段都要写剧情正文。")
            marks = list(_EVENT.finditer(body))
            if not marks:
                events.extend(re.split(r"\n\s*\n", body))
                continue
            if body[:marks[0].start()].strip():
                raise ValueError("有时段标题时，首个事件之前不可夹入无时段剧情。")
            for j, mark in enumerate(marks):
                span, _ = _heading(mark[0])
                end = marks[j+1].start() if j+1 < len(marks) else len(body)
                action = body[mark.end():end].strip()
                if not action:
                    raise ValueError("每个剧情时段都要有标题下的实际演出。")
                if spans and span[0] < spans[-1][1]:
                    raise ValueError("剧情时段不能倒序或重叠。")
                if act and (span[0] < act[0] or span[1] > act[1]):
                    raise ValueError("剧情时段越过所属大段的边界。")
                spans.append(span)
                events.append(action)
        if spans and len(spans) != len(events):
            raise ValueError("各大段须统一使用剧情时段或自然段。")
    except ValueError as exc:
        errors.append(str(exc))
        return [], [], []
    return acts, events, spans
