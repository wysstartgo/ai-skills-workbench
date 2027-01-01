"""CLI contracts and local review cues for directed timed drafts."""
import json
import re
import unittest

from test_shot_trace import check, GUIDE


ART = "- 一拍一，箭头位移骤增。"
SHOTS = """CUT 01｜00–01s\n松弦，12mm。
箭头放大，轮廓挤满画框。
CUT 02｜01–03s\n盾手挡住来箭。
撞击停两帧，刃口间距收紧，硬影压扁。"""
BODY = f"""【01｜全局画风锁定】
手绘战斗，硬影。
【02｜角色与素材锁定】
弓手与盾手。
【03｜场景与空间锁定】
承接首帧，弓手与盾手隔河相对。
【04｜色彩与光影设计】
蓝色逆光。
【05｜动作与战斗演出】
{ART}
【06｜特效美术设计】
首帧即战，松弦破盾，最后再度满弓。弓弦弹出白弧。
【07｜分镜时间轴】
{SHOTS}
【08｜声音设计】
无配乐，风声。
【09｜连续性与负面约束】
弓身无字。"""


class Direction(unittest.TestCase):
    def probe(self, body, *flags, fail=False):
        proc = check(body, "timed", "--directed", *flags, duration=3)
        self.assertEqual(proc.returncode, int(fail), proc.stderr + proc.stdout)
        return json.loads(proc.stdout)

    def test_nine_standalone_headers(self):
        for bad in ("", "【01｜全局画风锁定】手绘", "【01｜全局画风锁定】\n【01｜全局画风锁定】\n手绘",
                    "【01｜全局画风锁定】\n  ", "【01｜全局画风锁定】\n手绘\n【附记】\n一行"):
            with self.subTest(bad=bad):
                self.probe(BODY.replace("【01｜全局画风锁定】\n手绘战斗，硬影。", bad), fail=True)
        self.probe(BODY.replace("01｜全局画风锁定", "甲").replace("02｜角色与素材锁定", "01｜全局画风锁定")
                   .replace("甲", "02｜角色与素材锁定"), fail=True)
        self.probe(BODY.replace(SHOTS, "静止。\n" + SHOTS), fail=True)
        self.assertEqual(check("全程无声。", "bomb", "--directed").returncode, 2)

    def test_multiline_and_scoped_art(self):
        for rhythm in ("一拍一", "停两帧", "留2帧"):
            out = self.probe(BODY.replace("一拍一", rhythm), "--combat", "--trace", "箭头")
            self.assertEqual(out["stats"]["shot_trace"], {"箭头": ["0-1s"]})
            self.assertFalse(out["warnings"])
        for art in ("时间间距拉开。", "一拍一，时间间距变化。", "第一帧手绘。"):
            self.probe(BODY.replace(ART, art), "--combat", fail=True)
        self.probe(BODY.replace(ART, "眼神跟手。"), "--scene-type", "drama")

    def test_unrequested_frame_counts_are_review_notes(self):
        shots = ("CUT 01｜00–01s\n松弦，箭直取盾心。\n"
                 "CUT 02｜01–03s\n盾手迎上去，硬影沿盾边压扁，露出背后的小门。")
        text = BODY.replace(SHOTS, shots)
        draft = text.replace(ART, "箭来得急，盾手抢在门口截住。")
        out = self.probe(draft, "--combat")
        self.assertFalse(out["warnings"])
        self.assertEqual(out["stats"]["combat_review"]["timing_unmatched"],
                         ["05 用拍", "05 间距", "07 用拍", "07 间距"])
        for body, flags in ((text, ()), (draft, ("--high-density",)),
                            (draft.replace("手绘战斗", "画师阿宁，手绘战斗"), ("--artist", "阿宁"))):
            out = self.probe(body, "--combat", *flags)
            self.assertTrue(any("原画节奏" in w for w in out["warnings"]))
            self.assertTrue(any("间距变化" in w for w in out["warnings"]))

    def test_no_borrowing_from_other_windows_or_headers(self):
        for lens in ("超广角", "鱼眼", "12mm"):
            shots = f"CUT 01｜00–01s\n{lens}，蓝色硬影。\nCUT 02｜01–03s\n盾牌挤满画框。"
            warnings = self.probe(BODY.replace(SHOTS, shots), "--combat")["warnings"]
            self.assertTrue(any("0-1s" in w and lens in w and "透视" in w for w in warnings))
            self.assertTrue(any("0-1s" in w and "原画节奏" in w for w in warnings))
        repeated = "CUT 01｜00–01s\n举弓瞄准。\nCUT 02｜01–03s\n继续蓄势。"
        warnings = self.probe(BODY.replace(SHOTS, repeated), "--combat")["warnings"]
        self.assertTrue(any("接力" in w and "1-3s" in w for w in warnings))

    def test_story_cannot_launch_and_later_pose_is_not_input(self):
        lead = "CUT 01｜00–01s\n发梢飘起，目光转向远方。\nCUT 02｜01–03s\n再度满弓，松弦。"
        body = BODY.replace(SHOTS, lead)
        args = ("--combat", "--first-frame")
        self.assertIn("首帧即战", str(self.probe(body, *args)["warnings"]))
        self.probe(body.replace("承接首帧", "承接首帧满弓"), *args, fail=True)
        self.probe(body.replace("发梢飘起", "静候"), *args, fail=True)

    def test_visible_geometry_without_fighting(self):
        for flag in ("--combat", "--scene-type"):
            opts = (flag,) if flag == "--combat" else (flag, "drama")
            raw = BODY.replace(SHOTS, "CUT 01｜00–03s\n超广角，近大远小，张力十足。")
            self.assertIn("同窗透视", str(self.probe(raw, *opts)["warnings"]))
            solved = raw.replace("近大远小，张力十足", "两侧桥栏向外鼓成弧线，远灯只有一点")
            self.assertNotIn("同窗透视", str(self.probe(solved, *opts)["warnings"]))

    def test_local_frame_hold_vs_a_global_frame_rate(self):
        self.probe(BODY.replace(ART, "交点留三格，枪尖位移骤增。"), "--combat")
        for broad in ("逐帧手绘，步幅拉开。", "每秒24格，距离拉开。"):
            self.probe(BODY.replace(ART, broad), "--combat", fail=True)

    def test_shipped_directed_examples(self):
        pattern = r"`{3}text\n(.*?)\n`{3}"
        samples = re.findall(pattern, GUIDE.read_text(encoding="utf-8"), flags=re.S)
        axe = (GUIDE.parent / "combat-example.md").read_text(encoding="utf-8")
        axe_body = re.search(pattern, axe, flags=re.S)[1]
        for body, seconds, args in (
            (samples[0], 45, ["--combat", "--high-density", "--no-ending-standoff"]),
            (samples[2], 25, ["--scene-type", "drama"]),
            (axe_body, 11, ["--combat", "--high-density", "--artist", "金田伊功", "--artist", "磯光雄"]),
        ):
            with self.subTest(seconds=seconds):
                proc = check(body, "timed", "--first-frame", "--directed", *args, duration=seconds)
                self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
                self.assertEqual(json.loads(proc.stdout)["warnings"], [])

    def test_name_flags(self):
        flags = ("--avoid-name", "Aki", "--avoid-name", "乙")
        self.probe(BODY, *flags)
        self.probe(BODY.replace("硬影", "AKI 和乙"), *flags, fail=True)
        for options in (("--artist", "aki", *flags), ("--avoid-name", " ")):
            self.assertEqual(check(BODY, "timed", *options).returncode, 2)
        self.assertEqual(check("全程无声。乙。", "bomb", *flags).returncode, 1)
        escaped = json.dumps(dict(meta={}, world="河岸", characters=["乙"], audio="全程无声",
                                  constraints=[], shots=[dict(camera="远景", action_chain="松弦")]))
        self.assertEqual(check(escaped, "json", "--artist", "乙").returncode, 0)
        self.assertEqual(check(escaped, "json", *flags).returncode, 1)


if __name__ == "__main__":
    unittest.main()
