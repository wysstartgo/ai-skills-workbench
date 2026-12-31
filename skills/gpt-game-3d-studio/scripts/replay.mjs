/** Replay declared inputs in a disposable browser context. Never evaluate code from the route. */
import {chromium, chrome, mac} from './browser.mjs'
import {readFileSync, existsSync, mkdirSync, writeFileSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
import {setTimeout as delay} from 'node:timers/promises'

if(process.argv[2]==='--probe'){
  console.log(JSON.stringify({playwright:true,chromium:existsSync(chrome || chromium.executablePath())}))
  process.exit(0)
}
if(process.argv.length!==5) throw Error('node replay.mjs local.html|localhost-url route.json NEW_RUN_DIR')
const [target,route,out]=process.argv.slice(2)
const url=/^https?:/.test(target)?new URL(target):pathToFileURL(resolve(target))
if(url.protocol!=='file:' && !['localhost','127.0.0.1','[::1]'].includes(url.hostname))throw Error('Use a local test build')
const raw=readFileSync(route), cfg=JSON.parse(raw)
const {width=1280,height=720,mode,quality='default',release,steps,video=false}=cfg
if (!mode || !release || !steps?.length) throw Error('mode, release, steps required')
const actions=new Set(['wait','visible','hidden','text','press','down','up','click','drag','shot','measure','stop','reload','assert'])
for(const step of steps){
  if(!Array.isArray(step)||!actions.has(step[0])) throw Error('Invalid step '+JSON.stringify(step))
}
mkdirSync(out)
const issues=[], checks=[], shots=[], samples=[]
const report={mode,release,quality,width,height,video,issues,checks,shots,samples,
  routeHash:createHash('sha256').update(JSON.stringify({...cfg,release:null})).digest('hex'),
  input:JSON.parse(raw),entry:url.pathname.split('/').pop()}
let browser, page
try {
  const args=(process.env.STUDIO_METAL==='1'||(mac&&process.env.STUDIO_METAL!=='0'))?['--use-gl=angle','--use-angle=metal','--enable-gpu']:[]
  report.backend=args.length?'metal-requested':'default'
  browser=await chromium.launch({args,executablePath:chrome})
  report.browser=browser.version()
  const viewport={width,height}
  const context=await browser.newContext({viewport, recordVideo:video?{dir:out,size:viewport}:undefined})
  page=await context.newPage()
  page.setDefaultTimeout(cfg.timeout || 60000)
  page.on('pageerror',e=>issues.push(e.message.slice(0,320)))
  page.on('console',m=>{if(m.type()==='error') issues.push(m.text().slice(0,320))})
  const started=Date.now()
  await page.goto(url.href,{waitUntil:'domcontentloaded'})
  let measuring=false, input=0
  for(const [op,a,b,c,d] of steps){
    if(measuring && !['wait','press','down','up','click','drag','stop'].includes(op)) throw Error('Separate timing from captures and assertions')
    if(op==='assert'){
      const state=await page.evaluate(()=>window.studioState?.())
      if(!state||!Object.hasOwn(state,a)||JSON.stringify(state[a])!==JSON.stringify(b))throw Error('state assertion failed: '+a)
      checks.push([op,a,b])
    }else if(op==='wait'){
      if(!Number.isInteger(a)||a<0||a>180000)throw Error('Bad wait')
      await delay(a)
    }else if(op==='visible'||op==='hidden'||op==='text'){
      if(op==='text')await page.locator(a).filter({hasText:b}).first().waitFor({state:'visible'})
      else await page.locator(a).first().waitFor({state:op})
      checks.push([op,a,b])
      report.first ??= Date.now()-started
    }else if(['press','down','up'].includes(op)){await page.keyboard[op](a);input++}
    else if(op==='click'){await page.locator(a).click();input++}
    else if(op==='drag'){await page.mouse.move(a,b);await page.mouse.down();await page.mouse.move(c,d,{steps:12});await page.mouse.up();input++}
    else if(op==='reload')await page.reload()
    else if(op==='shot'){
      if(!/^[a-zA-Z0-9_-]+$/.test(a)||shots.includes(a))throw Error('Bad or duplicate shot id')
      await page.screenshot({path:join(out,a+'.png')})
      shots.push(a)
    }else if(op==='measure'){
      await page.evaluate(()=>new Promise((done,fail)=>{
        const watchdog=setTimeout(()=>fail(new Error('No animation frame in 10s')),10000)
        const state=window.__studioRAF={dt:[]}
        const tick=t=>{if(state.prev!==undefined)state.dt.push(t-state.prev);else {clearTimeout(watchdog);done()}
          state.prev=t;state.raf=requestAnimationFrame(tick)}
        requestAnimationFrame(tick)
      }))
      measuring=true
    }else if(op==='stop'){
      if(!measuring)throw Error('Missing measure')
      const data=await page.evaluate(()=>{const s=window.__studioRAF;cancelAnimationFrame(s.raf);delete window.__studioRAF;return s.dt})
      if(!data.length)throw Error('No frame samples')
      samples.push(...data)
      measuring=false
    }
  }
  if(measuring)throw Error('Missing stop')
  if(!input && cfg.requireInput!==false) throw Error('No input delivered')
  report.inputEvents=input
  if (shots.length){
    const {spawnSync}=await import('node:child_process')
    const {fileURLToPath}=await import('node:url')
    const result=spawnSync(process.env.STUDIO_PYTHON||'python3',[fileURLToPath(new URL('./vision5.py',import.meta.url)),'evidence',...shots.map(s=>resolve(out,s+'.png'))],{encoding:'utf8',cwd:resolve(out),timeout:30000})
    if(result.status!==0)throw Error('capture validation failed '+(result.stderr||result.stdout||'').slice(0,200))
    if(input&&shots.length>=2&&new Set(shots.map(s=>createHash('sha256').update(readFileSync(join(out,s+'.png'))).digest('hex'))).size===1)throw Error('all input captures identical')
  }
  report.behaviorAssertions=checks.filter(c=>c[0]==='assert').length
  if(samples.length){
    const s=[...samples].sort((a,b)=>a-b), pct=p=>+s[Math.ceil(s.length*p)-1].toFixed(2)
    Object.assign(report,{count:s.length,ms95:pct(.95),ms99:pct(.99),max:pct(1),over50:s.filter(t=>t>50).length})
  }
  await context.close()
 }catch(e){
  issues.push(e.message.slice(0,800))
  if(page) await page.screenshot({path:join(out,'failure.png'),timeout:3000}).catch(()=>{})
}
finally{
  await browser?.close()
  report.status=issues.length?'failed':report.behaviorAssertions?'asserted':'replayed'
  writeFileSync(join(out,'run.json'),JSON.stringify(report,null,2))
  console.log(JSON.stringify({...report,samples:undefined,input:undefined}))
  if(issues.length)process.exitCode=1
}
