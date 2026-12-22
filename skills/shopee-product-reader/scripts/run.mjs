import {batch} from './batch.mjs'
const urls=process.argv.slice(2)
const concurrency=urls[0]==='--tabs' ? Number(urls.splice(0,2)[1]) : 1
const {chromium}=await import('playwright-core')
const browser=await chromium.launch({channel:'chrome',headless:false})
try {
  const context=await browser.newContext({locale:'zh-TW'})
  context.setDefaultNavigationTimeout(30000)
  await context.route('**/*',route=>{
    const req=route.request()
    if(req.isNavigationRequest() && !req.frame().parentFrame() && new URL(req.url()).origin!=='https://shopee.tw') return route.abort()
    return route.continue()
  })
  const report=await batch(()=>context.newPage(),urls,concurrency)
  for (const row of report.results) console.log(JSON.stringify(row))
  console.error(JSON.stringify({concurrency,elapsed_ms:report.elapsed_ms,stopped:report.stopped}))
  if(report.stopped || report.results.some(r=>r.status!=='observed'))process.exitCode=2
} finally {await browser.close()}
