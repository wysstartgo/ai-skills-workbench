"""Opt-in evidence must come from the requested timed action passages."""
import json
import unittest

from test_shot_trace import check


BODY = "左肘被压回肋侧，腰背折成弧，髋还在向前送。"
CURVE = "原本笔直的两根栏杆在边缘向外鼓成大弧，画心塔柱仍直。"
DRAFT = f"""【故事核心与导演意图】
对手看见豁口。
【全局画风】
手绘。
【角色与空间】
桥上两人。
【高优先级作画要求】
{BODY}{CURVE}
【时间码分镜】
0-1s｜盾缘撞出豁口。
1–7.5s｜切向桥面。
{BODY}
{CURVE}
7.5-9s｜他认出缺角。
短刀从缺角穿入。
【原生声效】
全程不配 BGM。盾片落地。
【画面约束】
豁口保留。"""


class ActionReview(unittest.TestCase):
    def probe(self, text, *flags):
        result = check(text, "timed", "--directed", "--legacy-layout", *flags, duration=9)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_boundaries_context_and_multiline(self):
        out = self.probe(DRAFT, "--body-at", "0", "--body-at", "1",
                         "--curve-at", "7.49", "--curve-at", "7.5")
        review = out["stats"]["action_review"]
        first, middle = review["body"]
        same, last = review["curve"]
        self.assertIsNone(first["previous"])
        self.assertIsNone(last["next"])
        self.assertEqual((middle["previous"], middle["range"], middle["next"]),
                         ("0-1s", "1-7.5s", "7.5-9s"))
        self.assertEqual(middle["text"], same["text"])
        self.assertEqual(same["text"], f"切向桥面。\n{BODY}\n{CURVE}")
        self.assertTrue(all(middle["evidence"].values()))
        self.assertTrue(all(same["evidence"].values()))
        self.assertTrue(review["requires_manual_review"])
        self.assertEqual(len(out["warnings"]), 2)
        self.assertIn("0-1s", out["warnings"][0])
        self.assertIn("7.5-9s", out["warnings"][1])

    def test_camera_or_effects_cannot_supply_missing_motion(self):
        for bad in ("黑白闪帧，他被击飞，发丝拖出残影。6mm鱼眼，边缘全是放射线，强畸变，爪子冲出画框。",
                    "他转过肩，发丝弯成弧。栏杆近大远小，速度模糊，画心稳定。",
                    "肩上的发丝甩出弧线。门框弯成圆弧，画心不稳。",
                    "弓臂先弯，背景翻转。两道钢轨向外鼓成弧。"):
            with self.subTest(bad=bad):
                out = self.probe(DRAFT.replace("切向桥面。", bad), "--body-at", "1", "--curve-at", "1")
                # Remove the valid local lines, retaining identical global art instructions.
                self.assertFalse(out["warnings"])
                text = DRAFT.replace(f"切向桥面。\n{BODY}\n{CURVE}", bad)
                out = self.probe(text, "--body-at", "1", "--curve-at", "1")
                self.assertIn("人体", str(out["warnings"]))
                self.assertIn("弧变", str(out["warnings"]))

    def test_order_within_and_across_windows(self):
        out = self.probe(DRAFT, "--trace-order", "撞出豁口", "--trace-order", "认出缺角",
                         "--trace-order", "缺角", "--trace", "缺角")
        self.assertFalse(out["warnings"])
        rows = out["stats"]["action_review"]["trace_order"]
        self.assertEqual([r["range"] for r in rows], ["0-1s", "7.5-9s", "7.5-9s"])
        self.assertEqual(out["stats"]["shot_trace"], {"缺角": ["7.5-9s"]})
        self.assertGreater(rows[2]["offset"], rows[1]["offset"])
        for row in rows:
            self.assertTrue(row["text"].startswith(row["term"], row["offset"]))

    def test_missing_and_reversed_preserve_evidence(self):
        text = DRAFT.replace("切向桥面。", "【看见豁口】切向桥面。")
        out = self.probe(text, "--trace-order", "穿入", "--trace-order", "撞出豁口",
                         "--trace-order", "看见豁口", "--trace-order", "盾片落地",
                         "--trace-order", ".*", "--trace-order", "穿入")
        rows = out["stats"]["action_review"]["trace_order"]
        self.assertEqual([r["status"] for r in rows],
                         ["found", "out_of_order", "missing", "missing", "missing", "out_of_order"])
        self.assertEqual(rows[1]["text"], "盾缘撞出豁口。")
        self.assertIsNone(rows[2]["text"])
        self.assertEqual(len(out["warnings"]), 5)

    def test_cli_and_opt_in_only(self):
        self.assertNotIn("action_review", self.probe(DRAFT)["stats"])
        for args in (("--body-at", "-1"), ("--body-at", "nan"), ("--curve-at", "inf"),
                     ("--curve-at", "9"), ("--body-at", "0s"), ("--trace-order", "切"),
                     ("--trace-order", "切", "--trace-order", "  ")):
            with self.subTest(args=args):
                self.assertEqual(check(DRAFT, "timed", *args, duration=9).returncode, 2)
        self.assertEqual(check(DRAFT, "one-take", "--curve-at", "0").returncode, 2)
        broken = check(DRAFT.replace("1–7.5s", "2–7.5s"), "timed", "--legacy-layout", "--body-at", "1", duration=9)
        self.assertEqual(broken.returncode, 1)
        self.assertNotIn("action_review", json.loads(broken.stdout)["stats"])

    def test_body_needs_a_second_region(self):
        for bad in ("镜头外右肩猛沉。", "左肘急折，弓背弯了下去。", "右肩猛沉，肩上水珠四散。"):
            result = self.probe(DRAFT.replace(BODY, bad), "--body-at", "2")
            self.assertIn("人体", str(result["warnings"]))
            self.assertFalse(result["stats"]["action_review"]["body"][0]["evidence"]["structure"])

    def test_two_parts_with_no_pose_change(self):
        out = self.probe(DRAFT.replace(BODY, "左脚站稳，右手拉弓。"), "--body-at", "2")
        row = out["stats"]["action_review"]["body"][0]
        self.assertTrue(row["evidence"]["structure"])
        self.assertFalse(row["evidence"]["response"])
        self.assertIn("人体", str(out["warnings"]))

    def test_curve_needs_an_independent_reference(self):
        for bad in ("门柱先是笔直，后来向外鼓成大弧。", "桥栏弯成弧，画心一颗铜钉也扭曲了。"):
            result = self.probe(DRAFT.replace(CURVE, bad), "--curve-at", "2")
            self.assertIn("弧变", str(result["warnings"]))
            self.assertFalse(result["stats"]["action_review"]["curve"][0]["evidence"]["reference"])

    def test_fixed_fisheye_and_pose(self):
        body = "右肩骤沉，左膝还在向上冲。"
        curve = "两根门柱向外鼓成弧，画心石缝不弯。"
        result = self.probe(DRAFT.replace(CURVE, curve).replace(BODY, body),
                            "--body-at", "2", "--curve-at", "2")
        self.assertFalse(result["warnings"])


if __name__ == "__main__":
    unittest.main()
