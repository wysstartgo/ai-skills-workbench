#!/usr/bin/env python3
"""Master Prompt audit helper CLI for vibe-coded v2 simplification & verification.

Subcommands:
  - master-prompt: Print verbatim sections 1..9 of @gabriel1's Master Prompt.
  - scan-slop: Quantify lines, branching density, oversized files, and speculative slop markers.
  - report-template: Generate the Section 9 7-part First-Deliverable Audit skeleton.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List


SECTIONS: Dict[str, str] = {
    "intro": (
        "before you do anything, read every single prompt i ever wrote about this project, "
        "the raw prompts and full transcripts, not summaries, with strong recency bias. then take 10 steps back "
        "and in an unbiased way think deeply about what my real intentions are, not what i literally typed. "
        "like 90% of the things i've said probably don't matter for the real goal, find the 10% that does. "
        "question every big picture decision we've made, and EXHAUSTIVELY consider options. then ruthlessly simplify, "
        "and prove everything works instead of assuming it."
    ),
    "1": "1. first, really understand my intent — read raw prompts & transcripts with recency bias; extract the 10% north star; question literal wording if it conflicts with intent.",
    "2": "2. take 10 steps back and zoom out maximally — do near-exhaustive research, list 10 increasingly high-variance options, pick 50x cheaper reuse/one-call designs, fix root cause one level up.",
    "3": "3. question everything — rank top 10 big-picture assumptions; ask what metrics lie, what is missing, what overfits, and what happens if a fresh zero-context agent runs it.",
    "4": "4. simplify ruthlessly — cut branches & LOC by 2-4x; delete caches/retries/fallbacks/queues/unused flags/dual paths/SSOT duplicates; keep complexity from hiding across 10 files.",
    "5": "5. make everything people see or use dead simple — 2-second comprehension, one thing per screen, icon+number over prose, zero layout shift, real multi-viewport screenshots.",
    "6": "6. prove it, don't assume it — run 100%/0% lie-detector tests, inspect raw logs & 100 random samples, cold fresh-agent end-to-end test, blind A/B, label Proven vs Guessed, reject AI slop.",
    "7": "7. how to actually do the work — perfect smallest slice end-to-end first, batch all real-fork questions upfront, keep testing until proven.",
    "8": "8. how to talk to me — bottoms-up plain English first sentence summary, concrete numbers/quotes, uniquely numbered lists ('1. yes 2. drop 3. wdym').",
    "9": "9. what i want back first — 1) Intent 2) Top 5 Questions 3) Gap List 4) 5 Options 5) Simplification Plan (before->after) 6) Proven vs Guessed Checks 7) Batched Questions + end with: 'or should i just go ahead and fix everything?'",
}

CODE_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs", ".vue", ".rb", ".php"}
IGNORE_DIRS = {".git", "node_modules", "target", "dist", "build", ".venv", "venv", "__pycache__"}

BRANCH_RE = re.compile(r"\b(?:if|elif|else\s+if|switch|case|catch)\b|\?.*:")
SLOP_RE = re.compile(r"\b(?:TODO|FIXME|HACK|XXX|@ts-ignore|eslint-disable|any\b|fallback|retry|cache)\b", re.I)


def scan_repo(root: Path) -> dict:
    """Collect concrete Before numbers for lines, branches, oversized files, and patch markers."""
    total_files = 0
    total_lines = 0
    total_branches = 0
    total_slop_hits = 0
    large_files: List[dict] = []
    by_file: List[dict] = []

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            if p.suffix not in CODE_EXTS:
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            lines = len(txt.splitlines())
            branches = len(BRANCH_RE.findall(txt))
            slop_hits = len(SLOP_RE.findall(txt))
            total_files += 1
            total_lines += lines
            total_branches += branches
            total_slop_hits += slop_hits
            rel = p.relative_to(root).as_posix()
            entry = {"file": rel, "lines": lines, "branches": branches, "patch_slop_markers": slop_hits}
            by_file.append(entry)
            if lines > 350 or branches > 40:
                large_files.append(entry)

    by_file.sort(key=lambda x: (x["branches"], x["lines"]), reverse=True)
    return {
        "root": str(root),
        "code_files": total_files,
        "total_lines": total_lines,
        "target_lines_after_2_to_4x_cut": [max(1, total_lines // 4), max(1, total_lines // 2)],
        "total_branches": total_branches,
        "target_branches_after_cut": [max(1, total_branches // 4), max(1, total_branches // 2)],
        "patch_and_escape_markers": total_slop_hits,
        "bloated_files_gt350loc_or_40branches": large_files[:15],
        "top_branch_hotspots": by_file[:10],
    }


def render_report_template(project: str) -> str:
    """Return Section 9 7-part First-Deliverable Markdown audit skeleton."""
    return f"""# {project} — Master Audit & v2 Simplification Plan

*(1-sentence bottoms-up summary here: what is broken today, what the 10x simpler v2 looks like, and what is proven vs guessed.)*

## 1. Real Intent (North Star)
- **What we are actually trying to reach**: ...
- **Who uses it & what they must feel/decide in 2 seconds**: ...

## 2. Top 5 Big-Picture Questions to Challenge
1. ...
2. ...
3. ...
4. ...
5. ...

## 3. Gap List
- **What is completely missing**: ...
- **What we think we have, but actually don't**: ...
- **What should be good, but is actually bad**: ...
- **Blind spots we never talked about**: ...

## 4. 5 High-Variance Options (Boring Safe -> 50x Cheaper Radical)
1. **Option 1 (Safe)**: ...
2. **Option 2**: ...
3. **Option 3**: ...
4. **Option 4**: ...
5. **Option 5 (Radical / Delete most work)**: ...
- **Recommended pick & why**: ...

## 5. Simplification Plan (Real Numbers Before -> After)
| Metric | Before | Target After (2–4x Cut) | Deletion / Consolidation Move |
| :--- | :---: | :---: | :--- |
| Code lines / Modules | ... | ... | ... |
| Branches (`if/else/switch`) | ... | ... | ... |
| Caches / Retries / Queues / Flags | ... | `0` (delete unless proven needed) | ... |
| State storage places | ... | `1` (Single Source of Truth) | ... |

## 6. Obvious Checks Run & Findings (`Proven` vs `Guessed`)
- `[Proven]` (100% / 0% lie detector): ...
- `[Proven]` (Full log / trace / cold end-to-end run): ...
- `[Guessed]` / Not yet checked: ...

## 7. Questions for You (Reply with e.g. `1. yes 2. drop 3. wdym`)
1. ...
2. ...

Meanwhile I will continue simplifying the parts that don't depend on your answers — **or should i just go ahead and fix everything?**
"""


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Master Prompt Audit & Simplification CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_mp = sub.add_parser("master-prompt", help="Print Master Prompt pointer sections")
    p_mp.add_argument("--section", default="all", choices=[*SECTIONS.keys(), "all"])

    p_scan = sub.add_parser("scan-slop", help="Quantify codebase LOC, branches, and patch markers")
    p_scan.add_argument("--root", default=".", help="Directory to scan")

    p_rep = sub.add_parser("report-template", help="Generate Section 9 7-part Audit Report")
    p_rep.add_argument("--project", default="VibeProject-v2")
    p_rep.add_argument("--out", default="", help="Optional path to write Markdown file")

    args = parser.parse_args(argv)

    if args.cmd == "master-prompt":
        keys = ["intro", "1", "2", "3", "4", "5", "6", "7", "8", "9"] if args.section == "all" else [args.section]
        for k in keys:
            print(SECTIONS[k] + "\n")
        return 0

    if args.cmd == "scan-slop":
        root = Path(args.root).resolve()
        if not root.is_dir():
            print(f"Directory not found: {root}", file=sys.stderr)
            return 2
        print(json.dumps(scan_repo(root), ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "report-template":
        md = render_report_template(args.project)
        if args.out:
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(md, encoding="utf-8")
            print(f"Generated Section 9 audit template -> {out_p}")
        else:
            print(md)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
