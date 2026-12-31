"""Prepare a score-free review workspace. No model sources, task DB or earlier verdicts."""
import argparse
from pathlib import Path
import shutil
from factory import load,save,verify
from gate5 import form
from vision5 import blind

def prepare(project,out,baseline=None):
    project=Path(project).resolve()
    out=Path(out).resolve()
    def build(key):
        p=project/'builds'/key
        if p.resolve().parent!=project/'builds' or p.is_symlink():raise ValueError('invalid build')
        verify(p)
        return p
    d=build(load(project/'candidate.json')['build'])
    if load(project/'pipeline.json')['revision']!=d.name:raise ValueError('superseded candidate')
    if project in out.parents:raise ValueError('use a separate directory outside the project')
    if baseline:
        other=build(baseline)
        if other==d:raise ValueError('choose a different baseline')
    out.mkdir(parents=True,exist_ok=False)
    packet=out/'review'
    packet.mkdir()
    for name in load(d/'manifest.json'):
        if (name in ('index.html','pilot.json','film.json','trailer.mp4','visual.json','shots.json','art-review.jpg')
            or name.startswith('captures/') and name.endswith('.png')):
            if (packet/name).resolve().parent not in (packet,packet/'captures'):raise ValueError('unsafe path')
            (packet/name).parent.mkdir(exist_ok=True)
            shutil.copyfile(d/name,packet/name)
    save(packet/'review.json',form(d))
    references=Path(__file__).resolve().parents[1]/'references'
    for title in ('quality.md','gate5.md','cinematic.md'):
        shutil.copyfile(references/title,packet/title)
    (packet/'START.md').write_text('打开 index.html 试玩。先记录第一次犹豫和一次失败恢复，再看成片与截图。按 cinematic.md 对照 art-review.jpg，缺图时标记为候选。按 quality.md 和 gate5.md 填写 review.json 和 playtest 六项实测观察，保留构建号与证据相对路径。\n',encoding='utf-8')
    if baseline:
        blind(other/'captures',d/'captures',out/'comparison')
        print('Blind pass first:',out/'comparison'/'sheets')
    print('Independent review:',packet)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--baseline')
    a=p.parse_args()
    prepare(a.project,a.output,a.baseline)
