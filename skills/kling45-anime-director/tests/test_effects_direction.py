"""Offline contracts for the shipped FX example. No aesthetic score or model claims."""
import json
from pathlib import Path
import re
import unittest

from test_shot_trace import check


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "references"
ARTICLE = (REFERENCE / "effects-example.md").read_text(encoding="utf-8")
PROMPT = re.search(r"\x60{3}text\n(.*?)\n\x60{3}", ARTICLE, re.S)[1]
ALT = re.search(r"(?m)^> CUT 10｜08\.75–09\.5s\n> (.+)$", ARTICLE)[1]
HEADERS = ["01｜全局画风锁定", "02｜角色与素材锁定", "03｜场景与空间锁定", "04｜色彩与光影设计",
           "05｜动作与战斗演出", "06｜特效美术设计", "07｜分镜时间轴", "08｜声音设计", "09｜连续性与负面约束"]


class EffectsDirection(unittest.TestCase):
    def probe(self, text, *flags):
        res = check(text, "timed", "--directed", "--combat", "--high-density",
                    "--input-mode", "text", *flags, duration=12)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        return json.loads(res.stdout)

    def test_new_module_reachable_and_links_local(self):
        module = REFERENCE / "2d-effects-direction.md"
        self.assertIn("references/" + module.name, (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn(module.name, (REFERENCE / "combat-animation.md").read_text(encoding="utf-8"))
        for source in [module, REFERENCE / "effects-example.md"]:
            for link in re.findall(r"\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
                target = (REFERENCE / link.split("#")[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), link)

    def test_internal_levels_stay_out_of_delivery(self):
        self.assertEqual(re.findall(r"(?m)^【(.+)】$", PROMPT), HEADERS)
        self.assertNotRegex(PROMPT, r"L[1-5]|--(?:mode|trace|body-at|curve-at)")
        result = self.probe(PROMPT)
        self.assertEqual(result["warnings"], [])
        self.assertEqual(result["stats"]["timecode_segments"], 12)
        self.assertNotIn("action_review", result["stats"])

    def test_effects_keep_body_projection_and_causal_trace(self):
        terms = ["扣住蓝钉", "套筒往回缩", "镜底一掌拍进石槽", "上沿从后倾",
                 "正中瞳孔", "铁爪松开"]
        flags = [part for word in terms for part in ("--trace-order", word)]
        result = self.probe(PROMPT, "--curve-at", "2", "--body-at", "2.8", *flags)
        review = result["stats"]["action_review"]
        self.assertTrue(review["requires_manual_review"])
        self.assertEqual(result["warnings"], [])
        self.assertEqual([x["status"] for x in review["trace_order"]], ["found"] * len(terms))
        self.assertEqual(review["curve"][0]["range"], "1.75-2.75s")
        self.assertEqual(review["body"][0]["range"], "2.75-3.75s")

    def test_alternate_is_a_one_window_replacement(self):
        text, count = re.subn(r"(?m)(?<=CUT 10｜08\.75–09\.5s\n).+$", ALT, PROMPT)
        self.assertEqual(count, 1)
        self.assertEqual(sum(a != b for a, b in zip(text.splitlines(), PROMPT.splitlines())), 1)
        self.assertNotIn("白刺", text)
        result = self.probe(text, "--trace-order", "竖在镜底", "--trace-order", "正中瞳孔",
                            "--trace-order", "瞳孔向里凹")
        self.assertFalse(result["warnings"])

    def test_lost_leverage_not_repaired_by_a_global_tag(self):
        text = PROMPT.replace("套筒往回缩", "套筒继续下压")
        text = text.replace("【05｜动作与战斗演出】", "【05｜动作与战斗演出】\n套筒往回缩。")
        query = self.probe(text, "--trace-order", "套筒往回缩", "--trace-order", "正中瞳孔")
        first, last = query["stats"]["action_review"]["trace_order"]
        self.assertEqual((first["status"], last["status"]), ("missing", "found"))
        self.assertTrue(query["warnings"])


if __name__ == "__main__":
    unittest.main()
