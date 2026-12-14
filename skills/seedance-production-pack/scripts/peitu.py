# -*- coding: utf-8 -*-
r"""按上传图清单配图

用法：
    python peitu.py <投产包目录> <素材库目录>

对投产包里每个 上传图清单.txt（每行“图N｜相对素材库的路径”），
把图复制到同目录的 上传图\ 里，文件名前加“图N_”，方便按顺序上传。
找不到的图写进投产包根目录的 缺图清单.txt。已存在且一样大的不重复复制。
"""
import re
import shutil
import sys
from pathlib import Path


def read_text(p: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return p.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return p.read_text(encoding="utf-8", errors="ignore")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    pack, suku = Path(sys.argv[1]), Path(sys.argv[2])
    lists = sorted(pack.rglob("上传图清单.txt"))
    if not lists:
        print("没找到 上传图清单.txt")
        sys.exit(1)
    missing, copied = [], 0
    for lst in lists:
        out = lst.parent / "上传图"
        out.mkdir(exist_ok=True)
        for ln in read_text(lst).splitlines():
            m = re.match(r"\s*图\s*(\d+)\s*[|｜]\s*(.+?)\s*$", ln)
            if not m:
                continue
            n, rel = m.group(1), m.group(2).replace("\\", "/")
            src = suku / rel
            if not src.exists():
                missing.append(f"{lst.parent.relative_to(pack)}｜图{n}｜{m.group(2)}")
                continue
            dst = out / f"图{n}_{src.name}"
            if dst.exists() and dst.stat().st_size == src.stat().st_size:
                continue
            shutil.copy2(src, dst)
            copied += 1
    miss_file = pack / "缺图清单.txt"
    if missing:
        miss_file.write_text("\n".join(missing) + "\n", encoding="utf-8")
    elif miss_file.exists():
        miss_file.write_text("缺图 0\n", encoding="utf-8")
    print(f"清单 {len(lists)} 个，复制 {copied} 张，缺图 {len(missing)} 张")
    for x in missing:
        print("  缺：" + x)


if __name__ == "__main__":
    main()
