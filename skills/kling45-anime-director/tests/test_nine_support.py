"""Numbered section boundaries, object provenance and CUT replay."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
DESIGN = "铜铃呈水滴形，拇指大，棕色，黄铜，右侧缺角。"
TEXT = """【01｜全局画风锁定】
二维手绘，细线平涂。
【02｜角色与素材锁定】
学徒穿灰衣。
【03｜场景与空间锁定】
门口在右，窗格在左。
【04｜色彩与光影设计】
窗格投下蓝灰硬影。
【05｜动作与战斗演出】
小幅度收手，单纯文戏。
【06｜特效美术设计】
浮尘缓落。
【07｜分镜时间轴】
CUT 01｜00–03s
学徒抬手，托住细绳，屈肘。铜铃落下，挨到指尖，轻晃。

CUT 02｜03–05s
学徒侧头，松手，向门外看。
【08｜声音设计】
无配乐，仅两声轻响。
【09｜连续性与负面约束】
灰衣保持原色。"""
PLAN = {
    "首帧": [],
    "新登场": {"铜铃": {"类别": "特殊道具", "轮廓": "水滴形", "比例": "拇指大",
                       "色彩": "棕色", "材质": "黄铜", "辨识特征": "右侧缺角"}},
    "分镜": {
        "0-3s": {"角色/学徒": ["学徒抬手", "托住细绳", "屈肘"],
                 "特殊道具/铜铃": ["铜铃落下", "挨到指尖", "轻晃"]},
        "3-5s": {"角色/学徒": ["学徒侧头", "松手", "向门外看"]},
    },
}
BRIEF = {"首拍": ["学徒抬手"], "先后": ["托住细绳", "松手"],
         "画风": ["细线平涂", "蓝灰硬影"], "声音": ["两声轻响"],
         "同镜": {"接触": ["挨到指尖", "轻晃"]}}


class NineSupport(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def write(self, name, value):
        path = self.dir / name
        data = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        path.write_text(data, encoding="utf-8")
        return path

    def cli(self, name, *args, stdin="", rc=0):
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-S", str(SCRIPTS / name), *map(str, args)],
            cwd=self.dir, text=True, capture_output=True, input=stdin)
        self.assertEqual(result.returncode, rc, result.stderr + result.stdout)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def check(self, text, brief=BRIEF, rc=0):
        return self.cli("check_kling45_anime_prompt.py", self.write("稿.txt", text),
                        "--directed", "--duration", 5, "--mode", "timed", "--scene-type", "drama",
                        "--brief", self.write("起稿.json", brief),
                        "--object-review", self.write("对象.json", PLAN), rc=rc)

    def test_design_in_each_eligible_section(self):
        for anchor in ("学徒穿灰衣。", "窗格在左。", "浮尘缓落。"):
            with self.subTest(anchor=anchor):
                info = self.check(TEXT.replace(anchor, anchor + "\n" + DESIGN))["stats"]
                self.assertEqual(info["brief_review"]["同镜"]["接触"][0]["镜次"], "0-3s")
                self.assertEqual(info["object_review"]["new_objects"], ["铜铃"])

    def test_wrong_section_cannot_credit_content(self):
        misplaced = TEXT.replace("灰衣保持原色。", DESIGN)
        self.assertIn("首次显形前", str(self.check(misplaced, rc=1)["errors"]))
        body = TEXT.replace("学徒穿灰衣。", "学徒穿灰衣。\n" + DESIGN)
        for bad in ({"声音": ["蓝灰硬影"]}, {"画风": ["两声轻响"]},
                    {"先后": ["轻晃", "两声轻响"]}, {"同镜": {"误合并": ["屈肘", "松手"]}}):
            with self.subTest(brief=bad):
                self.assertIn(next(iter(bad)), str(self.check(body, bad, rc=1)["errors"]))

    def test_preserve_cut_headers_without_leaking_title_or_audio_into_action(self):
        slot = self.cli("scene_replay.py", "reserve", "-", "--duration", 5, "--at", 3,
                        stdin="CUT 02｜00–02s｜尾镜\n学徒侧头，松手，向门外看。")
        self.assertEqual(slot["core"], ["CUT 02｜03–05s｜尾镜\n学徒侧头，松手，向门外看。"])
        full = TEXT.replace("03–05s", "03–05s｜尾镜")
        out = self.cli("scene_replay.py", "review", self.write("留时.json", slot), "-",
                       "--cue", "尾镜", "--cue", "松手", "--cue", "两声轻响", stdin=full)
        self.assertEqual(out["on_screen"], slot["core"])
        self.assertTrue(out["lead_in"][0].startswith("CUT 01｜00–03s\n"))
        self.assertEqual(out["audio"], "无配乐，仅两声轻响。")
        self.assertTrue(out["mentions"]["两声轻响"]["audio_text"])
        self.assertEqual(out["mentions"]["两声轻响"]["inside"], [])
        self.assertEqual(out["mentions"]["尾镜"]["inside"], [])
        self.assertEqual(out["mentions"]["松手"]["inside"], ["3-5s"])

    def test_decimal_cut_times_round_trip(self):
        slot = self.cli("scene_replay.py", "reserve", "-", "--duration", 20, "--at", 8,
                        stdin="CUT 08｜04–05.5s\n抬手。\nCUT 09｜05.5–07s\n接住。")
        self.assertEqual(slot["core"], ["CUT 08｜08–09.5s\n抬手。", "CUT 09｜09.5–11s\n接住。"])

    def test_no_borrowing_across_declarations(self):
        broken = TEXT.replace("学徒穿灰衣。", DESIGN.replace("右侧缺角", ""))
        broken = broken.replace("门口在右", "右侧缺角。门口在右")
        self.assertIn("辨识特征", str(self.check(broken, rc=1)["errors"]))

    def test_reject_mixed_missing_or_repeated_cut(self):
        for second in ("1-3s｜落地。", "CUT 03｜01–03s\n落地。",
                       "CUT 01｜01–03s\n落地。", "CUT 02｜01–03s｜落地"):
            with self.subTest(second=second):
                err = self.cli("scene_replay.py", "reserve", "-", "--duration", 3,
                               stdin="CUT 01｜00–01s\n起跳。\n" + second, rc=2)
                self.assertNotIn("Traceback", err)
