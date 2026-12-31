"""Scene plan and camera timing for the three technical starters."""
from pathlib import Path
from genres import plan_scenario,scenario_html
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'

def plan(brief):
    if not isinstance(brief.get('title'),str) or not brief['title'].strip():raise ValueError('title required')
    if not isinstance(brief.get('subtitle',''),str):raise ValueError('subtitle must be text')
    brief.setdefault('subtitle','')
    brief.setdefault('ending','完成')
    brief.setdefault('seed',1)
    if brief.get('filmHeight',1080) not in (720,1080):raise ValueError('filmHeight must be 720 or 1080')
    return plan_scenario(brief)

def game_html(brief,project,models,media):
    return scenario_html(brief,project,models,media,A)

def lens(genre,j):
    if genre=='graph':return [(.1,.32,.5,.38,1,1.08,.22,.21),(.25,-.2,.36,.25,1.14,1.24,.75,.22),(.08,.14,.26,.45,1.2,1.02,.52,.24)][j]
    return {
        'slalom':[(.02,.16,.75,.66,1.04,1.15,.18,.28),(-.22,-.06,.53,.7,1.45,1.25,.78,.42),(.18,.03,.68,.49,1.2,1.56,.74,.36)],
        'duel':[(.41,.2,.53,.42,1.02,1.28,0,1.12),(-.25,.05,.31,.4,1.61,1.49,.18,1.28),(.06,.32,.45,.28,1.25,1.65,.23,1.25)],
        'garden':[(.62,.35,.72,.56,1,1.15,0,1.05),(-.21,.06,.52,.76,1.52,1.41,.6,1.06),(.16,.5,.68,.46,1.33,1.54,.45,1.21)]
    }[genre][j]

def shots(routes,seconds,genre='garden'):
    # Budget time by action count, reserve handles before the first move and after delivery.
    total=round(seconds*24)
    floor=[len(r['path'])*8+30 for r in routes]
    floor[-1]+=48
    if total<sum(floor): raise ValueError(f'Extend film to at least {(sum(floor)+23)//24} seconds')
    extra=total-sum(floor);result=[];offset=0
    for i,r in enumerate(routes):
        path=r['path'];steps=len(path)
        n=floor[i]+int(extra*(i+1)/len(routes))-int(extra*i/len(routes))
        safe=n-30-(48 if i==len(routes)-1 else 0)
        frames=[12+safe*j//steps for j in range(steps)]
        if i==len(routes)-1 and frames[-1]+8>n-42: raise ValueError('title overlaps delivery')
        events=[(frames[j],p['tile']) for j,p in enumerate(path) if p['tile'] in '*!L']
        marks=[0,n]
        for ratio in (.25,.68):
            anchor=min(events,key=lambda e:abs(e[0]-n*ratio))[0]
            cut=anchor-4
            if min(abs(cut-m) for m in marks)>=min(42,n*.2):marks.append(cut)
        marks.sort()
        for j,(f,e) in enumerate(zip(marks,marks[1:])):
            kind=['reveal','tracking','approach'][min(j,2)]
            yaw,end_yaw,el,end_el,zoom,end_zoom,follow,height=lens(genre,j)
            result.append(dict(first=offset+f,end=offset+e,stage=i,name=kind,angle=yaw,drift=end_yaw-yaw,el=el,
                endEl=end_el,follow=follow,height=height,zoom=zoom,endZoom=end_zoom,final=e==n,keys={m-f:p['key'] for m,p in zip(frames,path) if f<=m<e},
                triggers=[dict(frame=offset+m,contact=offset+m+6,tile=v) for m,v in events if f<=m<e]))
        offset+=n
    return result
