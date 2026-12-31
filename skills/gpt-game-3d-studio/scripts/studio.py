"""Small project ledger, local skill discovery, evidence checks, art score and paired QA."""
import argparse, datetime, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROJECT=Path.cwd().resolve()
LEDGER=Path('artifacts/studio/events.jsonl')
WEIGHTS={'style':10,'model':15,'material':10,'lighting':15,'depth':10,
         'motion':10,'life':10,'feedback':10,'stability':10}
ROUTES={'creative':['game-director','gameplay-systems'],
        'art':['aaa-graphics-builder','image-generator','architecture-effects'],
        'assets':['3d-generator'],'game':['gameplay-systems','game-ui-designer','audio-generator'],
        'qa':['debug-profiler','qa-release','game-director']}
HELPERS={'game-director':'check_evidence.py','qa-release':'inspect-threejs-canvas.mjs',
         'gameplay-systems':'create_threejs_game.py'}


def emit(obj):
    print(json.dumps(obj,ensure_ascii=False,indent=2))


def doctor():
    roots=[HERE.parent.parent,PROJECT/'.agents/skills',PROJECT/'skills',
           Path(os.getenv('CODEX_HOME',Path.home()/'.codex'))/'skills',Path.home()/'.agents/skills']
    found={}
    for phase,skills in ROUTES.items():
        found[phase]={}
        for name in skills:
            loc=next((r/('threejs-'+name) for r in roots if (r/('threejs-'+name)/'SKILL.md').is_file()),None)
            data={'read':str(loc/'SKILL.md')} if loc else None
            if loc and name in HELPERS and (loc/'scripts'/HELPERS[name]).is_file():
                data['helper']=str(loc/'scripts'/HELPERS[name])
            found[phase]['threejs-'+name]=data
    browser=None
    if shutil.which('node'):
        p=subprocess.run(['node',str(HERE/'replay.mjs'),'--probe'],capture_output=True,text=True,timeout=15)
        if p.returncode==0:
            browser=json.loads(p.stdout)
    sys.dont_write_bytecode=True
    from film import executable
    try:
        ff=shutil.which(executable())
    except (ImportError,RuntimeError):
        ff=None
    missing=[]
    for module,minimum,label in [('PIL',(10,0),'Pillow>=10'),('numpy',(1,24),'numpy>=1.24')]:
        try:
            v=__import__(module).__version__
            if tuple(map(int,v.split('.')[:2]))<minimum:missing.append(label)
        except (ImportError,ValueError,OSError):missing.append(label)
    try:
        if int(subprocess.check_output(['node','-p','process.versions.node.split(".")[0]']))<18:missing.append('Node.js>=18')
    except (OSError,ValueError,subprocess.CalledProcessError):missing.append('Node.js>=18')
    if not browser or not browser.get('playwright'):missing.append('Playwright (STUDIO_PLAYWRIGHT)')
    if not browser or not browser.get('chromium'):missing.append('Chromium (STUDIO_CHROME)')
    if not ff:missing.append('FFmpeg (STUDIO_FFMPEG or imageio-ffmpeg)')
    emit(dict(version='7.0.0',ready=not missing,missing=missing,skills=found,browser_files=browser,ffmpeg=ff,
              runtime_only=['Tripo MCP','image_gen','Sound','Vercel']))


def snapshot(name):
    p=Path(name).resolve(strict=True)
    if not p.is_file() or PROJECT not in p.parents or not p.stat().st_size:
        raise ValueError(f'Expected a non-empty project file: {name}')
    if p==LEDGER.resolve() or p.name.startswith('.env'):
        raise ValueError('Do not track the ledger itself or secrets')
    digest=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            digest.update(chunk)
    return (p.relative_to(PROJECT).as_posix(),digest.hexdigest())


def log(args):
    files=dict(snapshot(f) for f in args.file)
    if args.status=='tested' and not files:
        raise ValueError('tested requires --file for evidence')
    row=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),scene=args.scene,
             phase=args.phase,build=args.build,status=args.status,note=args.note,
             next=args.next,evidence=files)
    LEDGER.parent.mkdir(parents=True,exist_ok=True)
    with LEDGER.open('a',encoding='utf8') as f:
        f.write(json.dumps(row,ensure_ascii=False)+'\n')
    emit(row)


def resume(args):
    rows=[json.loads(line) for line in LEDGER.read_text().splitlines() if line.strip()]
    current={}
    tested={}
    for r in rows:
        if not args.scene or r['scene']==args.scene:
            current[r['scene'],r['phase']]=r
            if r['status']=='tested':
                tested[r['scene'],r['phase']]=r
    if not current:
        raise ValueError('No matching records')
    issues=[]
    for key,r in tested.items():
        expected=args.build or current[key]['build']
        if expected!=r['build']:
            issues.append([r['scene'],r['phase'],'different-build',r['build'],expected])
    for r in list(current.values())+[r for k,r in tested.items() if r is not current[k]]:
        for path,sha in r['evidence'].items():
            try:
                if snapshot(path)[1]!=sha:
                    issues.append([r['scene'],r['phase'],'changed',path])
            except (OSError,ValueError):
                issues.append([r['scene'],r['phase'],'missing',path])
    emit(dict(latest=sorted(current.values(),key=lambda r:r['at']),lastTest=list(tested.values()),recheck=issues))
    return int(bool(issues))


def score(args):
    if not args.card:
        return emit({k:{'weight':w,'score':None,'reason':'','evidence':[]} for k,w in WEIGHTS.items()})
    card=json.loads(args.card.read_text())
    if set(card)!=set(WEIGHTS):
        raise ValueError('Use the nine keys from studio.py score')
    missing=[]
    values={}
    proof=set()
    for key,w in WEIGHTS.items():
        row=card[key]
        grade=row['score']
        if grade is None:
            missing.append(key)
            continue
        if type(grade) not in (int,float) or not 0<=grade<=3 or not row['reason'].strip() or not row['evidence']:
            raise ValueError(key+': score must be 0..3 with reasons and local evidence')
        if not isinstance(row['evidence'],list):raise ValueError('Provide an evidence list')
        for path in row['evidence']:
            snapshot(path)
            proof.add(path)
        values[key]=w*grade/3
    if proof:
        from vision5 import validate_evidence
        validate_evidence(sorted(proof))
        if not missing and len(proof)<2:raise ValueError('A single file cannot prove all dimensions')
    emit(dict(points={k:round(v,2) for k,v in values.items()},unreviewed=missing,
              total=None if missing else round(sum(values.values()),2),subjective=True))


def compare(args):
    def load(p):
        rows=json.loads(p.read_text())
        result={}
        for r in rows if isinstance(rows,list) else [rows]:
            key=tuple(r.get(k) for k in ('mode','quality','width','height','video','backend','browser','routeHash'))
            if key in result or r.get('issues') or r.get('status')=='failed' or not r.get('count') or r.get('video'):
                raise ValueError('Duplicate, failed, unmeasured or video run: '+str(key))
            result[key]=r
        return result
    a,b=load(args.before),load(args.after)
    if not a or set(a)!=set(b):
        raise ValueError('Scene, route, browser or quality mismatch')
    pairs=[]
    for k,x in a.items():
        y=b[k]
        stats={f:round(y[f]-x[f],3) for f in ['first','ms95','ms99','max','over50','cpu95','gpu95']
               if x.get(f) is not None and y.get(f) is not None}
        pairs.append(dict(mode=k[0],quality=k[1],samples=[x['count'],y['count']],
                          routeVerified=bool(k[-1]),delta=stats,higher=[f for f,v in stats.items() if v>0]))
    emit(pairs)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('doctor')
    p=sub.add_parser('log')
    for key in ['scene','phase','build','note']:
        p.add_argument('--'+key,required=True)
    p.add_argument('--status',choices=['plan','pending','built','tested','blocked','decision'],required=True)
    p.add_argument('--next',default='')
    p.add_argument('--file',action='append',default=[])
    p=sub.add_parser('resume')
    p.add_argument('--scene')
    p.add_argument('--build',help='Flag tests that used a different build')
    sub.add_parser('score').add_argument('card',type=Path,nargs='?')
    p=sub.add_parser('compare')
    for key in ['before','after']:
        p.add_argument(key,type=Path)
    a=parser.parse_args()
    if a.cmd=='doctor':
        return doctor()
    return {'log':log,'resume':resume,'score':score,'compare':compare}[a.cmd](a)


if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,TypeError,KeyError,AttributeError,subprocess.TimeoutExpired) as e:
        sys.exit(str(e))
