"""End-to-end round trips from clean, synthetic version archives; no model calls."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from test_combat_regression import TEMPLATE, SCRIPT, write

TRIAL = SCRIPT.with_name("combat_trial.py")


class Trial(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.work, self.saved = self.base/"workspace", self.base/"review"
        self.src = self.base/"items.json"
        self.tasks = {n:dict(title=n,body=f"45 秒，场地 {n}") for n in ["01","02","03"]}
        write(self.src,self.tasks)
        self.archives = []
        for i in (1,2):
            path = self.base/f"{i}.zip"
            with zipfile.ZipFile(path,"w") as z:
                z.writestr("kling45-anime-director/SKILL.md", f'---\nmetadata:\n  version: "{i}.9.8"\n---')
            self.archives.append(path)

    def cli(self,stage,ok=True):
        args = [*self.archives,self.src] if stage=="prepare" else []
        r = subprocess.run([sys.executable,"-IB",TRIAL,stage,self.work,self.saved,*args],
                           text=True,capture_output=True)
        self.assertEqual(r.returncode,0 if ok else 2,r.stdout+r.stderr)

    def fill(self):
        self.cli("prepare")
        for d in self.work.glob("writer-*"):
            write(d/"answer.txt",TEMPLATE.format(quote="出招"+d.name[-1]))

    def test_trial_and_swapped_readers(self):
        self.fill()
        self.cli("seal")
        for t in self.tasks:
            dirs = [self.work/f"judge-{t}-{j}" for j in (1,2)]
            self.assertEqual((dirs[0]/"甲.txt").read_bytes(),(dirs[1]/"乙.txt").read_bytes())
            for d in dirs:
                self.assertFalse((d/"key.json").exists())
                obj = json.loads((d/"格式.json").read_text())
                for a in obj:
                    q = (d/f"{a}.txt").read_text().split("00–04.5s\n")[1].splitlines()[0]
                    for score in obj[a].values():
                        score.update(分=7,原文=q,判断="动作交接可见")
                write(d/"评分.json",obj)
        self.cli("collect")
        output = subprocess.check_output([sys.executable,"-IB",SCRIPT,self.saved],text=True)
        self.assertEqual(json.loads(output)["grand"],{"v1.9.8":210,"v2.9.8":210})

    def test_refuse_overwrite_or_incomplete_timeline(self):
        self.fill()
        self.cli("prepare",False)
        write(self.work/"writer-02-1/answer.txt",TEMPLATE.format(quote="出招").replace("45s","43s"))
        self.cli("seal",False)
        self.assertFalse((self.saved/"01_测试设计/封稿摘要.json").exists())

    def test_failed_review_does_not_unblind(self):
        self.fill()
        self.cli("seal")
        self.cli("collect",False)
        self.assertFalse((self.saved/"04_盲评/key.json").exists())

    def test_wrong_archive_root(self):
        with zipfile.ZipFile(self.archives[0],"a") as z:
            z.writestr("outside/extra.txt","extra")
        self.cli("prepare",False)
        self.assertFalse(self.work.exists())
