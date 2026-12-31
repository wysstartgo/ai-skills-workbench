"""Compile a supported action into a route. Unknown mechanics need a project adapter."""
import base64, hashlib, json, random, re
import math
from pathlib import Path
from genres import sample
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'

def infer(idea):
    text=re.sub(r'《[^》]+》','',idea).lower()
    matches=[]
    for name,words in [('flight','机械蛾|飞蛾|展翅|收翼|moth|fold wings'),('duel','格挡|回合对战|parry|counterattack'),('garden','果园|浇灌|收成|harvest|orchard'),('slalom','换道|绕礁|slalom|dodge reefs')]:
        if re.search(words,text):matches.append(name)
    if len(matches)==1:return matches[0]
    raise ValueError('Custom mechanic. Use the host design and adapter workflow in references/director7.md. No fallback template selected.')

def compose(idea,genre=None,chapters=None):
    if not idea.strip():raise ValueError('Give the player an action')
    g=genre or infer(idea)
    if g!='flight':return sample(g,idea,3 if chapters is None else chapters,A)
    if chapters not in (None,3):raise ValueError('Flight has three connected movements')
    name=re.search('《([^》]{1,14})》',idea)
    seed=int(hashlib.sha256(idea.encode()).hexdigest()[:8],16)
    rng=random.Random(seed)
    inverted=bool(re.search('避光|躲避星火|avoid light|惧光',idea,re.I))
    fast=bool(re.search('竞速|疾速|race|speedrun',idea,re.I))
    levels=[]
    for i,(name_cn,layout) in enumerate(zip(['星屑初醒','逆转星轨','黎明之前'],['ssgssgs','sgssgsgs','sgsgssggs'])):
        events=[]
        for j,k in enumerate(layout):
            d=i*140+round(14+115*j/(len(layout)-1),3)
            w=(1.95+i*.36)*math.sin(j*1.04+i*2.35+rng.uniform(-.22,.22))
            h=(.96+i*.24)*math.sin(j*1.92-i*.86+rng.uniform(-.28,.28))
            if i==0 and j==0:w=h=0
            events.append(dict(d=d,x=round(w,2),y=round(h,2),kind='gate' if k=='g' else 'light',
                swing=round((.25+i*.27) if k=='g' else 0,2),branch=k=='s' and j in (3,5) and abs(w)>.92))
        levels.append(dict(name=name_cn,events=events,goal=[2,3,3][i]))
    return dict(idea=idea,title=name[1] if name else ('逐影' if inverted else '衔光'),
        subtitle='UMBRAWING' if inverted else 'LUMENWING',genre=g,seed=seed,levels=levels,
        rule='shade' if inverted else 'kindle',speed=7.6 if fast else 5.8,filmHeight=1080,seconds=36,
        ending='你带回了夜的宁静。' if inverted else '原来，太阳一直藏在你的翅膀里。',
        budget=dict(attempts=3,targetP95=66.7,maxMinutes=20,credits=0))

def route(b):
    if b.get('filmHeight') not in (720,1080) or len(b['levels'])!=3 or b['rule'] not in ('shade','kindle') or not 3<=b['speed']<=9:raise ValueError('Unsupported flight rules')
    routes=[]
    for i,lev in enumerate(b['levels']):
        last=i*140
        path=[]
        for e in lev['events']:
            if not (last+9<=e['d']<(i+1)*140-5 and abs(e['x'])+abs(e['swing'])<4.1 and abs(e['y'])<=2.7 and e['kind'] in ('gate','light')):
                raise ValueError('Unsafe event spacing or flight bounds')
            last=e['d']
            path.append(dict(**e,fold=(e['kind']=='gate')!=(b['rule']=='shade')))
        if not 1<=lev['goal']<=sum(e['kind']=='light' for e in path) or not any(e['kind']=='gate' for e in path):raise ValueError('Need reachable goal and a gate')
        routes.append(dict(path=path,stage=i,goal=lev['goal']))
    return dict(routes=routes,repairs=[])

def render(b,project,models,media):
    def read(name):
        p=project/'src'/name
        return (p if p.is_file() else A/'flight'/name).read_text()
    if models:raise ValueError('Flight uses an articulated wing rig. Supply a compatible project src/hero.js adapter.')
    data={k:v for k,v in b.items() if k in ("seed","levels","title","subtitle","rule","speed","ending","dpr","exposure","sounds","durations")}
    for k,f in [('music',media),('effects',project/'effects.mp3')]:
        if f.exists():data[k]='data:audio/mpeg;base64,'+base64.b64encode(f.read_bytes()).decode()
    code='\n'.join(read(f+'.js') for f in ('world','hero','atmosphere','play'))
    content={'KIT':(A/'three-kit.js').read_text()+'\n/*\n'+(A/'THREE-LICENSE.txt').read_text()+'\n*/',
        'DATA':json.dumps(data,ensure_ascii=False).replace('<','\\u003c'),'PLAY':code}
    return inject(read('shell.html'),content)

def shots(b):
    # Source times use world distance. Cuts snap to interactions and the score's phrase edges.
    if b['seconds']!=36:raise ValueError('Provide a project edit for a different score duration')
    r=route(b)['routes']
    if [len(l['path']) for l in r]!=[7,8,9]:raise ValueError('Provide a project edit for the custom route')
    def mark(i,j):return r[i]['path'][j]['d']
    cuts=[(0,0,10,'portrait'),(4,10,mark(0,1)+4,'chase'),(8,mark(0,2)-11,mark(0,2)+5,'bank'),
      (11,mark(0,3)-9,mark(0,3)+5,'wing'),(14,145,mark(1,1)+5,'orbit'),
      (18,mark(1,4)-10,mark(1,4)+5,'chase'),(21,mark(2,2)-10,mark(2,2)+5,'profile'),
      (24,mark(2,6)-10,mark(2,7)+4,'chase'),(28,mark(2,8)-6,420,'rise'),(32,420,420,'title')]
    if any(a>z or z>n[1] for (_,a,z,_),n in zip(cuts,cuts[1:])):raise ValueError('Reorder shot ranges')
    return [dict(first=int(t*24),end=int(stop*24),start=a,finish=z,name=name,
                 cues=[dict(frame=int(24*t)+math.ceil((e['d']-a)*(24*(stop-t)-1)/(z-a)),event=e['kind']) for l in r for e in l['path'] if a<e['d']<=z])
            for (t,a,z,name),stop in zip(cuts,[x[0] for x in cuts[1:]]+[36])]

def graph_plan(b):
    """Solve a project-specific decision graph, independent of the browser state machine."""
    from collections import deque
    if not 1<=len(b['levels'])<=9:raise ValueError('Expected 1..9 chapters')
    routes=[]
    for level in b['levels']:
        states=level['states']
        initial=level['initial']
        if not 1<=len(states)<=4096 or initial not in states:raise ValueError('Invalid chapter graph')
        for node in states.values():
            if not isinstance(node['values'],list) or not node['values']:raise ValueError('Missing observation')
            if node.get('result') in ('won','lost'):continue
            if len(node['moves'])!=3 or any(k not in states for k in node['moves']):raise ValueError('Invalid branch')
        todo=deque([(initial,[])])
        seen=set()
        won=[];lost=None
        while todo:
            k,path=todo.popleft()
            if len(path)>24:continue
            node=states[k]
            if node.get('result')=='lost':
                if lost is None:lost=path
                continue
            if node.get('result')=='won':
                if len(path)>=2 and len(won)<2:won.append(path)
                continue
            key=(k,path[0]['key'] if path else None)
            if key in seen:continue
            seen.add(key)
            for button,dest in zip(('ArrowLeft','ArrowUp','ArrowRight'),node['moves']):
                after=states[dest]
                action=dict(key=button,values=after['values'],tile='L' if after.get('result')=='won' else after.get('cue','_'))
                todo.append((dest,path+[action]))
        if len(won)<2 or not lost:raise ValueError('Need two solutions and a failure route')
        routes.append(dict(path=won[0],alternative=won[1],failure=lost,par=len(won[0]),initial=states[initial]['values'],differentInputs=True))
    return dict(routes=routes,repairs=[])

def graph_html(b,project,models,media):
    if models:raise ValueError('Implement project-specific model slots first')
    # Never include the independent routes or the idea in the player build.
    data={k:b[k] for k in ('title','subtitle','ending','filmHeight','dpr','shadow','exposure','scene') if k in b}
    if media.exists():data['music']='data:audio/mpeg;base64,'+base64.b64encode(media.read_bytes()).decode()
    values=dict(KIT=(A/'three-kit.js').read_text()+'\n/*\n'+(A/'THREE-LICENSE.txt').read_text()+'\n*/',
        DATA=json.dumps(data,ensure_ascii=False).replace('<','\\u003c'),PLAY=(project/'src/play.js').read_text())
    return inject((project/'src/shell.html').read_text(),values)

def inject(template,values):
    for k in values:
        if template.count('/*'+k+'*/')!=1:raise ValueError('Missing or duplicate '+k)
    return re.sub(r'/\*(KIT|DATA|PLAY)\*/',lambda m:re.sub('</script',r'<\\/script',values[m[1]],flags=re.I),template)
