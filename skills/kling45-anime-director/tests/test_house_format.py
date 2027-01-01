"""Verify the project defaults without sending a prompt to a model."""
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_nine_support import TEXT
from test_shot_trace import ROOT, check

MJ = ROOT / "scripts/check_mj_first_frame.py"
spec = importlib.util.spec_from_file_location("mj", MJ)
mj = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mj)

OLD = """【全局画风】二维手绘。
【角色与空间】门外的学徒。
【时间码分镜】
0-5s｜侧头听铃声。
【原生声效】无配乐。
【画面约束】灰衣。"""


class HouseFormat(unittest.TestCase):
    def video(self, body, *flags, bad=False):
        result = check(body, "timed", "--scene-type", "drama", *flags, duration=5)
        self.assertEqual(result.returncode, int(bad), result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_nine_is_default_without_directed_flag(self):
        self.assertEqual(self.video(TEXT)["stats"]["layout"], "nine")
        self.assertIn("01｜全局画风锁定", str(self.video(OLD, bad=True)["errors"]))
        self.assertEqual(self.video(OLD, "--legacy-layout")["stats"]["layout"], "legacy-five")

    def test_cut_syntax_number_and_time(self):
        for invalid in ("CUT 03｜03–05s", "CUT 02｜3–5s", "CUT 02｜03-05s", "CUT 02|03–05s",
                        "CUT 02｜02–05s", "CUT 02｜04–05s", "CUT 02｜03–05s 侧头", "03–05s｜"):
            with self.subTest(invalid=invalid):
                self.video(TEXT.replace("CUT 02｜03–05s", invalid), bad=True)
        self.video(TEXT.replace("学徒侧头，松手，向门外看。", ""), bad=True)
        self.video(TEXT.replace("灰衣保持原色。", "CUT 03｜05–06s\n关门。"), bad=True)
        self.assertIn("禁止切镜", str(self.video(TEXT, "--locked-frame", bad=True)["errors"]))

    def test_named_cut_and_audio_do_not_leak(self):
        revised = TEXT.replace("03–05s", "03–05s｜手部特写")
        stats = self.video(revised, "--trace", "手部特写", "--trace", "两声轻响", "--trace", "松手")["stats"]
        self.assertEqual(stats["shot_trace"], {"手部特写": [], "两声轻响": [], "松手": ["3-5s"]})

    def test_exact_chinese_style_and_one_scene(self):
        digest = {"A": "09b11a4dafd682e91918edbd85e8808ba54dcadb5f4be5730f757d7f164d3e39"}
        for key, prefix in mj.styles().items():
            with self.subTest(key=key):
                if key in digest:
                    self.assertEqual(sha256(prefix.encode()).hexdigest(), digest[key])
                scene = "学徒侧头，右侧窗格斜切半张脸。" if key in digest else "A student turns toward a window."
                line = mj.compose(scene, key, "9:16")
                self.assertEqual(line, f"{prefix} {scene} --ar 9:16 --raw --v 9")
                self.assertFalse(mj.check(line, [scene], mj_style=key))
                self.assertEqual(mj.scene_content(line), (key, scene))

    def test_reject_missing_truncated_stacked_or_empty(self):
        a, a_en = mj.styles()["A"], mj.styles()["A-en"]
        for body in ("学生看门。", a[:-1] + " 学生看门。", a, a_en + " <scene>",
                     a + " " + a_en + " 学生看门。", "学生看门。 " + a, a + " --no 学生"):
            with self.subTest(body=body[-12:]):
                self.assertTrue(mj.check(body + " --ar 16:9 --raw --v 9"))
        self.assertTrue(mj.check(mj.compose("学徒侧头。"), mj_style="A-en"))
        self.assertTrue(mj.check(mj.compose("学徒侧头。"), ["空气透视"]))

    def test_cli_assembly_and_shared_anchors(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scene.txt"
            path.write_text("学徒侧头，右侧窗格斜切半张脸。\n", encoding="utf-8")
            out = subprocess.run([sys.executable, "-B", MJ, path, "--compose"], check=True,
                                 capture_output=True, text=True)
            self.assertEqual(out.stdout.strip(), mj.compose(path.read_text(encoding="utf-8")))
            path.write_text(out.stdout, encoding="utf-8")
            args = ("--first-frame", "--mj-prompt", str(path), "--mj-style", "A", "--strict")
            self.assertEqual(self.video(TEXT, *args, "--shared-pair", "学徒侧头", "学徒侧头")["stats"]["mj_style"], "A")
            err = self.video(TEXT, *args, "--shared-pair", "空气透视", "细线平涂", bad=True)["errors"]
            self.assertIn("首帧正文缺少", str(err))
            path.write_text(mj.compose("翠竹。"), encoding="utf-8")
            style_only = TEXT.replace("细线平涂", "精细锐利的手绘动画线稿")
            self.assertFalse(self.video(style_only, *args, bad=True)["stats"]["cross_draft_shared_anchors"])

    def test_core_guides_reachable_and_public_clean(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for ref in ("nine-sections", "mj-style-lock"):
            self.assertIn(f"(references/{ref}.md)", entry)
        self.assertEqual(tuple(mj.styles()), ("A", "A-en"))
