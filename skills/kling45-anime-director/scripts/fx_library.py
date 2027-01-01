"""Look up drawing terms in the two bundled drawing references."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path


_ROOT = Path(__file__).resolve().parents[1] / "references"
_BOOKS = ("effects-animation.md", "nuclear-lexicon-2d-25d.md")
# First header cell -> column naming the technique. Skip overview and case tables.
_TABLES = {"基础特效对象": 0, "工序归属分类": 1, "方案名称": 0,
           "中文专业术语": 0, "表现目标": 1}


def _entries(path):
    heading = ""
    column = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if path.name == "effects-animation.md" and line.startswith("## 六、"):
            break
        if line.startswith("#"):
            match = re.match(r"### \d+\. (.+)", line)
            heading = match[1] if match else ""
        if line.startswith("|"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if column is None:
                column = _TABLES.get(cells[0])
            elif len(cells) > column + 1 and cells[-1].strip(" :-") and "《" not in line:
                yield number, line, cells[column].strip("*")
        else:
            column = None
            if heading and line.lstrip().startswith(("- **辨识特征举例**", "- **可控制变量**", "- 中文转译：")):
                yield number, line, heading


def _normalize(text):
    # Fold spelling variants only for matching. Keep evidence exactly as printed.
    text = unicodedata.normalize("NFKC", text).casefold()
    if re.search("[a-z]", text):
        text = text.strip(".,;:!?()[]{}‘’“”'\"`").replace("&", " and ")
    return re.sub(r"[\s‐‑‒–—_/-]+", " ", text).strip()


def _select(path, terms, literal):
    candidates = []
    for number, line, label in _entries(path):
        title, body = (label, line) if literal else (_normalize(label), _normalize(line))
        named = {word for word in terms if word in title}
        hits = named | {word for word in terms if word in body}
        if hits:
            candidates.append((hits, len(named), {"行": number, "原文": line, "条目": label}))

    # Prefer coverage of different terms, then named techniques. Quote each entry once.
    selected = []
    covered = set()
    while candidates and len(selected) < 4:
        hits, _, row = max(candidates, key=lambda c: (len(c[0] - covered), c[1], len(c[0])))
        selected.append(row)
        covered.update(hits)
        candidates = [c for c in candidates if c[2]["条目"] != row["条目"]]
    return selected


def lookup(terms: list[str], *, literal=False) -> dict:
    """Return source lines from each book, including an empty list for no matches."""
    if not isinstance(terms, list) or not all(isinstance(t, str) and t.strip() for t in terms):
        raise ValueError("检索词须为非空字符串组成的列表。")
    words = {term.strip() for term in terms}
    if not literal:
        words = {_normalize(word) for word in words}
        words.discard("")
    return {name: _select(_ROOT / name, words, literal) for name in _BOOKS}
