"""Adversarial tests for source choice, real time boundaries and false confidence."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts/scene_replay.py"


class Replay(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="扩写 ")
        self.addCleanup(tmp.cleanup)
        self.place = Path(tmp.name)
        self.doc = self.place / "slot.json"

    def save(self, name, obj):
        f = self.place / name
        f.write_text(json.dumps(obj, ensure_ascii=False) if not isinstance(obj,str) else obj, encoding="utf-8")
        return f

    def run_cli(self, *args, text="", fail=False):
        p = subprocess.run([sys.executable, "-I", "-S", "-B", str(TOOL), *map(str,args)],
                           cwd=self.place, text=True, input=text, capture_output=True)
        self.assertEqual(p.returncode, 2 if fail else 0, p.stderr + p.stdout)
        self.assertNotIn("Traceback", p.stderr)
        if not fail:
            return json.loads(p.stdout)

    def reserve(self, raw="0-2s｜起身。\n2-5s｜回头。", *options):
        return self.run_cli("reserve","-","--duration",24,"--out",self.doc,*options,text=raw)

    def test_selected_scene_preserves_length_and_excludes_other(self):
        case = self.save("pick.json", {"selected":"C","treatment":"守门｜开门｜回望",
                                     "finalists":{"A":"被淘汰的一幕", "C":"门开了，闩垂下。"}})
        slot = self.reserve("0-2.5s｜起身。\n2.5–5s｜回头。","--at","7.5","--source",case)
        self.assertEqual(slot["core"], ["7.5-10s｜起身。","10-12.5s｜回头。"])
        self.assertEqual(slot["source"]["excerpt"], "门开了，闩垂下。")
        self.assertNotIn("被淘汰", json.dumps(slot,ensure_ascii=False))
        self.assertEqual([slot[k] for k in ["before_seconds","core_seconds","after_seconds"]],
                         ["7.5","5","11.5"])
        self.run_cli("reserve","-","--duration",24,"--out",self.doc,text="0-5s｜别覆盖",fail=True)
        self.assertEqual(json.loads(self.doc.read_text(encoding="utf-8")),slot)

    def test_bad_ranges_and_mismatched_choice(self):
        for bad in ("0-2s｜\n2-3s｜结束","2-4s｜静。\n3-5s｜重叠。","0-1s｜停。\n2-3s｜空。",
                    "9-8s｜倒转。","23-25s｜太长。","0-0s｜无时长。","一段无时间码的短稿"):
            self.run_cli("reserve","-","--duration",24,text=bad,fail=True)
        for bad in ("-1", "20", "NaN", "Infinity"):
            self.run_cli("reserve","-","--duration",24,"--at",bad,text="0-5s｜短稿。",fail=True)
        f = self.save("wrong.json", {"selected":"A","treatment":"甲","finalists":{"B":"乙"}})
        self.run_cli("reserve","-","--duration",24,"--source",f,text="0-3s｜测试。",fail=True)

    def test_first_and_last_are_not_forced_into_the_middle(self):
        for at in [0,40]:
            slot = self.run_cli("reserve","-","--duration",45,"--at",at,text="0-5s｜停手。")
            f = self.save("note.json", slot)
            reply = self.run_cli("review",f,"-",text="0-5s｜停手。\n5-40s｜一阵风。\n40-45s｜停手。")
            self.assertEqual(bool(reply["lead_in"]),at==40)
            self.assertEqual(bool(reply["lead_out"]),at==0)
            self.assertEqual(reply["reserved"],reply["on_screen"])

    def test_neighbors_cues_and_audio_separate(self):
        self.reserve("10-13s｜翻转。\n13-15s｜停。")
        body = """【角色与空间】蓝纸。
【时间码分镜】
0-7s｜阴影。
7-10s｜她提起画框。
10-15s｜画框翻转。
一滴黑墨沿画框边淌下。
15-18s｜黑墨落地。
18-24s｜灯灭。
【原生声效】木响。
【画面约束】蓝纸完整。"""
        out = self.run_cli("review",self.doc,"-","--cue","画框","--cue","木响","--cue","蓝纸","--cue","黑墨",text=body)
        self.assertEqual(out["mentions"]["画框"]["before"],["7-10s"])
        self.assertEqual(out["mentions"]["黑墨"]["after"],["15-18s"])
        self.assertEqual(out["mentions"]["黑墨"]["inside"],["10-15s"])
        self.assertTrue(out["mentions"]["木响"]["audio_text"])
        self.assertFalse(out["mentions"]["蓝纸"]["inside"])
        self.assertEqual(out["lead_out"],["15-18s｜黑墨落地。"])
        self.assertEqual(out["lead_in"],["7-10s｜她提起画框。"])
        self.assertTrue(out["notes"])

    def test_json_and_deliberate_loss(self):
        self.reserve("0-5s｜她折起扇子。","--at",12)
        doc={"shots":[{"time":"0-13s","camera":"定机","action_chain":["风吹"]},
                      {"time":"13-24s","camera":"低机位","action_chain":["灯熄"]}],
             "audio":{"bg":"纸响"}}
        out=self.run_cli("review",self.doc,"-","--cue","扇子",text=json.dumps(doc))
        self.assertTrue(out["timeline_ok"])
        self.assertEqual(len(out["on_screen"]),2)
        self.assertFalse(out["mentions"]["扇子"]["inside"])
        self.assertEqual(out["audio"],"纸响")
        self.assertGreaterEqual(len(out["notes"]),2)
        self.assertNotIn("quality",out)
        doc["shots"][1]["time"]="14-24s"
        self.run_cli("review",self.doc,"-",text=json.dumps(doc),fail=True)

    def test_shortened_or_corrupt_plan_is_rejected(self):
        plan = self.reserve()
        self.run_cli("review",self.doc,"-",text="0-23s｜少一秒。",fail=True)
        plan["after_seconds"]="NaN"
        self.run_cli("review",self.save("bad.json",plan),"-",text="0-24s｜全片。",fail=True)
        self.run_cli("review",self.save("bad.json",[]),"-",text="0-24s｜全片。",fail=True)

    def test_plain_source_already_chosen(self):
        f=self.save("brief.txt","影子比人先消失。")
        out=self.reserve("3-8s｜消失。","--source",f)
        self.assertEqual(out["source"],{"excerpt":"影子比人先消失。"})
        self.assertEqual(out["before_seconds"],"3")
        self.assertEqual(out["after_seconds"],"16")
