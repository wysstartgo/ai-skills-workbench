"""Portable synthetic dossiers. The test runner needs neither an archive nor network access."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/combat_regression.py"
VERSIONS = ("v8.2.7", "v11.0.0")
DIMENSIONS = ("技能设计", "连续攻防", "二维作画", "极限运镜", "打击反馈")
TEMPLATE = """【01｜全局画风锁定】
纸上
【02｜角色与素材锁定】
两道影子
【03｜场景与空间锁定】
桥头
【04｜色彩与光影设计】
黑白
【05｜动作与战斗演出】
推挤
【06｜特效美术设计】
雨
【07｜分镜时间轴】
CUT 01｜00–04.5s
{quote}
CUT 02｜04.5–45s
影子散开。
【08｜声音设计】
雨声
【09｜连续性与负面约束】
无字
"""


def write(path, data):
    if not isinstance(data, str):
        data = json.dumps(data, ensure_ascii=False)
    path.write_text(data, encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CombatRegression(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.setup, self.drafts, self.review = (self.root / p for p in ("01_测试设计", "02_匿名稿", "04_盲评"))
        for p in (self.setup, self.drafts, self.review):
            p.mkdir()
        self.fixture()

    def fixture(self, count=3, template=TEMPLATE, tie=False):
        tasks, key, seals = {}, {}, {}
        for i in range(count):
            t = f"{i+1:02d}"
            tasks[t] = {"title": f"桥{i}", "body": f"桥{i}上的对决"}
            order = "甲乙" if i % 2 else "乙甲"
            key[t] = {v: {"side": side} for v, side in zip(VERSIONS, order)}
            quotes = [f"桥{i}上向{way}移步" for way in "左右"]
            seals[t] = {s: write(self.drafts / f"{t}-{s}.txt", template.format(quote=q))
                        for s, q in zip(order, quotes)}
            # First version wins only the first round, by enough to win overall.
            points = [(8, 9), (10, 0)] if i == 0 else [(8, 9), (8, 9)]
            for reviewer, scores in enumerate(points, 1):
                labels = order if reviewer == 1 else order[::-1]
                raw = {s: {d: {"分": 5 if tie else n, "镜号": "01", "原文": q, "判断": "可读"}
                           for d in DIMENSIONS} for s, n, q in zip(labels, scores, quotes)}
                write(self.review / f"{t}-评审{reviewer}.json", raw)
        write(self.setup / "封稿摘要.json", seals)
        registry = {name: write(self.setup / name, data) for name, data in (
            ("三道委托.json", tasks), ("源包摘要.json", {v: {"archive": v} for v in VERSIONS}),
            ("盲评标准.md", "五项等权"), ("作者条件.txt", "独立完成"))}
        registry["key.json"] = write(self.review / "key.json", {"tasks": key})
        write(self.setup / "预登记.json", registry)

    def invoke(self, ok=True):
        run = subprocess.run([sys.executable, "-IB", str(SCRIPT), str(self.root)],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0 if ok else 1, run.stderr or run.stdout)
        data = json.loads(run.stdout)
        self.assertIs(data["ok"], ok)
        return data

    def test_reverse_both_orders_and_sum_instead_of_voting(self):
        write(self.review / "解盲汇总.json", "此文件故意损坏")
        write(self.review / "复算.py", "raise RuntimeError()")
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        data = self.invoke()
        a, b = VERSIONS
        self.assertEqual(data["cases"]["01"]["panels"][1]["original_order"], {"甲": a, "乙": b})
        self.assertEqual(data["cases"]["02"]["sums"], {a: 80, b: 90})
        self.assertEqual(data["disagreement"], ["01"])
        self.assertEqual(data["cases"]["01"]["dimension_disagreement"], list(DIMENSIONS))
        self.assertEqual(data["total"][a], dict.fromkeys(DIMENSIONS, 50))
        self.assertEqual(data["grand"], {a: 250, b: 225})
        self.assertEqual(data["winner"], a)
        self.assertEqual(data["votes"], {a: 1, b: 5})
        self.assertEqual(data["checked"], 60)
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_tie_and_variable_count(self):
        self.fixture(count=4, tie=True)
        self.assertEqual(self.invoke()["votes"], {"平": 8})
        self.assertEqual(self.invoke()["winner"], "平")
        self.fixture(count=2)
        self.invoke(False)

    def test_resealed_broken_structure(self):
        for old, new in (("04.5–45", "05–45"), ("04.5–45", "04–45"),
                         ("45s", "44s"), ("CUT 02", "CUT 03"), ("【08｜声音设计】", ""),
                         ("影子散开。", ""), ("雨声", "CUT 03｜45–46s\n雨声")):
            with self.subTest(old=old, new=new):
                self.fixture(template=TEMPLATE.replace(old, new))
                self.invoke(False)

    def test_corrupt_ratings(self):
        path = self.review / "01-评审2.json"
        for field, value in (("原文", "捏造"), ("镜号", "02"), ("分", -1), ("分", 11),
                             ("分", True), ("分", 8.0), ("判断", "")):
            with self.subTest(field=field, value=value):
                self.fixture()
                raw = json.loads(path.read_text(encoding="utf-8"))
                raw["甲"]["技能设计"][field] = value
                write(path, raw)
                self.invoke(False)
        self.fixture()
        write(path, (self.review / "01-评审1.json").read_bytes().decode())
        self.invoke(False)
        path.unlink()
        self.invoke(False)

    def test_duplicate_extra_or_incomplete_reviews(self):
        path = self.review / "03-评审1.json"
        text = path.read_text(encoding="utf-8")
        raw = json.loads(text)
        del raw["乙"]["极限运镜"]
        write(path, raw)
        self.invoke(False)
        write(path, '{"甲":{},' + text[1:])
        self.assertIn("重复", self.invoke(False)["error"])
        write(path, text)
        write(self.review / "03-评审3.json", text)
        self.invoke(False)

    def test_seal_and_preregistration(self):
        for path in (self.drafts / "02-乙.txt", self.review / "key.json", self.setup / "盲评标准.md"):
            with self.subTest(path=path):
                self.fixture()
                write(path, path.read_text(encoding="utf-8") + " ")
                self.assertIn("摘要", self.invoke(False)["error"])


if __name__ == "__main__":
    unittest.main()
