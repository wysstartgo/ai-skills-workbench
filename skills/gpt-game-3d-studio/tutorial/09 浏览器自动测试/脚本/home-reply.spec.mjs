import {test, expect} from 'playwright/test'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import fs from 'node:fs'

test('返港时抢先交付，等待本人回答',async({page})=>{
  test.setTimeout(180000)
  const base=process.env.TRACE_FILE?pathToFileURL(resolve(process.env.TRACE_FILE)).href:'https://tracebound.world/'
  await page.goto(base+'?trial=home&capture&isolated&high',{timeout:90000})
  await page.waitForFunction(()=>window.take?.view().g.dive,null,{timeout:85000})
  const log=[],key=page.keyboard
  async function step(action,frames){
    const row=await page.evaluate(n=>{
      for(let i=0;i<n;i++)take.advance(1/60,i===n-1)
      const {g,goal,hint}=take.view(),d=g.dive
      return {t:g.t,z:d.z,goal,hint,queue:!!d.queuedDelivery,answered:!!d.answered,settled:!!d.settled,
        events:take.fx.filter(e=>['clawReply','tinCall','success'].includes(e[1])).map(e=>[e[0],e[1]])}
    },frames)
    log.push({action,...row})
    console.log(action,row)
    fs.writeFileSync('home-reply.json',JSON.stringify(log,null,2))
    return row
  }
  await key.down('w')
  const dock=await step('W 划到码头',1080)
  await key.up('w')
  expect(dock.z).toBeGreaterThan(65.7)
  await key.press('e')
  const waiting=await step('E 提前交付，等 5 秒',300)
  expect(waiting.queue).toBe(true)
  expect(waiting.settled).toBe(false)
  expect(waiting.events.map(a=>a[1])).toEqual(['clawReply','clawReply'])
  await page.screenshot({path:'home-wait.jpg',quality:94})
  await key.press('j')
  const answered=await step('J 回一声，等 0.5 秒',30)
  expect(answered.answered).toBe(true)
  expect(answered.settled).toBe(false)
  const done=await step('不再按键，再等 0.6 秒',36)
  expect(done.settled).toBe(true)
  expect(done.events.map(a=>a[1])).toEqual(['clawReply','clawReply','tinCall','success'])
})
