import {test, expect} from 'playwright/test'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import fs from 'node:fs'

// 此处的 take 是《拾迹之旅》40.9.1 暴露给录制器的接口。移植到自己的游戏时替换 sample。
test('飞瀑峡谷 · 重放两次，再提前五秒松手',async({browser})=>{
  test.setTimeout(300000)
  const base=process.env.TRACE_FILE?pathToFileURL(resolve(process.env.TRACE_FILE)).href:'https://tracebound.world/'
  const sample=(page,i)=>page.evaluate(frame=>{
    take.advance(frame===0?0:1/30,true)
    const g=take.view().g
    return {frame,z:g.dive.z,gl:take.r.getContext().getError()}
  },i)
  const replay=async(label,release)=>{
    const page=await browser.newPage({viewport:{width:1080,height:1480}})
    const rows=[]
    try{
      await page.goto(base+'?trial=gorge&capture&isolated&high&clean=1',{timeout:90000})
      await page.waitForFunction(()=>!!window.take,null,{timeout:85000})
      await page.keyboard.down('w')
      for(let i=0;i<300;i++){
        if(i===release)await page.keyboard.up('w')
        const r=await sample(page,i)
        if(r.gl!==0||!Number.isFinite(r.z))throw Error('检查第 '+i+' 帧的场景、坐标或 WebGL 状态')
        rows.push(r)
      }
      if(release>=300)await page.keyboard.up('w')
      await page.screenshot({path:'gorge-'+label+'.jpg',quality:94})
      return rows
    }finally{await page.close()}
  }
  const first=await test.step('按住 W 录下基准路线',()=>replay('A',300))
  const second=await test.step('重开，用同样的输入重放',()=>replay('B',300))
  const control=await test.step('重开，第 150 帧松开 W',()=>replay('C',150))
  const diff=(a,b)=>a.findIndex((r,i)=>Math.abs(r.z-b[i].z)>1e-6)
  const result={fps:30,frames:first.length,keys:['W','W','W'],release:[300,300,150],
    repeatFirstDifference:diff(first,second),controlFirstDifference:diff(first,control),tolerance:1e-6,
    start:first[0].z,ends:[first,second,control].map(r=>r.at(-1).z)}
  fs.writeFileSync('gorge-replay.json',JSON.stringify({result,first,second,control},null,2))
  console.log(result)
  expect(result.repeatFirstDifference).toBe(-1)
  expect(result.controlFirstDifference).toBeGreaterThanOrEqual(150)
  expect(Math.abs(result.ends[0]-result.ends[2])).toBeGreaterThan(0.01)
})
