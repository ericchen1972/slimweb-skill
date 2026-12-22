import {readShopeeDOM} from './dom.mjs'

export function identity(input) {
  const u = new URL(input)
  const m = u.pathname.match(/^(?:\/product\/(\d+)\/(\d+)|\/[^/]+-i\.(\d+)\.(\d+))\/?$/)
  if (u.protocol !== 'https:' || u.host !== 'shopee.tw' || u.username || u.password || !m)
    throw new Error('Expected a Taiwan Shopee product URL')
  return {shop_id:m[1] || m[3],item_id:m[2] || m[4]}
}

export async function extract(tab, input, {navigate=true}={}) {
  const id = identity(input)
  const start = Date.now()
  if (navigate) {
    try {
      const response = await tab.goto(input)
      if (response?.status && [403,429].includes(response.status())) {
        return {...id,status:'blocked',http_status:response.status(),total_ms:Date.now()-start}
      }
    } catch (error) {
      // Some tabs finish rendering the product while a subresource delays load.
      // Never request the URL again here. Only inspect the same visible product.
      if (!/timeout|timed out|exceeded/i.test(String(error?.message))) throw error
      let actual
      try { actual = identity(await tab.url()) } catch { throw error }
      if (actual.item_id!==id.item_id || actual.shop_id!==id.shop_id) throw error
      const current = await (tab.playwright || tab).evaluate(readShopeeDOM)
      if (!current.name || !current.prices?.length || current.status==='blocked') throw error
    }
  }
  const loaded = Date.now()
  const page = tab.playwright || tab
  const end = data => ({...id,...data, navigation_ms:loaded-start,total_ms:Date.now()-start})
  const check = async () => {
    const url = await tab.url()
    try {
      const actual = identity(url)
      return actual.item_id===id.item_id && actual.shop_id===id.shop_id
    } catch { return false }
  }
  for (let attempt=0; attempt<3; attempt++) {
    if (!await check()) return end({status:'blocked_or_redirected'})
    const data = await page.evaluate(readShopeeDOM)
    if (!await check()) return end({status:'blocked_or_redirected'})
    if (data.status==='blocked') return end(data)
    if (attempt===2 || (data.prices.length && data.name && (data.description || data.details.length))) {
      return end({...data, attempts:attempt+1, stock_count:null, variant_matrix_verified:false})
    }
    // The first render may be a placeholder. Wait for visible DOM, never reload a challenge.
    const locator = data.prices.length
      ? page.getByText('商品描述',{exact:true})
      : page.locator('section:has(h1) .pyzxvq')
    try { await locator.first().waitFor({state:'visible',...(tab.playwright ? {timeoutMs:6000} : {timeout:6000})}) }
    catch { /* Final DOM read also handles missing or gated products. */ }
  }
}
