"""Exercise the shipped references from any working directory."""
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    from fx_library import lookup
finally:
    sys.path.pop(0)

EFFECTS = "effects-animation.md"
LEXICON = "nuclear-lexicon-2d-25d.md"


class FxLibrary(unittest.TestCase):
    def test_both_books_quote_real_distinct_lines_outside_project(self):
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(ROOT.parent)
        result = lookup(["烟尘", "桥本敬史", "空气透视", "分层团块"])
        self.assertEqual(set(result), {EFFECTS, LEXICON})
        for name, rows in result.items():
            lines = (ROOT / "references" / name).read_text(encoding="utf-8").splitlines()
            self.assertTrue(0 < len(rows) <= 4)
            self.assertEqual(len({row["行"] for row in rows}), len(rows))
            for row in rows:
                self.assertGreater(row["行"], 0)
                self.assertEqual(row["原文"], lines[row["行"] - 1])

    def test_heading_finds_the_method_and_stays_within_entry(self):
        result = lookup(["桥本敬史"])
        self.assertFalse(result[LEXICON])
        self.assertEqual(len(result[EFFECTS]), 1)
        row = result[EFFECTS][0]
        self.assertIn("桥本敬史", row["条目"])
        self.assertIn("烟团内部", row["原文"])
        self.assertIn("前景掠镜薄雾", row["原文"])

    def test_distinct_terms_reach_medium_timing_and_compositing(self):
        result = lookup(["玻璃绘画", "水彩晕染", "一拍二", "柔光漫射", "一拍二"])
        self.assertIn("湿润的颜料", result[EFFECTS][0]["原文"])
        lexicon = "".join(row["原文"] for row in result[LEXICON])
        for term in ("水彩晕染", "一拍二", "柔光漫射"):
            self.assertIn(term, lexicon)

    def test_secondary_column_and_noncombat_techniques(self):
        result = lookup(["手工撕裂毛边", "光束作画", "棱镜色散", "呼气白雾"])
        effects = "".join(row["原文"] for row in result[EFFECTS])
        lexicon = "".join(row["原文"] for row in result[LEXICON])
        self.assertIn("纸片叠置投影", effects)
        self.assertIn("虹彩光谱折边", effects)
        self.assertIn("光粒逆向收拢", lexicon)
        self.assertIn("白色雾气随风消散", lexicon)

    def test_literal_only_no_headers_commentary_films_or_characters(self):
        terms = ["不存在的检索词", ".*", "中文专业术语", "英文检索词", "画面举例",
                 "验证状态", "待实测", "普罗米亚", "威权居合刀客", "歌剧舞台水术师", "权杖轻顿"]
        self.assertEqual(lookup(terms), {EFFECTS: [], LEXICON: []})

    def test_english_variants_keep_source_spelling(self):
        for variants in (("“SQUASH–AND–STRETCH.”", "Squash & Stretch", "squash and stretch"),
                         ("WHIP  PAN!", "whip-pan", "Whip Pan"),
                         ("FOLLOW THROUGH", "Follow‑Through", "follow-through")):
            expected = lookup([variants[-1]])
            self.assertTrue(expected[LEXICON])
            for query in variants:
                self.assertEqual(lookup([query]), expected)
        literal = lookup(["whip pan"], literal=True)
        self.assertNotEqual(literal, lookup(["whip pan"]))

    def test_invalid_terms(self):
        for terms in ("烟", [None], [" "], ["烟", ""]):
            with self.assertRaises(ValueError):
                lookup(terms)


if __name__ == "__main__":
    unittest.main()
