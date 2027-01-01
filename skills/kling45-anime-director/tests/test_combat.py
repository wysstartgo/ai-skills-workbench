"""Regression probes for visible cues and delivery contracts, not animation scores."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from test_shot_trace import ROOT, check


def draft(shots, setup="承接首帧，弓已拉满。"):
    return (setup + "\n【全局画风】二维手绘战斗，墨线与硬影。"
            "\n【角色与空间】弓手和守卫。\n【时间码分镜】\n" + shots +
            "\n【原生声效】全程无声。\n【画面约束】单幅。")


class Combat(unittest.TestCase):
    def probe(self, body, *args, mode="timed", seconds=6, fail=False):
        if mode == "timed" and "【时间码分镜】" in body:
            args = (*args, "--legacy-layout")
        proc = check(body, mode, *args, duration=seconds)
        self.assertEqual(proc.returncode, int(fail), proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def test_intro_cannot_hide_in_a_declaration(self):
        body = draft("0-1s｜白羽翻飞，发梢飘起，双眼亮起。\n1-6s｜松弦，守卫抬盾格挡。",
                     "承接首帧，满弓。开场立即松弦。")
        for flags in ((), ("--high-density",), ("--combat",)):
            out = self.probe(body, "--first-frame", *flags, fail=True)
            self.assertIn("首帧即战 0-1s", out["errors"][0])

    def test_wait_cannot_be_erased_by_next_shot(self):
        body = draft("0-3s｜静止三秒，目光转向对手，青色剪影。\n3-6s｜松弦同时巨爪格挡，青色碎片翻飞。")
        opts = ("--combat", "--input-mode", "first", "--high-density")
        self.probe(body, *opts, fail=True)
        out = self.probe(body, *opts, "--opening-hold")
        self.assertTrue(out["stats"]["combat_review"]["opening_exception"])

    def test_simultaneous_and_already_in_contact(self):
        for line in ("白羽翻飞的同时弓手松弦，贴镜穿过格挡的方盾。",
                     "剑脊卸开刀锋，刀背反压过来，护腕轮廓压扁。",
                     "不等待，弦一松，箭已撞在盾面，碎片反弹。"):
            self.probe(draft("0-6s｜" + line), "--combat", "--first-frame")

    def test_cross_window_wait_and_camera_motion(self):
        text = draft("0-1s｜松弦击中，蓝色碎片。\n1-3s｜蓄势。蓝色剪影。\n"
                     "3-5s｜继续蓄力，镜头逼近瞄准的剪影。\n5-6s｜再次松弦，巨爪格挡，青色碎片。")
        result = self.probe(text, "--combat", "--high-density")
        self.assertIn("1–5s 连续准备", str(result["warnings"]))
        updated = text.replace("继续蓄力", "巨爪趁机反击")
        self.assertNotIn("连续准备", str(self.probe(updated, "--high-density")["warnings"]))

    def test_heading_is_not_a_drawn_action(self):
        body = draft("0-6s｜双方轮番进攻。").replace("墨线", "米山舞式墨线")
        result = self.probe(body, "--combat", "--artist", "米山舞")
        review = result["stats"]["combat_review"]
        self.assertTrue(review["requires_manual_review"])
        self.assertIsNone(review["units"][0]["drawing_hint"])
        self.assertIn("局部", str(result["warnings"]))
        self.probe(body, "--artist", "吉成曜", fail=True)

    def test_connecting_action_needs_no_drawing_keyword(self):
        first = "沿墙抢攻，把对手逼到河边。"
        body = ("【剧情】\n00:00—00:03｜追击\n" + first +
                "\n00:03—00:06｜截断\n对手横刀格挡，刀刃反光中先映出断裂的桥索。全程无声。")
        out = check(body, "story", "--combat", "--input-mode", "text", duration=6, final=True)
        data = json.loads(out.stdout)
        self.assertTrue(data["lint"]["passed"], out.stdout)
        self.assertTrue(data["lint"]["requires_manual_review"])
        review = data["stats"]["combat_review"]
        self.assertEqual(review["drawing_unmatched"], ["#1"])
        self.assertIsNone(review["units"][0]["drawing_hint"])
        self.assertIsNotNone(review["units"][1]["drawing_hint"])

    def test_specific_treatment_still_needs_review(self):
        body = "【画风】\n画师阿宁。\n【剧情】\n沿墙抢攻，把对手逼到河边。\n\n刀刃反光中映出断裂的桥索。全程无声。"
        for text, flags in [(body, ["--artist", "阿宁"]), (body.replace("反光", "上"), [])]:
            out = check(text, "story", "--combat", *flags, duration=6, final=True)
            data = json.loads(out.stdout)
            self.assertFalse(data["lint"]["passed"])
            self.assertIn("局部", str(data["warnings"]))

    def test_pair_and_drama(self):
        text = draft("0-6s｜落叶飘起，静候，随后拔刀。落到尾帧。")
        self.probe(text, "--input-mode", "pair", "--combat", fail=True)
        result = self.probe(text, "--input-mode", "pair", "--scene-type", "drama")
        self.assertNotIn("combat_review", result["stats"])

    def test_explicit_silence_survives_and_still_conflicts_with_audio(self):
        prose = "全程完全无声。桥边的空椅。"
        self.assertFalse(self.probe(prose, "--scene-type", "drama", mode="free")["warnings"])
        self.probe(prose, mode="audio-driven", fail=True)

    def test_one_take_no_invented_clock(self):
        out = self.probe("一镜到底。左掌架开铁尺，黑色剪影挤满画框。全程无声。",
                         "--input-mode", "text", "--combat", "--high-density", mode="one-take")
        rows = out["stats"]["combat_review"]["units"]
        self.assertEqual(rows[0]["range"], "#1")
        self.assertNotIn("timecode_segments", out["stats"])

    def test_json_holes_and_compatibility(self):
        doc = dict(meta={}, world={"site": "码头"}, characters={}, audio="全程无声", constraints=[],
                   shots=[dict(time="0-6s", camera="全景", action_chain=["棍端架住一击，手臂轮廓挤扁。"])])
        dump = lambda x: json.dumps(x, ensure_ascii=False)
        self.probe(dump(doc), "--combat", "--strict", mode="json")
        for field in ["camera", "time", "action_chain"]:
            shot = doc["shots"][0].copy()
            del shot[field]
            old = dump(dict(doc, shots=[shot]))
            self.assertTrue(self.probe(old, mode="json")["warnings"])
            self.probe(old, "--strict", mode="json", fail=True)
        for value in [" ", True, [" "], {"x": False}]:
            self.probe(dump(dict(doc, world=value)), "--strict", mode="json", fail=True)
            bad = dict(doc["shots"][0], camera=value)
            self.probe(dump(dict(doc, shots=[bad])), "--strict", mode="json", fail=True)
        del doc["world"]
        self.probe(dump(doc), "--strict", mode="json", fail=True)

    def test_strict_pairing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "首图.txt"
            path.write_text("银灰短发，黑金太刀，手绘墨线，暖金逆光 --ar 16:9 --raw --v 9", encoding="utf-8")
            flags = ("--mj-prompt", str(path), "--mj-style", "custom", "--input-mode", "first")
            other = "从首帧起，红甲骑士抡锤。全程无声。"
            self.assertTrue(self.probe(other, *flags, mode="bomb")["warnings"])
            self.probe(other, *flags, "--strict", mode="bomb", fail=True)
            self.probe("承接首图，银灰短发，黑金太刀挥出。全程无声。", *flags, "--strict", mode="bomb")

    def test_new_example(self):
        example = (ROOT / "references/combat-example.md").read_text(encoding="utf-8")
        body = re.search(r"`{3}text\n(.*?)\n`{3}", example, re.S)[1]
        data = self.probe(body, "--combat", "--high-density", "--first-frame",
                          "--artist", "金田伊功", "--artist", "磯光雄", seconds=11)
        self.assertEqual(len(data["stats"]["combat_review"]["units"]), 8)


if __name__ == "__main__":
    unittest.main()
