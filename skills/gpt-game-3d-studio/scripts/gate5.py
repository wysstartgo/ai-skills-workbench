"""Final delivery gate. Editorial judgement is explicit. Never infer a score from automation."""
from decimal import Decimal
import json
from pathlib import Path
from studio import WEIGHTS
from cinematic import CHECKS,VISUAL
from vision5 import validate_evidence
from factory import digest,verify,load,save,collect,fingerprint

MINIMUM=Decimal('9.5')

def grade(rows):
    if set(rows)!=set(WEIGHTS):raise ValueError('All nine dimensions are required')
    total=Decimal(0)
    for k,w in WEIGHTS.items():
        v=rows[k]['score']
        if type(v) not in (int,float) or not 0<=v<=10:raise ValueError('Missing or invalid score for '+k)
        total+=Decimal(str(v))*w
    return total/100

def form(d):
    card={'build':d.name,'manifest':digest(d/'manifest.json'),'reviewer':'',
            'blockers':[],'warningReview':'','playerExperience':'','deliveryChecked':False,
            'ratings':{k:dict(weight=w,score=None,evidence=[],observation='',polish='') for k,w in WEIGHTS.items()}}
    if load(d/'design.json').get('reviewVersion') in (3,4):
        card['cinematic']={key:'' for key in CHECKS}
    if load(d/'design.json').get('reviewVersion')==4:
        card['playtest']={key:'' for key in ('firstInput','mistake','recovery','alternative','finalBeat','audio')}
    return card

def consider(project,d,review,check_inputs=True):
    rows=verify(d)
    if review['build']!=d.name or review['manifest']!=digest(d/'manifest.json'):
        raise ValueError('Stale review: changed build or manifest')
    if check_inputs:
        b=load(project/'brief.json')
        current=fingerprint(project,collect(project,b),project/'score.mp3')
        if not d.name.startswith(current+'-'):raise ValueError('Changed inputs. Build and review again.')
    pilot=load(d/'pilot.json')
    visual=load(d/'visual.json')
    film=load(d/'film.json') if 'film.json' in rows else None
    if pilot.get('status')!='verified' or pilot.get('issues')!=[] or visual.get('issues')!=[]:
        raise ValueError('Unresolved QA issues')
    if film and (film['issues'] or film['motion']['issues'] or film['motion']['blanks_s']):
        raise ValueError('Unresolved film issues')
    warnings=visual['warnings']+(film['motion']['warnings'] if film else [])
    if warnings and not review['warningReview'].strip():raise ValueError('Explain the remaining warnings')
    if not review['reviewer'].strip() or not review['playerExperience'].strip() or review['deliveryChecked'] is not True:
        raise ValueError('Missing play and delivery review')
    if not isinstance(review['blockers'],list) or review['blockers']:raise ValueError('Resolve blockers first')
    version=load(d/'design.json').get('reviewVersion',1)
    if version not in (1,2,3,4):raise ValueError('Unsupported review version')
    v2=version>=2
    cards=review['ratings']
    score=grade(cards)
    media=set()
    if version>=3:
        if 'art-review.jpg' not in rows:
            raise ValueError('Missing art target. Add art-target.png to the project and rebuild.')
        media.add(str(d/'art-review.jpg'))
        notes=review.get('cinematic',{})
        if not isinstance(notes,dict) or any(not isinstance(notes.get(k),str) or not notes[k].strip() for k in CHECKS):
            raise ValueError('Complete the six cinematic observations')
        if len({notes[k].strip().casefold() for k in CHECKS})!=len(CHECKS):
            raise ValueError('Use distinct cinematic observations')

    if version==4:
        play=review.get('playtest',{})
        required=form(d)['playtest']
        if not isinstance(play,dict) or any(not isinstance(play.get(k),str) or not play[k].strip() for k in required):
            raise ValueError('Missing independent playtest notes')
        if len({play[k].strip().casefold() for k in required})!=len(required):
            raise ValueError('Record distinct playtest observations')
        if '-full-' in d.name and (not film or load(d/'filming.json')['status']!='verified'):
            raise ValueError('Missing verified film')
    for k,card in cards.items():
        files=card['evidence']
        if card['weight']!=WEIGHTS[k] or not card['observation'].strip() or (v2 and not card['polish'].strip()) or not files or not isinstance(files,list):
            raise ValueError('Missing observation or evidence: '+k)
        if k in ('style','material','lighting','depth','model','life') and not any(s.startswith('captures/') and s.endswith('.png') for s in files):
            raise ValueError('Expected gameplay image for '+k)
        if k in ('feedback','stability') and 'pilot.json' not in files:raise ValueError('Expected pilot.json for '+k)
        if k=='motion' and film and 'trailer.mp4' not in files:raise ValueError('Review the actual trailer')
        if k=='motion' and not film and not any(s.startswith('captures/moved-') for s in files):
            raise ValueError('Review movement, include a moved capture')
        for s in files:
            if s not in rows or not (s.startswith('captures/') or s in ('pilot.json','film.json','visual.json','trailer.mp4')):
                raise ValueError('Unrecognized build evidence '+s)
            media.add(str(d/s))
    if not any('/captures/level-' in s for s in media):raise ValueError('Need a starting play frame')
    if not any('/captures/moved-' in s for s in media):raise ValueError('Need a post-input frame')
    import os
    pwd=Path.cwd()
    try:
        os.chdir(d)
        validate_evidence(sorted(media))
    finally:os.chdir(pwd)
    visual_ok=version<3 or all(Decimal(str(cards[k]['score']))>=MINIMUM for k in VISUAL)
    return dict(build=d.name,score=str(score),minimum=str(MINIMUM),passed=score>=MINIMUM and visual_ok,
                subjective=True,priorities=sorted([k for k in WEIGHTS if cards[k]['score']<9.5],
                key=lambda k:WEIGHTS[k]*(10-cards[k]['score']),reverse=True))

def adjudicate(project,d,primary,second,check_inputs=True):
    """Two independent records. Do not average away a failed review."""
    a=consider(project,d,primary,check_inputs)
    if not second:raise ValueError('Missing independent review')
    if primary['reviewer'].strip().casefold()==second['reviewer'].strip().casefold():
        raise ValueError('Distinct reviewer identities required')
    if (primary['playerExperience'].strip()==second['playerExperience'].strip() or
        all(primary['ratings'][k]['observation'].strip()==second['ratings'][k]['observation'].strip() for k in WEIGHTS)):
        raise ValueError('Independent observations required')
    b=consider(project,d,second,check_inputs)
    if load(d/'design.json').get('reviewVersion') in (3,4) and all(
            primary['cinematic'][k].strip().casefold()==second['cinematic'][k].strip().casefold() for k in CHECKS):
        raise ValueError('Independent cinematic observations required')
    if load(d/'design.json').get('reviewVersion')==4 and primary['playtest']==second['playtest']:
        raise ValueError('Independent playtest observations required')
    scores=[Decimal(r['score']) for r in (a,b)]
    return dict(build=d.name,score=str(min(scores)),minimum=str(MINIMUM),
                passed=all(r['passed'] for r in (a,b)),subjective=True,
                reviews=[a,b],priorities=list(dict.fromkeys(a['priorities']+b['priorities'])))

def certificate_report(project,d,certificate):
    if load(d/'design.json').get('reviewVersion') in (2,3,4) or 'independent' in certificate:
        report=adjudicate(project,d,certificate['card'],certificate.get('independent'),False)
    else:
        report=consider(project,d,certificate['card'],False)
    if report!=certificate.get('report'):raise ValueError('Approval report mismatch')
    return report

def run_gate(project):
    pending=load(project/'candidate.json')
    d=project/'builds'/pending['build']
    if d.parent!=project/'builds' or d.name in ('..','.'):raise ValueError('Invalid build')
    if load(project/'pipeline.json')['revision']!=d.name:raise ValueError('candidate superseded')
    path=project/'reviews'/(d.name+'.json')
    card=load(path)
    try:
        independent=load(path.with_suffix('.independent.json'))
        report=adjudicate(project,d,card,independent)
    except Exception as exc:
        save(path.with_suffix('.result.json'),dict(passed=False,reason=str(exc)))
        raise
    save(path.with_suffix('.result.json'),report)
    if not report['passed']:
        raise ValueError('Polish required: '+json.dumps(report))
    certificate={'card':card,'independent':independent,'report':report}
    save(project/'reviews'/(d.name+'.passed.json'),certificate)
    save(project/'current.json',dict(build=d.name,entry='builds/'+d.name+'/index.html',score=report['score']))
    q=load(project/'pipeline.json')
    q.update(stage='delivery',status='complete',score=report['score'])
    save(project/'pipeline.json',q)
    print(json.dumps(report))
