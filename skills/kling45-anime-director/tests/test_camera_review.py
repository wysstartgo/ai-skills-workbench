"""Camera and combat cues must stay separate. No real generation."""
import json
import re
import unittest

import test_first_draft as draft
import test_object_review as objects
from test_shot_trace import ROOT

from test_shot_trace import check


class CameraReview(unittest.TestCase):
    def probe(self, line, *flags, mode="one-take", error=None):
        if mode == "timed":
            flags = (*flags, "--legacy-layout")
            text = ("【全局画风】手绘。\n【角色与空间】甲乙在桥上。\n【时间码分镜】\n"
                    f"0-3s｜{line}\n3-6s｜乙退到桥头。\n【原生声效】无配乐。\n【画面约束】单幅。")
        else:
            text = "一镜到底。\n" + line + "\n无配乐。"
        proc = check(text, mode, *flags, duration=6)
        self.assertEqual(proc.returncode, int(bool(error)), line + proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        if error:
            self.assertIn(error, str(result["errors"]))
        return result

    def test_opening_wait_belongs_to_the_actor(self):
        for lead in ("镜头静止，", "摄影机保持静止时", "镜头停顿半拍，"):
            self.probe(lead + "甲拔刀，乙侧身退。", "--combat")
        for lead in ("镜头贴地逼近，", "镜头静止，", "摄影机绕过柱子，"):
            self.probe(lead + "甲静止三秒，才拔刀。", "--combat", error="首帧即战")

    def test_camera_does_not_parry(self):
        for line in ("摄影机绕过柱子", "前景遮挡镜头", "镜头抢先逼近", "甲绕过柱子"):
            data = self.probe(line + "，乙蓄势。", "--combat", "--high-density")
            response = data["stats"]["combat_review"]["units"][0]["response_hint"]
            self.assertEqual(response, "绕过" if line.startswith("甲") else None)

    def test_continuous_motion_and_audio(self):
        for line in ("甲横切至乙胸前。近景里镜头跟住刀背。", "刀锋横切到近景的木桩。",
                     "不靠硬切，摄影机连续推到特写。", "无须硬切，镜头环绕形成正反打构图。",
                     "雨声硬切至静音。", "音效瞬间硬切，镜头贴地跟拍。"):
            self.probe(line)
        for line in ("切到中景。", "切到甲的手部特写。", "画面切至远景。", "切回双人全景。",
                     "不硬切，但切回全景。", "音效硬切，画面切到甲身后。"):
            self.probe(line, error="切镜")

    def test_locked_frame_is_opt_in(self):
        for line in ("固定机位，随后镜头横移。", "摄影机缓慢推近。", "机位向后移动。",
                     "镜头拉远。", "快速变焦。", "甩镜。", "推近至特写。", "摄影机跟随甲。",
                     "镜头从左向右平移。", "镜头从全景推至特写。", "镜头向前推。", "镜头绕甲一周。"):
            self.probe(line)
            self.probe(line, "--locked-frame", error="--locked-frame")
        self.probe("固定机位，切到全景。", mode="timed")
        self.probe("切到全景。", "--locked-frame", mode="timed", error="切镜")
        self.assertEqual(check("机位不动，甲朝镜头走。无配乐。", "bomb", "--locked-frame").returncode, 0)
        self.assertEqual(check("镜头绕行。无配乐。", "bomb", "--locked-frame").returncode, 1)

    def test_locked_story_beats_are_not_cuts(self):
        text = """【摄影机与运镜】
锁定构图。
【剧情】
0–3s｜推镜的错觉
甲从桌后朝镜头逼近。
3–6s｜手
焦点从杯沿移到手。全程无声。
【禁项】
切镜、跟拍、Whip Pan。"""
        for mode in ("free", "story"):
            result = check(text, mode, "--locked-frame", duration=6, final=True)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            data = json.loads(result.stdout)
            self.assertEqual(data["stats"]["story"]["events"], 2)
            self.assertEqual(data["warnings"], [])
        for moving in (text.replace("锁定构图", "Push-in"), text.replace("甲从桌后朝镜头逼近", "镜头滚转"),
                       text.replace("焦点从杯沿移到手", "硬切到全景")):
            self.assertEqual(check(moving, "story", duration=6, final=True).returncode, 0)
            failed = check(moving, "story", "--locked-frame", duration=6, final=True)
            self.assertIn("--locked-frame", str(json.loads(failed.stdout)["errors"]))

    def test_english_camera_grammar(self):
        for command in ("Push in", "CRASH-ZOOM", "Snap zoom", "Whip-pan", "camera roll", "dolly zoom",
                        "Tracking shot", "push‑in", "Pull back", "dolly-out", "Camera pans left",
                        "The camera slowly pushes in", "Camera moves closer"):
            with self.subTest(command=command):
                self.probe("前半固定，随后" + command + "到杯沿。", mode="story")
                self.probe("随后" + command + "到杯沿。", "--locked-frame", mode="story", error="--locked-frame")
                self.probe("禁止 " + command + "。", "--locked-frame", mode="story")
        for phrase in ("No push-in or snap zoom.", "Avoid a whip-pan.", "Without camera roll.",
                       "No push-in, pull-back, or dolly zoom.", "No push-in or a whip-pan.",
                       "The actors pull back from the camera.", "The actors push in towards the camera.",
                       "演员正对镜头前冲。", "They pull back slowly.",
                       "Don't use a crash zoom.", "禁止 dolly zoom、跟拍和变焦。",
                       "只做 rack focus，甲推门，乙向镜头前冲。", "甲推镜框，乙摇镜子。",
                       "They push in their chairs.", "Actor moves toward the camera."):
            self.assertFalse(self.probe(phrase, "--locked-frame", mode="story")["warnings"])
        self.probe("No dolly in, then whip-pan.", "--locked-frame", mode="story", error="--locked-frame")
        self.probe("No dolly in, camera pans left.", "--locked-frame", mode="story", error="--locked-frame")
        self.probe("They pull back from the camera. Camera rolls.", "--locked-frame", mode="story", error="--locked-frame")
        self.probe("They pull back the camera.", "--locked-frame", mode="story", error="--locked-frame")
        self.probe("禁止推进镜头，随后 Crash zoom。", "--locked-frame", mode="story", error="--locked-frame")
        self.probe("Hard-cut to wide.", "--locked-frame", mode="story", error="切镜")

    def test_locked_frame_can_hold_many_beats(self):
        text = "0-3s｜画面不动，甲朝镜头冲来。\n3-6s｜焦点从刀尖移到乙脸上。全程无声。"
        result = self.probe(text, "--locked-frame")
        self.assertEqual(result["stats"]["timecode_segments"], 2)
        self.assertFalse(result["warnings"])
        for line in ("固定机位，甲拉开距离，乙从镜头前绕过。", "禁止推拉摇移、变焦和切镜。",
                     "无变焦，不跟拍，镜头不移动。", "不使用镜头横移，焦点转移到甲脸上。",
                     "禁止推镜、拉镜、摇镜和变焦。", "焦点切到近景人物。", "甲拉近距离。"):
            self.assertFalse(self.probe(line, "--locked-frame", mode="timed")["warnings"])
        self.probe("不变焦，随后镜头缓慢推进。", "--locked-frame", error="--locked-frame")
        self.assertTrue(self.probe("拉近。", "--locked-frame")["warnings"])

    def test_fixture_continuity_and_locked_composition(self):
        samples = (ROOT / "references/combat-example.md").read_text(encoding="utf-8")
        part = samples.split("## 踏板没有弹起来")[1]
        multi, moving, fixed = ["".join(re.findall(r"(?m)^> (.*)", section))
                                for section in part.split("### ")[1:]]
        self.probe(multi, error="切镜")
        self.probe(moving)
        self.probe(moving, "--locked-frame", error="--locked-frame")
        self.probe(fixed, "--locked-frame")

    def test_framing_must_not_erase_an_earlier_action(self):
        brief = {"首拍": ["守桥人", "蹬阶"]}
        for lead in ("固定机位。", "一镜到底。镜头静止，", "全程锁定构图。砰！"):
            draft.FirstDraft().probe(brief, objects.BODY.replace("CUT 01｜00–03s\n", "CUT 01｜00–03s\n" + lead))
        for lead in ("固定构图。弩箭射出！", "镜头静止三秒。", "先看桥面。"):
            draft.FirstDraft().probe(brief, objects.BODY.replace("CUT 01｜00–03s\n", "CUT 01｜00–03s\n" + lead), expect="首拍")

    def test_shift_focus_or_change_view(self):
        self.probe("镜头切换焦点，从近景的枪尖移到远处灯台。", "--locked-frame")
        self.probe("镜头切换焦点，随后切到手部特写。", error="切镜")
        self.probe("镜头跟着左移。", "--locked-frame", error="--locked-frame")
        self.probe("不需要切镜，甲猛然逼近，乙后撤。", "--locked-frame")

if __name__ == "__main__":
    unittest.main()
