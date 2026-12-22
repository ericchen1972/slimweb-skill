export function readShopeeDOM() {
  const all = (node, css) => [...(node?.querySelectorAll(css) || [])]
  const text = node => node?.innerText?.trim() || ''
  const h = document.querySelector('h1')
  const name = text(h)
  if (/安全性驗證|身分驗證|^登入$|^Login$|Verification/i.test(name) ||
      (!h && /請滑動以完成拼圖|請先登入/.test(text(document.body)))) return {status:'blocked'}
  const sections = all(document,'section > h2')
  const after = label => all(document,'h2,h3').find(el => text(el) === label)?.nextElementSibling
  const desc = after('商品描述')
  const main = document.querySelector('img[alt^="Product image"]')
  const area = h?.parentElement?.parentElement?.parentElement
  const prices = text(area).split(/\n(?:運送|分期0利率|服務與保障|數量)(?:\n|$)/)[0]
    .split('\n').map(s=>s.trim()).filter(s=>/^(?:NT)?\$\s*[\d,.]+(?:\s*[-~–至]\s*(?:NT)?\$?\s*[\d,.]+)?$/.test(s)).slice(0,2)
  const image = i => /^https:\/\/(?:[\w-]+\.)+susercontent\.com\/file\/[\w.-]+(?:[?#].*)?$/i.test(i?.src || '') ? i.src : null
  const galleryRoot = main?.closest('section') || document.querySelector('img[alt="icon video play"]')?.closest('section')
  const gallery = all(galleryRoot,'picture img').filter(i=>!/_cover(?:[?#]|$)/.test(i.src))
  const detail = all(desc,'img')
  const images = [...new Set(gallery.map(image).filter(Boolean))]
  const details = detail.map(image).filter(Boolean)
  const groups = [], optionInfo = []
  for (const title of sections) {
    const label = text(title)
    if (['數量','商品規格','商品描述'].includes(label)) break
    if (/運送|服務與保障|分期|折價券|優惠/.test(label)) continue
    const buttons = all(title.nextElementSibling,'button[aria-label][aria-disabled]')
    if (!buttons.length) continue
    groups.push([label,buttons.map(b=>b.getAttribute('aria-label'))])
    optionInfo.push(buttons.map(b=>({image:image(b.querySelector('img')),disabled:b.getAttribute('aria-disabled')==='true'})))
  }
  const stock=text(after('商品數量')), category=text(after('分類')), ship=text(after('出貨地'))
  const description=text(desc)
  const missing = Object.entries({name,prices,images,stock,category,ship,description:description||details})
    .filter(([,v])=>!v.length).map(([k])=>k)
  if (details.length!==detail.length || gallery.some(i=>!i.src)) missing.push('image_sources')
  if (!groups.length) missing.push('options_unconfirmed')
  return {status:missing.length?'review':'observed',name,prices,stock,category,ship,groups,description,images,details,optionInfo,missing}
}
