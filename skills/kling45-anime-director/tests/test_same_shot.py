"""Check literal sequences against action segments and validated shot boundaries."""
import copy
import json
import unittest

import test_first_draft
from test_object_review import BODY, PLAN

BRIEF = {"同镜": {"刀尖急停": ["内钩", ["咬进", "卡住"], "刃口停两帧"],
                "火舌转向": ["火舌", "冲到断口", "分成两叉"]}}
DRAMA = ("--scene-type", "drama", "--input-mode", "text")


class SameShot(unittest.TestCase):
    probe = test_first_draft.FirstDraft.probe

    def test_example_and_legacy(self):
        result = self.probe(BRIEF)
        self.assertFalse(result["warnings"])
        info = result["stats"]["brief_review"]
        self.assertTrue(info["requires_manual_review"])
        self.assertEqual(info["同镜"], {
            "刀尖急停": [{"镜次": "0-3s", "短语": ["内钩", "咬进", "刃口停两帧"]}],
            "火舌转向": [{"镜次": "0-3s", "短语": ["火舌", "冲到断口", "分成两叉"]}]})
        self.assertNotIn("同镜", self.probe({"先后": ["咬进", "分成两叉"]})["stats"]["brief_review"])

    def test_missing_reversed_negated_overlapping_or_outside_action(self):
        for substitute in ("", "不要刃口停两帧", "刃口停一帧"):
            body = BODY.replace("刃口停两帧", substitute).replace("无配乐", "刃口停两帧。无配乐")
            info = self.probe(BRIEF, body, expect="刀尖急停")["stats"]["brief_review"]
            self.assertTrue(info["同镜"]["火舌转向"])
        for words in (["内钩", "刃口停两帧", "咬进"], ["内钩咬进", "咬进锁舌"], ["贴身抢攻", "内钩"]):
            self.probe({"同镜": {"局部": words}}, expect="局部")

    def test_one_window_with_two_shots(self):
        plan = copy.deepcopy(PLAN)
        one = plan["分镜"]["0-3s"]
        two = {"起句": "贴刃的橙红", "特效/火舌": one.pop("特效/火舌"), "特效/电弧": one.pop("特效/电弧")}
        plan["分镜"]["0-3s"] = [one, two]
        info = self.probe(BRIEF, objects=plan)["stats"]["brief_review"]["同镜"]
        self.assertEqual(info["刀尖急停"][0]["镜次"], "0-3s 第1镜")
        self.assertEqual(info["火舌转向"][0]["镜次"], "0-3s 第2镜")
        words = ["刃口停两帧", "火舌"]
        self.probe({"先后": words, "同镜": {"越界": words}}, objects=plan, expect="越界")
        two["起句"] = "不存在"
        self.probe(BRIEF, objects=plan, expect="同窗换镜")
        self.probe(BRIEF, objects=None, expect="--object-review")

    def test_noncombat_scope_and_synonyms(self):
        brief = {"同镜": {"落笔": ["握紧", ["落笔", "写下"]]}}
        body = "她握紧手中的笔，轻轻写下一个字。全程无声。"
        info = self.probe(brief, body, None, "free", DRAMA)["stats"]["brief_review"]
        self.assertIn("动作段", info["同镜范围"])
        self.assertEqual(info["同镜"]["落笔"], [{"镜次": "#1", "短语": ["握紧", "写下"]}])
        self.probe(brief, body.replace("轻轻", "\n\n轻轻"), None, "free", DRAMA, "落笔")
        timed = "【全局画风】水粉。\n【角色】她。\n【时间码分镜】\n0-1s｜她握紧笔。\n1-3s｜写下一个字。\n【原生声效】全程无声。\n【画面约束】单幅。"
        self.probe(brief, timed, None, "timed", (*DRAMA, "--legacy-layout"), "落笔")

    def test_json_text_leaves_only(self):
        doc = dict(meta={}, world="花园", characters={}, constraints=[], audio="听到风声。全程无声。",
                   shots=[dict(time="0-1s", camera="推近", action_chain={"出场": ["起身", "关窗"]}),
                          dict(time="1-3s", camera="侧拍", action_chain="转身")])
        args = (json.dumps(doc), None, "json", DRAMA)
        self.probe({"同镜": {"动作": ["起身", "关窗"]}}, *args)
        for words in (["出场", "起身"], ["推近", "关窗"], ["起身", "风声"], ["关窗", "转身"]):
            self.probe({"同镜": {"越界": words}}, *args, expect="越界")

    def test_bad_specifications(self):
        for value in (None, [], {}, {" ": ["甲", "乙"]}, {"甲": "乙丙"}, {"甲": ["乙"]},
                      {"甲": ["乙", []]}, {"甲": ["乙", ["丙", " "]]}, {"甲": [False, "乙"]},
                      {"甲": ["乙", "乙"]}, {"甲": [["乙", "丙"], ["丁", "乙"]]}):
            with self.subTest(value=value):
                self.probe({"同镜": value}, expect="--brief")
        self.probe('{"同镜":{"甲":["乙","丙"],"甲":["丁","戊"]}}', expect="重复键")
