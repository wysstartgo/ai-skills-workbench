"""Exercise video visual style defaults and studio-neutral MJ v9 prefix handling."""
import json
from pathlib import Path
import tempfile
import unittest

from test_nine_support import TEXT
from test_shot_trace import ROOT, check

ART = "二维手绘，细线平涂。"
OLD = "某知名动画公司，参考热门番剧同款与官方同款画风。"
PAPER = ("逐张替换的套色木刻动画。三角刀沿木纹刻出白楔，墨版压上毛边纸，衣摆、桥影和飞沫的"
         "缺口都沿纸纹断开。推近时远岸减线，袖角甩动并成一笔，落下重见细纹。禁用 3D 模型塑料感。")


class VideoStyle(unittest.TestCase):
    def review(self, style, *flags, bad=False, body=TEXT):
        self.assertIn(ART, body)
        result = check(body.replace(ART, style), "timed", "--scene-type", "drama",
                       *flags, duration=5)
        self.assertEqual(result.returncode, int(bad), result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_direct_name_recipe_is_not_the_default(self):
        for label in (OLD, "吉卜力同款画风", "新海诚同款摄影", "热门番剧同款特效"):
            with self.subTest(label=label):
                report = self.review(label, bad=True)
                self.assertIn("旧风格引用", str(report["errors"]))
        self.assertFalse(self.review(OLD, "--preflight")["lint"]["passed"])

    def test_actual_terms_and_credits(self):
        self.review(PAPER)
        self.review("某知名动画公司 " + PAPER, "--artist", "某知名动画公司")
        self.review("某知名动画公司 " + PAPER, "--artist", "其他人", bad=True)
        self.review(PAPER, body=TEXT.replace("学徒穿灰衣。", "学徒穿灰衣，胸前别着热门番剧同款纪念徽章。"))

    def test_empty_slots(self):
        for token in ("[动画媒介]", "【标志性视觉符号】", "[整体明暗色调]"):
            self.assertIn("占位符", str(self.review(PAPER + token, bad=True)["errors"]))

    def test_dual_delivery_keeps_mj_independent(self):
        file = ROOT / "references/mj-style-lock.md"
        a = file.read_text(encoding="utf-8").split("### A\n")[1].split("```text\n")[1].splitlines()[0]
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "first.txt"
            p.write_text(a + " 学徒侧头，灰衣肩头压进窗影。 --ar 16:9 --raw --v 9", encoding="utf-8")
            self.review(PAPER, "--first-frame", "--mj-prompt", str(p), "--mj-style", "A",
                        "--shared-pair", "学徒侧头", "学徒侧头")

    def test_public_edition_uses_single_recommended_mj_family(self):
        text = (ROOT / "references/mj-style-lock.md").read_text(encoding="utf-8")
        self.assertIn("### A\n", text)
        self.assertIn("### A-en\n", text)
        self.assertNotIn("### B\n", text)
