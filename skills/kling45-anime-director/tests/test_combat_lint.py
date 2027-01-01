"""Exercise the real CLI's default gate with and without recognizable mistakes."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from test_shot_trace import CHECK, ROOT

DOC = (ROOT / "evals/combat-lint.md").read_text(encoding="utf-8")
BODY, BRIEF, OBJECTS, MOVES, TAKES = re.findall(r"`{3}(?:json|text)\n(.*?)\n`{3}", DOC, re.S)
L, R = "角色/闯桥人", "角色/守桥人"
BASE = ["--mode", "timed", "--duration", "6", "--directed", "--combat",
        "--input-mode", "text"]
FIGHT = "闯桥人蹬墙，屈膝躲开，空手抵住砖面。守桥人扫空，顺势转肩，前脚堵住门缝。全程无声。"
HANDS = {
    "首帧": [], "新登场": {},
    "分镜": {"#1": {L: ["闯桥人蹬墙", "屈膝躲开", "空手抵住砖面"],
                     R: ["守桥人扫空", "顺势转肩", "前脚堵住门缝"]}}
}
PLAIN = {"战法": {L: {"性格": "抢先", "身法": "蹬墙", "取舍": "屈膝躲开", "主技": []},
                R: {"性格": "稳守", "身法": "转肩", "取舍": "堵住门缝", "主技": []}},
         "交锋": {"空挥后堵门": ["屈膝躲开", "守桥人扫空", "堵住门缝"]}}


class CombatLint(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.brief, self.objects, self.takes = map(json.loads, (BRIEF, OBJECTS, TAKES))

    def put(self, name, data):
        path = self.folder / name
        path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def call(self, *opts, body=BODY, fail=None):
        proc = subprocess.run([sys.executable, "-I", "-B", CHECK, self.put("video.txt", body), *opts],
                              text=True, capture_output=True, cwd=self.folder)
        self.assertEqual(proc.returncode, int(bool(fail)), proc.stderr + proc.stdout[:1200])
        out = json.loads(proc.stdout)
        if fail:
            self.assertIn(fail, str(out["errors"]))
            self.assertFalse(out["lint"]["passed"])
        return out

    def sample(self, *, body=BODY, fail=None, study=True):
        opts = [*BASE, "--brief", self.put("brief.json", self.brief),
                "--object-review", self.put("objects.json", self.objects)]
        if study == "-":
            opts.extend(("--fx-study", "-", self.put("takes.json", self.takes)))
        elif study:
            hits = self.folder / "hits.json"
            if not hits.exists():
                subprocess.run([sys.executable, "-I", "-B", ROOT / "scripts/fx_study.py", "lookup",
                                self.put("moves.json", MOVES), "--out", hits],
                               cwd=self.folder, capture_output=True, check=True)
            opts.extend(("--fx-study", hits, self.put("takes.json", self.takes)))
        return self.call(*opts, body=body, fail=fail)

    def hands(self, brief=PLAIN, objects=HANDS, body=FIGHT, fail=None, first=False):
        return self.call("--mode", "bomb", "--duration", "3", "--combat",
                         "--brief", self.put("b", brief), "--object-review", self.put("o", objects),
                         *(["--first-frame"] if first else []), body=body, fail=fail)

    def test_text_review_needs_no_ledger_but_deep_review_requires_both(self):
        out = self.call(*BASE)
        self.assertEqual(out["lint"]["scope"], "combat-text")
        self.assertIn("未核对", out["lint"]["note"])
        self.assertIn("combat_review", out["stats"])
        self.assertNotIn("combat_lint", out["stats"])
        self.call(*BASE, "--deep-review", fail="--brief")
        self.call(*BASE, "--high-density", fail="--brief")
        self.call(*BASE, "--brief", self.put("brief.json", self.brief), fail="--object-review")
        self.call(*BASE, "--object-review", self.put("objects.json", self.objects), fail="--brief")
        self.call(*BASE, "--fx-study", "-", self.put("takes.json", self.takes), fail="--brief")
        explicit = self.call(*[arg for arg in BASE if arg != "--combat"], "--deep-review",
                             "--brief", self.put("brief.json", self.brief),
                             "--object-review", self.put("objects.json", self.objects))
        self.assertEqual(set(explicit["stats"]["combat_lint"]["逐招"]), {"撞浪", "引流"})
        self.call(*[item for item in BASE if item != "--combat"], fail="--combat")
        old = self.call(*BASE, "--preflight")
        self.assertEqual(old["lint"]["status"], "仅诊断")
        self.assertFalse(old["lint"]["passed"])
        self.brief = {"首拍": ["闯桥人"]}
        self.assertIn("交锋", str(self.sample(fail="战法", study=False)["errors"]))

    def test_shipped_fixture_checks_the_actual_actions_and_studies(self):
        self.objects["分镜"] = dict(reversed(self.objects["分镜"].items()))
        out = self.sample()
        self.assertTrue(out["lint"]["passed"], out["warnings"])
        self.assertEqual(out["lint"]["body_sha256"], hashlib.sha256(BODY.encode()).hexdigest())
        lint = out["stats"]["combat_lint"]
        self.assertEqual(lint["战法"][R]["取舍"], ["0-2s", "侧肩让开正面"])
        self.assertEqual(lint["交锋"]["来不及收势"][-1][0], "4-6s")
        self.assertEqual(set(lint["逐招"]), {"引流", "撞浪"})

    def test_actor_cannot_borrow_or_live_only_in_the_overview(self):
        self.brief["战法"][L]["身法"] = "以后脚为轴"
        self.sample(fail=L)
        self.brief["战法"][L]["身法"] = "撞开正面"
        self.sample(fail="撞开正面")
        del self.brief["战法"][L]
        self.sample(fail="漏查")

    def test_empty_personality_labels_or_checkmarks_are_not_actions(self):
        self.brief["战法"][R]["性格"] = ""
        self.sample(fail="缺性格")
        self.brief["战法"][R]["性格"] = "冷静"
        self.brief["战法"][R]["取舍"] = "冷静"
        self.sample(fail="具体可见")
        self.brief["战法"][R]["取舍"] = "后脚为轴"
        self.sample(fail="独立动作")

    def test_independent_effects_and_moves(self):
        r = self.brief["战法"][R]
        r["特效"]["特效/水线"][1] = "挤成厚楔"
        self.sample(fail="水线")
        del r["特效"]
        self.sample(fail="未对应")
        r["主技"] = []
        self.sample(fail="试写清单")

    def test_no_study_still_checks_ownership_and_action(self):
        lint = self.sample(study=False)["stats"]["combat_lint"]
        for name, owner in (("撞浪", L), ("引流", R)):
            self.assertEqual(lint["逐招"][name]["使用者"], owner)
            self.assertTrue(lint["能力设计"][name]["落点对应"])
            self.assertFalse("入选" in lint["逐招"][name])
        self.assertFalse((self.folder / "hits.json").exists())
        spec = self.brief["能力设计"]["引流"]
        spec["运动方式"] = "这句不在动作区"
        self.sample(study=False, fail="运动方式")
        spec.pop("运动方式")
        self.assertTrue(self.sample(study=False)["ok"])
        spec.pop("作用机制")
        self.sample(study=False, fail="作用机制")

    def test_shared_material_is_not_an_ownership_anchor(self):
        # Both characters touch the same water. Swapping their moves still fails.
        self.brief["战法"][R]["主技"], self.brief["战法"][L]["主技"] = ["撞浪"], ["引流"]
        self.brief["能力设计"]["撞浪"]["能力来源"] = "水线"
        self.brief["能力设计"]["引流"]["生成位置"] = "浪头"
        errors = self.sample(study=False, fail="没有对应本人的动作")["errors"]
        for move in ("撞浪", "引流"):
            self.assertTrue(any(move in error and "没有对应本人的动作" in error for error in errors))

    def test_optional_studies_still_bind_text_and_owner(self):
        self.assertTrue(self.sample(study="-")["ok"])
        self.assertFalse((self.folder / "hits.json").exists())
        self.brief["战法"][R]["主技"], self.brief["战法"][L]["主技"] = ["撞浪"], ["引流"]
        self.sample(fail="落点没有")
        self.sample(study="-", fail="落点没有")
        self.sample(study=False, fail="没有对应本人的动作")
        self.brief = json.loads(BRIEF)
        self.takes["引流"]["入选"] = "甲"
        self.sample(fail="缺失或倒序")
        self.sample(study="-", fail="缺失或倒序")

    def test_changed_action_same_ending_rejected_even_with_updated_objects(self):
        self.objects["分镜"]["0-2s"][R][1] = "被浪撞开"
        self.sample(body=BODY.replace("侧肩让开正面", "被浪撞开"), fail="侧肩让开正面")

    def test_order_negation_and_first_action(self):
        self.brief["交锋"]["来不及收势"].reverse()
        self.sample(fail="来不及收势")
        self.brief = json.loads(BRIEF)
        self.objects["分镜"]["0-2s"][L][-1] = "闯桥人没有双掌扑空，肩头还在往前赶"
        del self.brief["同镜"]  # isolate the cross-shot check
        self.sample(body=BODY.replace("双掌扑空", "没有双掌扑空"), fail="主动让路")
        self.objects = json.loads(OBJECTS)
        self.sample(body=BODY.replace("CUT 01｜00–02s\n", "CUT 01｜00–02s\n弩箭先射出，"), fail="首拍")
        self.assertTrue(self.sample(body=BODY.replace("CUT 01｜00–02s\n", "CUT 01｜00–02s\n浪头翻起，同时"))["ok"])

    def test_melee_and_drama_without_forced_effects(self):
        self.assertTrue(self.hands()["ok"])
        out = self.call("--mode", "bomb", "--scene-type", "drama", body="她抬眼，手还在搓袖角。全程无声。")
        self.assertFalse(out["lint"]["combat"])
        self.assertNotIn("combat_lint", out["stats"])

    def test_colored_clones_trigger_review_not_an_esthetic_verdict(self):
        text = "闯桥人沉肩，右脚抢位，红袖后摆。守桥人沉肩，右脚抢位，蓝袖后摆。全程无声。"
        obj = {"首帧": [], "新登场": {}, "分镜": {"#1": {
            L: ["闯桥人沉肩", "右脚抢位", "红袖后摆"], R: ["守桥人沉肩", "右脚抢位", "蓝袖后摆"]}}}
        b = {"战法": {k: {"性格": "同门", "身法": "沉肩", "取舍": "右脚抢位", "主技": []}
                    for k in (L, R)}, "交锋": {"同招": ["红袖后摆", "蓝袖后摆"]}}
        out = self.hands(b, obj, text)
        self.assertIn("去名去色", str(out["warnings"]))
        self.assertFalse(out["lint"]["passed"])

    def test_json_cannot_borrow_camera_text(self):
        doc = {"meta": {}, "characters": [L, R], "world": "门前", "shots": [
            {"time": "0-3s", "action_chain": FIGHT, "camera": "高机位"}], "audio": "全程无声", "constraints": []}
        self.brief = dict(PLAIN, 交锋={"镜位借用": ["屈膝躲开", "高机位"]})
        self.call("--mode", "json", "--strict", "--duration", "3", "--combat",
                  "--brief", self.put("b", self.brief), "--object-review",
                  self.put("o", dict(HANDS, 分镜={"0-3s": HANDS["分镜"]["#1"]})), body=doc, fail="镜位借用")

    def test_damage_and_occlusion_are_review_cues(self):
        out = self.hands(body=FIGHT.replace("全程无声", "下一格白光遮住双肩。全程无声"))
        self.assertEqual(len(out["stats"]["combat_lint"]["回读"]), 2)

    def test_partial_overlaps_and_ungrounded_chains(self):
        r = self.brief["战法"][R]
        r.update(身法="侧肩让开", 取舍="让开正面")
        self.sample(fail="独立动作")
        self.brief = json.loads(BRIEF)
        self.brief["交锋"] = {"无关线索": ["前两张", "袖底那道天光"]}
        self.sample(fail="活动对象引文")

    def test_framing_clause_is_not_a_second_attack(self):
        self.assertTrue(self.sample(body=BODY.replace("CUT 01｜00–02s\n", "CUT 01｜00–02s\n侧面全景，")
                                    .replace("蹬石，沉肩", "蹬石，随后沉肩"))["ok"])
        args = [arg for arg in BASE if arg != "--combat"]
        self.call(*args, body=BODY.replace("贴身抢攻", "不做激烈战斗"))

    def test_offscreen_attacker_proxy_with_visible_defender(self):
        b = json.loads(json.dumps(PLAIN))
        b["战法"]["武器/机弩"] = {"性格": "机械直射", "身法": "弦弹直", "取舍": "锁住缺口", "主技": []}
        o = json.loads(json.dumps(HANDS))
        o["首帧"] = ["机弩"]
        o["分镜"]["#1"]["武器/机弩"] = ["机弩锁住缺口", "弦弹直", "弩身后挫"]
        self.hands(b, o, "承接首帧，机弩锁住缺口，弦弹直，弩身后挫。" + FIGHT, first=True)

    def test_ten_dimensions_per_move_keep_private_facts_outside_action(self):
        lint = self.sample()["stats"]["combat_lint"]["能力设计"]
        dims = {"能力来源", "发动条件", "生成位置", "运动方式", "攻击范围",
                "作用机制", "视觉形态", "环境影响", "使用代价", "克制关系"}
        self.assertEqual(set(lint), {"撞浪", "引流"})
        for name, owner in (("撞浪", L), ("引流", R)):
            row = lint[name]
            self.assertEqual(row["使用者"], owner)
            self.assertEqual(row["动作区"].keys() | row["仅设定"].keys(), dims)
            self.assertTrue(row["落点对应"])
        self.assertIn("克制关系", lint["引流"]["仅设定"])
        self.assertEqual(lint["引流"]["动作区"]["使用代价"]["镜次"], ["0-2s"])

    def test_ten_questions_not_ten_required_answers(self):
        spec = self.brief["能力设计"]["撞浪"]
        for name in list(spec):
            with self.subTest(dim=name):
                saved = spec.pop(name)
                if name == "作用机制":
                    self.sample(fail=name)
                else:
                    self.assertTrue(self.sample()["ok"])
                spec[name] = "无效原文"
                self.sample(fail=name)
                spec[name] = saved
        # A single grounded mechanism is sufficient without optional studies.
        for row in self.brief["能力设计"].values():
            mechanism = row["作用机制"]
            row.clear()
            row["作用机制"] = mechanism
        self.assertTrue(self.sample(study=False)["ok"])
        spec["未知字段"] = "文字"
        self.sample(study=False, fail="未知字段")

    def test_required_ability_names_and_no_extras(self):
        spec = self.brief.pop("能力设计")
        self.sample(fail="能力设计")
        self.brief["能力设计"] = dict(spec, 未采用的水锤=spec["撞浪"])
        self.sample(fail="未采用的水锤")
        self.brief["能力设计"] = {"撞浪": spec["撞浪"]}
        self.sample(fail="引流")

    def test_no_mechanism_only_in_overview_or_notes(self):
        spec = self.brief["能力设计"]["引流"]
        for bad in ("先让开路", {"设定": "把水流推到桥边"}, "引流", True, ["翻腕"]):
            with self.subTest(bad=bad):
                spec["作用机制"] = bad
                self.sample(fail="作用机制")

    def test_placeholder_and_cross_move_swaps(self):
        designs = self.brief["能力设计"]
        designs["撞浪"], designs["引流"] = designs["引流"], designs["撞浪"]
        self.sample(fail="入选落点")
        self.sample(study=False, fail="没有对应本人的动作")
        designs["撞浪"], designs["引流"] = designs["引流"], designs["撞浪"]
        for bad in ("", "通过", {"设定": "同上"}, {"设定": None}, {"设定": "   "}):
            designs["引流"]["使用代价"] = bad
            self.sample(fail="使用代价")
        designs["引流"]["使用代价"] = {"设定": "本场无额外消耗，按已定能力处理"}
        self.assertTrue(self.sample()["lint"]["passed"])

    def test_all_dimensions_cannot_be_a_single_repeated_tag(self):
        spec = self.brief["能力设计"]["撞浪"]
        spec.update(dict.fromkeys(spec, "挤成厚楔"))
        self.sample(fail="十项")

    def test_offscreen_outcome_requires_a_chain_from_the_move(self):
        # A defender leaves the frame. Only the injured party is visible later.
        self.objects["分镜"]["4-6s"].pop(R)
        self.brief["能力设计"]["引流"]["作用机制"] = "单膝触地"
        self.brief["交锋"]["来不及收势"][-1] = "肩膀震得一沉"
        body = BODY.replace("守桥人前脚踏回横缝，伸臂封路，衣袖晚一拍才落回腕边。", "")
        self.sample(body=body, fail="延迟结果")
        self.sample(study=False, body=body, fail="延迟结果")
        self.brief["交锋"]["来不及收势"][-1] = "闯桥人单膝触地"
        self.assertTrue(self.sample(body=body)["ok"])
        self.assertTrue(self.sample(study=False, body=body)["ok"])

    def test_orphan_design_and_no_magic_melee(self):
        b = dict(PLAIN, 能力设计=self.brief["能力设计"])
        self.hands(brief=b, fail="未在战法中登记")
        self.assertTrue(self.hands()["ok"])
