"""Story events are neither settings nor promised shots."""
import json
from pathlib import Path
import tempfile
import unittest

from test_shot_trace import check

OPENING = "师傅抬手，压住纸角，松开。"
RESULT = "徒弟扭头，捂住嘴，肩膀抖动。"
TEXT = f"""【整体画面风格】
旧纸上墨线平涂。
【人物形象锁定】
宽肩师傅蓄短须，瘦徒弟穿蓝褂。
【动画与表演】
师傅动作慢半拍。
【摄影与空间】
左边是窗。
【声音设计】
无配乐，发条轻响。
【剧情】
{OPENING}

{RESULT}
【连续性与禁项】
保留短须。"""


class Story(unittest.TestCase):
    def run_check(self, text, *args, error=False, **files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, obj in files.items():
                p = Path(tmp) / (name + ".json")
                p.write_text(json.dumps(obj), encoding="utf-8")
                args += ("--" + name.replace("_", "-"), str(p))
            out = check(text, "story", *args, duration=6, final=True)
        self.assertEqual(out.returncode, int(error), out.stderr + out.stdout)
        return json.loads(out.stdout)

    def test_untimed_and_coarse_acts(self):
        for a, b in [("", ""), ("第一幕｜修理", "第二幕｜偷笑"),
                     ("第一幕｜00–04s｜修理", "第二幕｜04–06s｜偷笑")]:
            s = TEXT.replace(OPENING, a+"\n"+OPENING).replace(RESULT, b+"\n"+RESULT)
            stats = self.run_check(s, "--trace", "偷笑", "--trace", "徒弟", "--trace", "短须")["stats"]
            self.assertEqual(stats["shot_trace"], {"偷笑": [], "徒弟": ["#2"], "短须": []})
            self.assertEqual(stats["story"]["events"], 2)
            self.assertEqual(stats["story"]["acts"], 2 if a else 0)
            self.assertNotIn("timecode_segments", stats)

    def test_minimum_and_structure(self):
        self.run_check("【整体画面风格】\n水墨。\n【动画与表演】\n雪花轻飘。\n【声音设计】\n全程无声。\n【剧情】\n雪盖住河岸。")
        for s in ("", TEXT.replace("【剧情】", "【剧情】\n【剧情】"),
                  TEXT.replace("【剧情】", "【镜头】"), TEXT.replace("【剧情】\n", "【剧情】"),
                  TEXT.replace("师傅动作慢半拍。", ""), TEXT.replace(OPENING, "").replace(RESULT, ""),
                  TEXT.replace("【声音设计】", "【声音设计】\n【连续性与禁项】")):
            self.run_check(s, error=True)

    def test_story_front_matter_is_open(self):
        self.run_check("【剧情】\n他眨了眨眼。无配乐。")
        self.run_check(TEXT.replace("【摄影与空间】", "【镜头】"))
        self.run_check("【Cut-out animation】\n剪纸边缘毛糙。\n【剧情】\n鸟掠过树冠。无配乐。")
        self.run_check("她抬头看见【营业中】，笑了。无配乐。")
        self.run_check("【剧情】\n她笑了。【禁项】闭眼。", error=True)
        setup = """【配乐与声音】
无配乐，袖口擦响。
【面部表演】
嘴角先绷紧。
【极致橡胶动画与人物动态】
宽肩师傅压低重心，帽子迟半拍落下。
【摄影机与运镜】
沿桌沿横移。
【盐粒结晶的毛边】
水彩留白。
【剧情】
0–3s｜手的回声
师傅抬手。

纸角微颤。
3–6s｜松口气
徒弟转身。
【连续性与负面约束】
不让帽子掉下。"""
        data = self.run_check(setup, "--trace", "手的回声", "--trace", "微颤", "--trace", "帽子",
                              "--trace", "嘴角", "--trace", "掉下",
                              brief={"画风": ["水彩留白"], "声音": ["袖口擦响"],
                                     "首拍": ["师傅抬手"], "先后": ["微颤", "徒弟转身"]})
        self.assertEqual(data["stats"]["shot_trace"],
                         {"手的回声": [], "微颤": ["#1"], "帽子": [], "嘴角": [], "掉下": []})
        self.run_check(setup.replace("无配乐，", "背景音乐持续，"), error=True)
        self.run_check(setup.replace("师傅抬手。\n\n纸角微颤。", ""), error=True)
        self.run_check(setup.replace("徒弟转身。", ""), error=True)
        self.run_check(setup.replace("【连续性与负面约束】", "【运镜】"), error=True)

    def test_merged_split_and_custom_setup(self):
        for prefix in ("【画风、角色和声音】\n墨线，师傅蓄短须。无配乐。",
                       "【风格】\n灰纸。\n【作画】\n墨线。\n【Foley】\n无配乐。",
                       "【画风】\n灰纸。\n【声音】\n雨声。\n【材质】\n墨线。\n【檐下的雨】\n无配乐。",
                       "【冬晨的纸铺】\n墨线。无配乐。"):
            self.run_check(prefix + "\n【剧情】\n纸角微颤。", brief={"画风": ["墨线"], "声音": ["无配乐"]})

    def test_continuity_directions_are_checked_but_never_used_as_actions(self):
        text = TEXT.replace("无配乐，", "").replace("保留短须。", "全程无配乐。保留短须。")
        self.assertFalse(self.run_check(text, "--locked-frame")["warnings"])
        self.run_check(text.replace("全程无配乐", "背景音乐持续全片"), error=True)
        self.run_check(text + "镜头持续推进。", "--locked-frame", error=True)
        self.run_check(text + "再抬手。", brief={"先后": ["捂住嘴", "再抬手"]}, error=True)
        self.run_check(text + "\n【禁项】\n背景音乐、切镜、跟拍。", "--locked-frame")

    def test_no_cut_or_missing_act_body(self):
        for line in ("CUT 01｜00–06s", "CUT 1", "镜头01：", "0-5s｜跳起", "00:01—00:06｜答话",
                     "0–6秒 切近景", "第一幕｜00–03s｜开头", "第一幕｜抬手\n第二幕｜偷笑",
                     "第一幕｜00–02s｜看\n抬手。\n第二幕｜03–06s｜笑",
                     "第一幕｜抬手\n抬手。\n第二幕｜02–06s｜笑"):
            with self.subTest(line=line):
                self.run_check(TEXT.replace(OPENING, line+"\n"+OPENING), error=True)

    def test_setup_prohibitions_and_act_titles_are_not_actions(self):
        self.run_check(TEXT, brief={"画风": ["墨线"], "声音": ["发条轻响"],
                                    "首拍": ["师傅抬手"], "先后": ["压住纸角", "捂住嘴"]})
        for bad in ({"画风": ["发条"]}, {"声音": ["墨线"]}, {"首拍": ["宽肩"]},
                    {"先后": ["短须", "松开"]}, {"首拍": ["修理"]}, {"先后": ["松开", "保留短须"]}):
            self.run_check(TEXT.replace(OPENING, "第一幕｜修理\n"+OPENING), error=True, brief=bad)

    def test_object_evidence_and_scope(self):
        plan = {"首帧": [], "新登场": {}, "分镜": {
            "#1": {"角色/师傅": ["师傅抬手", "压住纸角", "松开"]},
            "#2": {"角色/徒弟": ["徒弟扭头", "捂住嘴", "肩膀抖动"]}}}
        r = self.run_check(TEXT, object_review=plan, brief={"同镜": {"按纸": ["师傅抬手", "松开"]}})
        self.assertIn("不能证明同镜", r["stats"]["brief_review"]["同镜范围"])
        self.run_check(TEXT.replace(OPENING, "他顿住。").replace("宽肩", OPENING+"宽肩"),
                       error=True, object_review=plan)

    def test_story_embedded_evidence_ignores_titles_and_prohibitions(self):
        embedded = "00:00—00:06｜风声\n木刻夜景。远处一声桨响。不配乐。"
        for lead in ("", "【剧情】\n", "【摄影与空间】\n固定远景。\n【剧情】\n"):
            out = self.run_check(lead + embedded, "--scene-type", "drama",
                                 brief={"画风": ["木刻"], "声音": ["桨响"]})
            self.assertTrue(out["lint"]["passed"], out)
            self.run_check(lead + embedded, brief={"声音": ["风声"]}, error=True)
        self.run_check("【剧情】\n" + embedded + "\n【禁项】\n禁止掌声。",
                       brief={"声音": ["掌声"]}, error=True)
        self.run_check(embedded + "随后配乐响起。", error=True)
        out = self.run_check(embedded.replace("远处一声桨响。", ""), "--scene-type", "drama")
        self.assertTrue(any("场景声" in w for w in out["warnings"]))

    def test_common_guards(self):
        self.run_check(TEXT, "--avoid-name", "师傅", error=True)
        self.run_check(TEXT.replace("无配乐", "背景音乐"), error=True)
        self.run_check(TEXT.replace("旧纸上", "从提供的首帧开始。"), "--input-mode", "text", error=True)
        self.assertEqual(self.run_check(TEXT, "--combat")["lint"]["scope"], "combat-text")
        r = self.run_check(TEXT, "--combat", "--deep-review", error=True)
        self.assertIn("--brief", str(r["errors"]))

    def test_story_guide_and_timed_variant(self):
        guide = (Path(__file__).resolve().parents[1] / "references/story-flow.md").read_text(encoding="utf-8")
        sample = guide.split("```text\n")[1].split("```")[0]
        r = check(sample, "story", "--scene-type", "drama", "--input-mode", "text",
                  "--trace", "从指缝间", "--trace", "一对薄尾鳍", "--trace", "鱼掉。", duration=15, final=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        stats = json.loads(r.stdout)["stats"]
        self.assertEqual(stats["story"]["event_spans"], [[0,3.5],[3.5,6],[6,9],[9,12],[12,15]])
        self.assertEqual(stats["shot_trace"], {"从指缝间": ["#3"], "一对薄尾鳍": [], "鱼掉。": ["#5"]})

    def test_event_window_is_not_a_cut(self):
        for title in ("0-6s｜跳起", "00:00—00:06｜答话"):
            data = self.run_check(TEXT.replace(OPENING, title+"\n"+OPENING),
                                  "--trace", "跳起", "--trace", "捂住嘴",
                                  brief={"首拍": ["师傅抬手"], "先后": ["松开", "捂住嘴"]})
            self.assertEqual(data["stats"]["shot_trace"], {"跳起": [], "捂住嘴": ["#1"]})
            self.assertEqual(data["stats"]["story"]["event_spans"], [[0,6]])

    def test_one_public_story_mode(self):
        import subprocess, sys
        for script, args in (("check_kling45_anime_prompt.py", []), ("fx_study.py", ["check"])):
            p = Path(__file__).resolve().parents[1]/"scripts"/script
            help_text = subprocess.check_output([sys.executable, "-B", p, *args, "--help"], text=True)
            self.assertNotIn(",free,", help_text)
            self.assertIn("story", help_text)
        for mode in ("free", "story"):
            r = check("师徒收伞。\n\n伙计笑出了声。全程无声。", mode, "--trace", "笑出了声", final=True)
            self.assertEqual(r.returncode, 0, r.stderr+r.stdout)
            result = json.loads(r.stdout)["stats"]
            self.assertEqual(result["mode"], "story")
            self.assertEqual(result["shot_trace"]["笑出了声"], ["#2"])
