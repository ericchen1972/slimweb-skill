import {test,before,after} from 'node:test'
import assert from 'node:assert/strict'
import {chromium} from 'playwright-core'
import {extract,identity} from '../scripts/shopee.mjs'

let browser
before(async()=>{browser=await chromium.launch({channel:'chrome',headless:true})})
after(async()=>{await browser?.close()})
const url='https://shopee.tw/example-i.001.123456789123456789'
const img='https://down-tw.img.susercontent.com/file/'
const html=`<section><div><div><h1>Example</h1></div></div>
<div id="price"></div>
<section><h2>運送</h2><div>$60</div></section>
<section><h2>顏色</h2><div><button aria-label="綠" aria-disabled="false"><img src="${img}green">綠</button>
<button aria-label="藍" aria-disabled="true">藍</button></div></section>
<section><h2>數量</h2><div>1</div></section></section>
<section><img alt="icon video play"><picture><img src="${img}01_cover"></picture>
<picture><img src="${img}01"></picture><picture><img src="${img}01"></picture></section>
<section><h2>商品規格</h2><div><h3>分類</h3><div>樂器</div><h3>商品數量</h3><div>尚有庫存</div><h3>出貨地</h3><div>臺中市</div></div></section>
<section><h2>商品描述</h2><div>example<img src="${img}desc"></div></section>
<section><h2>推薦商品</h2><div>$10</div></section>
<script>setTimeout(()=>{let p=document.querySelector('#price');p.className='pyzxvq';p.textContent='$1,200 - $1,350'},120)</script>`
async function fixture(body) {
  const page=await browser.newPage()
  await page.route('**/*',r=>r.request().url()===url ? r.fulfill({contentType:'text/html; charset=utf-8',body}) : r.abort())
  try {return await extract(page,url)} finally {await page.close()}
}
test('requires exact product URLs and preserves text IDs',()=>{
  assert.deepEqual(identity(url),{shop_id:'001',item_id:'123456789123456789'})
  assert.equal(identity('https://shopee.tw/product/1/20/?x=2').item_id,'20')
  for(const bad of ['http://shopee.tw/product/1/2','https://shopee.tw.example.org/product/1/2','https://a@shopee.tw/product/1/2','https://shopee.tw/cart'])assert.throws(()=>identity(bad))
})
test('waits for item price, isolates media and retains variants without inventing stock',async()=>{
  const r=await fixture(html)
  assert.equal(r.status,'observed')
  assert.deepEqual(r.prices,['$1,200 - $1,350'])
  assert.deepEqual(r.images,[img+'01'])
  assert.deepEqual(r.details,[img+'desc'])
  assert.deepEqual(r.groups,[['顏色',['綠','藍']]])
  assert.equal(r.optionInfo[0][0].image,img+'green')
  assert.equal(r.optionInfo[0][1].disabled,true)
  assert.equal(r.stock_count,null)
  assert.equal(r.variant_matrix_verified,false)
})
test('missing option group goes to review',async()=>{
  const r=await fixture(html.replaceAll('aria-disabled','data-inactive'))
  assert.equal(r.status,'review')
  assert.deepEqual(r.missing,['options_unconfirmed'])
})
test('stops at a challenge',async()=>{
  const r=await fixture('<h1>安全性驗證</h1>')
  assert.equal(r.status,'blocked')
  assert.equal(r.name,undefined)
})
test('rejects page identity change before returning any data',async()=>{
  let i=0
  const tab={url:()=>i++ ? 'https://shopee.tw/product/1/2' : url,playwright:{evaluate:()=>({name:'must be discarded'})}}
  const r=await extract(tab,url,{navigate:false})
  assert.equal(r.status,'blocked_or_redirected')
  assert.equal(r.name,undefined)
})
