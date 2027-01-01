"""Run the per-move drawing study from an unrelated cwd against the bundled books."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOVES = {"裂风": ["桥本敬史", "烟尘", "分层团块", "空气透视"], "换印": ["水墨动画", "飞白", "晕染", "墨浪"]}
WIND = "烟瓣贴地倒卷，露出一道脚印。"
INK = "墨浪拖出飞白，末端裂成三滴。"
PLAN = {
    "裂风": {"试写": {"甲": "烟团抵住檐底，两翼挤出。", "乙": WIND}, "自创": "乙", "入选": "乙",
           "落点": {"0-1s": ["贴地倒卷", "露出一道脚印"]}},
    "换印": {"试写": {"甲": INK, "乙": "印角先褪白，墨线沿掌纹回流。"}, "自创": "乙", "入选": "甲",
           "落点": {"1-3s": ["拖出飞白", "裂成三滴"]}},
}
BODY = f"""【全局画风】手绘水墨。
【角色】持印人。
【时间码分镜】
0-1s｜{WIND}
1-3s｜{INK}
【原生声效】全程无声。
【画面约束】单幅。"""


class FxStudy(unittest.TestCase):
    def write(self, name, data):
        text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
        (self.cwd / name).write_text(text, encoding="utf-8")
        return name

    def cli(self, *args, error=None, script="fx_study.py"):
        p = subprocess.run([sys.executable, "-I", "-B", ROOT / "scripts" / script, *args],
                           cwd=self.cwd, text=True, capture_output=True)
        self.assertEqual(p.returncode, int(error is not None), p.stdout + p.stderr)
        if error is None:
            return json.loads(p.stdout)
        self.assertNotIn("Traceback", p.stderr)
        self.assertIn(error, p.stderr)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.plan = copy.deepcopy(PLAN)
        self.hits = self.cli("lookup", self.write("moves", MOVES), "--out", "hits")

    def check(self, body=BODY, mode="timed", objects=None, error=None, hits="hits"):
        flags = ("--object-review", self.write("objects", objects)) if objects is not None else ()
        return self.cli("check", hits, self.write("plan", self.plan), self.write("draft", body),
                        "--mode", mode, *flags, error=error)

    def test_each_move_quotes_both_books_and_output_is_exclusive(self):
        self.assertEqual(self.hits.keys(), MOVES.keys())
        for name, row in self.hits.items():
            self.assertEqual(row["检索词"], MOVES[name])
            self.assertEqual(set(row["出处"]), {"effects-animation.md", "nuclear-lexicon-2d-25d.md"})
            for book, entries in row["出处"].items():
                lines = (ROOT / "references" / book).read_text(encoding="utf-8").splitlines()
                self.assertTrue(entries)
                for item in entries:
                    self.assertEqual(item["原文"], lines[item["行"] - 1])
                    self.assertTrue(any(t in item["条目"] + item["原文"] for t in MOVES[name]))
        self.assertEqual(json.loads((self.cwd / "hits").read_text(encoding="utf-8")), self.hits)
        self.write("existing", "保留")
        self.cli("lookup", "moves", "--out", "existing", error="existing")
        self.assertEqual((self.cwd / "existing").read_text(encoding="utf-8"), "保留")

    def test_one_word_one_book_or_no_hits_can_still_be_compared(self):
        moves = {"裂风": ["桥本敬史"], "换印": ["原创的空心折墨"]}
        hits = self.cli("lookup", self.write("moves", moves), "--out", "partial")
        self.assertTrue(hits["裂风"]["出处"]["effects-animation.md"])
        self.assertFalse(hits["裂风"]["出处"]["nuclear-lexicon-2d-25d.md"])
        self.assertFalse(any(hits["换印"]["出处"].values()))
        self.assertEqual(self.check(hits="partial"), self.check(hits="-"))

    def test_no_lookup_checks_takes_but_never_swallows_invalid_records(self):
        self.write("hits", "null")
        self.check(error="检索结果")
        self.check(hits="-")
        self.check(BODY.replace(INK, ""), hits="-", error="换印")

    def test_old_literal_rankings_are_still_verified(self):
        moves = dict(MOVES, 换印=["whip pan", "烟尘"])
        hits = self.cli("lookup", self.write("moves", moves))
        old = self.cli("lookup", self.write("moves", {"换印": ["烟尘"]}))["换印"]["出处"]
        self.assertNotEqual(hits["换印"]["出处"], old)
        hits["换印"]["出处"] = old
        self.write("hits", hits)
        self.check()
        old["effects-animation.md"][0]["原文"] += "篡改"
        self.write("hits", hits)
        self.check(error="换印")

    def test_either_choice_can_win(self):
        result = self.check()
        self.assertIn("需人工复核", result)
        self.assertEqual(result["逐招"], {k: {"方案数": 2, "入选": r["入选"], "落点": r["落点"]}
                                        for k, r in PLAN.items()})

    def test_missing_lookup_or_study_and_stale_evidence(self):
        self.write("hits", {"裂风": self.hits["裂风"]})
        self.check(error="换印")
        self.write("hits", self.hits)
        removed = self.plan.pop("换印")
        self.check(error="换印")
        self.plan["换印"] = removed
        self.hits["换印"]["出处"].clear()
        self.write("hits", self.hits)
        self.check(error="换印")

    def test_variants_must_be_distinct_and_identifiable(self):
        row = self.plan["换印"]
        row["自创"] = "甲"
        for variants, reason in (({"甲": INK}, "不同"), ({"甲": INK, "乙": INK.replace("，", "！ ")}, "不同"),
                                 ({"甲": INK, "乙": INK + "镜头推近。"}, "区分")):
            row["试写"] = variants
            self.check(error=reason)
        row.update(PLAN["换印"])
        for field in ("入选", "自创"):
            row[field] = "丙"
            self.check(error=field)
            row[field] = PLAN["换印"][field]

    def test_winner_and_shot_must_both_contain_ordered_positive_evidence(self):
        for replacement in ("末端裂成三滴，再拖出飞白。", "不要拖出飞白，末端裂成三滴。"):
            self.check(BODY.replace(INK, replacement), error="换印")
        self.check(BODY.replace(INK, "").replace(WIND, WIND + INK), error="换印")
        self.check(BODY.replace(INK, "").replace("手绘水墨。", INK).replace("全程无声。", INK), error="换印")
        self.plan["换印"]["入选"] = "乙"
        self.check(error="入选案")

    def test_two_shots_in_one_window(self):
        body = BODY.replace("0-1s", "0-3s").replace("\n1-3s｜", "")
        second = {"起句": "墨浪", "特效/墨浪": ["墨浪", "拖出飞白", "裂成三滴"]}
        objects = {"分镜": {"0-3s": [{"特效/烟瓣": ["烟瓣", "贴地倒卷", "露出一道脚印"]}, second]}}
        for i, row in enumerate(self.plan.values(), 1):
            row["落点"] = {f"0-3s 第{i}镜": row["落点"].popitem()[1]}
        self.check(body, objects=objects)
        second["起句"] = "末端"
        self.check(body, objects=objects, error="换印")
        second["起句"] = "无此句"
        self.check(body, objects=objects, error="同窗换镜")

    def test_json_action_values_only(self):
        shot = dict(time="1-3s", camera=INK, action_chain={"变化": ["拖出飞白", "裂成三滴"]})
        doc = dict(shots=[dict(time="0-1s", action_chain=WIND), shot], audio=INK)
        self.check(doc, "json")
        shot["action_chain"] = {"拖出飞白": "裂成三滴"}
        self.check(doc, "json", error="换印")

    def test_malformed_inputs(self):
        for bad in ([], ["烟尘", "烟尘"], ["烟尘", {}], None):
            self.cli("lookup", self.write("bad", {"裂风": bad}), error="裂风")
        self.check({"shots": {}}, "json", error="shots")
        self.check({"shots": [None]}, "json", error="shots")
        self.check(objects="null", error="逐对象记录")
        self.check(BODY.replace("1-3s", "0-1s"), error="重复镜次")
        self.plan = '{"换印":{},"换印":{}}'
        self.check(error="重复键")

    def test_two_established_techniques_no_original_quota(self):
        for row in self.plan.values():
            row.pop("自创")
        main = "一拳正中盾心，金田闪光，盾手停在台沿。"
        other = main.replace("金田闪光", "黑白反相冲击帧")
        row = self.plan["裂风"]
        row.update(试写={"甲": main, "乙": other}, 入选="甲", 落点={"0-1s": ["金田闪光"]})
        draft = BODY.replace(WIND, main)
        self.assertEqual(self.check(draft)["逐招"]["裂风"]["入选"], "甲")
        self.check(draft.replace(main, other), error="裂风")
        row["落点"]["0-1s"] = ["盾心"]
        self.check(draft, error="区分")
        for bad in ([], [""], ["金田闪光", "金田闪光"], "金田闪光"):
            row["落点"]["0-1s"] = bad
            self.check(draft, error="裂风")

    def test_selection_still_required_without_original(self):
        row = self.plan["换印"]
        row.pop("自创")
        row.pop("入选")
        self.check(error="入选")
        row["入选"] = "甲"
        row["自创"] = None
        self.check(error="自创")

    def test_documented_study(self):
        import re
        doc = (ROOT / "references/fx-study-tools.md").read_text(encoding="utf-8")
        moves, takes = re.findall(r"```json\n(.*?)\n```", doc, re.S)
        shot = re.search(r"```text\n(.*?)\n```", doc, re.S)[1]
        self.cli("lookup", self.write("moves", moves), "--out", "demo")
        out = self.cli("check", "demo", self.write("takes", takes),
                       self.write("shot", shot), "--mode", "timed")
        self.assertEqual(out["逐招"]["移震"]["入选"], "乙")

    def test_legacy_checker_still_accepts_a_plain_brief(self):
        brief = self.write("brief", {"先后": ["贴地倒卷", "拖出飞白"]})
        result = self.cli(self.write("draft", BODY), "--mode", "timed", "--legacy-layout", "--duration", "3",
                          "--brief", brief, script="check_kling45_anime_prompt.py")
        self.assertNotIn("同镜", result["stats"]["brief_review"])

    def test_story_fx_quotes_exclude_settings(self):
        for index, move in enumerate(self.plan.values(), 1):
            move["落点"] = {f"#{index}": next(iter(move["落点"].values()))}
        setup = f"【整体画面风格】\n手绘。\n【动画与表演】\n{INK}\n【声音设计】\n全程无声。\n【剧情】\n"
        self.check(setup + f"第一幕｜起风\n{WIND}\n\n{INK}", mode="story")
        self.check(setup + f"{WIND}\n\n持印人后退。", mode="story", error="未在对应动作原文")
        self.check(setup + f"CUT 01｜00–01s\n{WIND}\n\n{INK}", mode="story", error="CUT")


if __name__ == "__main__":
    unittest.main()
