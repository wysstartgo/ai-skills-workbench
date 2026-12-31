"""Cross-check story routing, independent plans and capture timing."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from director7 import compose, graph_html, graph_plan, infer, inject, route, shots
from factory import fingerprint
from genres import GENRES, plan_scenario

class Direction(unittest.TestCase):
    def test_select_by_action(self):
        for text,kind in [('《机械蛾》给果园浇灌','garden'),('格挡','duel'),('绕礁换道','slalom'),('收翼','flight')]:
            self.assertEqual(infer(text),kind)
        for text in ['《果园》停桨寻找倒影','格挡并浇灌','']:
            with self.assertRaises(ValueError):infer(text)

    def test_contrasting_prompts(self):
        a,b=[compose('《同名》机械蛾'+s) for s in ('展翅接住星火','惧光竞速')]
        self.assertNotEqual(a['levels'],b['levels'])
        self.assertGreater(b['speed'],a['speed'])
        for l,r in zip(route(a)['routes'],route(b)['routes']):
            for x,y in zip(l['path'],r['path']):
                self.assertNotEqual(x['fold'],y['fold'])

    def test_varied_puzzles(self):
        for kind in GENRES:
            b=compose('《雪原》挑战',kind,9)
            self.assertEqual(len(set(str(l['sequence']) for l in b['levels'])),9)
            self.assertTrue(all(r['differentInputs'] and r['failure'] for r in plan_scenario(b)['routes']))

    def test_timing(self):
        b=compose('机械蛾展翅')
        movie=shots(b)
        for x,y in zip(movie,movie[1:]):
            self.assertEqual(x['end'],y['first'])
            self.assertLessEqual(x['finish'],y['start'])
        self.assertEqual(movie[-1]['end'],864)
        for s in movie:
            for cue in s['cues']:
                self.assertTrue(s['first']<=cue['frame']<s['end'])
        for change in ({'x':9},{'d':0},{'kind':'invalid'}):
            b=compose('机械蛾')
            b['levels'][0]['events'][0].update(change)
            with self.assertRaises(ValueError):route(b)

    def test_new_rules(self):
        graph={'port':dict(values=[0],moves=['low','high','lost']),
               'low':dict(values=[1],moves=['lost','dawn','port']),
               'high':dict(values=[2],moves=['dawn','port','lost']),
               'lost':dict(values=[3],result='lost'),'dawn':dict(values=[4],result='won')}
        b=dict(levels=[dict(states=graph,initial='port')],title='《折光》')
        plan=graph_plan(b)['routes'][0]
        self.assertNotEqual(plan['path'],plan['alternative'])
        self.assertEqual(plan['failure'][0]['values'],[3])
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);(d/'src').mkdir()
            (d/'src/play.js').write_text('void 0')
            (d/'src/shell.html').write_text('/*KIT*/const b=/*DATA*/;/*PLAY*/')
            self.assertNotIn('"states"',graph_html(b,d,[],d/'score.mp3'))
            sig=fingerprint(d,[],d/'score.mp3')
            (d/'effects.mp3').write_bytes(b'test fixture')
            self.assertNotEqual(sig,fingerprint(d,[],d/'score.mp3'))
        graph['dawn']['result']='lost'
        with self.assertRaises(ValueError):graph_plan(b)

    def test_shell_safety(self):
        with self.assertRaises(ValueError):inject('/*KIT*//*KIT*/',dict(KIT='x'))
        self.assertNotIn('</script',inject('/*DATA*/',dict(DATA='</ScRiPt>')).lower())
