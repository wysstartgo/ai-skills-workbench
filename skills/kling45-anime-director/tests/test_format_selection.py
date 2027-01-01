"""Guard the numbered writing menu, the compiler mapping and optional story treatments."""
import ast
import json
import re
import unittest

from test_shot_trace import ROOT, check


class FormatSelection(unittest.TestCase):
    def test_menu_maps_to_all_public_modes(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        guide = (ROOT / "references/format-composition.md").read_text(encoding="utf-8")
        menu = re.findall(r"^> (\d)\. (.+?) · ", entry, re.M)
        table = re.findall(r"^\| (\d)\. (.+?) \| `--mode ([\w-]+).*?`", guide, re.M)
        names = [(n, re.sub(r"\[(.+?)\]\(.*?\)", r"\1", label)) for n, label, _ in table]
        self.assertEqual(menu, names)
        self.assertEqual([n for n, _ in menu], list("1234567"))
        modes = [m for _, _, m in table]
        self.assertEqual(modes, ["timed", "story", "bomb", "causal", "audio-driven", "one-take", "json"])
        tree = ast.parse((ROOT / "scripts/check_kling45_anime_prompt.py").read_text(encoding="utf-8"))
        public = next(ast.literal_eval(node.value) for node in tree.body
                      if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "PROMPT_MODES"
                                                              for t in node.targets))
        self.assertCountEqual(modes, public)

    def test_unoccupied_scene_can_open_directly_on_story(self):
        guide = (ROOT / "references/story-flow.md").read_text(encoding="utf-8")
        sample = guide.split("### 另一种完整写法")[1].split("```text\n")[1].split("```")[0]
        self.assertEqual(re.findall(r"^【(.+?)】", sample, re.M), ["剧情"])
        proc = check(sample, "story", "--locked-frame", "--input-mode", "text", "--scene-type", "drama",
                     "--trace", "木船", duration=6, final=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(data["lint"]["passed"], data["warnings"])
        self.assertEqual(data["stats"]["story"]["event_spans"], [[0, 2.5], [2.5, 6]])
        self.assertEqual(data["stats"]["shot_trace"]["木船"], ["#2"])

    def test_motion_and_expression_are_independent(self):
        for section, play in [
            ("", "守桥人背对河面，听见船笛才把旗放下。"),
            ("【面部表演】\n只有左侧嘴角藏不住笑。\n", "她垂眼读信，左嘴角轻轻抬起。"),
            ("【极致橡胶动画】\n只给彩球，铁板保持刚性。\n", "彩球贴铁板摊平，沿反向拉长后飞出。"),
        ]:
            with self.subTest(section=section):
                proc = check(section + "【剧情】\n00:00—00:06｜变化\n" + play + "无配乐。",
                             "story", "--input-mode", "text", duration=6, final=True)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertTrue(json.loads(proc.stdout)["lint"]["passed"], proc.stdout)

