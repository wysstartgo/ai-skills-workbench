const $=id=>document.getElementById(id),clamp=(v,l=0,h=1)=>Math.max(l,Math.min(v,h))
const V=T.Vector3,lerp=(a,b,k)=>a+(b-a)*k,smooth=x=>clamp(x)**2*(3-2*clamp(x))
const params=new URLSearchParams(location.search),film=params.has('studio-film'),lab=film||params.has('studio-test')
const reversed=game.rule==='shade', events=game.levels.flatMap(l=>l.events), serial='flight-'+game.seed
document.title=game.title+' · '+game.subtitle
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:lab,powerPreference:'high-performance'})
document.body.prepend(renderer.domElement)
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=game.exposure||1.13
const scene=new T.Scene(),camera=new T.PerspectiveCamera(54,1,.075,240),env=vault(T,scene,renderer)
const orrery=createOrrery(T,scene),hero=createMoth(T);scene.add(hero.root)
const showObjects=obstacles(T,scene,env,events,reversed)
const light=new T.PointLight(0xffaf42,2,7);scene.add(light)
const halo=env.glow(scene,0x1aa4cd,5,.31)
let portrait=false,touch=false
function resize(){
 portrait=innerWidth<innerHeight*.88
 const scale=film?1:Math.min(devicePixelRatio,game.dpr||1.65,2050/innerWidth)
 renderer.setPixelRatio(scale);renderer.setSize(innerWidth,innerHeight,false)
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
 touch=matchMedia('(pointer:coarse)').matches||navigator.maxTouchPoints>0
 document.body.classList.toggle('touch',touch)
 $('hint').textContent=touch?'拖动 · 飞行':'方向键 · 飞行　　空格 · 收翼'
}
resize();window.addEventListener('resize',()=>{resize();if(lab)draw()})
const particles=[],trail=[],traces=[]
for(let i=0;i<42;i++){
 const p=env.glow(scene,0xffd26d,.2,1);p.visible=false;particles.push(p)
}
for(let s of [-1,1]){
 const data=new Float32Array(24*3),geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.BufferAttribute(data,3))
 const line=new T.Line(geo,new T.LineBasicMaterial({transparent:true,opacity:.6,blending:T.AdditiveBlending,color:0x96fff5,depthWrite:false}))
 line.frustumCulled=false;scene.add(line);trail.push({line,data,s})
}
function get(key){try{return localStorage.getItem(serial+key)}catch{return null}}
function put(key,val){try{localStorage.setItem(serial+key,val)}catch{}}
let muted=get('mute')==='1',music=game.music&&!lab?new Audio(game.music):null,ac,fx
if(music){music.loop=true;music.volume=.52}
function audioOn(){
 if(lab||muted)return
 if(music)music.play().catch(()=>{})
 if(game.effects&&!ac&&window.AudioContext){
  ac=new AudioContext()
  ac.decodeAudioData(Uint8Array.from(atob(game.effects.split(',')[1]),x=>x.charCodeAt(0)).buffer).then(v=>fx=v).catch(()=>{})
 }
 if(ac)ac.resume().catch(()=>{})
}
function sound(i,rate=1){
 if(!ac||!fx||muted||lab)return
 const s=ac.createBufferSource(),g=ac.createGain()
 s.buffer=fx;s.playbackRate.value=rate;g.gain.value=[.86,.42,.55,.72,.82][i]
 s.connect(g).connect(ac.destination)
 s.start(0,(game.sounds||[0,1.96,4,7.96,8.35])[i],(game.durations||[1.6,.82,1.14,.41,1.6])[i])
}
function mute(){
 $('waves').setAttribute('d',muted?'M16 9L22 15M22 9L16 15':'M16 8Q20 12 16 16M19 5Q25 12 19 19')
 $('sound').setAttribute('aria-pressed',String(muted))
 if(muted){music?.pause();ac?.suspend().catch(()=>{})}
}
mute()
const s={mode:'menu',t:0,stage:0,d:0,x:0,y:0,vx:0,vy:0,idx:0,fold:0,fire:0,total:0,hp:3,bonus:0,streak:0,flash:0,hit:0,flare:0,notice:0}
const keys=new Set(),destination={x:0,y:0}
let grace=0,folding=false,drag=null,chapterBase=0,chapterBonus=0,hard=false,reason='',pending=0
let memory=Number(get('best'))||0,saved=null
try{saved=JSON.parse(get('save'))}catch{}
function validSave(v){
 if(!v||![1,2].includes(v.stage)||!Number.isInteger(v.total)||!Number.isInteger(v.bonus)||typeof v.hard!=='boolean')return false
 const cleared=game.levels.slice(0,v.stage),past=cleared.flatMap(l=>l.events)
 return v.total>=cleared.reduce((sum,l)=>sum+l.goal,0)&&v.total<=past.filter(e=>e.kind==='light').length&&v.bonus>=0&&v.bonus<=past.filter(e=>e.branch).length
}
if(!validSave(saved))saved=null

function resetControls(){keys.clear();drag=null;folding=false;$('fold').classList.remove('down')}
function ui(){
 const m=s.mode,playing=m==='play'||m==='ignite',home=m==='menu'
 $('curtain').hidden=playing;$('hud').hidden=!playing;$('pause').hidden=!playing
 $('controls').hidden=film
 $('title').classList.toggle('short',!home||game.title.length>3)
 const tip=touch?'在画面上拖动飞行　·　按住右下角收翼':'方向键或 WASD 飞行　·　按住空格收翼'
 const words=reversed?'收翼藏光，展翅穿环。':'展翅接住星火，收翼穿过青色齿环。'
 const labels={
  menu:[game.subtitle,game.title,reversed?'光太刺眼，夜空忘了星星。\n'+words:'天文钟停了，世上只剩下最后一只蛾。\n'+words,saved?'接续 · '+game.levels[saved.stage].name:'启 程　 ›',tip],
  pause:['PAUSE','时针暂歇',words+'\n每章集齐目标星火，失误可从章首重飞。','继续飞行',tip],
  lost:['REWIND','星火未熄',reason+'\n'+words,'重试本章',tip],
  end:[game.subtitle,hard?'星轨大师':reversed?'静夜归来':'长夜已尽',game.ending+'\n星火 '+s.total+'　双环 '+s.bonus+'　最佳积分 '+memory,'再飞一次','']
 }
 if(playing&&document.activeElement instanceof HTMLButtonElement)document.activeElement.blur()
 if(!playing){
  const [cap,title,desc,start,help]=labels[m]
  $('eyebrow').textContent=cap;$('title').textContent=title;$('desc').textContent=desc
  $('start').textContent=start;$('help').textContent=help
  $('alt').hidden=false
  $('alt').textContent=home?(saved?'从头启程':'试炼模式 · 加速无吸附'):m==='end'?'试炼模式 · 加速无吸附':'返回起点'
 }
}
function notify(text,secs=1.6){$('notice').textContent=text;s.notice=secs}
function startStage(i,total,bonus){
 resetControls();s.t=i*140/(game.speed*(hard?1.22:1));chapterBase=total;chapterBonus=bonus
 Object.assign(s,{stage:i,x:0,y:0,vx:0,vy:0,d:i*140,idx:events.findIndex(e=>e.d>i*140),fire:0,total,bonus,mode:'play',hp:3,streak:0,fold:0,hit:0,flash:0,flare:0})
 destination.x=destination.y=0;pending=grace=0
 for(const p of particles)p.visible=false
 traces.length=0;ui();audioOn();notify((hard?'试炼　':'')+['第一刻 · 星火落在翅上','第二刻 · 齿轮开始游移','第三刻 · 把光送回日心'][i],2)
}
function begin(){
 if(s.mode==='menu'){hard=!!saved?.hard;startStage(saved?.stage||0,saved?.total||0,saved?.bonus||0)}
 else if(s.mode==='pause'){s.mode=pending?'ignite':'play';ui();audioOn()}
 else if(s.mode==='lost')startStage(s.stage,chapterBase,chapterBonus)
 else if(s.mode==='end'){hard=false;startStage(0,0,0)}
}
function pause(){
 if(s.mode==='pause')return begin()
 if(!['play','ignite'].includes(s.mode))return
 s.mode='pause';resetControls();ui();music?.pause();ac?.suspend().catch(()=>{})
}
function loss(why){reason=why;s.mode='lost';resetControls();ui()}
$('start').onclick=begin;$('pause').onclick=pause
$('alt').onclick=()=>{
 if(s.mode==='menu'||s.mode==='end'){
  hard=s.mode==='end'||!saved;saved=null;put('save','');startStage(0,0,0)
 }else{s.mode='menu';pending=0;s.stage=0;s.total=0;s.vx=s.vy=0;s.d=0;s.idx=0;s.x=s.y=s.fold=s.hit=s.flare=0;for(const p of particles)p.visible=false;music?.pause();ui()}
}
$('sound').onclick=()=>{muted=!muted;put('mute',muted?1:0);mute();if(!muted&&s.mode!=='pause')audioOn()}
function fold(on){
 if(on&&s.mode==='ignite'){finish();return}
 if(s.mode!=='play')return
 if(on&&!folding)sound(1)
 folding=on;$('fold').classList.toggle('down',on)
}
function finish(){
 s.mode='end';pending=0;grace=0;memory=Math.max(memory,s.total+s.bonus)
 put('best',memory);put('save','');saved=null;resetControls();s.flash=1;ui();sound(4)
}
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey)return
 if(e.repeat){if(e.code==='Space'||e.code==='Enter')e.preventDefault();return}
 const k=e.code
 if(!['Enter','Escape','Space','KeyM','KeyR','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','KeyA','KeyS','KeyW','KeyD'].includes(k))return
 if(e.target instanceof HTMLButtonElement&&e.target.matches(':focus-visible')&&k==='Enter')return
 e.preventDefault()
 if(k==='Escape')pause()
 else if(k==='KeyM')$('sound').click()
 else if(k==='KeyR'&&['play','lost'].includes(s.mode))startStage(s.stage,chapterBase,chapterBonus)
 else if(k==='Enter'){if(s.mode==='ignite')finish();else begin()}
 else if(k==='Space'){if(['menu','lost','end','pause'].includes(s.mode))begin();else fold(true)}
 else keys.add(k)
})
window.addEventListener('keyup',e=>{keys.delete(e.code);if(e.code==='Space')fold(false)})
window.addEventListener('blur',()=>{if(!lab&&['play','ignite'].includes(s.mode))pause()})
$('fold').onpointerdown=e=>{e.preventDefault();$('fold').setPointerCapture(e.pointerId);fold(true)}
$('fold').onlostpointercapture=()=>fold(false)
const canvas=renderer.domElement
canvas.onpointerdown=e=>{
 if(s.mode==='ignite'){finish();return}
 if(s.mode!=='play')return
 drag={id:e.pointerId,x:e.clientX,y:e.clientY,a:s.x,b:s.y}
 canvas.setPointerCapture(e.pointerId)
}
canvas.onpointermove=e=>{
 if(!drag||e.pointerId!==drag.id)return
 destination.x=clamp(drag.a+(e.clientX-drag.x)*11/innerWidth,-4,4)
 destination.y=clamp(drag.b-(e.clientY-drag.y)*9/innerHeight,-2.6,2.6)
}
canvas.onlostpointercapture=()=>drag=null
const expected=e=>(e.kind==='gate')!==reversed
function aim(e,t=s.t,i=s.idx){return [e.x+e.swing*Math.sin(t*1.6+i),e.y]}
function burst(x,y,z,color){
 particles.forEach((p,i)=>{
  const a=i*2.4,r=.7+((i*37)%13)*.23
  p.position.set(x,y,z);p.material.color.set(color)
  p.userData={x:Math.cos(a)*r,y:Math.sin(a)*r,life:.45+(i%7)*.077}
  p.visible=true
 })
}
function impact(e){
 const gate=e.kind==='gate',[x,y]=aim(e)
 const gap=Math.hypot(s.x-x,s.y-y),extra=e.branch&&Math.hypot(s.x+e.x,s.y+e.y)<.98
 const posture=expected(e)?s.fold>.65:s.fold<.4
 const ok=posture&&(extra||gap<(gate?(hard?.72:1.04):(hard?1.12:1.52)))
 const cue={d:e.d,t:s.t,kind:e.kind,fold:s.fold,miss:extra?Math.hypot(s.x+e.x,s.y+e.y):gap,ok,extra:!!extra}
 traces.push(cue)
 if(ok){
  if(gate){grace=.19;sound(2);s.flare=.67;notify('穿环　✧',.8)}
  else{
   s.fire++;s.total++;s.streak++
   const repair=extra&&s.hp<3
   if(extra){s.bonus++;if(repair)s.hp++}
   s.flare=.58;sound(0,1+Math.min(s.streak,6)*.055)
   notify(extra?(repair?'双环 +1　·　修复一枚羽片':'双环 +1　·　羽片已满'):s.fire===game.levels[s.stage].goal?'星火已足　·　继续向前':'星火　+'+1,.98)
  }
  burst(s.x,s.y,-s.d,gate?0x71ffff:0xffd26b)
 }else if(gate){
  s.hp--;s.streak=0;s.hit=1;sound(3)
  burst(s.x,s.y,-s.d,0xff6131)
  const why=posture?'飞偏了，跟住移动的环心。':reversed?'进入齿环前要松开展翼。':'收翼晚了，穿环前按住收翼。'
  if(!s.hp)loss(why);else notify(why,1.35)
 }else{notify(posture?'偏离星火　·　跟住光点':reversed?'按住收翼，藏住星光':'松开收翼，才能接住星火',1.25);s.streak=0}
}
function advance(dt){
 if(s.mode==='pause')return
 if(s.mode==='lost'||s.mode==='end')s.vx=s.vy=0
 s.t+=dt;s.hit=Math.max(0,s.hit-2*dt);s.flare=Math.max(0,s.flare-dt*1.45);s.notice-=dt;s.flash=Math.max(0,s.flash-dt*.72)
 if(s.mode==='ignite'){pending+=dt;s.fold*=Math.exp(-dt*5);return}
 if(s.mode!=='play')return
 grace-=dt
 s.fold=lerp(s.fold,(grace>0?!reversed:folding)?1:0,1-Math.exp(-dt*13))
 const axis=(a,b)=>Number(keys.has(a)||keys.has(b))
 const dx=axis('ArrowRight','KeyD')-axis('ArrowLeft','KeyA'),dy=axis('ArrowUp','KeyW')-axis('ArrowDown','KeyS')
 const e=events[s.idx],delta=e?e.d-s.d:999
 if(dx||dy){destination.x=s.x;destination.y=s.y}
 let vx=dx*5.45,vy=dy*5.1
 if(s.d>410){vx=-s.x*3;vy=-s.y*3}
 else if(drag||film){vx=clamp((destination.x-s.x)*8,-6.8,6.8);vy=clamp((destination.y-s.y)*8,-6,6)}
 else if(e&&!hard&&delta<10&&!dx&&!dy){
  const [x,y]=aim(e),dist=Math.hypot(s.x-x,s.y-y)
  const bonus=e.branch&&Math.hypot(s.x+e.x,s.y+e.y)<Math.min(1.02,dist)
  if(bonus||dist<2.2){
   vx=((bonus?-e.x:x)-s.x)*2.6;vy=((bonus?-e.y:y)-s.y)*2.6
  }
 }
 const response=1-Math.exp(-dt*13)
 s.vx=lerp(s.vx,vx,response);s.vy=lerp(s.vy,vy,response)
 s.x=clamp(s.x+s.vx*dt,-4,4);s.y=clamp(s.y+s.vy*dt,-2.6,2.6)
 s.d+=dt*game.speed*(hard?1.22:1)
 if(e&&s.d>=e.d){impact(e);s.idx++}
 if(s.mode==='play'&&s.d>=(s.stage+1)*140-.0001){
  if(s.fire<game.levels[s.stage].goal){loss('本章还差 '+(game.levels[s.stage].goal-s.fire)+' 枚星火。');return}
  if(s.stage===2){s.d=420;pending=.001;s.mode='ignite';s.notice=0;resetControls();ui();return}
  chapterBase=s.total;chapterBonus=s.bonus;s.stage++;s.fire=0;s.hp=3
  saved={total:s.total,bonus:s.bonus,stage:s.stage,hard};put('save',JSON.stringify(saved))
  sound(4);notify(s.stage===1?'Ⅱ　星轮转动　·　双环修复羽片并加分':'Ⅲ　最后一程　·　向着日心',2.4)
 }
}
function hud(){
 const e=events[s.idx],l=game.levels[s.stage],percent=s.d/4.2+'%'
 $('chapter').textContent=['Ⅰ','Ⅱ','Ⅲ'][s.stage]+'　'+l.name
 $('score').textContent=(s.fire>=l.goal?'✦ '+s.fire+'　✓':'✦ '+s.fire+' / '+l.goal)+(s.bonus?'　◎ '+s.bonus:'')
 $('health').textContent='◆'.repeat(s.hp)+'◇'.repeat(3-s.hp)
 $('fill').style.width=percent;$('dot').style.left=percent
 $('notice').hidden=s.notice<=0
 $('hint').hidden=!e
 $('notice').style.opacity=clamp(s.notice*4)
 $('fold').textContent=s.mode==='ignite'?'点燃':'收翼'
 $('aim').hidden=!e
 if(!e){$('prompt').style.color='#ffe69a';$('prompt').textContent=s.mode==='ignite'?(touch?'轻触 · 交出星火':'按下空格 · 交出星火'):'向着日心';return}
 const [x,y]=aim(e),distance=e.d-s.d,point=new V(x,y,-e.d).project(camera)
 const cold=expected(e),a=$('aim')
 const bonus=e.branch&&Math.hypot(s.x+e.x,s.y+e.y)<Math.hypot(s.x-x,s.y-y)
 if(bonus)point.set(-e.x,-e.y,-e.d).project(camera)
 a.style.left=50+point.x*50+'%';a.style.top=50-point.y*50+'%'
 a.style.color=cold?'#8ffffa':'#ffe19b';a.style.opacity=clamp((distance-5)/6)
 a.style.transform='translate(-50%,-50%) scale('+(.96+clamp(distance/16)*.47)+')'
 const dx=(bonus?-e.x:x)-s.x,dy=(bonus?-e.y:y)-s.y,dir=(Math.abs(dx)>.72?(dx>0?'→':'←'):'')+(Math.abs(dy)>.66?(dy>0?'↑':'↓'):'')
 const verb=cold?(folding?'保持收翼':touch?'按住收翼':'按住空格收翼'):(folding?'松开展翅':'展翅')
 $('prompt').textContent=(dir||'◎')+'　'+verb+' · '+(e.kind==='gate'?'穿环':e.branch?(bonus?'双环 +1 分':'星火 · 另侧双环'):reversed?'藏光':'接星火')
 $('prompt').style.color=a.style.color
}
const embers=Array.from({length:18},()=>{
 const gem=new T.Mesh(new T.OctahedronGeometry(.079),new T.MeshBasicMaterial({color:0xffe491,toneMapped:false}))
 scene.add(gem);env.glow(gem,0xff9a22,.63,.54);return gem
})
let previous=0
function draw(shot='',u=0){
 const {d,t,x,y}=s,home=s.mode==='menu',end=s.mode==='end',cover=home||end||s.mode==='lost'||s.mode==='pause'
 const dt=Math.max(0,t-previous);previous=t
 const dawn=clamp(smooth((d-345)/85)*.52+(end?.48*(1-s.flash):0))
 const bank=clamp(s.vx*.12,-1,1),h=y+Math.sin(4*t)*.045
 const offset=home?.45*Math.sin(t*.92):0
 hero.root.position.set(x+offset,h,-d)
 hero.root.rotation.set((home?.47:.19)+s.vy*.035,home?Math.sin(t*.58)*.25:-bank*.42,-bank*.48+Math.sin(t*1.6)*.035)
 hero.update({time:t,dt,fold:s.fold,bank,energy:s.total/14,boost:s.flare})
 const gathering=smooth((d-410)/10)
 embers.forEach((gem,i)=>{
  gem.visible=!home&&(!end||s.flash>.04)&&i<s.total
  if(!gem.visible)return
  const a=i*2.4+t*1.9
  const transfer=end?smooth(1-s.flash):0
  const r=lerp(.19+.05*Math.sin(t+i),2.6,gathering)*(1-transfer)
  gem.position.set(x+r*Math.cos(a),h+r*Math.sin(a)-.11,-d+lerp(.62+i*.142,-1-4*transfer,gathering))
  gem.scale.setScalar(lerp(.51,1.9,gathering))
 })
 light.position.set(x,h+.5,-d+1.6);light.intensity=2+5*s.flare
 halo.position.set(x,h,-d-.48);halo.material.opacity=.2+s.flare*.5
 for(const p of particles)if(p.visible){
  const v=p.userData;v.life-=dt;p.visible=v.life>0
  p.position.x+=v.x*dt;p.position.y+=v.y*dt;p.position.z+=dt*.7
  p.material.opacity=.75*clamp(v.life*3)
 }
 for(const {data,line,s:sign} of trail){
  line.visible=!cover&&s.d>1
  for(let i=0;i<24;i++){
   const k=i/23
   data[3*i]=x+sign*(.26-.16*s.fold+k*.13)-k*s.vx*.14
   data[3*i+1]=h+.025-k*.44+.046*Math.sin(t*7-k*9)-k*s.vy*.12
   data[3*i+2]=-d+.42+k*1.84
  }
  line.geometry.attributes.position.needsUpdate=true
  line.material.opacity=.16+s.flare*.72
 }
 orrery.update({distance:d,time:t,phase:s.stage,dawn});showObjects(d,t,home||shot==="portrait"?-1:s.idx,dawn)
 let fov=portrait?62:52
 function frame(a,b,c,tx,ty,tz,roll=0){
  camera.position.set(a,b,c-d);camera.lookAt(tx,ty,tz-d);camera.rotateZ(roll)
 }
 if(cover&&!film){
  if(portrait)frame(x,y+1.3,Math.max(6,3.95/camera.aspect),x,y-4.1,-7)
  else frame(x-.85,y+1.84,Math.max(5.35,6.65/camera.aspect),x-camera.aspect*1.96,y-2.15,-8)
 }else frame(x*(portrait?.93:.83),y*.9+2.01,portrait?Math.max(6.6,3.3/camera.aspect):6.47,x*.55,y*.55-.16,-10,-bank*.065+s.hit*.04*Math.sin(52*t))
 if(shot==='portrait'){
  hero.root.rotation.x=.46
  frame(x-1.6+u*2,y+1.46,2.62+u*2.1,x,h,0,.32-.35*u)
 }
 if(shot==='bank')frame(x+2.7-u*2,y+.92,4,x,y,-1.7,-.35+u*.44)
 if(shot==='wing')frame(x-.56,y+2.93,2.29,x,h,0,.17-u*.46)
 if(shot==='profile')frame(x+3.1,y+1.6,1.3+2.5*u,x,h,0,-.17)
 if(shot==='orbit')frame(x-3.1+u*5.2,y+2+u,4.6,x,y,-2.3,.24-u*.48)
 if(shot==='rise')frame(x*.9,y*.75+2.1,5.1+u*2,x*.49,y*.45,-9)
 if(shot==='title')frame(x-.65,y+1.68,6.6+u*1.65,x-5,y-1,-9)
 camera.fov=fov;camera.updateProjectionMatrix();env.update(camera,t,d,dawn)
 renderer.render(scene,camera)
 if(!film){
  $('veil').style.background=s.hit?'#ff3e1a':'#fff0c8'
  $('veil').style.opacity=Math.max(s.hit*.22,s.flash*.32)
  if(!cover)hud()
 }
}
function tick(seconds,shot,u){
 let remain=seconds
 while(remain>1e-8){
  const dt=Math.min(1/90,remain)
  if(film&&s.mode==='play'){
   const e=events[s.idx],delta=e?e.d-s.d:0
   folding=e&&expected(e)&&delta<5.2
   const [x,y]=e?aim(e,s.t+.12):[0,0]
   destination.x=x;destination.y=y
  }
  advance(dt);remain-=dt
 }
 draw(shot,u)
}
window.studioState=()=>({...s,hard,muted,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,traces:traces.slice()})
ui()
if(film){
 document.querySelector('main').hidden=true;$('glass').hidden=true
 startStage(0,0,0)
 const out=document.createElement('canvas'),g=out.getContext('2d')
 out.width=innerWidth;out.height=innerHeight
 window.studioFrame=({distance,name,u})=>{
  if(name==='title'&&s.mode==='ignite')finish()
  tick(name==='title'?1/24:Math.max(0,(distance-s.d)/game.speed),name,u)
  if(s.mode==='lost'||traces.some(e=>!e.ok))throw Error('Replay diverged at '+s.d)
  const w=out.width,h=out.height
  g.drawImage(canvas,0,0,w,h);g.save();g.scale(w/1920,h/1080)
  const edge=g.createRadialGradient(960,510,390,960,510,1140)
  edge.addColorStop(0,'#00000000');edge.addColorStop(1,'#020617ac')
  g.fillStyle=edge;g.fillRect(0,0,1920,1080)
  if(name==='title'){
   const fade=g.createLinearGradient(0,0,1230,0)
   fade.addColorStop(0,'#020914f3');fade.addColorStop(1,'#04112700')
   g.fillStyle=fade;g.fillRect(0,0,1920,1080)
   g.globalAlpha=smooth(u*4);g.fillStyle='#ffde9e';g.textAlign='center'
   g.font='600 185px "Songti SC",serif';g.fillText([...game.title].join(' '),516,568,810)
   g.font='33px Georgia';g.fillText([...game.subtitle].join('  '),516,665,800)
   g.globalAlpha=.48*clamp(1-u*5);g.fillStyle='#ffedc5';g.fillRect(0,0,1920,1080)
  }
  g.restore();return out.toDataURL('image/jpeg',.962).split(',')[1]
 }
}else if(lab)window.studioTick=n=>tick(n)
else{
 let last=performance.now()
 function loop(now){tick(Math.max(0,Math.min(.075,(now-last)/1000)));last=now;requestAnimationFrame(loop)}
 requestAnimationFrame(loop)
}
draw()
