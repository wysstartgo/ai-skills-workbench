"""Resumable local build, playtest, shoot and delivery runner for the bundled scenarios."""
import sys
sys.dont_write_bytecode=True
import argparse,contextlib,copy,hashlib,io,json,os,shutil,subprocess,time,zipfile,signal,uuid
from pathlib import Path
from plan5 import plan,game_html,shots,A,ROOT
from assets5 import collect
import director7
from genres import GENRES, sample
from vision5 import assess,video
from film import audit,executable
TOOLS=ROOT/'scripts'
def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda:stream.read(2**20),b''): h.update(chunk)
    return h.hexdigest()
def save(p,obj):
    tmp=p.with_name(p.name+'.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    tmp.replace(p)
def load(p):
    return json.loads(p.read_text())
def arch(out,files):
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        for name,path in files.items(): z.write(path,name)
    with zipfile.ZipFile(out) as z:
        if z.testzip():raise ValueError('package integrity failure')
def fingerprint(project,models,media):
    sources=[project/'brief.json',*sorted(A.rglob('*')),*sorted(TOOLS.glob('*.py')),*sorted(TOOLS.glob('*.mjs')),
             *sorted((project/'src').glob('*')),media,project/'effects.mp3',project/'art-target.png',project/'trailer.mp3',project/'assets5.sqlite3',*[p for role,p in models]]
    return hashlib.sha256(json.dumps([(p.name,digest(p)) for p in sources if p.is_file() and not p.name.startswith('.')]).encode()).hexdigest()[:20]
def verify(d):
    rows=load(d/'manifest.json')
    required={'index.html','game.zip','pilot.json','visual.json','plan.json','design.json','tested.json'}
    if '-full-' in d.name:required.update(['shots.json','filming.json','film.json','trailer.mp4'])
    if not required.issubset(rows):
        raise ValueError('incomplete manifest')
    if any((d/name).resolve().parent!=d.resolve() and d.resolve() not in (d/name).resolve().parents or not (d/name).is_file() or digest(d/name)!=sha for name,sha in rows.items()):
        raise ValueError('artifact changed or missing')
    return rows
def run(project,skipfilm,rerun):
    brief=load(project/'brief.json')
    flight=brief['genre']=='flight'
    planner,renderer={'flight':(director7.route,director7.render),'graph':(director7.graph_plan,director7.graph_html)}.get(brief['genre'],(plan,game_html))
    media=project/'score.mp3'
    trailer=project/'trailer.mp3'
    if not trailer.exists():trailer=media
    models=collect(project,brief)
    sig=fingerprint(project,models,media)+('-play' if skipfilm else '-full')
    budget=brief.get('budget',{})
    seconds=int(brief.get('seconds',30))
    if not 3<=seconds<=120:raise ValueError('seconds must be 3..120')
    maxruns=min(5,max(1,int(budget.get('attempts',2))))
    deadline=time.monotonic()+max(30,min(7200,60*float(budget.get('maxMinutes',12))))
    root=project/'builds';root.mkdir(exist_ok=True)
    job=project/'pipeline.json'
    queue=load(job) if job.exists() else {}
    if rerun or queue.get('input')!=sig:
        queue={'input':sig,'revision':sig+'-'+uuid.uuid4().hex[:6],'events':[],'attempt':0}
    def event(stage,status,**kw):
        queue.update(stage=stage,status=status)
        queue['events'].append(dict(at=int(time.time()),stage=stage,status=status,**kw))
        save(job,queue)
        print(stage,status,kw,flush=True)
    def invoke(phase,d):
        remain=deadline-time.monotonic()
        if remain<=0:raise TimeoutError('production time budget exhausted')
        env=dict(os.environ)
        if phase=='film':env['STUDIO_FFMPEG']=str(executable())
        proc=subprocess.Popen(['node',TOOLS/('flight.mjs' if flight else 'pilot.mjs'),phase,d],env=env,start_new_session=True)
        try:
            if proc.wait(timeout=remain):raise ValueError('see '+str(d/('pilot.json' if phase=='test' else 'filming.json')))
        except BaseException:
            if proc.poll() is None:
                if os.name=='posix':os.killpg(proc.pid,signal.SIGTERM)
                else:proc.terminate()
            raise
    d=root/queue['revision']
    def activate():
        from gate5 import form
        verify(d)
        path=project/'reviews'/(d.name+'.json')
        path.parent.mkdir(exist_ok=True)
        if not path.exists():save(path,form(d))
        peer=path.with_suffix('.independent.json')
        if not peer.exists():save(peer,form(d))
        save(project/'candidate.json',dict(build=d.name,entry='builds/'+d.name+'/index.html'))
        event('review','pending',minimum=9.5,review=str(path),independent=str(peer))
    if queue.get('stage')=='review' or queue.get('status')=='complete':
        verify(d);print('Already tested. Check the current review before delivery.',d);return
    if queue.get('status')=='blocked' and queue.get('stage')=='tune': raise ValueError('iteration budget reached, change brief or source')
    try:
        resume_film=queue.get('stage') in ('film','package') and (d/'tested.json').exists()
        if resume_film:
            for name,sha in load(d/'tested.json').items():
                if digest(d/name)!=sha:raise ValueError('stale evidence, use --fresh')
            oracle=load(d/'plan.json')
        else:
            event('plan','running')
            design=copy.deepcopy(brief);design['reviewVersion']=4;design['hasScore']=media.is_file()
            oracle=planner(design)
            if not skipfilm:
                if flight:director7.shots(brief)
                else:shots(oracle['routes'],seconds,brief['genre'])
            for fix in queue.get('tuning',[]):design.update(fix)
            while True:
                if queue['attempt']>=maxruns:
                    event('tune','blocked');raise ValueError('iteration budget reached')
                queue['attempt']+=1
                d=root/(queue['revision']+'-a'+str(queue['attempt']))
                d.mkdir()
                event('build','running',directory=d.name,repairs=oracle['repairs'])
                save(d/'plan.json',oracle);save(d/'design.json',design)
                (d/'index.html').write_text(renderer(design,project,models,media))
                event('playtest','running')
                invoke('test',d)
                r=load(d/'pilot.json')
                if r['status']!='verified' or len(r['levels'])!=len(design['levels']) or not r['assertions']: raise ValueError('insufficient verification')
                event('vision','running')
                v=assess(d/'captures');save(d/'visual.json',v)
                if v['issues'] or len(v['changes'])!=len(design['levels']):raise ValueError(str(v['issues'])+' / check images')
                fix={}
                if max(l['ms95'] for l in r['levels'])>float(budget.get('targetP95',50)):
                    fix.update(dpr=max(.7,design.get('dpr',1)*.84),shadow=max(512,round(design.get('shadow',1536)*.67)))
                means=[x['mean'] for x in v['frames'].values()]
                if min(means)>215 or max(means)<35:
                    fix['exposure']=design.get('exposure',1.14)*(.72 if min(means)>215 else 1.4)
                if not fix:break
                queue.setdefault('tuning',[]).append(fix);design.update(fix);event('tune','running',changes=fix)
            queue['revision']=d.name
            save(d/'tested.json',{str(p.relative_to(d)):digest(p) for p in d.rglob('*') if p.is_file()})
        if not skipfilm:
            event('film','running')
            edit=director7.shots(brief) if flight else shots(oracle['routes'],seconds,brief['genre']);save(d/'shots.json',edit)
            if trailer.exists():shutil.copyfile(trailer,d/'mix.mp3')
            if flight and (project/'effects.mp3').is_file():shutil.copyfile(project/'effects.mp3',d/'effects.mp3')
            invoke('film',d)
            with contextlib.redirect_stdout(io.StringIO()) as output:
                audit(d/'trailer.mp4',24,seconds*24,trailer.exists())
            result=json.loads(output.getvalue())
            result.update(motion=video(d/'trailer.mp4'));save(d/'film.json',result)
            if result['issues'] or result['motion']['issues'] or result['motion']['blanks_s']:raise ValueError('Inspect film.json and correct the edit before packaging')
            if design_height:=load(d/'design.json').get('filmHeight'):
                if result['size']!=f'{design_height*16//9}x{design_height}':raise ValueError('wrong video dimensions')
        if fingerprint(project,collect(project,brief),media)!=sig.split('-')[0]:raise ValueError('input changed during build')
        from cinematic import compare
        compare(project,d)
        event('package','running')
        arch(d/'game.zip',{'index.html':d/'index.html','THREE-LICENSE.txt':A/'THREE-LICENSE.txt'})
        save(d/'manifest.json',{str(p.relative_to(d)):digest(p) for p in sorted(d.rglob('*')) if p.is_file() and p.name!='manifest.json'})
        activate()
    except Exception as exc:
        event(queue['stage'],'blocked',reason=str(exc)[:600]);raise

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['init','create','run','status','rollback','verify','approve'])
    parser.add_argument('project',type=Path)
    parser.add_argument('--genre',choices=(*GENRES,'flight'))
    parser.add_argument('--chapters',type=int,default=None)
    parser.add_argument('--idea');parser.add_argument('--build');parser.add_argument('--fresh',action='store_true')
    parser.add_argument('--game-only',action='store_true')
    args=parser.parse_args();p=args.project.resolve()
    if args.action in ('init','create'):
        n=3 if args.chapters is None else args.chapters
        if not 1<=n<=9:raise ValueError('expected 1..9 chapters')
        brief=director7.compose(args.idea or '机械蛾收翼',args.genre,n) if args.idea or args.genre=='flight' else sample(args.genre or 'garden',None,n,A)
        p.mkdir(parents=True,exist_ok=False)
        save(p/'brief.json',brief)
        print(p/'brief.json')
        if args.action=='init':return
    if args.action=='status':
        for name in ['current.json','candidate.json','pipeline.json']:
            if (p/name).exists():print((p/name).read_text())
        return
    if args.action=='verify':
        from gate5 import certificate_report
        selected=load(p/'current.json')
        d=p/'builds'/selected['build']
        if d.resolve().parent!=p/'builds' or selected['entry']!='builds/'+d.name+'/index.html':
            raise ValueError('invalid delivery pointer')
        result=certificate_report(p,d,load(p/'reviews'/(d.name+'.passed.json')))
        if not result['passed'] or result['score']!=load(p/'current.json')['score']:raise ValueError('review failed')
        print(len(verify(d)),'verified files',d,result['score']);return
    if not p.is_dir():raise ValueError('project directory missing')
    if os.name=='posix':
        import fcntl
        lock=(p/'.production.lock').open('a')
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if args.action=='approve':
        from gate5 import run_gate
        run_gate(p)
        return
    if args.action=='rollback':
        if not args.build or Path(args.build).name!=args.build or args.build in ('.','..'):raise ValueError('specify --build ID')
        d=p/'builds'/args.build;verify(d)
        from gate5 import certificate_report
        result=certificate_report(p,d,load(p/'reviews'/(d.name+'.passed.json')))
        if not result['passed']:raise ValueError('rollback version not approved')
        save(p/'current.json',dict(build=d.name,entry='builds/'+d.name+'/index.html',score=result['score']))
        print('restored',d);return
    run(p,args.game_only,args.fresh)
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit(str(e))
