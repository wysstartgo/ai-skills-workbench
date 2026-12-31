import {test, expect} from 'playwright/test'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import fs from 'node:fs'

test('拾迹之旅 · 两敲一答', async ({page}) => {
  const local = process.env.TRACE_FILE ? pathToFileURL(resolve(process.env.TRACE_FILE)).href : 'https://tracebound.world/'
  await test.step('进入练习，加载游戏的可控时钟', async () => {
    await page.goto((process.env.TRACE_URL || local)+'?trial=echo&capture&isolated&high',{timeout:90000})
    await page.waitForFunction(()=>!!window.take,null,{timeout:85000})
  })
  const key=page.keyboard, timeline=[]
  async function advance(frames) {
    const state=await page.evaluate(n=>{
      for(let f=0;f<n;f+=2)take.advance(Math.min(2,n-f)/60)
      const {g,hint,goal}=take.view(), d=g.dive
      const hits=take.fx.filter(e=>['tinCall','clawReply'].includes(e[1]))
      return {phase:d.ride.phase,count:d.ride.knock?.struck,answer:!!d.echoBond,goal,hint,hits,gl:take.r.getContext().getError()}
    },frames)
    timeline.push(state)
    expect(state.gl).toBe(0)
    return state
  }
  await test.step('抢按 E，不能跳过暗号', async () => {
    await key.press('e')
    expect((await advance(30)).phase).toBe('invite')
  })
  await test.step('按住 J 两秒，铜盖只响一次', async () => {
    await key.down('j')
    await advance(14)
    await page.screenshot({path:'first.jpg',quality:94})
    await key.down('j')
    const held=await advance(106)
    expect(held.count).toBe(1)
    expect(held.answer).toBe(false)
    await key.up('j')
  })
  await test.step('松开再敲，第二声后仍需等待', async () => {
    await key.press('j')
    const second=await advance(17)
    expect(second.count).toBe(2)
    expect(second.answer).toBe(false)
    await key.press('e')
  })
  await test.step('等巨钳回应，核对声音事件的次序', async () => {
    const reply=await advance(77)
    expect(reply.phase).toBe('invite')
    expect(reply.answer).toBe(true)
    expect(reply.hits.map(e=>e[1])).toEqual(['tinCall','tinCall','clawReply'])
    expect(reply.hits[2][0]-reply.hits[1][0]).toBeCloseTo(1.30,1)
    await page.screenshot({path:'answer.jpg',quality:94})
  })
  await test.step('巨钳俯身后，出现上背提示',async()=>{
    expect((await advance(172)).hint).toContain('E')
  })
  await test.step('按 E 上背，进入同行段落',async()=>{
    await key.press('e')
    expect((await advance(60)).phase).toBe('mount')
  })
  fs.writeFileSync('events.json',JSON.stringify(timeline,null,2))
})
