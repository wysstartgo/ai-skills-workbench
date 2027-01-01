"""Test the discovery graph from the user-facing entry, without external packages."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def local_targets(page):
    text = page.read_text(encoding="utf-8")
    for href in re.findall(r'\]\(([^)\n]+)\)', text):
        if href.startswith(("https:", "http:", "mailto:")):
            continue
        path, _, fragment = unquote(href).partition("#")
        yield (page.parent / path).resolve() if path else page, fragment


def reachable(start):
    pending, seen = [start], set()
    while pending:
        page = pending.pop()
        if page in seen:
            continue
        seen.add(page)
        for f, _ in local_targets(page):
            if ROOT in f.parents and f.suffix == ".md" and f.is_file() and ROOT / "evals" not in f.parents:
                pending.append(f)
    return seen


class ResourceGraph(unittest.TestCase):
    def test_no_specialist_guide_requires_an_eval_detour(self):
        pages = reachable(ROOT / "SKILL.md")
        self.assertFalse(set((ROOT / "references").rglob("*.md")) - pages)

    def test_internal_destinations(self):
        for page in ROOT.rglob("*.md"):
            for target, fragment in local_targets(page):
                with self.subTest(page=page.name, target=target.name, fragment=fragment):
                    self.assertIn(ROOT, target.parents)
                    self.assertTrue(target.is_file())
                    if fragment and target.suffix == ".md":
                        raw = target.read_text(encoding="utf-8")
                        titles = re.findall(r'(?m)^#+ (.+)$', raw)
                        slugs = {re.sub(r'[^\w\s-]', '', t.lower().strip()).replace(' ', '-') for t in titles}
                        self.assertIn(fragment, slugs)
