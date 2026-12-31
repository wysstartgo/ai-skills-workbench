// Fixed decision windows keep touch controls and deterministic input replays in sync.
const $=q=>document.querySelector(q), film=location.search.includes('studio-film')
const race=game.genre==='slalom', duel=game.genre==='duel'
const imported=new Map(), loader=new window.StudioKit.GLTFLoader()
loader.setMeshoptDecoder(window.StudioKit.MeshoptDecoder)
for(const [role,encoded] of Object.entries(game.models||{})){
 const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
 const gltf=await loader.parseAsync(bytes.buffer,'')
 const root=gltf.scene
 const bounds=new T.Box3().setFromObject(root)
 const size=bounds.getSize(new T.Vector3()),center=bounds.getCenter(new T.Vector3())
 const span=Math.max(size.x,size.y,size.z)
 if(!Number.isFinite(span)||span<=0)throw Error('Invalid model bounds for '+role)
 const pivot=new T.Group()
 root.position.sub(new T.Vector3(center.x,bounds.min.y,center.z))
 pivot.add(root)
 pivot.scale.setScalar(({boat:2.65,fighter:2.55,opponent:2.55,mill:4.9})[role]/span)
 root.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true})
 imported.set(role,{pivot,clips:gltf.animations})
}
let mixers=[]
function replaceModel(parent,role){
 const model=imported.get(role)
 if(!model)return
 parent.clear()
 const instance=window.StudioKit.clone(model.pivot)
 parent.add(instance)
 if(model.clips.length){
  const mixer=new T.AnimationMixer(instance.children[0])
  mixer.clipAction(model.clips[0]).play()
  mixers.push(mixer)
 }
}
const keys=['ArrowLeft','ArrowUp','ArrowRight']
const labels=race?['左转','直行','右转']:duel?['格挡','反击','修复']:['蓄水','浇灌','采收']
const rules=race?'看下一排航标选航道。星标得分，碰礁损失一点船体。':
 duel?'格挡蓄力，反击消耗全部蓄力。破绽时伤害翻倍。受击损失一点护甲。':
 '浇灌消耗一份水。长到 3 可采收，集市日收益翻倍。'
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:film})
document.body.appendChild(renderer.domElement)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFShadowMap
renderer.toneMapping=T.ACESFilmicToneMapping
renderer.toneMappingExposure=game.exposure||1.02
const cam=new T.OrthographicCamera(-8,8,7,-7,.1,95)
function fit(){
 const a=innerWidth/innerHeight,h=Math.max(14.5,15/a)
 renderer.setPixelRatio(film?(game.filmHeight||1080)/720:Math.min(devicePixelRatio,game.dpr||1.5))
 renderer.setSize(innerWidth,innerHeight)
 Object.assign(cam,{top:h/2,bottom:-h/2,left:-a*h/2,right:a*h/2})
 cam.updateProjectionMatrix()
}
window.onresize=fit;fit()
let scene,stage,level,values,turn,historyLog,mode,t,busy,player,other,track,crops,wind,pips,drift,prev,action,muted=false,flash
const music=game.music&&!film?new Audio(game.music):null
if(music){music.loop=true;music.volume=.45}
$('#mute').hidden=!music
let shapes,materials
function group(x=0,y=0,z=0,parent=scene){
 const g=new T.Group();g.position.set(x,y,z);parent.add(g);return g
}
function piece(parent,k,col,x,y,z,w,h,d){
 if(!shapes.has(k))shapes.set(k,[
  ()=>new T.BoxGeometry(1,1,1),()=>new T.CylinderGeometry(.5,.53,1,12),
  ()=>new T.IcosahedronGeometry(.55,0),()=>new T.ConeGeometry(.68,1,7),
  ()=>new T.OctahedronGeometry(.65),()=>new T.TorusGeometry(.44,.07,6,24)
 ][k]())
 if(!materials.has(col))materials.set(col,new T.MeshStandardMaterial({color:col,roughness:.7,flatShading:true}))
 const o=new T.Mesh(shapes.get(k),materials.get(col));o.scale.set(w,h,d);o.position.set(x,y,z)
 o.receiveShadow=true;o.castShadow=true;parent.add(o);return o
}
const box=(g,...a)=>piece(g,0,...a),gold=0xffbc36,white=0xffefd0,iron=0x203758,red=0xe55029,teal=0x168e8c
function tree(x,z,size){
 const g=group(x,0,z);g.scale.setScalar(size)
 piece(g,1,0x704327,0,.68,0,.26,1.4,.26)
 for(let i=0;i<3;i++)piece(g,3,[0x206155,0x2a8861,0x7cb154][i],0,1.05+i*.5,0,1.43-i*.29,1.45,1.43-i*.29)
}
function knight(x,color){
 const g=group(x,.1,0)
 for(let s of [-1,1]){
  box(g,iron,.37*s,.25,0,.56,.47,.86)
  piece(g,2,color,.94*s,1.5,0,.83,.94,1)
  box(g,gold,.93*s,1,.25,.5,.5,.62)
 }
 piece(g,1,color,0,1.08,0,1.44,1.34,1.3)
 piece(g,1,gold,0,1.62,0,1.59,.18,1.44)
 box(g,iron,0,2.1,0,1.33,.88,1.12)
 for(let a of [-1,1])box(g,0x95ffe9,.26*a,2.13,.572,.24,.14,.08)
 piece(g,1,color,0,2.52,0,1.72,.42,1.49)
 piece(g,3,gold,0,2.91,0,.62,.56,.68)
 box(g,red,0,1.68,-.54,.99,.14,1.28)
 const shield=piece(g,1,color,-.76,1.24,.77,1.32,.2,1.32);shield.rotation.x=Math.PI/2
 piece(g,4,gold,-.76,1.24,.92,.6,.7,.28)
 return g
}
function build(){
 mixers=[]
 if(scene){for(const x of [...shapes.values(),...materials.values()])x.dispose();scene.traverse(o=>o.isLight&&o.dispose?.())}
 scene=new T.Scene();shapes=new Map();materials=new Map()
 const backdrop=race?0x9de7ef:duel?0x514360:0xf9cf91
 scene.background=new T.Color(backdrop);scene.fog=new T.Fog(backdrop,25,48)
 scene.add(new T.HemisphereLight(0xfffbef,0x7993ba,1.68))
 const sun=new T.DirectionalLight(0xffe6be,2.38)
 sun.position.set(-5,12,6);sun.castShadow=true;sun.shadow.mapSize.setScalar(game.shadow||1024)
 Object.assign(sun.shadow.camera,{left:-10,right:10,bottom:-12,top:12});sun.shadow.normalBias=.035
 scene.add(sun)
 const rim=new T.DirectionalLight(duel?0xff8353:0xfff9df,1.55)
 rim.position.set(1,3,-7);scene.add(rim)
 drift=[]
 for(let i=0;i<34;i++){
  const a=i*2.4,r=10+(i%6)
  piece(scene,3,duel?0x513555:race?0x427988:0x9cab6d,r*Math.cos(a),-5,r*Math.sin(a)-9,5,5+i%8,5)
 }
 if(race){
  box(scene,0x26a6be,0,-.58,-1,42,1,45)
  for(const s of [-1,1]){
   for(let j=0;j<12;j++){
    const z=5-j*1.35
    piece(scene,2,0x466379,5.1*s,.12,z,2.3,1.3+j%3*.59,2.7)
    if(j%3===0)tree(5.2*s,z,.96)
    piece(scene,1,j%2?white:red,3.55*s,.15,z,.26,.56,.26)
   }
  }
  for(let i=0;i<42;i++)drift.push(box(scene,0x98eee6,Math.sin(i*8)*3.3,0,0,.043,.012,.2+(i%5)*.11))
  player=group(0,0,3.25)
  piece(player,2,red,0,.37,0,1.58,.85,2.65)
  box(player,white,0,.56,0,1.24,.26,1.71)
  box(player,iron,0,.8,-.25,.84,.52,.79)
  box(player,white,0,1.11,-.25,1.04,.13,.95)
  piece(player,1,iron,0,1.44,-.15,.048,.77,.048)
  box(player,gold,.22,1.73,-.15,.49,.25,.06)
  for(const s of [-1,1])box(player,0xc3fffb,.58*s,.058,1.43,.17,.1,1.66).rotation.y=.24*s
  replaceModel(player,'boat')
  track=level.sequence.map(row=>{
   const g=group()
   for(let j=0;j<3;j++){
    if(row[j]==='#')piece(g,2,0x383854,(j-1)*2.25,.36,0,1.8,1.68,1.68)
    if(row[j]==='*'){
     piece(g,4,gold,(j-1)*2.25,.98,0,1,1.22,1)
     piece(g,5,0xffdb64,(j-1)*2.25,.93,0,1.76,1.76,1.76)
    }
   }
   return g
  })
 }else if(duel){
  piece(scene,1,iron,0,-1.34,0,11.3,2.55,11.3)
  piece(scene,1,0xb97f60,0,-.05,0,10.96,.21,10.96)
  for(let j=0;j<14;j++){
   const a=j*2*Math.PI/14
   box(scene,j%2?0x704655:0x453452,4.65*Math.cos(a),.074,4.65*Math.sin(a),1.25,.05,1.74).rotation.y=-a
   if(j<7)continue
   const x=5.28*Math.cos(a),z=5.28*Math.sin(a)
   piece(scene,1,iron,x,1.2,z,.79,3,.79)
   piece(scene,1,gold,x,2.7,z,1.04,.22,1.04)
   drift.push(piece(scene,4,0xff7020,x,3.28,z,.81,1.55,.83))
  }
  for(const r of [2.4,8.5])piece(scene,5,gold,0,.1,0,r,r,.25).rotation.x=Math.PI/2
  player=knight(-2.39,teal);other=knight(2.39,red)
  replaceModel(player,'fighter');replaceModel(other,'opponent')
  player.rotation.y=.98;other.rotation.y=-.98
  flash=piece(scene,4,0xffdf8f,0,1.74,0,1,1,1)
 }else{
  box(scene,0x825232,0,-1.09,0,10.8,2,8.6)
  box(scene,0x97b550,0,0,0,11,.39,8.8)
  for(let i=0;i<7;i++)tree(-4.9+i*1.62,-3.6,.7+(i%3)*.23)
  for(let j=0;j<5;j++)tree(4.65,j*1.44-2,.66)
  const mill=group(-3,.19,-1.62)
  piece(mill,1,white,0,1.74,0,1.98,3.5,1.98)
  box(mill,0x704127,0,.67,.95,.79,1.34,.19)
  piece(mill,3,red,0,4.14,0,2.38,1.54,2.38)
  wind=group(0,3.21,1.12,mill)
  for(let i=0;i<4;i++){let g=group(0,0,0,wind);g.rotation.z=Math.PI*i/2
   box(g,0x71412e,0,.96,0,.096,2.17,.16);box(g,white,.24,1.3,0,.42,1.55,.09)}
  piece(wind,2,gold,0,0,.14,.55,.55,.55)
  replaceModel(mill,'mill')
  crops=[]
  for(let j=0;j<3;j++){
   box(scene,0x75442d,1.21,.25,j*1.72-1.28,5.95,.36,1.39)
   for(let i=0;i<4;i++){
    const g=group(-.87+i*1.36,.41,j*1.72-1.28)
    piece(g,1,0x558830,0,.71,0,.12,1.65,.12)
    for(const s of [-1,1])piece(g,2,0x68bb37,.22*s,.85,0,.96,.46,.54).rotation.z=s*.64
    piece(g,2,(j+i)%2?red:gold,0,1.57,0,.85,.85,.85)
    crops.push(g)
   }
  }
  for(let j=0;j<3;j++)drift.push(piece(scene,1,0x2cabcd,-3.16,.41,1.25+j,1.03,1,1.03))
 }
 pips=[0,1,2].map(j=>piece(scene,4,duel?0x79ffff:gold,(j-1)*.52,.46,4.3,.46,.55,.46))
}
function reset(i){
 stage=i;level=game.levels[i];turn=0;mode='play';historyLog=[];busy=0;t=0
 values=race?[1,0,2]:duel?[0,0,3]:[0,0,2]
 prev=values.slice();build();ui();render(0)
}
function ui(){
 const [x,y,z]=values,mark=level.sequence[turn],done=turn===level.sequence.length
 $('#place').textContent=(stage+1)+' / '+game.levels.length+'　'+level.name
 $('#status').textContent=race?'船体 '+z+'　星标 '+y+' / '+level.goal:duel?'护甲 '+z+'　蓄力 '+x+'　伤害 '+y+' / '+level.goal:
 '存水 '+z+'　生长 '+x+'/3　收成 '+y+' / '+level.goal
 $('#rule').textContent=rules
 const info=race?[...(mark||'')].map(c=>({'*':'★','#':'礁','.':'水'})[c]).join('　'):
  ({'!':'敌方出招','o':'敌方破绽','-':duel?'敌方蓄势':'晴天','+':'暖阳 · 生长翻倍','~':'阵雨 · 水 +1','$':'集市 · 收益翻倍'})[mark]
 $('#cue').textContent=done?'本轮结束':(turn+1)+' / '+level.sequence.length+'　'+info
 $('#panel').hidden=mode==='play'||film
 $('h2').textContent=({pause:'暂停',lost:'再试一次',chapter:'达成目标',end:'旅程完成'})[mode]||''
 $('p').textContent=mode==='end'?game.ending:mode==='lost'?(z===0&&(duel||race)?'耐久耗尽，试试提前避险。':'还差 '+(level.goal-y)+' 分。按 Z 可返回上一步。'):level.name
 $('#go').textContent=mode==='pause'?'继续':mode==='chapter'?'下一关':mode==='end'?'从头挑战':'重试'
 $('#mute').textContent=muted?'×':'♫'
}
function command(key){
 if(key==='m')muted=!muted
 if(key==='Escape'||(key==='Enter'&&mode==='pause')){
  if(mode==='play'||mode==='pause')mode=mode==='pause'?'play':'pause'
 }
 if(music){if(mode==='pause'||muted)music.pause();else music.play().catch(()=>{})}
 if(key==='Enter'&&mode!=='play')return reset(mode==='lost'?stage:(stage+1)%game.levels.length)
 if(key==='r')return reset(stage)
 if(key==='z'&&mode!=='pause'&&turn){
  values=historyLog.pop();turn--;busy=0;mode='play';prev=values.slice()
 }else if(keys.includes(key)&&mode==='play'&&!busy){
  prev=values.slice();historyLog.push(prev)
  action=keys.indexOf(key);busy=.27
  const mark=level.sequence[turn++]
  let [x,y,z]=values
  if(race){
   x=T.MathUtils.clamp(x+action-1,0,2)
   if(mark[x]==='#')z--
   if(mark[x]==='*')y++
  }else if(duel){
   if(action===0)x=Math.min(3,x+1)
   if(action===1){y+=x*(mark==='o'?2:1);x=0}
   if(mark==='!'&&action!==0)z--
   if(action===2)z=Math.min(3,z+1)
  }else{
   if(action===0)z=Math.min(3,z+2)
   if(action===1&&z>0&&x<3){x=Math.min(3,x+(mark==='+'?2:1));z--}
   if(action===2&&x===3){x=0;y+=mark==='$'?2:1}
   if(mark==='~')z=Math.min(z+1,3)
  }
  values=[x,y,z]
 }
 ui()
}
function render(dt,shot){
 if(mode!=='pause'){
  t+=dt
  for(const mixer of mixers)mixer.update(dt)
  if(busy){
   busy=Math.max(0,busy-dt)
   if(!busy){
    if((race||duel)&&!values[2])mode='lost'
    else if(turn===level.sequence.length)mode=values[1]<level.goal?'lost':stage+1===game.levels.length?'end':'chapter'
    ui()
   }
  }
 }
 const u=1-busy/.27,k=u*u*(3-2*u),a=Math.sin(u*Math.PI),v=prev.map((x,j)=>x+(values[j]-x)*k)
 if(race){
  player.position.x=(v[0]-1)*2.25;player.position.y=.12+.08*Math.sin(3*t)+a*.13
  player.rotation.z=(prev[0]-values[0])*.25*a;player.rotation.y=player.rotation.z
  track.forEach((g,j)=>{
   g.position.z=3.25-(j-turn+2-k)*2.81
   g.visible=j>=turn-(busy?1:0)&&g.position.z>-15
   g.scale.setScalar(j===turn-1?1-k:1)
  })
  drift.forEach((m,j)=>m.position.z=6-(j*2.83+50-t*1.1%20-k*1.9-turn*1.9%20+60)%20)
 }else if(duel){
  player.position.x=-2.39+(action===1?1.86:.32)*a;player.rotation.z=-.12*a
  other.position.x=2.39-(level.sequence[turn-1]==='!'?1.47:.1)*a
  player.position.y=.1+.09*a+.018*Math.sin(t*5)
  other.rotation.z=(values[1]>prev[1]?-.38:.19)*a
  drift.forEach((f,i)=>f.scale.y=1.48+.38*Math.sin(i+5*t))
  flash.visible=!!busy;flash.scale.setScalar(1.43*a)
 }else{
  wind.rotation.z=t*.53+turn*.35+u*.35
  crops.forEach((m,i)=>{m.scale.y=.12+v[0]*.32;m.rotation.z=.066*Math.sin(t*2+i);m.children[3].visible=v[0]>2.5})
  drift.forEach((m,i)=>{m.visible=v[2]>i;m.scale.y=Math.min(1,Math.max(0,v[2]-i))*1.12})
 }
 pips.forEach((o,j)=>{o.visible=j<values[duel?0:2];o.rotation.y=t*1.6})
 const yaw=shot?shot.angle:race?.085:duel?.18:.45
 const height=shot?19*Math.tan(shot.el):race?17:duel?10:14
 const focus=new T.Vector3(0,shot?shot.height:race?.25:1,0)
 if(shot){
  focus.x=(race?player.position.x:duel?player.position.x:1.2)*shot.follow
  focus.z=(race?player.position.z:duel?0:.65)*shot.follow
 }
 cam.position.set(Math.sin(yaw)*19,height,Math.cos(yaw)*19).add(focus)
 cam.lookAt(focus);cam.zoom=shot?shot.zoom:1
 cam.updateProjectionMatrix();renderer.render(scene,cam)
}
document.title=$('h1').textContent=game.title;$('small').textContent=game.subtitle
labels.forEach((s,i)=>{const b=document.createElement('button');b.textContent=['← ','↑ ','→ '][i]+s;b.dataset.key=keys[i];$('#actions').appendChild(b)})
document.querySelectorAll('button').forEach(b=>b.onclick=()=>command(b.dataset.key))
window.addEventListener('keydown',e=>{
 if(e.repeat||e.metaKey||e.ctrlKey||e.altKey)return
 if([...keys,'Escape','Enter','m','z','r'].includes(e.key)){e.preventDefault();command(e.key)}
})
window.addEventListener('blur',()=>{if(mode==='play'&&!film)command('Escape')})
reset(0)
window.studioState=()=>({stage,mode,values:[...values],steps:turn,busy:busy>0,time:t,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles})
if(film){
 $('main').hidden=true
 const c=document.createElement('canvas'),g=c.getContext('2d')
 c.width=renderer.domElement.width;c.height=renderer.domElement.height
 window.studioFrame=(dt,shot)=>{
  render(dt,shot);g.drawImage(renderer.domElement,0,0)
  g.save();g.scale(c.width/1280,c.height/720);g.textAlign='center'
  if(shot.card){
   g.globalAlpha=shot.card;g.fillStyle='#061d36cd';g.fillRect(0,0,1280,720)
   g.font='900 76px serif';g.fillStyle='#fff5cd';g.fillText(game.title,640,365,1100)
   g.font='600 23px sans-serif';g.fillText(game.subtitle,640,420,1080)
  }else{
   g.fillStyle='#091e36c9';g.fillRect(0,638,1280,82);g.fillStyle='#fff5cf';g.font='600 28px sans-serif'
   g.fillText(level.name+'　·　'+(level.caption||$('#status').textContent),640,689,1170)
  }
  g.restore();return c.toDataURL('image/jpeg',.93).split(',')[1]
 }
}else{
 let last=performance.now()
 function loop(n){render(Math.min(.06,Math.max(0,n-last)/1000));last=n;requestAnimationFrame(loop)}
 requestAnimationFrame(loop)
}
