"""A writing format and the scene's technical promises are independent."""
import json
import unittest

from test_combat_lint import BODY
from test_direction import BODY as ARC, SHOTS
from test_shot_trace import check


class ReviewModes(unittest.TestCase):
    def gate(self, text, *args, mode="story", duration=6, error=None):
        proc = check(text, mode, *args, duration=duration, final=True)
        self.assertEqual(proc.returncode, 1 if error else 0, proc.stderr + proc.stdout[:650])
        out = json.loads(proc.stdout)
        if error:
            self.assertIn(error, str(out["errors"]))
        return out

    def test_background_is_not_the_performer(self):
        keyword = "闯桥人后脚蹬石"
        def test_lead(lead, *opts, **kw):
            return self.gate(BODY.replace(keyword, lead + keyword),
                             "--combat", "--input-mode", "text", *opts, mode="timed", **kw)
        result = test_lead("背后的石栏静止不动，")
        self.assertFalse(any("首帧即战" in w for w in result["warnings"]))
        test_lead("背后的石栏静止不动，闯桥人静止两秒，", error="首帧即战")
        test_lead("闯桥人静止两秒，", "--opening-hold")

    def test_temporary_medium_shift_is_not_a_global_direction(self):
        local = "刻版动画。雷鸣时整幅改为3D写实渲染，只一瞬，墨线再次合拢。无配乐。"
        self.assertIn("混合媒介", str(self.gate(local)["warnings"]))
        self.gate("全片采用3D写实材质。无配乐。", error="范围冲突")
        self.assertFalse(self.gate("全片禁用3D写实材质。无配乐。")["warnings"])

    def test_duration_words_and_inputs(self):
        for lead in ("从首帧到末帧始终保持石栏在后景。", "从首帧一直到最后一帧不露天花板。"):
            self.gate(lead + "全程无声。", "--input-mode", "text")
        for lead in ("从提供的首帧到末帧。", "从首帧到末帧，沿用上传的参考图。"):
            self.gate(lead + "全程无声。", "--input-mode", "text", error="外部图片")

    def test_no_music_means_no_music(self):
        for phrase in ("全片不设配乐。", "不添加任何背景音乐。", "不安排 BGM。"):
            out = self.gate(phrase + "钟鸣后他抬眼。", "--sound-driven")
            self.assertFalse(out["warnings"])
            self.gate(phrase + "随后配乐响起。", "--sound-driven", error="BGM")

    def test_sound_and_continuity_apply_across_modes(self):
        for mode in ("story", "bomb", "causal", "audio-driven", "one-take"):
            with self.subTest(mode=mode):
                text = "一镜到底。雨声硬切至虫鸣，眼睛睁开。镜头贴地向前推。全片不设配乐。"
                opts = ("--sound-driven", "--continuous")
                out = self.gate(text, *opts, mode=mode)
                self.assertTrue(out["stats"]["composition"]["continuous"])
                self.assertTrue(out["stats"]["composition"]["sound_driven"])
                self.gate(text, *opts, "--locked-frame", mode=mode, error="锁定构图")
                self.gate(text + "画面切回全景。", *opts, mode=mode, error="切镜")
                self.gate("一镜到底。全程无声。", *opts, mode=mode, error="声音驱动")

    def test_negative_silence_is_not_a_silent_track(self):
        out = self.gate("不采用全片无声，钟声响起时他回头。无配乐。", "--sound-driven")
        self.assertFalse(out["warnings"])
        self.gate("拒绝全片无声，随后改成全程静默。", "--sound-driven", error="声音驱动")

    def test_events_can_change_without_a_cut(self):
        script = """【声音与运动】
不设配乐。相机跟住表针。
【剧情】
00:00—00:03｜门铃
叮的一声，表针倒走。
00:03—00:06｜开门
他伸手按停秒针。雨声硬切到钟声。"""
        opts = ("--sound-driven", "--continuous")
        result = self.gate(script, *opts)
        self.assertEqual(result["stats"]["story"]["events"], 2)
        self.gate(script.replace("他伸手", "硬切到手部特写。他伸手"), *opts, error="切镜")

    def test_nine_one_cut(self):
        opts = ("--directed", "--continuous", "--sound-driven")
        self.gate(ARC, *opts, mode="timed", duration=3, error="一个 CUT")
        one = ARC.replace(SHOTS, "CUT 01｜00–03s\n听见弓弦声，守卫抬盾。")
        self.gate(one, *opts, mode="timed", duration=3)
        self.gate(one.replace("风声", "全片无声"), *opts, mode="timed", duration=3, error="声音驱动")

    def test_continuous_prose_distinguishes_time_windows_and_cuts(self):
        continuous = "一镜到底。\n0-3s｜他回头。\n3-6s｜她停下。无配乐。"
        cut = "一镜到底。\nCUT 01｜00–03s\n他回头。\nCUT 02｜03–06s\n她停下。无配乐。"
        self.gate(continuous, mode="one-take")
        self.gate("未切镜。雨停了。无配乐。", "--continuous")
        self.gate("未切镜，随后画面切到手部。无配乐。", "--continuous", error="切镜")
        self.gate(cut, mode="one-take", error="一个 CUT")
        self.gate(cut, "--continuous", mode="causal", error="一个 CUT")

    def test_structured_actions_share_visual_contracts(self):
        doc = dict(meta=dict(input_mode="text"), characters=["拾伞人"], world="雨夜",
                   audio="雨声，无配乐。", constraints=[],
                   shots=[dict(time="0-3s", camera="跟拍", action_chain="雨落，他收伞。"),
                          dict(time="3-6s", camera="视点随伞柄下沉", action_chain="带开两扇木门。")])
        def gate(*args, error=None):
            # JSON encoded with Unicode escapes must not suppress conflicts.
            self.gate(json.dumps(doc), "--strict", "--continuous", "--sound-driven",
                      *args, mode="json", error=error)
        gate()
        gate("--locked-frame", error="锁定构图")
        doc["shots"][1]["camera"] = "硬切到伞尖。"
        gate(error="切镜")
        doc["shots"][1]["camera"] = "转焦"
        doc["audio"] = "全片无声"
        gate(error="声音驱动")
        doc["audio"] = "背景音乐响起"
        gate(error="BGM")
        gate("--allow-bgm")
