import {test} from 'node:test'
import assert from 'node:assert/strict'
import {batch} from '../scripts/batch.mjs'

const urls=[1,2,3,4].map(id=>'https://shopee.tw/product/12/'+id)
function fake(stop){
  let active=0,peak=0,created=0
  return {
    counts:()=>({active,peak,created}),
    async open(){
      created++
      peak=Math.max(peak,++active)
      let url
      return {
        goto:async u=>{url=u;if(stop==='throw')throw new Error('failure')},
        url:()=>url,
        evaluate:async()=>{
          if(stop==='gate')return {status:'blocked'}
          await new Promise(resolve=>setTimeout(resolve,url.endsWith('1')?30:2))
          return {status:'observed',name:url,prices:['$2'],description:'x'}
        },
        close:async()=>{active--}
      }
    }
  }
}
test('limits parallel tabs, preserves input order, closes owned tabs',async()=>{
  const f=fake()
  const r=await batch(f.open,urls,2)
  assert.deepEqual(r.results.map(x=>x.name),urls)
  assert.deepEqual(f.counts(),{active:0,peak:2,created:2})
  assert.equal(r.stopped,false)
})
for (const cause of ['gate','throw'])test('stops pending work on '+cause,async()=>{
  const f=fake(cause)
  const r=await batch(f.open,urls,2)
  assert.equal(r.stopped,true)
  assert.deepEqual(f.counts(),{active:0,peak:2,created:2})
  assert.equal(r.results[3].status,'not_started')
})
test('validates the entire workload before opening Chrome tabs',async()=>{
  const f=fake()
  for(const n of [0,5,1.5])await assert.rejects(batch(f.open,urls,n))
  await assert.rejects(batch(f.open,[urls[0],'https://example.org/'],1))
  assert.equal(f.counts().created,0)
})
test('a tab creation failure cleans up the first tab',async()=>{
  const f=fake()
  let count=0
  await assert.rejects(batch(async()=>{if(count++) throw Error('cannot open');return f.open()},urls,2))
  assert.equal(f.counts().active,0)
})
test('HTTP 429 stops the batch without inspecting the challenge',async()=>{
  const r=await batch(async()=>({goto:async()=>({status:()=>429}),close:async()=>{}}),urls,1)
  assert.equal(r.results[0].status,'blocked')
  assert.equal(r.results[0].http_status,429)
  assert.equal(r.results[1].status,'not_started')
})
test('a blank tab after navigation timeout is never retried',async()=>{
  let count=0
  const r=await batch(async()=>({goto:async()=>{count++;throw Error('Timed out')},url:()=> 'about:blank',close:async()=>{}}),urls,1)
  assert.equal(count,1)
  assert.equal(r.results[0].reason,'timeout')
  assert.equal(r.stopped,true)
})
