"""Contract tests. All review scores and records here are synthetic, in temporary folders."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from PIL import Image,ImageDraw
from factory import load,save,digest,verify,fingerprint
from gate5 import form,grade,run_gate,certificate_report,adjudicate
from genres import sample,GENRES
from cinematic import compare,VISUAL,CHECKS
from plan5 import plan,shots,A,game_html
from review_pack import prepare
from tripo_handoff import audit

class Plans(unittest.TestCase):
    def test_story_and_film(self):
        for seed in range(12):
            b=sample(GENRES[seed%3],'《远灯》'+str(seed),1+seed%9,A)
            paths=plan(b)['routes']
            movie=shots(paths,b['seconds'],b['genre'])
            self.assertEqual(movie[0]['first'],0)
            self.assertEqual(movie[-1]['end'],24*b['seconds'])
            self.assertTrue(all(x['end']==y['first'] for x,y in zip(movie,movie[1:])))
            self.assertLess(movie[-1]['triggers'][-1]['contact'],movie[-1]['end']-42)
            self.assertEqual(len([s for s in movie if s['final']]),len(paths))
            self.assertEqual(sum(len(s['keys']) for s in movie),sum(len(p['path']) for p in paths))
            self.assertEqual(b['title'],'远灯')
        with self.assertRaises(ValueError):shots(paths,3)

    def test_other_genres(self):
        for name in GENRES:
            b=sample(name,'《示例》',3,A)
            paths=plan(b)['routes']
            self.assertEqual(len(paths),3)
            for p,l in zip(paths,b['levels']):
                self.assertTrue(p['differentInputs'])
                self.assertTrue(p['failure'])
                self.assertEqual(len(p['path']),len(l['sequence']))
            b['levels'][0]['goal']=999
            with self.assertRaisesRegex(ValueError,'no won route'):plan(b)

    def test_storyboard_matches_input(self):
        for name in GENRES:
            b=sample(name,None,3,A)
            paths=plan(b)['routes']
            movie=shots(paths,b.get('seconds',30),name)
            for i,route in enumerate(paths):
                group=[s for s in movie if s['stage']==i]
                keys=[s['keys'][f] for s in group for f in sorted(s['keys'])]
                self.assertEqual(keys,[item['key'] for item in route['path']])
                for s in group:
                    self.assertTrue(0<=s['follow']<=1)
                    self.assertGreater(min(s['zoom'],s['endZoom']),0)
                    self.assertTrue(all(0<=k<s['end']-s['first'] for k in s['keys']))
                    for e in s['triggers']:
                        self.assertIn(e['frame']-s['first'],s['keys'])
                        self.assertLess(e['frame'],e['contact'])
                        self.assertLess(e['contact'],group[-1]['end'])

    def test_model_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            model=d/'example.glb'
            model.write_bytes(b'fixture')
            for g,r in [('slalom','boat'),('duel','fighter'),('duel','opponent'),('garden','mill')]:
                b=sample(g,None,1,A)
                self.assertIn('Zml4dHVyZQ==',game_html(b,d,[(r,model)],d/'score.mp3'))
                with self.assertRaisesRegex(ValueError,'role does not match'):
                    game_html(b,d,[('mill' if g!='garden' else 'boat',model)],d/'score.mp3')

    def test_custom_script_text_and_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for name in GENRES:
                b=sample(name,None,1,A)
                b['title']='</script><img src=x>'
                plan(b)
                html=game_html(b,d,[],d/'score.mp3')
                self.assertNotIn('</script><img',html)
                self.assertNotIn('data:audio/mpeg;base64',html)
                self.assertNotIn('/*PLAY*/',html)

    def test_tripo_chain(self):
        p={'generation':{'task':dict(status='success',task_type='text_to_model',model_ids=['a'])},
           'conversion':{'task':dict(status='success',task_type='export_model',task_id='b',export_id='c')},
           'download':{'export':dict(format='glb',source_model_id='a',task_id='b',export_id='c',download_url='private')}}
        with patch('tripo_handoff.validate',return_value=(None,dict(triangles=40,sha256='mock',extensions=[]))):
            self.assertNotIn('private',str(audit(Path('.'),'a.glb','mill',50,p)))
            for key in ('source_model_id','task_id','export_id','format'):
                bad=copy.deepcopy(p)
                bad['download']['export'][key]='wrong'
                with self.assertRaises(ValueError):audit(Path('.'),'a.glb','mill',50,bad)

class Gate(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p=p=Path(tmp.name).resolve()/'fixture'
        p.mkdir()
        save(p/'brief.json',{})
        self.d=d=p/'builds'/(fingerprint(p,[],p/'score.mp3')+'-play-test')
        (d/'captures').mkdir(parents=True)
        for f in ('game.zip','index.html','tested.json','plan.json'):(d/f).write_text('test fixture')
        save(d/'design.json',dict(reviewVersion=2))
        save(d/'pilot.json',dict(status='verified',issues=[],steps=3,assertions=['fixture'],levels=[
            dict(stage=0,steps=3,draws=1,triangles=1,ms95=10)]))
        save(d/'visual.json',dict(issues=[],warnings=[]))
        for i,k in enumerate(('level','moved')):
            im=Image.new('RGB',(480,270),'#182949')
            ImageDraw.Draw(im).rectangle((50+i*100,60,220+i*100,170),fill='gold')
            im.save(d/'captures'/(k+'-0.png'))
        save(d/'manifest.json',{str(f.relative_to(d)):digest(f) for f in d.rglob('*') if f.is_file()})
        save(p/'pipeline.json',dict(revision=d.name))
        save(p/'candidate.json',dict(build=d.name))
        (p/'reviews').mkdir()
        self.a=self.card('synthetic-A')
        self.b=self.card('synthetic-B')
        self.path=p/'reviews'/(d.name+'.json')
    def card(self,label):
        r=form(self.d)
        r.update(reviewer=label,playerExperience=label,deliveryChecked=True)
        for k,c in r['ratings'].items():
            c.update(observation=label+k,polish='fixture',score=9.5,
                     evidence=['pilot.json','captures/level-0.png','captures/moved-0.png'])
        return r
    def test_threshold_and_rollback_certificate(self):
        save(self.path,self.a)
        with self.assertRaises(FileNotFoundError):run_gate(self.p)
        self.b['ratings']['style']['score']=9.49
        self.assertEqual(str(grade(self.b['ratings'])),'9.499')
        save(self.path.with_suffix('.independent.json'),self.b)
        with self.assertRaisesRegex(ValueError,'Polish required'):run_gate(self.p)
        self.assertFalse((self.p/'current.json').exists())
        self.b['ratings']['style']['score']=9.5
        save(self.path.with_suffix('.independent.json'),self.b)
        run_gate(self.p)
        certificate=load(self.path.with_suffix('.passed.json'))
        self.assertTrue(certificate_report(self.p,self.d,certificate)['passed'])
        del certificate['independent']
        with self.assertRaises(ValueError):certificate_report(self.p,self.d,certificate)
    def cinematic_fixture(self,with_target=True):
        if with_target:
            im=Image.new('RGB',(480,270),'#183345')
            ImageDraw.Draw(im).ellipse((20,40,290,245),fill='orange')
            im.save(self.p/'art-target.png')
        new=self.d.with_name(fingerprint(self.p,[],self.p/'score.mp3')+'-play-test')
        if self.d!=new:self.d.rename(new)
        self.d=new
        save(new/'design.json',dict(reviewVersion=3))
        compare(self.p,new)
        save(new/'manifest.json',{str(f.relative_to(new)):digest(f) for f in new.rglob('*') if f.is_file() and f.name!='manifest.json'})
        save(self.p/'candidate.json',dict(build=new.name))
        save(self.p/'pipeline.json',dict(revision=new.name))
        self.a=self.card('synthetic-A')
        self.b=self.card('synthetic-B')
        for r in (self.a,self.b):
            r['cinematic']={k:r['reviewer']+' '+k for k in CHECKS}

    def test_independent_player_notes(self):
        self.cinematic_fixture()
        save(self.d/'design.json',dict(reviewVersion=4))
        manifest=load(self.d/'manifest.json')
        manifest['design.json']=digest(self.d/'design.json')
        save(self.d/'manifest.json',manifest)
        for card in (self.a,self.b):
            card['manifest']=digest(self.d/'manifest.json')
        with self.assertRaisesRegex(ValueError,'Missing independent playtest'):
            adjudicate(self.p,self.d,self.a,self.b)
        self.a['playtest']=self.b['playtest']={key:key for key in form(self.d)['playtest']}
        with self.assertRaisesRegex(ValueError,'Independent playtest observations'):
            adjudicate(self.p,self.d,self.a,self.b)
        self.b['playtest']={key:'second-'+key for key in form(self.d)['playtest']}
        self.assertTrue(adjudicate(self.p,self.d,self.a,self.b)['passed'])
        self.b['ratings']['motion']['score']=9.49
        self.assertFalse(adjudicate(self.p,self.d,self.a,self.b)['passed'])

    def test_visual_floor_beats_high_average(self):
        self.cinematic_fixture()
        report=adjudicate(self.p,self.d,self.a,self.b)
        self.assertTrue(report['passed'])
        cert=dict(card=self.a,independent=self.b,report=report)
        self.assertTrue(certificate_report(self.p,self.d,cert)['passed'])
        for key in VISUAL:
            bad=copy.deepcopy(self.b)
            for row in bad['ratings'].values():row['score']=10
            bad['ratings'][key]['score']=9.49
            report=adjudicate(self.p,self.d,self.a,bad)
            self.assertGreater(float(report['reviews'][1]['score']),9.5)
            self.assertFalse(report['passed'])
            self.assertIn(key,report['priorities'])

    def test_reference_required_and_checked(self):
        self.cinematic_fixture(False)
        with self.assertRaisesRegex(ValueError,'Missing art target'):
            adjudicate(self.p,self.d,self.a,self.b)
        self.cinematic_fixture()
        out=self.p.parent/'comparison'
        prepare(self.p,out)
        self.assertTrue((out/'review/art-review.jpg').is_file())
        self.assertFalse((out/'review/art-target.png').exists())
        self.assertEqual(set(load(out/'review/review.json')['cinematic']),set(CHECKS))
        (self.p/'art-target.png').unlink()
        with self.assertRaisesRegex(ValueError,'Changed inputs'):
            adjudicate(self.p,self.d,self.a,self.b)

    def test_observations_cannot_be_cloned(self):
        self.cinematic_fixture()
        for notes in ({},self.a['cinematic'],dict.fromkeys(CHECKS,'same')):
            with self.assertRaisesRegex(ValueError,'cinematic observations'):
                adjudicate(self.p,self.d,self.a,dict(self.b,cinematic=notes))

    def test_blind_packet(self):
        out=self.p.parent/'external'
        save(self.path,self.a)
        prepare(self.p,out)
        for f in ('START.md','quality.md','gate5.md'):
            self.assertTrue((out/'review'/f).stat().st_size)
        self.assertFalse((out/'review/reviews').exists())
        self.assertFalse((out/'review/review.json').read_text().find('synthetic-A')>=0)
        self.assertIsNone(load(out/'review/review.json')['ratings']['style']['score'])
    def test_reject_clone_blocker_tamper(self):
        for key,v in [('reviewer','synthetic-A'),('blockers',['soft lock']),('playerExperience','synthetic-A'),('manifest','stale')]:
            with self.assertRaises(ValueError):adjudicate(self.p,self.d,self.a,dict(self.b,**{key:v}))
        bad=copy.deepcopy(self.b)
        bad['ratings']['style']['evidence']=['index.html']
        with self.assertRaises(ValueError):adjudicate(self.p,self.d,self.a,bad)
        save(self.p/'brief.json',{'changed':True})
        with self.assertRaisesRegex(ValueError,'Changed inputs'):adjudicate(self.p,self.d,self.a,self.b)
        (self.d/'index.html').write_text('changed')
        with self.assertRaises(ValueError):verify(self.d)

if __name__=='__main__':unittest.main()
