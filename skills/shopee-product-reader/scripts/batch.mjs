import {identity,extract} from './shopee.mjs'

// A worker owns its tab for the entire batch. Never pass a user-owned tab here.
export async function batch(openTab,urls,concurrency=1){
  if(!Number.isInteger(concurrency)||concurrency<1||concurrency>4)throw new RangeError('Choose 1–4 tabs')
  if(!Array.isArray(urls)||!urls.length||urls.length>10)throw new RangeError('Supply 1–10 product links')
  const results=urls.map(url=>({...identity(url),status:'not_started'}))
  const started=Date.now(),tabs=[]
  let next=0,stopped=false
  async function worker(tab){
    while(!stopped && next<urls.length){
      const i=next++,start_ms=Date.now()-started
      try {
        const r=await extract(tab,urls[i])
        results[i]={...r,start_ms,end_ms:Date.now()-started}
        if(!['review','observed'].includes(r.status)) stopped=true
      } catch (error) {
        stopped=true
        const message=String(error?.message || '')
        let reason=/timeout|timed out|exceeded/i.test(message)?'timeout':
          /closed|detached/i.test(message)?'tab_closed':
          /429|too many requests/i.test(message)?'rate_limit':'other'
        try {
          const current=new URL(await tab.url())
          if(/verify|captcha|login|challenge/i.test(current.pathname)) reason='challenge'
        } catch {}
        results[i]={...identity(urls[i]),status:'navigation_error',reason,start_ms,end_ms:Date.now()-started}
      }
    }
  }
  let closeFailures=0
  try {
    for(let i=0;i<Math.min(urls.length,concurrency);i++)tabs.push(await openTab())
    await Promise.all(tabs.map(worker))
  } finally {
    for(const tab of tabs)try {await tab.close()}catch {closeFailures++;stopped=true}
  }
  return {concurrency,elapsed_ms:Date.now()-started,stopped,closeFailures,results}
}
