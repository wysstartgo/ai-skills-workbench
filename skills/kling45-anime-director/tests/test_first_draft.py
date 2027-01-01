"""CLI regression tests using a pre-writing brief separate from shot quotations."""

import copy
import json
import re
import tempfile
import unittest
from pathlib import Path

from test_shot_trace import ROOT, check
from test_object_review import BODY, PLAN, FLAGS


def documented_brief():
    text = (ROOT / "references/input-and-delivery.md").read_text(encoding="utf-8")
    section = text.split("### 起稿前保留依据", 1)[1]
    return json.loads(re.search(r"`{3}json\n(.*?)\n`{3}", section, re.S)[1])


BRIEF = documented_brief()


class FirstDraft(unittest.TestCase):
    def probe(self, brief=BRIEF, body=BODY, objects=PLAN, mode="timed", flags=FLAGS, expect=None):
        with tempfile.TemporaryDirectory() as folder:
            opts = list(flags)
            for name, data in [("brief", brief), ("object-review", objects)]:
                if data is None:
                    continue
                path = Path(folder) / (name + ".json")
                path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False),
                                encoding="utf-8")
                opts.extend(("--" + name, str(path)))
            proc = check(body, mode, *opts, duration=3)
        self.assertEqual(proc.returncode, int(expect is not None), proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        if expect:
            self.assertIn(expect, str(result["errors"]), result)
        return result

    def test_documentation_example_and_old_replay(self):
        good = self.probe()
        self.assertEqual(good["warnings"], [])
        info = good["stats"]["brief_review"]
        self.assertTrue(info["requires_manual_review"])
        self.assertEqual(info["首拍"], ["守桥人", "蹬阶"])
        self.assertEqual(info["建议空演"]["时段"], "0-3s")
        self.assertEqual(info["先后"], ["蹬阶", "咬进", "断成两截"])
        self.assertEqual(info["分工"]["武器/钩刀"], [["0-3s", "咬进"]])
        self.assertIn("未提供", self.probe(None)["stats"]["brief_review"]["note"])

    def test_named_in_research_but_omitted_from_draft_and_record(self):
        brief = copy.deepcopy(BRIEF)
        brief["分工"]["召唤物/青隼"] = ["推开", "啄开"]
        self.probe(brief, expect="召唤物/青隼")
        # Quoting a different actor or a global heading does not fulfil a member's job.
        self.probe({"分工": {"角色/守桥人": ["咬进", "断口露白"]}}, expect="角色/守桥人")
        self.probe({"分工": {"武器/钩刀": ["压腕"]}}, expect="武器/钩刀")

    def test_passive_or_absent_inventory_cannot_perform_a_required_action(self):
        plan = copy.deepcopy(PLAN)
        entry = plan["分镜"]["0-3s"]
        entry["定姿/武器/钩刀"] = [entry.pop("武器/钩刀")[0]]
        self.probe({"分工": {"武器/钩刀": "随腕"}}, objects=plan, expect="武器/钩刀")
        self.probe(objects=None, expect="--object-review")
        self.probe({"画风": ["冷灰"]}, objects=None, expect="--object-review")

    def test_precise_term_suffices_but_only_in_its_own_section(self):
        style = re.search(r"【01｜全局画风锁定】\n(.+)", BODY)[1]
        short = BODY.replace(style, "套色木刻。")
        brief = {"画风": [["套色木刻", "木版套色"]]}
        self.assertFalse(self.probe(brief, short)["warnings"])
        verbose = short.replace("套色木刻。", "所谓套色木刻，就是多次套印。")
        self.assertIn("术语解释", str(self.probe(brief, verbose)["warnings"]))
        misplaced = short.replace("套色木刻", "高级动画电影").replace("单幅", "套色木刻。单幅")
        self.probe(brief, misplaced, expect="画风")
        self.probe(brief, short.replace("套色木刻", "禁用套色木刻"), expect="画风")
        self.probe({"声音": ["右肘"]}, expect="声音")

    def test_specific_opener_cannot_be_delayed_by_another_attack(self):
        brief = {"首拍": ["守桥人", ["蹬地", "蹬阶"]]}
        self.probe(brief, BODY.replace("CUT 01｜00–03s\n", "CUT 01｜00–03s\n砰！"))
        for lead in ("红电急劈。", "她先挥拳，随后", "弩箭射出！", "先撞开门。"):
            self.probe(brief, BODY.replace("CUT 01｜00–03s\n", "CUT 01｜00–03s\n" + lead), expect="首拍")
        self.probe({"分工": {"角色/守桥人": ["守桥人"]}}, expect="名称本身")

    def test_missing_actor_cannot_mask_style_or_first_action_loss(self):
        plan = copy.deepcopy(PLAN)
        del plan["分镜"]["0-3s"]["武器/钩刀"]
        response = self.probe(body=BODY.replace("CUT 01｜00–03s\n", "CUT 01｜00–03s\n挥拳。").replace("粗黑", "精美"),
                              objects=plan, expect="漏查")
        self.assertIn("画风", str(response["errors"]))
        self.assertIn("首拍", str(response["errors"]))
        self.assertIn("未验证对象分工", str(response["errors"]))

    def test_reversing_payoff_and_setup_is_detected_even_in_one_shot(self):
        self.probe({"先后": ["断成两截", "蹬阶"]}, expect="先后")
        self.probe({"先后": ["咬进", "咬进"]}, expect="先后")
        self.probe({"先后": ["抢救", "蹬阶"]}, expect="先后")
        self.probe({"先后": [["断成两截", "蹬阶"], "咬进"]})

    def test_invalid_brief_is_not_a_clean_review(self):
        for brief in ([], {}, {"分工": []}, {"画风": "木刻"}, {"分工": {"刀": "抬起"}},
                      {"先后": ["挥剑"]}, {"声音": [[""]]}, {"画凤": ["水粉"]},
                      '{"画风":["水粉"],"画风":["靛蓝"]}', '{'):
            with self.subTest(brief=brief):
                self.probe(brief, expect="--brief")

    def test_drama_prose_json_and_timing_reminder(self):
        flags = ("--scene-type", "drama", "--input-mode", "text")
        self.probe({"画风": ["水粉"], "声音": ["全程无声"]},
                   "水粉。窗外的风吹起书页。全程无声。", None, "free", flags)
        payload = {"meta": {}, "world": {"style": "水粉"}, "characters": {},
                   "shots": [{"time": "0-1s", "camera": "推近", "action_chain": ["先张手，然后握紧，接着转身，最后松手。"]},
                             {"time": "1-3s", "camera": "锁定", "action_chain": "纸片落地。"}],
                   "audio": "全程无声", "constraints": []}
        args = (json.dumps(payload), None, "json", (*flags, "--strict"))
        result = self.probe({"画风": ["水粉"], "先后": ["松手", "落地"], "声音": ["全程无声"]}, *args)
        self.assertIn("短时间", str(result["warnings"]))
        self.probe({"先后": ["推近", "落地"]}, *args, expect="先后")
        self.probe({"画风": ["style"]}, *args, expect="画风")

    def test_primary_routes_link_to_local_guidance(self):
        main = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/first-draft.md", main)
        style = "用专业术语锁定画风"
        self.assertIn("anime-style-fusion-matrix.md#" + style, main)
        self.assertIn("## " + style, (ROOT / "references/anime-style-fusion-matrix.md").read_text(encoding="utf-8"))
        self.assertIn("--brief", main)
