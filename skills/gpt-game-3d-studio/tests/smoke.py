"""Integration check. Generate candidates in fresh folders without approving any of them."""
from pathlib import Path
import argparse,json,subprocess,sys,zipfile

root=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def run(dest,genre,game_only):
    cmd=[sys.executable,str(root/'scripts/factory.py')]
    p=dest/genre
    subprocess.run(cmd+['create',str(p),'--genre',genre]+(['--game-only'] if game_only else []),check=True)
    b=read(p/'candidate.json')['build']
    d=p/'builds'/b
    qa=read(d/'pilot.json')
    assert qa['status']=='verified' and not qa['issues'] and len(qa['levels'])==3
    assert (d/'captures/portrait.png').exists() and (d/'captures/landscape.png').exists()
    assert not read(d/'visual.json')['issues']
    if not game_only:
        f=read(d/'film.json')
        assert f['size']=='1920x1080' and not f['issues'] and not f['motion']['issues']
        assert f['frames']==24*read(p/'brief.json').get('seconds',30)
    assert (p/'reviews'/(b+'.independent.json')).exists()
    with zipfile.ZipFile(d/'game.zip') as archive:
        assert archive.testzip() is None and archive.read('index.html')==(d/'index.html').read_bytes()
    rejected=subprocess.run(cmd+['approve',str(p)],capture_output=True,text=True)
    assert rejected.returncode and not (p/'current.json').exists()
    assert any(msg in rejected.stderr for msg in ['Explain the remaining warnings','Missing play and delivery review'])
    print('PASS',genre,qa['steps'],'steps',len(qa['assertions']),'assertions',flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('dest',type=Path)
    a.add_argument('--genres',nargs='+',default=['slalom','duel','garden'])
    a.add_argument('--game-only',action='store_true')
    ns=a.parse_args()
    ns.dest.mkdir(exist_ok=True,parents=True)
    for name in ns.genres:run(ns.dest.resolve(),name,ns.game_only)
