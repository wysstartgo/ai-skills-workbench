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
const open=async(film=false,touch=false)=>{
 const p=await browser.newPage({hasTouch:touch,viewport:touch?{width:320,height:568}:{width:1280,height:720}})
 p.setDefaultTimeout(15000)
 await p.route('**/*',r=>/^(file|data|blob):/.test(r.request().url())?r.continue():r.abort())
 p.on('pageerror',e=>issues.push(e.message.slice(0,300)))
 p.on('console',m=>{if(m.type()==='error')issues.push(m.text().slice(0,400))})
 await p.goto(url+(film?'?studio-film':''));await p.waitForFunction(()=>typeof window.studioState==='function')
 return p
}
const check=(condition,label)=>{if(!condition)throw Error(label);report.assertions.push(label)}
const state=()=>page.evaluate(()=>window.studioState())
const press=k=>page.keyboard.press(k)
const shot=name=>page.screenshot({path:join(dir,'captures',name+'.png')})
const wait=async()=>await page.waitForFunction(()=>!window.studioState().busy)
async function scenarios(){
 page=await open()
 const match=async (v,n,m)=>{
  const s=await state()
  check(s.steps===n&&s.mode===m&&JSON.stringify(s.values)===JSON.stringify(v),'turn '+s.stage+'/'+n+' '+m)
 }
 for(const [i,r] of routes.entries()){
  await match(r.initial,0,'play');await shot('level-'+i)
  await press('Escape');const t=(await state()).time
  await press('ArrowUp');await page.waitForTimeout(100);await match(r.initial,0,'pause')
  check((await state()).time===t,'pause '+i);await press('Escape')
  const go=async (path,fail=false)=>{
   for(const [j,row] of path.entries()){
    await press(row.key);await wait()
    await match(row.values,j+1,j+1!==path.length?'play':fail?'lost':i===routes.length-1?'end':'chapter')
    report.steps++
    if(path===r.path&&j===0)await shot('moved-'+i)
   }
  }
  await go(r.failure,true);await shot('failure-'+i)
  await press('Enter');await match(r.initial,0,'play')
  await press(r.path[0].key);await wait();await press('z');await match(r.initial,0,'play')
  await go(r.alternative);await press('r');await match(r.initial,0,'play')
  await page.evaluate(()=>{window.times=[];let last;const f=n=>{if(last)window.times.push(n-last);last=n;requestAnimationFrame(f)};requestAnimationFrame(f)})
  await go(r.path)
  const v=await page.evaluate(()=>window.times.slice().sort((a,b)=>a-b)),s=await state()
  check(v.length>1&&s.draws>0&&s.triangles>0,'render '+i)
  report.levels.push({stage:i,steps:s.steps,draws:s.draws,triangles:s.triangles,ms95:+v[Math.ceil(v.length*.95)-1].toFixed(2),frames:v.length,differentInputs:r.differentInputs})
  await shot('delivered-'+i);await press('Enter')
 }
 await match(routes[0].initial,0,'play')
 await page.close()
}
async function smallScreen(){
 page=await open(false,true)
 const first=routes[0].path[0].key
 const pad=k=>page.locator('[data-key="'+k+'"]')
 const tap=async k=>{await pad(k).tap();await wait()}
 await tap(first)
 check((await state()).steps===1,'320x568 touch move')
 await page.waitForTimeout(225);await shot('portrait')
 await tap('z');check((await state()).steps===0,'320x568 undo')
 await tap(first);await tap('r')
 check((await state()).mode==='play'&&(await state()).steps===0,'320x568 restart')
 await page.setViewportSize({width:844,height:390});await page.waitForTimeout(180)
 await shot('landscape')
 await tap('Escape')
 check((await state()).mode==='pause','landscape pause')
 await page.tap('#go');check((await state()).mode==='play','landscape resume')
 await page.close()
}

async function shoot(){
 page=await open(true)
 const plan=read('shots.json'),fps=24
 const args=['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','pipe:0']
 if(existsSync(join(dir,'mix.mp3')))args.push('-stream_loop','-1','-i',join(dir,'mix.mp3'),'-af','afade=t=out:st='+(plan.at(-1).end/fps-1.6)+':d=1.5','-c:a','aac','-b:a','160k')
 args.push('-t',String(plan.at(-1).end/fps),'-pix_fmt','yuv420p','-vcodec','libx264','-preset','veryfast','-crf','17','-movflags','+faststart',join(dir,'trailer.mp4'))
 encoder=spawn(process.env.STUDIO_FFMPEG||'ffmpeg',args,{stdio:['pipe','ignore','inherit']})
 let finished=once(encoder,'close').catch(e=>{issues.push(e.message);return [1]})
 encoder.stdin.on('error',e=>issues.push(e.message))
 let level=-1
 for(const s of plan){
  if(s.stage!==level){if(level>=0)await press('Enter');level=s.stage}
  for(let n=s.first;n<s.end;n++){
   const k=s.keys[n-s.first];if(k)await press(k)
   const u=(n-s.first)/(s.end-s.first),curve=u*u*(3-2*u),w=s.first===0?1-(1-u)**2:.47*u+.53*curve
   const shot={u,w,curve,local:n-s.first,duration:s.end-s.first,opening:s.first===0,
    first:s.name==='reveal',final:s.final,last:s===plan.at(-1),angle:s.angle+s.drift*w,el:s.el+(s.endEl-s.el)*w,follow:s.follow,height:s.height,zoom:s.zoom+(s.endZoom-s.zoom)*w,card:Math.min(1,Math.max(0,(n-plan.at(-1).end+42)/17))}
   const data=await page.evaluate(([dt,shot])=>window.studioFrame(dt,shot),[1/fps,shot])
   if(encoder.exitCode!==null||!encoder.stdin.writable)throw Error('encoder stopped before frame '+n)
   await new Promise((ok,fail)=>encoder.stdin.write(Buffer.from(data,'base64'),e=>e?fail(e):ok()))
  }
  if(s.final){const st=await state();check(st.stage===level&&['chapter','end'].includes(st.mode),'film reaches delivery '+level)}
 }
 encoder.stdin.end();if((await finished)[0]!==0)throw Error('encoder failed')
}
try{
 if(job==='test'){
  mkdirSync(join(dir,'captures'),{recursive:true})
  await scenarios()
  await smallScreen()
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
