"""Executable delivery cases. These test contracts, not visual quality."""
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unittest

from test_shot_trace import ROOT, check


class Delivery(unittest.TestCase):
    def run_case(self, text, mode="bomb", *args, duration=6, fails=False):
        proc = check(text, mode, *args, duration=duration)
        self.assertEqual(proc.returncode, int(fails), proc.stderr + proc.stdout)
        return json.loads(proc.stdout)

    def test_short_inputs(self):
        examples = (ROOT / "references/input-and-delivery.md").read_text(encoding="utf-8")
        samples = re.findall(r"\x60{3}text\n(.*?)\n\x60{3}", examples, re.S)
        self.assertEqual(len(samples), 3)
        for text, case in zip(samples, [(3, "text", "bomb"), (6, "pair", "causal"), (9, "first", "story")]):
            duration, source, mode = case
            result = self.run_case(text, mode, "--input-mode", source, duration=duration)
            self.assertFalse(result["warnings"], result)
            self.assertEqual(result["stats"]["input_mode"], source)

    def test_wrong_endpoint_claims(self):
        for mode, text in [("text", "从提供的首帧开始"), ("first", "对齐指定尾帧"),
                           ("pair", "首帧直接起动，尾帧留空")]:
            with self.subTest(mode=mode):
                self.run_case(text, "bomb", "--input-mode", mode, fails=True)
        self.run_case("全片无声。", "bomb", "--input-mode", "text", "--first-frame", fails=True)
        self.assertFalse(self.run_case("固定全景。全片无声。", "bomb", "--input-mode", "text")["warnings"])

    def test_header_only_pair_and_portrait(self):
        def header(w, h):
            return b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", w, h)
        with tempfile.TemporaryDirectory() as tmp:
            first, last = (Path(tmp) / name for name in ("first.png", "last.png"))
            first.write_bytes(header(900, 1600))
            last.write_bytes(header(1080, 1920))
            text = "从首帧的潮线退到尾帧的沙滩。全程无声。"
            args = ("--image", str(first), "--last-image", str(last))
            result = self.run_case(text, "bomb", *args)
            self.assertEqual(result["stats"]["last_frame_image"]["width"], 1080)
            self.assertFalse(result["warnings"])
            self.run_case(text, "bomb", *args, "--aspect", "0:9", fails=True)
            for dims in ((1600,900),(800,0)):
                last.write_bytes(header(*dims))
                self.run_case(text, "bomb", *args, fails=True)

    def test_json_and_timing(self):
        self.run_case("[]", "json", fails=True)
        doc = dict(meta=dict(duration_seconds=6), characters={}, world={}, audio="全程无声",
                   constraints=[], shots=[dict(time="0-6s", camera="静止", action_chain="夜灯亮。")])
        self.run_case(json.dumps(doc, ensure_ascii=False), "json")
        doc["shots"].append(dict(time="5-6s"))
        self.run_case(json.dumps(doc), "json", fails=True)
        self.run_case("0-2.9s｜水滴落下。\n3-6s｜碎开。全片无声。", "causal", fails=True)
        self.run_case("0-6s｜夜灯熄灭。\n【原生声效】\n0-6s｜不配BGM，风声。", "causal")

    def test_policy_and_continuity(self):
        self.run_case("一镜到底。转身后硬切至门口。全程无声。", "one-take", fails=True)
        self.run_case("一镜到底，没有硬切。全程无声。", "one-take")
        self.run_case("全片无声。", "audio-driven", fails=True)
        self.run_case("背景音乐响起。", fails=True)
        self.run_case("背景音乐响起。", "bomb", "--allow-bgm")
        for text in ("@图1向前跑。", "根据用户要求开场。", "向北跑。", " "):
            self.run_case(text, fails=True)


    def test_continuity_and_negation(self):
        for text in ("全程无声，硬切。", "没有硬切但随后跳切。", "转身，切到特写。"):
            self.run_case("一镜到底。" + text, "one-take", fails=True)
        for text in ("不允许硬切、跳切、正反打。", "没有硬切。", "不用硬切。"):
            self.run_case("一镜到底。" + text + "全程无声。", "one-take")
        self.run_case("一镜到底。\n0-3s｜等人。\n4-6s｜跟上。全片无声。", "one-take", fails=True)
        self.run_case("0-3s｜\n3-6s｜船离岸。全片无声。", "causal", fails=True)

    def test_conflicting_audio(self):
        self.run_case("不配BGM但加入192 BPM交响乐。", fails=True)
        self.run_case("无背景音乐也没有配乐，留纸响。")
        self.run_case("全程无声。收音机的指针停了。")
        result = self.run_case("全程无声。汽笛响起。")
        self.assertTrue(any("静默" in w for w in result["warnings"]))

    def test_ambient_sound_without_bgm_abbreviation(self):
        data = self.run_case("全程无配乐。环境声由近及远，山谷中一阵回声。", "bomb", "--scene-type", "drama")
        self.assertFalse(data["warnings"])

    def test_specific_sound_does_not_require_a_separate_heading(self):
        for phrase in ("只听现场声，车轮声渐远。", "车轮碾过接缝，成对的轻响渐渐加快。"):
            data = self.run_case("【剧情】\n" + phrase + "无配乐。", "story", "--scene-type", "drama")
            self.assertTrue(data["lint"]["passed"], data["warnings"])
        empty = self.run_case("【剧情】\n00:00—00:06｜现场声\n路上一片黑。无配乐。",
                              "story", "--scene-type", "drama")
        self.assertTrue(any("场景声" in w for w in empty["warnings"]))

    def test_audio_cut_is_not_a_picture_cut(self):
        for edit in ("硬切全声轨至绝对静音", "音轨硬切到雨声", "突然硬切掉环境声"):
            with self.subTest(edit=edit):
                msg = f"一镜到底。镜头停在窗边。{edit}。现场声恢复。无音乐。"
                result = self.run_case(msg, "one-take")
                self.assertFalse(result["warnings"], result)
        for edit in ("音轨硬切到雨声，画面硬切。", "硬切全声轨，同时硬切至远景。", "声音硬切至特写。", "画面硬切至无声的特写。"):
            self.run_case(f"一镜到底。{edit}无音乐。", "one-take", fails=True)
        self.run_case("一镜到底。无音乐但加入192 BPM交响乐。", "one-take", fails=True)

    def test_json_contracts(self):
        doc = dict(meta=dict(duration_seconds=6, input_mode="text"), characters={}, world={},
                   audio="全程无声", constraints=[], shots=[dict(time="0-6s", camera="静止", action_chain="灯灭。")])
        def encoded():
            return json.dumps(doc, ensure_ascii=False)
        self.assertEqual(self.run_case(encoded(), "json")["stats"]["input_mode"], "text")
        self.run_case(encoded(), "json", "--input-mode", "first", fails=True)
        for key, val in (("input_mode", "multi"), ("aspect_ratio", "0:9"), ("duration_seconds", 10)):
            prior = doc["meta"].copy()
            doc["meta"][key] = val
            self.run_case(encoded(), "json", fails=True)
            doc["meta"] = prior
        for text in ("从首帧的灯光开始。", "   ", []):
            doc["shots"][0]["action_chain"] = text
            self.run_case(encoded(), "json", fails=True)

    def test_mj_examples_and_joint(self):
        guide = (ROOT / "references/anime-style-fusion-matrix.md").read_text(encoding="utf-8")
        examples = re.findall(r"\x60{3}text\n(.*?)\n\x60{3}", guide, re.S)
        self.assertEqual(len(examples), 2)
        timed = (ROOT / "references/prompt-templates-and-examples.md").read_text(encoding="utf-8")
        video = re.search(r"\x60{3}text\n(.*?)\n\x60{3}", timed, re.S)[1]
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "首帧 设计.txt"
            for idx, text in enumerate(examples + ["黑白铅笔，侧光下的信封。 --ar 9:16 --v 9"]):
                source.write_text(text, encoding="utf-8")
                res = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/check_mj_first_frame.py"),
                                      str(source), *(["--mj-style", "custom"] if idx == 2 else [])], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stderr)
                if idx == 0:
                    args = ("--first-frame", "--mj-prompt", str(source), "--preflight", "--strict", "--aspect")
                    result = self.run_case(video, "timed", *args, "16:9", duration=45)
                    self.assertFalse(result["warnings"])
                    self.run_case(video, "timed", *args, "9:16", duration=45, fails=True)


if __name__ == "__main__":
    unittest.main()
