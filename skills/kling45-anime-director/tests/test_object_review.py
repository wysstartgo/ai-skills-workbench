"""Exercise independent evidence and mutations of the local worked example."""
import copy
import json
from pathlib import Path
import re
import tempfile
import unittest

from test_shot_trace import ROOT, check


EXAMPLE = (ROOT / "evals/object-example.md").read_text(encoding="utf-8")
BODY = re.search(r"`{3}text\n(.*?)\n`{3}", EXAMPLE, re.S)[1]
PLAN = json.loads(re.search(r"`{3}json\n(.*?)\n`{3}", EXAMPLE, re.S)[1])
INTRO = re.search(r"挥出披风才露出.+", BODY)[0]
FLAGS = ("--combat", "--directed", "--first-frame")


class ObjectReview(unittest.TestCase):
    def probe(self, body=BODY, plan=PLAN, expect=None, mode="timed", flags=FLAGS):
        with tempfile.TemporaryDirectory() as tmp:
            if plan is not None:
                path = Path(tmp) / "objects.json"
                data = plan if isinstance(plan, str) else json.dumps(plan, ensure_ascii=False)
                path.write_text(data, encoding="utf-8")
                flags = (*flags, "--object-review", str(path))
            proc = check(body, mode, *flags, duration=3)
        self.assertEqual(proc.returncode, int(expect is not None), proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        if expect:
            self.assertIn(expect, " ".join(result["errors"]), result)
        return result

    def test_example_checks_four_objects_without_adding_a_column(self):
        result = self.probe()
        self.assertFalse(result["warnings"])
        self.assertEqual(len(re.findall(r"(?m)^【", BODY)), 9)
        report = result["stats"]["object_review"]
        self.assertTrue(report["requires_manual_review"])
        self.assertEqual(len(report["shots"][0]["objects"]), 4)
        self.assertEqual(report["new_objects"], ["钩刀"])

    def test_no_drawing_credit_transfer_in_old_drafts(self):
        body = BODY.replace("守桥人后脚蹬阶", "炮口开火，强大的炮火迎面而来。守桥人后脚蹬阶")
        out = self.probe(body, None)
        self.assertTrue(out["stats"]["combat_review"]["units"][0]["drawing_hint"])
        self.assertIn("武器「炮口开火」", str(out["warnings"]))
        self.assertIn("特效「炮火迎面而来」", str(out["warnings"]))
        self.assertEqual(out["stats"]["object_review"]["inventory"], "未提供")
        for end in ("火焰很强，发梢扬起", "雨珠跟着这笔斜线起火", "赤色余焰仍贴着发梢向后冲"):
            self.assertIn("特效", str(self.probe(BODY.replace("到末钉缩成白点", end), None)["warnings"]))

    def test_names_only_flagged_separately(self):
        body = BODY.replace(INTRO, "只召唤一次，白鸦、红狐、岩蟹一起作战。")
        warnings = self.probe(body, None)["warnings"]
        for name in ["白鸦", "红狐", "岩蟹"]:
            self.assertIn("召唤物「" + name + "」", str(warnings))

    def test_deleting_one_chain_leaves_others_intact(self):
        for key, parts in PLAN["分镜"]["0-3s"].items():
            with self.subTest(key=key):
                body = BODY.replace(parts[-1], "一声巨响")
                out = self.probe(body, expect=key)
                self.assertEqual(len(out["errors"]), 1)

    def test_same_window_second_actor_and_effect_are_required(self):
        plan = copy.deepcopy(PLAN)
        plan["首帧"].append("哨兵")
        body = BODY.replace("刀背弹起", "哨兵左脚蹬地，扭身避开，右手撑墙。刀背弹起")
        self.probe(body, plan, "漏查首帧对象「哨兵」")
        plan["分镜"]["0-3s"]["角色/哨兵"] = ["哨兵左脚蹬地", "扭身避开", "右手撑墙"]
        self.probe(body, plan)
        del plan["分镜"]["0-3s"]["特效/电弧"]
        self.probe(body, plan, "特效「电弧」没有独立引文")

    def test_action_cannot_borrow_a_substring_from_body_or_another_effect(self):
        plan = copy.deepcopy(PLAN)
        plan["分镜"]["0-3s"]["特效/火舌"] = ["贴刃的橙红火舌", "逐颗跳过", "缩成白点"]
        self.probe(plan=plan, expect="重复借用")
        plan["分镜"]["0-3s"]["特效/火舌"] = ["贴刃的橙红火舌", "沿裂缝分成两叉", "冲到断口"]
        self.probe(plan=plan, expect="未依次找到")
        plan["分镜"]["0-3s"]["特效/火舌"] = ["守桥人后脚蹬阶", "冲到断口", "沿裂缝分成两叉"]
        self.probe(plan=plan, expect="首条引文未指向本对象")

    def test_shared_contact_keeps_both_approaches_and_reactions_independent(self):
        body = "甲蹬地，乙转肩，两掌相抵，甲后滑，乙屈肘。全程无声。"
        row = {"角色/甲": ["甲蹬地", "两掌相抵", "甲后滑"],
               "角色/乙": ["乙转肩", "两掌相抵", "乙屈肘"]}
        plan = {"首帧": [], "新登场": {}, "分镜": {"#1": row}}
        opts = dict(mode="free", flags=("--combat", "--input-mode", "text"))
        self.probe(body, plan, "重复借用", **opts)
        row["共用接点"] = {"两掌相抵": ["角色/甲", "角色/乙"]}
        report = self.probe(body, plan, **opts)["stats"]["object_review"]
        self.assertEqual(report["shots"][0]["objects"], ["角色/甲", "角色/乙"])
        for index, quote in ((0, "甲蹬地，乙转肩"), (2, "甲后滑"), (2, "后滑，乙屈肘")):
            bad = copy.deepcopy(plan)
            bad["分镜"]["#1"]["角色/乙"][index] = quote
            self.probe(body, bad, "重复借用", **opts)
        self.probe(body.replace("两掌相抵", "两掌相抵，两掌相抵"), plan, "共用接点", **opts)
        for malformed in (None, {}, {"两掌相抵": ["角色/甲", "角色/甲"]},
                          {"两掌相抵": ["角色/乙", "角色/丙"]}, {"乙屈肘": ["角色/甲", "角色/乙"]}):
            row["共用接点"] = malformed
            self.probe(body, plan, "共用接点", **opts)

    def test_multiple_effects_cannot_become_one_chain(self):
        plan = copy.deepcopy(PLAN)
        shots = plan["分镜"]["0-3s"]
        del shots["特效/电弧"]
        shots["特效/火舌"] = ["贴刃的橙红火舌", "冲到断口", "钩尖拉出锯齿状的蓝白电弧"]
        self.probe(plan=plan, expect="特效「电弧」没有独立引文")

    def test_helpful_failure_for_all_five_traits_before_first_use(self):
        for key, phrase in PLAN["新登场"]["钩刀"].items():
            if key != "类别":
                with self.subTest(key=key):
                    self.probe(BODY.replace(phrase, ""), expect=key)
        self.probe(BODY.replace(INTRO, "").replace("刀背弹起", "刀背弹起。" + INTRO), expect="首次显形前")
        self.probe(BODY.replace(INTRO, "").replace("二维手绘", INTRO + "二维手绘"), expect="首次显形前")
        self.probe(BODY.replace("长及前臂", "\n长及前臂"))

    def test_different_categories_and_borrowing_from_a_sibling(self):
        plan = copy.deepcopy(PLAN)
        setup = [INTRO]
        extra = []
        for i, (name, kind) in enumerate(zip(("白鸦", "纸鳐", "青蛇", "桥卫", "铃铛"),
                                             ("召唤物", "召唤物", "召唤物", "敌人", "特殊道具"))):
            scale = f"宽{i+1}掌"
            setup.append(f"{name}呈菱形，{scale}，墨青，油纸，右端缺一角。")
            plan["新登场"][name] = dict(类别=kind, 轮廓="呈菱形", 比例=scale, 色彩="墨青",
                                         材质="油纸", 辨识特征="右端缺一角")
            pose = name + "悬在半空"
            extra.append(pose)
            plan["分镜"]["0-3s"]["定姿/" + kind + "/" + name] = [pose]
        body = BODY.replace(INTRO, "".join(setup)).replace("到末钉缩成白点", "到末钉缩成白点。" + "，".join(extra))
        self.probe(body, plan)
        plan["新登场"]["纸鳐"]["比例"] = "宽3掌"
        result = self.probe(body, plan, "纸鳐」首次显形前缺少独立的比例")
        self.assertEqual(len(result["errors"]), 1)

    def test_frame_exemption_and_stationary_bypass(self):
        plan = copy.deepcopy(PLAN)
        plan["新登场"].clear()
        self.probe(plan=plan, expect="未核对首帧")
        plan["首帧"].append("钩刀")
        self.probe(BODY.replace(INTRO, ""), plan)
        self.probe(BODY.replace("承接首帧。", ""), plan, "不能以首帧豁免", flags=("--combat", "--input-mode", "text"))
        plan["分镜"]["0-3s"]["定姿/敌人/铁鹰"] = ["铁鹰扑向"]
        result = self.probe(BODY.replace("刀背弹起", "铁鹰扑向桥下，刀背弹起"), plan, "未核对首帧")
        self.assertIn("主动出击", str(result["errors"]))

    def test_inventory_cannot_hide_a_weapon_by_deleting_both_entries(self):
        plan = copy.deepcopy(PLAN)
        del plan["分镜"]["0-3s"]["武器/钩刀"]
        del plan["新登场"]["钩刀"]
        for weapon in ("钩刀", "战锤", "长枪", "匕首"):
            with self.subTest(weapon=weapon):
                body = BODY.replace("钩刀", weapon)
                self.probe(body, plan, f"未登记对象「{weapon}」")
                # Neither the introduction nor a check row needs to survive to find it.
                self.probe(body.replace(INTRO.replace("钩刀", weapon), ""), plan, f"未登记对象「{weapon}」")
                self.probe(body, None)

    def test_foe_summon_and_prop_can_be_independently_missing(self):
        for phrase, term in (("黑骑士从门后冲出", "黑骑士"), ("她召唤出一只纸鹤", "纸鹤"),
                             ("罗盘悬在头顶", "罗盘"), ("他取出一枚令牌", "令牌")):
            with self.subTest(phrase=phrase):
                body = BODY.replace("到末钉缩成白点", "到末钉缩成白点。\n" + phrase)
                self.probe(body, PLAN, f"未登记对象「{term}」")
        body = BODY.replace(INTRO, INTRO + "\n敌人名为霜魁，灰鳞。").replace("刀背弹起", "霜魁冲出桥洞。刀背弹起")
        self.probe(body, PLAN, "未登记对象「霜魁」")

    def test_negation_and_similes_are_not_introductions(self):
        for phrase in ("她没有拔出长剑", "不召唤出纸鹤", "战锤不入画", "雨丝如一柄长枪刺出",
                       "浪头掠过像巨炮开火", "她召唤出一阵风", "握紧匕首般的冰片"):
            with self.subTest(phrase=phrase):
                self.probe(BODY.replace("刀背弹起", phrase + "。刀背弹起"))

    def test_compounds_and_aliases_resolve_to_their_own_occurrence(self):
        plan = copy.deepcopy(PLAN)
        entry = plan["新登场"].pop("钩刀")
        entry["简称"] = "弯刀"
        plan["新登场"]["乌金钩刀"] = entry
        row = plan["分镜"]["0-3s"]
        chain = row.pop("武器/钩刀")
        row["武器/乌金钩刀"] = chain
        for shot_name in ("乌金钩刀", "弯刀"):
            chain[0] = shot_name + "随腕翻出披风"
            self.probe(BODY.replace("露出钩刀", "露出乌金钩刀").replace("钩刀随", shot_name + "随"), plan)
        plan = copy.deepcopy(PLAN)
        plan["首帧"].append("长枪手")
        plan["分镜"]["0-3s"]["角色/长枪手"] = ["长枪手抵墙", "肩胛前送", "左肘后挫"]
        body = BODY.replace("刀背弹起", "长枪手抵墙，肩胛前送，左肘后挫。刀背弹起")
        self.probe(body, plan)
        self.probe(body.replace("肩胛前送", "拔出长枪，肩胛前送"), plan, "未登记对象「长枪」")

    def test_semantic_trait_swaps_and_novel_wording(self):
        for x, y in (("比例", "材质"), ("色彩", "比例"), ("轮廓", "辨识特征")):
            with self.subTest(first=x, second=y):
                plan = copy.deepcopy(PLAN)
                spec = plan["新登场"]["钩刀"]
                spec[x], spec[y] = spec[y], spec[x]
                result = self.probe(plan=plan, expect=f"更像{y}")
                self.assertIn(f"更像{x}", str(result["errors"]))
        plan = copy.deepcopy(PLAN)
        spec = plan["新登场"]["钩刀"]
        body = BODY.replace(spec["比例"], "横跨整扇桥门").replace(spec["材质"], "月壤烧结的霜釉")
        spec.update(比例="横跨整扇桥门", 材质="月壤烧结的霜釉")
        self.assertTrue(self.probe(body, plan)["stats"]["object_review"]["requires_manual_review"])

    def test_same_clock_two_shots_cannot_lend_evidence(self):
        plan = copy.deepcopy(PLAN)
        one = plan["分镜"]["0-3s"]
        two = {"起句": "钩尖拉出", "特效/电弧": one.pop("特效/电弧")}
        plan["分镜"]["0-3s"] = [one, two]
        self.assertEqual(len(self.probe(plan=plan)["stats"]["object_review"]["shots"]), 2)
        one["特效/火舌"][-1] = "缩成白点"
        self.probe(plan=plan, expect="第1镜 特效/火舌")
        two["起句"] = "并无此句"
        self.probe(plan=plan, expect="同窗换镜")

    def test_alias_and_explicit_freeze_then_missing_window(self):
        plan = copy.deepcopy(PLAN)
        plan["新登场"]["钩刀"]["简称"] = "刀钩"
        plan["分镜"]["0-2s"] = plan["分镜"].pop("0-3s")
        body = BODY.replace("00–03s", "00–02s").replace("【08｜声音设计】", "CUT 02｜02–03s\n刀钩停在半空。\n【08｜声音设计】")
        self.probe(body, plan, "2-3s 缺逐对象检查")
        plan["分镜"]["2-3s"] = {"定姿/武器/钩刀": ["刀钩停在半空"]}
        self.probe(body, plan)
        plan["分镜"]["2-3s"] = {"承接/武器/钩刀": ["刀钩停在半空", "刀背弹起"]}
        self.probe(body, plan, "本镜未依次找到")

    def test_non_combat_new_prop_and_no_borrowing_from_later_sentence(self):
        body = "铜铃扁圆，掌心大，青绿，磨砂铜，三瓣裂口。铜铃被风托起，撞上窗框，转了半圈。全程无声。"
        entry = dict(类别="特殊道具", 轮廓="扁圆", 比例="掌心大", 色彩="青绿", 材质="磨砂铜", 辨识特征="三瓣裂口")
        plan = {"首帧": [], "新登场": {"铜铃": entry},
                "分镜": {"#1": {"特殊道具/铜铃": ["铜铃被风托起", "撞上窗框", "转了半圈"]}}}
        flags = ("--input-mode", "text", "--scene-type", "drama")
        self.probe(body, plan, mode="free", flags=flags)
        for setup in ("", "【摄影与空间】\n固定近景。\n"):
            head = setup + "【剧情】\n00:00—00:03｜风来\n"
            self.probe(head + body, plan, mode="story", flags=flags)
            self.probe(head + "铜铃飞进来。" + body, plan, "首次显形前", "story", flags)
        self.probe("铜铃飞进来。" + body, plan, "首次显形前", "free", flags)
        self.assertNotIn("object_review", self.probe("树影移过桥面。全程无声。", None, mode="free", flags=flags)["stats"])

    def test_preposed_traits_in_documented_bell_and_neighbor_boundaries(self):
        guide = (ROOT / "references/object-review.md").read_text(encoding="utf-8")
        bell = re.search(r"(?m)^- (袖中藏着.*)$", guide)[1]
        plan = copy.deepcopy(PLAN)
        plan["新登场"]["铜铃"] = dict(类别="特殊道具", 轮廓="扁圆", 比例="掌心大", 色彩="暗绿",
                                  材质="锈斑", 辨识特征="铃唇裂成三瓣")
        plan["分镜"]["0-3s"]["定姿/特殊道具/铜铃"] = ["铜铃留在袖口"]
        body = BODY.replace(INTRO, INTRO.rstrip("。") + "，" + bell).replace(
            "右肘被顶回胸前", "右肘被顶回胸前，铜铃留在袖口")
        self.probe(body, plan)
        self.probe(body.replace("掌心大的", "").replace("长及前臂", "掌心大，长及前臂"),
                   plan, "铜铃」首次显形前缺少独立的比例")
        plan["新登场"]["钩刀"]["比例"] = "掌心大"
        self.probe(body, plan, "钩刀」首次显形前缺少独立的比例")

    def test_json_world_before_action_no_credit_from_camera(self):
        body = dict(meta={"input_mode": "first"}, characters={"守桥人": "承接首帧"}, world=INTRO,
                    shots=[dict(time="0-3s", camera="侧拍", action_chain=BODY.split("CUT 01｜00–03s")[1].split("【08｜")[0])],
                    audio="全程无声", constraints=["单幅"])
        opts = dict(mode="json", flags=("--combat", "--strict"))
        self.probe(json.dumps(body), **opts)
        body["shots"][0]["camera"] = INTRO
        body["world"] = "桥头"
        self.probe(json.dumps(body), expect="首次显形前", **opts)

    def test_bad_manifest_is_a_readable_error(self):
        for value in ("", None, False, [], {}):
            plan = copy.deepcopy(PLAN)
            plan["新登场"]["钩刀"]["材质"] = value
            self.probe(plan=plan, expect="材质")
        self.probe(plan='{"首帧":[],"首帧":[]}', expect="重复键")
        self.probe(plan={}, expect="顶层")
        self.probe(plan="bad", expect="无法读取")
