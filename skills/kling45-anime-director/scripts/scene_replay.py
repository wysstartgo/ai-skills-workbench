#!/usr/bin/env python3
"""Reserve a passage before writing, then read its surrounding cuts in context.

Standard library only. This checks timeline structure, never dramatic impact.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

# Reuse the exact timecode and Markdown conventions of the delivery checker,
# also when Python is run with -I and the package directory is not on sys.path.
_spec = importlib.util.spec_from_file_location(
    "_kling_delivery", Path(__file__).resolve().with_name("check_kling45_anime_prompt.py")
)
_delivery = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_delivery)
RANGE = re.compile(r"\s*(\d+(?:\.\d+)?)\s*[-–—~至]\s*(\d+(?:\.\d+)?)\s*s?\s*")
SCHEMA = "scene-replay/1"


def read(name: str) -> str:
    return (sys.stdin.read() if name == "-" else Path(name).read_text(encoding="utf-8-sig")).strip()


def num(value) -> Decimal:
    n = Decimal(str(value))
    if not n.is_finite() or n < 0 or n > 45:
        raise ValueError("时间须在 0–45 秒内。")
    return n


def fmt(n: Decimal) -> str:
    return format(n.normalize(), "f")


def label(row) -> str:
    return f"{fmt(row[0])}-{fmt(row[1])}s"


def cut_time(n: Decimal) -> str:
    whole, point, fraction = fmt(n).partition(".")
    return whole.zfill(2) + point + fraction


def lines(rows, cuts=None) -> list[str]:
    if not cuts:
        return [f"{label(row)}｜{row[2]}" for row in rows]
    return [f"CUT {number:02d}｜{cut_time(a)}–{cut_time(b)}s{suffix}\n{action}"
            for (a, b, action), (number, suffix) in zip(rows, cuts, strict=True)]


def chosen(filename: str | None) -> dict:
    if not filename:
        return {}
    s = read(filename)
    if not s:
        raise ValueError("来源文件为空。")
    if not filename.lower().endswith(".json") and not s.startswith(("{", "[")):
        return {"excerpt": s}
    doc = json.loads(s)
    if not isinstance(doc, dict):
        raise ValueError("请给已选短稿的 pick 文件或纯文本摘录。")
    key, treatment = doc.get("selected"), doc.get("treatment")
    if not isinstance(key, str) or not key.strip() or not isinstance(treatment, str) or not treatment.strip():
        raise ValueError("未找到入选作品。请使用 pick 的输出，不要传全部候选。")
    result = {"selected": key, "treatment": treatment}
    if "finalists" in doc:
        entries = doc["finalists"]
        cut = entries.get(key) if isinstance(entries, dict) else None
        if not isinstance(cut, str) or not cut.strip():
            raise ValueError("入选标识和决选片段不一致。")
        result["excerpt"] = cut
    return result


def strings(value):
    if isinstance(value, str) and value.strip():
        yield value.strip()
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for k, item in value.items():
            if k != "time":
                yield from strings(item)


def parse(raw: str, *, cuts=None):
    rows = []
    stripped = raw.lstrip()
    if stripped.startswith(("{", "[")) or re.search(r"(?m)^\s*\x60{3}json\s*$", raw):
        doc = json.loads(_delivery.extract_prompt_body(raw, "json"))
        if not isinstance(doc, dict) or not isinstance(doc.get("shots"), list):
            raise ValueError("JSON 需要 shots 数组。")
        for i, shot in enumerate(doc["shots"], 1):
            m = RANGE.fullmatch(str(shot.get("time", ""))) if isinstance(shot, dict) else None
            if not m:
                raise ValueError(f"第 {i} 段需要明确的起止时间。")
            rows.append((num(m[1]), num(m[2]), " ".join(strings(shot))))
        audio = " ".join(strings(doc.get("audio")))
    else:
        body = _delivery.extract_prompt_body(raw, "timed")
        block = _delivery.timecode_block(body)
        marks = list(_delivery.TIMECODE_LINE_RE.finditer(block))
        headers = []
        for i, m in enumerate(marks):
            stop = marks[i+1].start() if i+1 < len(marks) else len(block)
            content = block[m.end():stop].strip()
            rows.append((num(m[1]), num(m[2]), content))
            # Keep the CUT identifier and any archival title for display only.
            # They cannot count as action, even after a time shift.
            heading = m[0].strip()
            if heading.startswith("CUT"):
                cut = _delivery.CUT_HEADING.fullmatch(heading)
                if not cut:
                    raise ValueError(f"第 {i+1} 段的 CUT 标题格式不正确。")
                # A reserved excerpt can start at CUT 08 rather than CUT 01.
                number = int(cut[1])
                if not number or (headers and number != headers[-1][0] + 1):
                    raise ValueError("片段内的 CUT 编号须连续递增。")
                headers.append((number, heading.partition("s")[2]))
        nine = _delivery.nine_sections(body)
        if (nine or headers) and len(headers) != len(rows):
            raise ValueError("CUT 片段不可混用旧式时间码。")
        if cuts is not None:
            cuts.extend(headers)
        if nine:
            audio = nine.get("08", "").strip()
        else:
            m = re.search(r"【原生声效[^】]*】(.*?)(?:【画面约束|$)", body, flags=re.S)
            audio = m[1].strip() if m else ""
    if not rows:
        raise ValueError("没有标准时间码。不带时间码的作品请按段落人工对读。")
    for i, (start, end, content) in enumerate(rows):
        if not content or end <= start:
            raise ValueError(f"第 {i+1} 段为空或时长无效。")
        if i and start != rows[i-1][1]:
            raise ValueError(f"第 {i} 和 {i+1} 段之间存在断层或重叠。")
    return rows, audio


def reserve(raw, duration, at=None, source=None):
    d = num(duration)
    if d < 3:
        raise ValueError("全片按本包范围应有 3–45 秒。")
    cuts = []
    rows, _ = parse(raw, cuts=cuts)
    shift = Decimal(0) if at is None else num(at)-rows[0][0]
    placed = [(a+shift, b+shift, text) for a,b,text in rows]
    start, end = placed[0][0], placed[-1][1]
    if start < 0 or end > d:
        raise ValueError("核心段放不进指定时长。调整位置或外围安排，不会自动压缩。")
    return {"schema":SCHEMA, "duration":fmt(d), "before_seconds":fmt(start),
            "core_seconds":fmt(end-start), "after_seconds":fmt(d-end),
            "source":chosen(source), "core":lines(placed, cuts)}


def replay(plan, raw, cues):
    if not isinstance(plan, dict) or plan.get("schema") != SCHEMA:
        raise ValueError("请提供 reserve 产生的文件。")
    core = plan.get("core")
    if not isinstance(core, list) or not all(isinstance(s, str) for s in core):
        raise ValueError("保留的片段格式不完整。")
    reference, _ = parse("\n".join(core))
    start, end = reference[0][0], reference[-1][1]
    d = num(plan.get("duration"))
    if (d < 3 or end > d or num(plan.get("before_seconds")) != start
            or num(plan.get("core_seconds")) != end-start or num(plan.get("after_seconds")) != d-end):
        raise ValueError("保留片段的时间信息不一致，请重新 reserve。")
    cuts = []
    rows, audio = parse(raw, cuts=cuts)
    rendered = lines(rows, cuts)
    if rows[0][0] != 0 or rows[-1][1] != d:
        raise ValueError(f"成稿必须覆盖 0–{fmt(d)} 秒。")
    indices = [i for i, (a,b,_) in enumerate(rows) if a < end and b > start]
    i,j = indices[0],indices[-1]
    notes = []
    if rows[i][0] != start or rows[j][1] != end:
        notes.append("预留边界落在成稿段落内部。已列整段，核对实际可见时长。")
    positions = {}
    for term in cues:
        key = term.strip()
        if not key:
            raise ValueError("定位词不能为空。")
        hit = key.casefold()
        locations = {zone:[label(z) for z in parts if hit in z[2].casefold()]
                     for zone,parts in (("before",rows[:i]), ("inside",rows[i:j+1]), ("after",rows[j+1:]))}
        locations["audio_text"] = hit in audio.casefold()
        positions[key] = locations
        if not locations["inside"]:
            notes.append(f"核心时间内未找到字面词「{key}」。核对同义表达或遗漏。")
        if locations["before"]:
            notes.append(f"「{key}」更早出现，核对是必要铺垫还是提前揭晓。")
    return {"timeline_ok": True, "window": f"{fmt(start)}-{fmt(end)}s",
            "source":plan.get("source",{}), "reserved":core,
            "lead_in":rendered[max(0,i-1):i], "on_screen":rendered[i:j+1],
            "lead_out":rendered[j+1:j+2], "audio":audio, "mentions":positions,
            "notes":notes, "scope":"仅核对时间和字面位置。请人工对读先后、接触、视线、声音和后果。"}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    p = sub.add_parser("reserve", help="放入关键几秒的时间码正文，不改变其时长")
    p.add_argument("core", help="局部时间码文件，或 - 从标准输入读")
    p.add_argument("--duration", required=True)
    p.add_argument("--at", help="整体平移至指定秒点，缺省沿用原时间")
    p.add_argument("--source", help="本次已选 pick.json 或已定短戏纯文本")
    p.add_argument("--out", type=Path, help="只写入新文件")
    p = sub.add_parser("review", help="对读原戏、预留段、前后文和声音")
    p.add_argument("plan")
    p.add_argument("prompt")
    p.add_argument("--cue", action="append", default=[], help="可重复的画面或声音字面词")
    args = cli.parse_args()
    try:
        if args.action == "reserve":
            doc = reserve(read(args.core),args.duration,args.at,args.source)
        else:
            doc = replay(json.loads(read(args.plan)),read(args.prompt),args.cue)
        s = json.dumps(doc, ensure_ascii=False, indent=2)
        if getattr(args, "out", None):
            with args.out.open("x",encoding="utf-8") as f:
                f.write(s+"\n")
        print(s)
    except (ValueError, OSError, InvalidOperation) as exc:
        cli.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
