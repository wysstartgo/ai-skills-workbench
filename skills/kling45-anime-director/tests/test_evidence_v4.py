"""Actual CLI. Keep the intent independent of phrasing and the evidence honest."""
import copy
import unittest

import test_first_draft
import test_combat_lint as combat
import test_object_review as obj


class Evidence(unittest.TestCase):
    probe = test_first_draft.FirstDraft.probe
    drama = ("--scene-type", "drama", "--input-mode", "text")
    script = "小偷蹲在街口，右手食指挑起倒影，第一盏灯熄灭。无配乐。"
    brief = {"分工": {"角色/小偷": ["挑起", "勾起"]},
             "先后": [["勾起", "挑起"], "熄灭"],
             "同镜": {"离水": [["勾起", "挑起"], "熄灭"]}}
    objects = {"首帧": [], "新登场": {}, "分镜": {
        "#1": {"角色/小偷": ["小偷蹲在街口", "右手食指勾起"]}}}

    def test_brief_only_reports_unverified_roles_and_checks_order(self):
        result = self.probe(self.brief, self.script, None, "story", self.drama)
        checked = result["stats"]["brief_review"]
        self.assertEqual(checked["待复读分工"], self.brief["分工"])
        self.assertEqual(checked["分工"], {})
        self.assertIn("未验证对象分工", str(result["warnings"]))
        self.probe(self.brief, "第一盏灯熄灭，小偷挑起倒影。无配乐。",
                   None, "story", self.drama, "先后")

    def test_relink_only_named_actor_and_registered_unique_variants(self):
        result = self.probe(self.brief, self.script, self.objects, "story", self.drama)
        info = result["stats"]["brief_review"]
        self.assertEqual(info["分工"]["角色/小偷"], [["#1", "挑起"]])
        self.assertIn("右手食指挑起", str(result["warnings"]))
        for text in [self.script.replace("挑起", "钩起"),
                     self.script.replace("右手", "右手食指挑起一滴水，右手"),
                     self.script.replace("右手", "并未右手")]:
            self.probe(self.brief, text, self.objects, "story", self.drama, "更新引文")
        plan = copy.deepcopy(self.objects)
        plan["分镜"]["#1"]["角色/店主"] = ["店主伸手"]
        self.probe(self.brief, self.script.replace("右手", "店主伸手，右手"),
                   plan, "story", self.drama, "更新引文")

    def test_one_event_is_not_proof_of_one_shot(self):
        for edit in ("硬切到上方圆灯", "切到正面特写", "Cut to the lamp"):
            self.probe(self.brief, self.script.replace("第一盏", edit + "，第一盏"),
                       self.objects, "story", self.drama, "同镜")
        for edit in ("镜头不切换", "音轨硬切到雨声", "镜头切换焦点", "禁止切镜", "no hard cut"):
            self.probe(self.brief, self.script.replace("第一盏", edit + "，第一盏"),
                       self.objects, "story", self.drama)
        # A valid later co-occurrence should still count after an early edit.
        self.probe(self.brief, "挑起帘子。硬切。" + self.script, self.objects,
                   "story", self.drama)

    def combat_fixture(self):
        fixture = combat.CombatLint()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        return fixture

    def test_compact_actions_do_not_let_actors_exchange_evidence(self):
        fixture = self.combat_fixture()
        plan = copy.deepcopy(combat.HANDS)
        left = plan["分镜"]["#1"][combat.L]
        plan["分镜"]["#1"][combat.L] = ["，".join(left)]
        result = fixture.hands(objects=plan)
        self.assertEqual(result["errors"], [])
        self.assertIn(combat.L, result["stats"]["combat_lint"]["战法"])
        plan["分镜"]["#1"][combat.L] = ["闯桥人"]
        fixture.hands(objects=plan, fail="不能只列名称")
        plan["分镜"]["#1"][combat.L] = ["闯桥人蹬墙", "顺势转肩"]
        fixture.hands(objects=plan, fail="重复借用")

    def test_only_mechanism_required_but_the_caster_still_matters(self):
        fixture = self.combat_fixture()
        designs = fixture.brief["能力设计"]
        for name in designs:
            designs[name] = {"作用机制": designs[name]["作用机制"]}
        self.assertTrue(fixture.sample(study=False)["lint"]["passed"])
        designs["撞浪"], designs["引流"] = designs["引流"], designs["撞浪"]
        fixture.sample(study=False, fail="没有对应本人的动作")
        designs["撞浪"] = {"作用机制": "闯桥人"}
        fixture.sample(study=False, fail="代替动作")

    def test_embroidery_and_an_actual_bolt_in_the_same_shot(self):
        probe = obj.ObjectReview().probe
        for phrase in ("袖上绣着一道银色闪电", "衣袖上的闪电纹随布褶合起"):
            motif = obj.BODY.replace("刀背弹起", phrase + "。刀背弹起")
            result = probe(motif)
            self.assertNotIn("特效「闪电」", str(result["warnings"]))
            probe(motif.replace("刀背弹起", "闪电扑向台阶，刀背弹起"),
                  expect="特效「闪电」没有独立引文")
