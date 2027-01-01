"""Checks the audition helper's limited mechanical contract, not artistic taste."""
from pathlib import Path
import subprocess
import json
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/audition.py"
EXCERPTS = [
    "灯灭｜猫抬头｜墙上一点火",
    "弯腰｜门开了｜月光涌进",
    "伞翻起｜风击窗｜花碎了",
    "压低纸面｜鸟落下｜翅膀打开",
]


def invoke(*args, lines=(), expect=0):
    p = subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)],
                       input="\n".join(lines), text=True, capture_output=True)
    if p.returncode != expect:
        raise AssertionError((p.returncode, p.stderr))
    if expect == 0:
        return json.loads(p.stdout)


class Audition(unittest.TestCase):
    def test_prompts_reproducible_and_not_fixed(self):
        for kind in ("action", "drama", "visual"):
            a = invoke("draw", kind, "--seed", 123)
            self.assertEqual(a, invoke("draw", kind, "--seed", 123))
            self.assertEqual(len(set(a["directions"])), 3)
            self.assertNotEqual(a["directions"], invoke("draw", kind, "--seed", 874)["directions"])
            self.assertNotIn("selected", a)

    def test_order_preserves_works_and_pick(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "题 一.json"
            result = invoke("screen", "-", "--seed", 42, "--out", source, lines=EXCERPTS)
            self.assertEqual(result, json.loads(source.read_text(encoding="utf-8")))
            self.assertNotIn("selected", result)
            self.assertNotIn("score", result)
            self.assertNotEqual(list(result["takes"].values()), EXCERPTS)
            self.assertCountEqual(result["takes"].values(), EXCERPTS)
            for label, text in result["takes"].items():
                self.assertEqual(invoke("pick", source, label), {"selected":label,"treatment":text})
            invoke("screen", "--out", source, lines=EXCERPTS, expect=2)
            self.assertEqual(json.loads(source.read_text(encoding="utf-8")), result)

    def test_shared_ending_is_allowed_and_duplicates_are_not(self):
        first = EXCERPTS[:3]
        for bad in ("", "只有一格", "分开||结束", "灯灭｜猫抬头｜墙上一点火。"):
            invoke("screen", lines=first+[bad], expect=2)
        self.assertTrue(invoke("screen", lines=first+["灯灭|有人回头|月光涌进"])["checks"])

    def test_each_early_choice_reaches_both_outcomes(self):
        flags = ("draw", "visual", "--early", "风", "水", "--late", "影", "声", "--seed", 12)
        combinations = invoke(*flags)["pairs"]
        self.assertEqual(len(combinations), 4)
        self.assertEqual({(x["early"], x["late"]) for x in combinations},
                         {("风","影"), ("水","影"), ("风","声"), ("水","声")})
        self.assertEqual(combinations, invoke(*flags)["pairs"])
        invoke("draw", "drama", "--early", "甲", "乙", expect=2)
        invoke("draw", "action", "--early", "甲", "甲！", "--late", "门", "墙", expect=2)

    def test_two_excerpts_compete_and_writer_chooses(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "screen.json"
            pair = Path(tmp) / "duel.json"
            options = invoke("screen", "--out", src, "--seed", 30, lines=EXCERPTS)
            cuts = ["D｜灯亮，门缝透出一线光。","B｜远方响起铃声。"]
            view = invoke("duel", src, "--out", pair, lines=cuts)
            self.assertEqual(set(view["finalists"]), {"D","B"})
            self.assertNotIn("selected", view)
            result = invoke("pick", pair, "D")
            self.assertEqual(result["treatment"], options["takes"]["D"])
            self.assertEqual(result["finalists"]["D"], cuts[0].split("｜")[1])
            invoke("pick", pair, "A", expect=2)
            for bad in [cuts[:1], cuts + ["C｜落雨"], [cuts[0],cuts[0]], ["B|起", "C|起！"]]:
                invoke("duel", src, lines=bad, expect=2)

    def test_bad_pick_and_nonexistent_subject(self):
        invoke("draw", "unknown", expect=2)
        for doc in ("[]", "{", '{"takes":{"A":"a"}}'):
            invoke("pick", "-", "A", lines=[doc], expect=2)
