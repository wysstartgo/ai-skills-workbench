"""Small deterministic games. Independent Python oracle for the browser implementations."""
import base64
import collections
import json
import re
import random

KEYS = ['ArrowLeft','ArrowUp','ArrowRight']
GENRES = ('slalom','duel','garden')

def sample(name, idea, chapters, assets):
    if name not in GENRES or not 1<=chapters<=9:
        raise ValueError('unknown scenario or chapter count')
    b=json.loads((assets/'scenarios'/(name+'.json')).read_text())
    if idea:
        b['idea']=idea
        title=re.search('《([^》]{1,14})》',idea)
        if title:b.update(title=title[1],subtitle='')
    maps=b['levels']
    b['levels']=[dict(maps[i%len(maps)]) for i in range(chapters)]
    # Vary the actual puzzle while keeping the solver independent of its presentation.
    rng=random.Random(idea or name)
    used=set()
    for i,level in enumerate(b['levels']):
        seq=level['sequence']
        if i>=len(maps):level['name']+=' · '+str(i+1)
        if idea or i>=len(maps):
            for attempt in range(160):
                pattern=list(seq)
                rng.shuffle(pattern)
                if name=='slalom':pattern=[m[::-1] if rng.randrange(2) else m for m in pattern]
                else:pattern=''.join(pattern)
                if pattern==seq or str(pattern) in used:continue
                level['sequence']=pattern
                try:
                    if plan_scenario(dict(genre=name,levels=[level]))['routes'][0]['differentInputs']:break
                except ValueError:pass
            else:raise ValueError('Need a new playable puzzle')
        used.add(str(level['sequence']))
    b['seconds']=max(10,6*chapters)
    return b

def initial(g,l):
    if g=='slalom':return (1,0,2)   # lane, stars, hull
    if g=='duel':return (0,0,3)     # charge, damage, health
    return (0,0,2)                  # growth, harvest, water

def step(g,l,state,turn,a):
    x,y,z=state
    mark=l['sequence'][turn]
    if g=='slalom':
        x=max(0,min(2,x+a-1))
        z-=int(mark[x]=='#')
        y+=int(mark[x]=='*')
    elif g=='duel':
        if a==0:x=min(3,x+1)
        elif a==1:
            y+=x*(2 if mark=='o' else 1)
            x=0
        if mark=='!' and a!=0:z-=1
        if a==2:z=min(3,z+1)
    else:
        if a==0:z=min(3,z+2)
        elif a==1 and z and x<3:
            z-=1
            x=min(3,x+(2 if mark=='+' else 1))
        elif a==2 and x>=3:
            y+=2 if mark=='$' else 1
            x=0
        if mark=='~':z=min(3,z+1)
    return (x,y,z)

def mode(g,l,state,n):
    if g!='garden' and state[2]<=0:return 'lost'
    if n==len(l['sequence']):return 'won' if state[1]>=l['goal'] else 'lost'
    return 'play'

def search(g,l,order,goal='won',efficient=True):
    # Separate first choices where possible, not just another copy of the best path.
    todo=collections.deque([(initial(g,l),[])])
    seen=set()
    while todo:
        state,path=todo.popleft()
        n=len(path)
        if (n,state) in seen:continue
        seen.add((n,state))
        if len(seen)>60000:raise ValueError('too many scenario states')
        for action in order:
            new=step(g,l,state,n,action)
            if efficient and goal=='won' and g=='garden':
                if action==0 and state[2]==3:continue
                if action==1 and (state[2]==0 or state[0]==3):continue
                if action==2 and state[0]<3:continue
            result=mode(g,l,new,n+1)
            move=dict(key=KEYS[action],values=list(new),tile='L' if result=='won' else '*' if new[1]>state[1] else '_')
            if result==goal:return path+[move]
            if result=='play':todo.append((new,path+[move]))
    if efficient and g=='garden' and goal=='won':return search(g,l,order,goal,False)
    raise ValueError('no '+goal+' route for '+l['name'])

def plan_scenario(b):
    g=b['genre']
    if g not in GENRES or not 1<=len(b['levels'])<=9:raise ValueError('invalid scenario')
    routes=[]
    for l in b['levels']:
        seq=l['sequence']
        valid=(isinstance(seq,list) and all(isinstance(s,str) and re.fullmatch(r'[.#*]{3}',s) for s in seq)
               if g=='slalom' else isinstance(seq,str) and not set(seq)-set('!o-' if g=='duel' else '+~$-'))
        if not valid or not 3<=len(seq)<=24 or type(l['goal'])!=int or l['goal']<1 or not l['name']:
            raise ValueError('invalid '+g+' level')
        path=search(g,l,[1,0,2])
        alt=search(g,l,[2,0,1])
        routes.append(dict(path=path,alternative=alt,failure=search(g,l,[1,2,0],'lost'),
                           par=len(path),initial=list(initial(g,l)),differentInputs=path!=alt))
    return dict(routes=routes,repairs=[])

def scenario_html(b,project,models,media,A):
    roles={'slalom':{'boat'},'duel':{'fighter','opponent'},'garden':{'mill'}}
    if any(role not in roles[b['genre']] for role,_ in models):raise ValueError('Asset role does not match scene')
    data={k:b[k] for k in ('title','subtitle','genre','levels','filmHeight','dpr','shadow','exposure','ending') if k in b}
    data['models']={role:base64.b64encode(path.read_bytes()).decode() for role,path in models}
    if media.exists():data['music']='data:audio/mpeg;base64,'+base64.b64encode(media.read_bytes()).decode()
    def source(name):
        p=project/'src'/name
        return (p if p.exists() else A/'scenarios'/name).read_text()
    vendor=(A/'three-kit.js').read_text()+'\n/*\n'+(A/'THREE-LICENSE.txt').read_text()+'\n*/\n'
    values=dict(KIT=vendor,DATA=json.dumps(data,ensure_ascii=False).replace('<','\\u003c'),PLAY=source('scenario.js'))
    template=source('scenario.html')
    for key in values:
        if template.count('/*'+key+'*/')!=1:raise ValueError('missing or duplicate '+key)
    return re.sub(r'/\*(KIT|DATA|PLAY)\*/',lambda m:values[m[1]].replace('</script','<\\/script'),template)
