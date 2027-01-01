#!/usr/bin/env python3
"""Prepare independent author copies, seal both sides, then collect two reversed ballots per task."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import sys
import zipfile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from combat_regression import DIMENSIONS, SIDES, nonempty, panel, parse, read, require, timeline

PKG = "kling45-anime-director"
AUTHOR = """独立完成本目录 request.txt。使用本目录 kling45-anime-director/SKILL.md，按包内实际流程起稿、设计、比较和自检。只交一次最终成稿 answer.txt，九段正文不带版本、工具、作者或代码围栏。工作材料放 work，第一份完整正文在工作目录另存 first.txt，保留 brief.json、objects.json 及本次实际使用的其他材料。运行本包完整战斗文字终检，使用 timed、directed、duration 45、input-mode text、combat、high-density 及适用的依据和主技选项，结果保存为 work/result.json。不能通过时保留实际状态和正文。仅在本目录工作，离线撰稿，不查其他目录、调用外部服务、另派人或生成媒体。"""


def save(path, data):
    if not isinstance(data, (str, bytes)):
        data = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    with path.open("xb") as out:
        out.write(data.encode("utf-8") if isinstance(data, str) else data)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def bundle(path):
    with zipfile.ZipFile(path) as z:
        files = {}
        for info in z.infolist():
            if info.is_dir():
                continue
            name = info.filename
            prefix, _, rel = name.partition("/")
            require(prefix == PKG and rel and "\\" not in rel and
                    all(p not in ("", ".", "..") for p in rel.split("/")) and rel not in files,
                    f"异常包内路径 {name}")
            files[rel] = z.read(info)
    match = re.search(r'(?m)^\s*version:\s*["\x27]?(\d+\.\d+\.\d+)["\x27]?\s*$',
                      files["SKILL.md"].decode("utf-8"))
    require(match, "缺少有效版本号")
    meta = dict(archive=path.name, sha256=digest(path.read_bytes()),
                files={k: digest(v) for k, v in files.items()})
    return "v" + match[1], meta, files


def prepare(work, root, old, new, source):
    require(not work.exists() and not root.exists(), "请选择新的隔离目录和验收目录")
    items = parse(read(source))
    require(len(items) >= 3 and all(re.fullmatch(r"\d{2,}", t) and nonempty(r["title"]) and
            nonempty(r["body"]) and "45" in r["body"] for t, r in items.items()), "至少三道完整 45 秒题")
    packs = [bundle(z) for z in (old, new)]
    require(packs[0][0] != packs[1][0], "两个版本号不能相同")
    guide = read(Path(__file__).resolve().parents[1] / "evals/feature-combat-regression.md")
    rubric = guide.split("## 评审独立读取的量表")[1].split("## 复现方法")[0].strip()
    work.mkdir(parents=True)
    setup = root / "01_测试设计"
    setup.mkdir(parents=True)
    for folder in ("02_匿名稿", "03_文字核对", "04_盲评"):
        (root / folder).mkdir()
    save(setup / "三道委托.json", items)
    save(setup / "作者条件.txt", AUTHOR + "\n")
    save(setup / "源包摘要.json", {v: m for v, m, _ in packs})
    save(setup / "盲评标准.md", rubric + "\n")
    flips = [0, 1] + [secrets.randbelow(2) for _ in range(len(items)-2)]
    secrets.SystemRandom().shuffle(flips)
    mapping = {}
    first = secrets.randbelow(2)
    for i, (t, row) in enumerate(items.items()):
        mapping[t] = {}
        for j, (v, _, files) in enumerate(packs):
            writer = f"writer-{t}-{1+(j ^ (i%2) ^ first)}"
            directory = work / writer
            (directory / "work").mkdir(parents=True)
            save(directory / "request.txt", row["body"].strip()+"\n")
            save(directory / "instruction.txt", AUTHOR+"\n")
            for rel, data in files.items():
                target = directory / PKG / rel
                target.parent.mkdir(exist_ok=True, parents=True)
                save(target, data)
            mapping[t][v] = dict(writer=writer, side=SIDES[j ^ flips[i]])
    save(work / "key.json", dict(tasks=mapping, nonce=secrets.token_hex(24)))
    save(setup / "预登记.json", {p.name:digest(p.read_bytes()) for p in [*setup.iterdir(),work / "key.json"]})


def inputs(work, root):
    setup = root / "01_测试设计"
    registry = parse(read(setup / "预登记.json"))
    for name in ("三道委托.json","作者条件.txt","源包摘要.json","盲评标准.md","key.json"):
        read((work if name=="key.json" else setup) / name, registry[name])
    return parse(read(setup / "三道委托.json")), parse(read(work / "key.json"))["tasks"]


def seal(work, root):
    items, mapping = inputs(work, root)
    setup = root / "01_测试设计"
    meta = parse(read(setup / "源包摘要.json"))
    drafts = {}
    for t, row in items.items():
        drafts[t] = {}
        for version, item in mapping[t].items():
            require(re.fullmatch(r"writer-[0-9]+-[12]", item["writer"]), "作者目录无效")
            directory = work / item["writer"]
            require(read(directory / "request.txt").strip()==row["body"].strip() and
                    read(directory / "instruction.txt")==read(setup / "作者条件.txt"), "委托或说明变动")
            for f, h in meta[version]["files"].items():
                require(not Path(f).is_absolute() and ".." not in Path(f).parts and
                        digest((directory / PKG / f).read_bytes())==h, f"副本变更 {f}")
            body = (directory / "answer.txt").read_bytes()
            text = body.decode("utf-8-sig")
            timeline(text, item["writer"])
            require(not any(v in text for v in meta) and PKG not in text, "正文泄露版本或包名")
            drafts[t][item["side"]] = body
    template = {a:{d:{"分":None,"镜号":"01","原文":"","判断":""} for d in DIMENSIONS} for a in SIDES}
    for t, pair in drafts.items():
        require(set(pair)==set(SIDES), "缺稿")
        for a in SIDES:
            save(root / "02_匿名稿" / f"{t}-{a}.txt", pair[a])
        for j in range(2):
            directory = work / f"judge-{t}-{j+1}"
            directory.mkdir()
            save(directory / "委托.txt", items[t]["body"])
            save(directory / "盲评标准.md", (setup / "盲评标准.md").read_bytes())
            save(directory / "格式.json", template)
            for i, side in enumerate(SIDES):
                save(directory / (side+".txt"), pair[SIDES[i ^ j]])
    save(setup / "封稿摘要.json", {t:{a:digest(data) for a,data in pair.items()} for t,pair in drafts.items()})


def collect(work, root):
    items, mapping = inputs(work, root)
    setup = root / "01_测试设计"
    seals = parse(read(setup / "封稿摘要.json"))
    output = root / "04_盲评"
    ballots = {}
    for t, row in items.items():
        require(re.fullmatch(r"[0-9]+",t),"题号异常")
        order = {m["side"]:v for v,m in mapping[t].items()}
        shots = {v:timeline(read(root / "02_匿名稿" / f"{t}-{a}.txt",seals[t][a]),t)
                 for a,v in order.items()}
        for j in range(2):
            folder = work / f"judge-{t}-{j+1}"
            require(read(folder / "委托.txt")==row["body"] and
                    read(folder / "盲评标准.md")==read(setup / "盲评标准.md"), "评审题面或标准变动")
            for i,a in enumerate(SIDES):
                read(folder / (a+".txt"),seals[t][SIDES[i ^ j]])
            path = folder / "评分.json"
            panel(path, {a:order[SIDES[i ^ j]] for i,a in enumerate(SIDES)}, shots)
            ballots[f"{t}-评审{j+1}.json"] = path.read_bytes()
    for name, data in ballots.items():
        save(output / name,data)
    save(output / "key.json", (work / "key.json").read_bytes())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode",choices=("prepare","seal","collect"))
    cli.add_argument("work",type=Path)
    cli.add_argument("root",type=Path)
    cli.add_argument("sources",nargs="*",type=Path)
    args=cli.parse_args()
    if len(args.sources)!=(3 if args.mode=="prepare" else 0):
        cli.error("prepare 需要旧版 ZIP、新版 ZIP 和题目 JSON，其他子命令只接两个目录")
    a,b=args.work.resolve(),args.root.resolve()
    if a==b or a in b.parents or b in a.parents:
        cli.error("两个目录须独立")
    try:
        {"prepare":prepare,"seal":seal,"collect":collect}[args.mode](a,b,*args.sources)
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError,zipfile.BadZipFile) as exc:
        cli.error(str(exc))
    print(args.mode,"OK")
