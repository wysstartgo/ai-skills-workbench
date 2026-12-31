/** Browser player for the scene adapters. The level oracle is produced by a separate Python solver. */
import {chromium, chrome, mac} from './browser.mjs'
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
const [job,src]=process.argv.slice(2),dir=resolve(src)
const browser=await chromium.launch({executablePath:chrome,args:mac&&process.env.STUDIO_METAL!=='0'?['--use-gl=angle','--use-angle=metal','--enable-gpu']:[]})
const read=f=>JSON.parse(readFileSync(join(dir,f),'utf8')),save=(name,o)=>writeFileSync(join(dir,name),JSON.stringify(o,null,2))
const issues=[],report={status:'running',browser:browser.version(),issues,assertions:[],steps:0,levels:[]}
const {routes}=read('plan.json'),brief=read('design.json'),url=pathToFileURL(join(dir,'index.html')).href
let page,encoder
async function open(query='test',mobile=false){
 const h=brief.filmHeight
 page=await browser.newPage({hasTouch:mobile,viewport:mobile?{width:390,height:844}:query==='film'?{width:h*16/9,height:h}:{width:1280,height:720}})
 page.setDefaultTimeout(12000)
 await page.route('**/*',r=>/^(file|data|blob):/.test(r.request().url())?r.continue():r.abort())
 page.on('pageerror',e=>issues.push(e.message.slice(0,320)))
 page.on('console',m=>{if(m.type()==='error')issues.push(m.text().slice(-440))})
 await page.goto(url+(query?'?studio-'+query:''))
 await page.waitForFunction(()=>typeof window.studioState==='function')
}
const check=(ok,message)=>{if(!ok)throw Error(message);report.assertions.push(message)}
const state=()=>page.evaluate(()=>studioState())
const tick=n=>page.evaluate(n=>studioTick(n),n)
const snap=async name=>{
 await page.waitForTimeout(275)
 await page.screenshot({path:join(dir,'captures',name+'.png')})
}
async function live(){
 await open('')
 await page.click('#start')
 await page.keyboard.down('KeyD')
 await page.waitForFunction(()=>studioState().x>.56)
 await page.keyboard.up('KeyD')
 await page.keyboard.down('Space')
 await page.waitForFunction(()=>studioState().fold>.72)
 await page.keyboard.up('Space')
 await page.keyboard.press('Escape')
 check((await state()).mode==='pause','Normal entry responds to real-time controls')
 if(brief.hasScore)check(await page.evaluate(()=>music.currentTime>0&&music.paused),'Music started and paused')
 await page.click('#sound')
 check((await state()).muted,'Mute from pause')
 await page.click('#start')
 await page.waitForFunction(()=>studioState().mode==='play'&&studioState().fold<.2)
 await page.close()
}
async function replay(){
 await open()
 await snap('menu')
 await page.click('#start')
 await page.keyboard.down('ArrowLeft');await tick(.33);await page.keyboard.up('ArrowLeft')
 const before=await state()
 await page.keyboard.press('Escape');await tick(1)
 check(before.x<-.8&&(await state()).d===before.d&&(await state()).mode==='pause','Keyboard turn, freeze and resume')
 await page.click('#start')
 const dark=brief.rule==='shade'
 if(dark)await page.keyboard.down('Space')
 const firstGate=routes[0].path.find(e=>e.kind==='gate')
 await tick((firstGate.d-before.d)/brief.speed+.06)
 check((await state()).hp===2,'Incorrect posture damages a shield')
 await snap('impact')
 await page.keyboard.up('Space');await page.keyboard.press('r')
 if(!dark)await page.keyboard.down('Space')
 await tick(145/brief.speed);await page.keyboard.up('Space')
 const failed=await state()
 check(failed.mode==='lost'&&failed.traces.some(e=>!e.ok),'Miss a goal or break all shields')
 await snap('failure')
 await page.click('#start');await tick(.02)
 check((await state()).idx===0&&(await state()).hp===3,'Retry restores route and shields')
 let count=0
 for(const {path,stage,goal} of routes){
  const first=await state()
  check(first.stage===stage&&first.mode==='play','Entered chapter '+stage)
  check((await page.textContent('#chapter')).includes(brief.levels[stage].name)&&!!(await page.textContent('#prompt')),'Chapter and action visible '+stage)
  await snap('level-'+stage)
  const fps=await measure(stage)
  let earned=0,draws=0,triangles=0
  for(const [j,e] of path.entries()){
   const st=await state(),time=(e.d-st.d)/brief.speed
   const x=e.branch?-e.x:e.x+e.swing*Math.sin((st.t+time)*1.6+count),y=e.branch?-e.y:e.y
   const a=x<st.x?1120:160,b=y<st.y?100:620
   await page.mouse.move(a,b);await page.mouse.down()
   await page.mouse.move(a+(x-st.x)*1280/11,b-(y-st.y)*720/9)
   if(e.fold)await page.keyboard.down('Space')
   await tick(time-.42)
   if(j===(stage===0?1:stage===1?1:6))await snap('moved-'+stage)
   await tick(.46);await page.mouse.up()
   if(e.fold)await page.keyboard.up('Space')
   const post=await state(),cross=post.traces.at(-1)
   if(e.kind==='light')earned++
   check(cross&&cross.d===e.d&&cross.kind===e.kind&&cross.ok&&!!cross.extra===!!e.branch&&
     (e.fold?cross.fold>.65:cross.fold<.4)&&post.hp===3&&post.fire===earned&&post.idx===count+1,'Contact '+count+' '+e.kind+(e.branch?' alternate':''))
   if(e.branch){
    check((await page.textContent('#notice')).includes('羽片已满'),'Full shield bonus without repair '+count)
    if(post.bonus===1)await snap('bonus')
   }
   draws=Math.max(draws,post.draws);triangles=Math.max(triangles,post.triangles)
   count++
  }
  check(earned>=goal&&draws>0&&triangles>0,'Rendered and lit chapter '+stage)
  report.levels.push({stage,steps:path.length,draws,triangles,...fps})
  await tick(((stage+1)*140-(await state()).d)/brief.speed+.02)
  if(stage===0){
   const checkpoint=await state()
   await page.reload();await page.click('#start')
   await tick(0)
   const restored=await state()
   check(restored.total===checkpoint.total&&restored.stage===1&&restored.d===140,'Resume saved chapter after reload')
  }
 }
 check((await state()).mode==='ignite','Wait for the final gesture')
 await page.keyboard.press('Escape');await tick(.1);await page.keyboard.press('Escape');await tick(1.6)
 check((await state()).mode==='ignite'&&!await page.isVisible('#notice')&&!await page.isVisible('#hint'),'Final choice waits without stale cues')
 await snap('ignite')
 await page.keyboard.press('Space');await tick(1.7)
 check((await state()).mode==='end','Final gesture ignites the sun')
 await snap('ending')
 await page.click('#alt')
 check((await state()).hard,'Challenge has no guided steering')
 await tick(1);await page.keyboard.press('r')
 check((await state()).d===0,'Restart by keyboard')
 report.steps=count
 await page.close()
}
async function mobile(){
 await open('test',true)
 await snap('portrait-menu');await page.tap('#start');await tick(.2)
 const cdp=await page.context().newCDPSession(page)
 const send=(type,...touchPoints)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
 const button=await page.locator('#fold').boundingBox(),second={x:button.x+30,y:button.y+30,id:2}
 await send('touchStart',{x:130,y:470,id:1})
 await send('touchMove',{x:177,y:410,id:1})
 await send('touchStart',{x:177,y:410,id:1},second)
 await tick(.63)
 const f=await state()
 check(f.fold>.8&&f.x>.9&&f.y>.3,'Touch drag and fold simultaneously')
 await send('touchEnd');await tick(.5)
 check((await state()).fold<.1,'Touch release')
 await snap('portrait')
 await page.setViewportSize({width:844,height:390});await tick(.6);await snap('landscape')
 await page.tap('#pause');await page.tap('#start');check((await state()).mode==='play','Landscape pause and resume')
 await page.close()
}
async function measure(stage){
  const times=await page.evaluate(()=>new Promise(resolve=>{
   let prev,values=[]
   function frame(t){
    if(prev)values.push(t-prev)
    prev=t
    studioTick(1/60)
    if(values.length===68)resolve(values.slice(12).sort((a,b)=>a-b))
    else requestAnimationFrame(frame)
   }
   requestAnimationFrame(frame)
  }))
  const p95=times[Math.ceil(times.length*.95)-1]
  check((await state()).stage===stage&&p95>0,'Frame intervals for chapter '+stage)
  return {ms95:p95,ms50:times[28]}
}
async function shoot(){
 await open('film')
 const shots=read('shots.json'),audio=existsSync(join(dir,'mix.mp3')),fx=existsSync(join(dir,'effects.mp3'))
 const args=['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','pipe:0']
 if(audio){
  args.push('-stream_loop','-1','-i',join(dir,'mix.mp3'))
  const cues=shots.flatMap(s=>s.cues).concat({event:'sun',frame:shots.at(-1).first})
  const filters=['[1:a]volume=0.86[bed]']
  let bus='[bed]',n=1
  if(fx){
   args.push('-i',join(dir,'effects.mp3'))
   for(const cue of cues){
    const i=cue.event==='sun'?4:cue.event==='gate'?2:0
    const start=(brief.sounds||[0,1.96,4,7.96,8.35])[i],len=(brief.durations||[1.6,.82,1.14,.41,1.6])[i]
    filters.push('[2:a]atrim=start='+start+':duration='+len+',asetpts=PTS-STARTPTS,afade=t=out:st='+(len-.21)+':d=0.2,adelay='+Math.round(cue.frame*1000/24)+':all=1,volume=.65[s'+n+']')
    bus+='[s'+n+']';n++
   }
  }
  filters.push(bus+'amix=inputs='+n+':normalize=0,alimiter=limit=0.93,afade=t=out:st='+(brief.seconds-1.6)+':d=1.5[audio]')
  args.push('-filter_complex',filters.join(';'),'-map','0:v','-map','[audio]','-c:a','aac','-b:a','192k')
 }
 args.push('-t',String(brief.seconds),'-pix_fmt','yuv420p','-vcodec','libx264','-preset','veryfast','-crf','18','-movflags','+faststart',join(dir,'trailer.mp4'))
 encoder=spawn(process.env.STUDIO_FFMPEG||'ffmpeg',args,{stdio:['pipe','ignore','inherit']})
 const finished=once(encoder,'close').catch(e=>{issues.push(e.message);return [1]})
 encoder.stdin.on('error',e=>issues.push(e.message))
 for(const s of shots){
  for(let n=s.first;n<s.end;n++){
   const u=(n-s.first)/(s.end-s.first-1)
   const frame=await page.evaluate(q=>studioFrame(q),{name:s.name,distance:s.start+(s.finish-s.start)*u,u})
   if(!encoder.stdin.writable)throw Error('Encoder stopped at '+n)
   await new Promise((ok,fail)=>encoder.stdin.write(Buffer.from(frame,'base64'),e=>e?fail(e):ok()))
   report.steps++
  }
 }
 encoder.stdin.end();check((await finished)[0]===0,'Encoded all shots')
 const st=await state()
 check(st.mode==='end'&&st.traces.length===routes.flatMap(l=>l.path).length&&st.traces.every(x=>x.ok),'Rendered from valid contacts through ending')
}
try{
 if(job==='test'){
  mkdirSync(join(dir,'captures'),{recursive:true})
  await live();await replay()
  await mobile()
 }else if(job==='film')await shoot()
 else throw Error('test or film required')
}catch(e){
 issues.push(e.message.slice(0,900))
 if(page&&!page.isClosed())await page.screenshot({path:join(dir,'failure.png'),timeout:2500}).catch(()=>{})
 if(encoder)encoder.kill()
}finally{
 report.status=issues.length?'failed':'verified'
 save(job==='test'?'pilot.json':'filming.json',report)
 await browser.close()
 console.log(report.status,report.steps,issues.slice(0,3))
 if(issues.length)process.exitCode=1
}
