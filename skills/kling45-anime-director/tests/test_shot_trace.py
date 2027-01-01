"""Exercise the prompt checker and its optional shot index, without generating media."""

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "check_kling45_anime_prompt.py"
GUIDE = ROOT / "references" / "prompt-templates-and-examples.md"


def check(text, mode, *options, duration=45, final=False):
    # Historical fixtures isolate individual checks, without a complete combat brief.
    # Integration tests exercise the CLI default (no --preflight) and its exit code.
    if not final and ("--combat" in options or "--high-density" in options):
        options = (*options, "--preflight")
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "prompt.txt"
        source.write_text(text, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-B", str(CHECK), str(source), "--mode", mode,
             "--duration", str(duration), *options],
            capture_output=True, text=True, check=False,
        )
    return result


class TestShotTrace(unittest.TestCase):
    def test_only_action_section_and_literal_terms(self):
        text = """【全局画风】赛璐璐，金田透视，涂抹帧，甩镜，冲击帧。
【角色】铜鸟，翼下有蓝纹。
【时间码分镜】
0-1.5s｜铜鸟冲过桥头。
右翼断了一片铜羽，铜羽飞入画面。
1.5–3s｜它落在桥栏上，右翼缺了一角。
【原生声效】全程不配 BGM。铜羽落地。
【画面约束】蓝纹不消失，战损延续。"""
        r = check(text, "timed", "--legacy-layout", "--trace", "右翼", "--trace", "铜羽",
                  "--trace", "蓝纹", "--trace", ".*", duration=3)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["stats"]["shot_trace"], {
            "右翼": ["0-1.5s", "1.5-3s"], "铜羽": ["0-1.5s"], "蓝纹": [], ".*": []
        })

    def test_json_values_not_keys_or_character_locks(self):
        text = json.dumps({
            "meta": {}, "characters": {"hero": "left wing"}, "constraints": [],
            "shots": [{"time": "0-3s", "camera": {"left wing": "cut"}},
                      {"action_chain": ["Fold the LEFT WING", "left wing"]}],
            "audio": {"music": "no BGM"},
        })
        r = check(text, "json", "--trace", "left wing", "--trace", "0-3s")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout)["stats"]["shot_trace"],
                         {"left wing": ["#2"], "0-3s": []})

    def test_trace_never_overrides_an_error(self):
        r = check("{", "json", "--trace", "wing")
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("shot_trace", json.loads(r.stdout)["stats"])
        self.assertEqual(check("", "free", "--trace", "wing").returncode, 2)
        self.assertEqual(check("", "timed", "--trace", "  ").returncode, 2)

    def test_timecoded_modes_share_the_same_trace(self):
        text = """固定机位一镜到底。先听到雨声。
0-1s｜风扇停转。
1-3s｜纸页垂下，指针归零。
【原生声效】不配 BGM。风扇停转后只剩雨声。
【画面约束】窗户完好。"""
        for mode in ("one-take", "causal", "audio-driven"):
            with self.subTest(mode=mode):
                result = check(text, mode, "--trace", "风扇", "--trace", "指针", "--trace", "雨声", duration=3)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(json.loads(result.stdout)["stats"]["shot_trace"],
                                 {"风扇": ["0-1s"], "指针": ["1-3s"], "雨声": []})
                bad = check(text.replace("1-3s", "2-3s"), mode, "--trace", "风扇", duration=3)
                self.assertEqual(bad.returncode, 1)
                self.assertNotIn("shot_trace", json.loads(bad.stdout)["stats"])

    def test_untimed_prose_remains_valid_without_trace(self):
        text = "固定机位，一镜到底。风扇停下。全程无声。"
        self.assertEqual(check(text, "one-take", duration=3).returncode, 0)
        missing = check(text, "one-take", "--trace", "风扇", duration=3)
        self.assertEqual(missing.returncode, 2)
        self.assertIn("找不到标准时间码行", missing.stderr)

    def test_seven_examples_and_opt_in_output(self):
        blocks = re.findall(r"```(?:text|json)\n([\s\S]*?)\n```", GUIDE.read_text(encoding="utf-8"))
        cases = [
            ("timed", 45, ["--high-density", "--no-ending-standoff"]),
            ("one-take", 30, ["--input-mode", "text"]), ("timed", 25, ["--scene-type", "drama"]),
            ("causal", 15, ["--input-mode", "pair"]), ("audio-driven", 20, []),
            ("story", 45, ["--input-mode", "text"]),
            ("json", 45, []),
        ]
        self.assertEqual(len(blocks), len(cases))
        for body, (mode, duration, extra) in zip(blocks, cases):
            with self.subTest(mode=mode, duration=duration):
                if "--input-mode" not in extra:
                    extra = ["--first-frame", *extra]
                r = check(body, mode, *extra, duration=duration)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                data = json.loads(r.stdout)
                self.assertEqual(data["warnings"], [])
                self.assertNotIn("shot_trace", data["stats"])


if __name__ == "__main__":
    unittest.main()
