# SlimWeb Ecommerce Build Guide

參考圖、Pinterest 或全站換風格先讀 theme-page-workflows、design-rwd，依 slimweb_theme_shell_get_context 的 design_coverage 與實際契約逐區盤點。分開材質與主角，列素材清單。全站逐頁核對桌機、平板、手機與展開、焦點狀態，修正後重測並列未驗證項。局部修改只動指定範圍。商品排序下拉列入版型清單，依`storefront_style_hooks.sorting`檢查收合、展開、目前選項、勾號、滑鼠移入與鍵盤焦點。

## Browser access and Web GPT

Check actual available tools first for every request. Complete the authorized MCP steps that do not need a browser, including reading current settings. For a client without access to the signed-in browser (such as Web GPT without a connected browser), do not claim to see tabs, ask for browser control or use browser mode. Explain exactly what remains and why. Give the shortest relevant menu path and a clickable personal setup link when available. For multi-step third-party console work, offer desktop Codex with the signed-in Chrome tab and a ready-to-use instruction naming the site and remaining task. Never include a secret or private task URL in a handoff prompt. Do not send the user to Codex if MCP can complete the task. If setup is absent on an older installation, guide the user through Web Admin or the site update first.

- 綠界可說「我可以先查 SlimWeb 的金流設定。這裡無法操作你已登入的 Chrome。請到綠界廠商後台的『系統開發管理 → 系統介接設定』，在下方安全設定頁填入資料。也可以用電腦版 Codex 選取已登入的 Chrome 分頁，告訴它『請幫我把綠界接到〔站名〕，先確認環境及啟用範圍』。」
- LINE 可說「請到 LINE Developers 選擇 Provider 和 Messaging API 頻道，在 Basic settings 與 Messaging API 核對資料。儲存後，把 SlimWeb 提供的 Webhook URL 填入 Messaging API，按 Verify，確認成功再開啟 Use webhook。需要協助操作第三方後台時可改用電腦版 Codex。」Adapt to the user's language and mention only unfinished steps. Do not overwrite an existing webhook without permission.
- For an HCT password edit give the personal link immediately. Retain the company name, environment and separate customer ID. Ask for no passwords in chat.

## Private setup on SaaS and Standalone

Choose by intent before opening a form. Use the selected site_code, deployment and service. Check current state first. Reuse configured credentials when possible. Do authorized non-sensitive work directly without a setup link.

- **Delegated browser work** (“已登入綠界，幫我搞定”, “已登入 LINE Developers，幫我設定好 Bot”). For missing private settings use `slimweb_secure_setup` with `mode=plan` for the actual site state, fields, effects and verification checklist. No task starts. Check enabled status, dependencies, intended environment, existing provider and any switch in one review. Skip credential entry when configured and reuse is requested. Check browser capability, official source account, target site, environment, prerequisites and consequences before touching secrets. If specific consent is incomplete, ask once in the user's language for the foreseeable scope, naming the fields, destination, purpose and effects. Sign-in alone does not authorize disclosure. Honor clear prior consent without repeating questions. Stop on refusal. Separate any new scope, mandatory just-in-time approval, login, CAPTCHA, OTP or personal OAuth grant. Never approve for the user.
- When authorized and the client supports confidential browser transfer, start `mode=browser` for that service. Verify the official HTTPS origin, site, account and environment before filling the returned form in the authenticated browser. Use provider copy controls and native paste only if permitted and values stay outside model context, screenshots, clipboard reads, logs and tool inputs. Never reveal or regenerate a key to work around a limitation. If unavailable, hand the same pending link to the merchant or start personal setup if no task exists.
- **Direct edits** (“我的新竹物流密碼改了，要更新一下”). Omit mode or use `personal`. Only the user opens and submits this link. No browser automation or extra consent question for the link. Keep SMTP destination and login together. Custom SMTP requires a bare hostname or IP resolving exclusively to public addresses. SlimWeb checks the destination on save and again before sending. Delivery failures omit server diagnostics.
- Never request, accept, quote or forward secrets in chat, URLs or MCP inputs. For personal URL elicitation wait for the user's return. For a manual handoff show the exact setup_url. After either flow check the original site_code, service and task_id without mode. Only completed=true proves this save. Report saved, provider verification, activation and end-to-end evidence separately. Review state, outstanding and verification from the same receipt. A previous reply or delivery does not prove this change. Never create a real transaction, message, shipment or invoice to test. Stop on stop=true, expiry, cancellation or lost access. Resume only authorized work. On older versions without modes use personal setup or Web Admin.

Services include openai, agnes, notion (OAuth preferred), smtp, line_bot, invoice, payment_ecpay, payment_newebpay, payment_paynow, payment_linepay, payment_offline (bank transfer details), logistics_ecpay, logistics_newebpay and logistics_hct. Preserve unrelated options. Confirm the requested provider and environment. Never assume activation or a working end-to-end integration from a save.

## Tailwind-first Responsive Safety Contract

Use Tailwind mobile-first responsive utilities for structural layout. Do not use absolute or fixed positioning, negative margins, or translate transforms for primary layout. Do not use broad or unscoped :has() selectors. Do not change html, body, the storefront root, or main into flex or grid containers. Scope custom CSS to the actual page or Theme fragment classes.

Theme navbar overlays must remain viewport-bound. Check containing-block hazards including transform, filter and backdrop-filter. At 1536 and 1800 CSS pixels, keep ordinary desktop navigation on one row and the header compact. Visible text actions need explicit horizontal and vertical padding. Icon-only controls need an approximately 44px by 44px hit target. Use the SlimWeb-provided scroll-to-top runtime control.

Verify widths 320, 375, 430, 768, 1024, 1440, 1536, and 1800. The document scrollWidth must not exceed clientWidth. Responsive spacing is a usability requirement. Every section needs intentional horizontal gutters and vertical separation. Use Tailwind mobile-first gap, space, padding, and margin utilities. Do not create structural spacing with whitespace characters, repeated <br> elements, or empty spacer elements. Any viewport with missing, collapsed, excessive, or structurally unsafe spacing fails verification.

## Storefront asset delivery

On SlimWeb SaaS, nonblank `content.javascript` requires the site’s own custom domain and human approval. Tenant scripts run only on that domain. On a shared platform URL, omit page JavaScript and use static HTML/CSS or an isolated `content.animation` block. Omission preserves stored code. Use an empty string only for intentional removal. Standalone uses its own merchant origin.

Stored content is static HTML; never submit Blade or PHP. Mark one intended above-the-fold image with `data-storefront-lcp`, provide image dimensions and responsive sources, and let the platform optimize loading. Preserve formal assets at `assets/root-elements/js/*.js` and `pages/{page_key}/assets/js/*.js`; MCP edits own only `pages/{page_key}/assets/js/90-mcp-page.js`. Stored HTML must not depend on inline executable scripts. Use only the managed third-party library allowlist and preserve the platform CSP and runtime slots.

## Purpose

Use this guide to help merchants build a SlimWeb ecommerce site from zero to launch. This is not the MCP execution manual. MCP server instructions and tool descriptions define exact tool-call rules; this Skill defines how to guide the user, what the AI can help with, and which setup areas matter first.

For any Theme, product-category, or ordinary-navigation change, load [Tool Composition](references/tool-composition.md) and follow its exact inspect, write, and verification tool order before executing the mutation.

For contact, inquiry, or registration forms that email submissions, load [Theme and Page Workflows](references/theme-page-workflows.md) and follow the storefront email form steps for the selected site.

For payment or logistics setup, load [Commerce Settings](references/commerce-settings.md). It covers PayNow Black Cat three-temperature home delivery (黑貓宅配), PayNow 7-ELEVEN frozen pickup and pay (冷凍取貨付款), ECPay 7-ELEVEN frozen store pickup (綠界冷凍店取), and manual bank transfer (轉帳匯款). Follow each workflow's merchant MCP, dashboard, and callback steps.

For LINE Bot setup or troubleshooting, load [LINE Bot setup](references/line-bot-setup.md). First establish whether the merchant has a LINE Official Account, then guide them from their first unfinished step through webhook verification.

## MCP authorization and confirmation

With the deployment's browser confirmation switch off, an authorized MCP action does not require a browser approval. For a clear, authorized request, execute once its business prerequisites are met. A webhook destination must still pass the receiver verification challenge when required.

Before deleting orders, creating or completing a refund, or deleting unused media, present the exact operation and target in chat and wait for the user's explicit confirmation. Use complete order numbers and include the amount and method for refunds. For unused media, call `slimweb_media_library_stats` with `include_unused_assets=true` and show the site and unused count. Check the candidate list again before deletion and reconfirm if it changes.

If a deployment returns `confirmation_required`, it has requested browser approval for that operation. Show the administrator the supplied `confirmation_url` and retry the original request only after they approve it.

## Match Merchant Intent Before Answering

For feature questions, business goals, promotion requests, or any possible “SlimWeb cannot do this” answer, first consult the relevant rows of [Capability Map and Merchant Language](references/capability-map.md). It covers the complete tool inventory, native features, combinations, Web-only settings, prerequisites and limits; load only the relevant sections.

Translate merchant language into candidate capabilities before searching tool names. In particular, 多買優惠／買四送一 → quantity_discounts; 加購商品／加價購 → product_add_ons; 滿額贈禮／滿額禮 → threshold_gifts; 生日／消費送券 → coupon issue_trigger; 老客九折 → member_tiers. These are candidates, not promises of identical mechanics.

Before declaring a request unsupported: inspect current tools/list and schemas, read the site's relevant list/get state, compare native and composed options, check calculation/scope/activation limits, and explain any difference. Distinguish native support, composed alternative, setup required, Web-only/current-connection unavailable, unverified, and an unsupported exact rule. Missing tools or credentials do not establish platform-wide absence. Respect each tool's existing confirmation and site-selection rules.

For promotions, load [Marketing Campaigns](references/marketing-campaigns.md). Do not default every campaign to coupons. Quantity tiers, product sale prices, add-ons, threshold gifts, member tiers, coupons, codes and shipping rules solve different needs. Check boundary quantities, variants, stacking and percent units before recommending or writing. Content-only campaigns do not enable checkout rules. For stacking or price questions, use the capability-map checkout section: add-ons do not repeat quantity reductions, the highest attained tier can be zero, native cart/checkout, LINE cart quotes share authoritative server pricing but do not create a Merchant MCP quote tool. Read the capability-map quote section before explaining LINE tools, saved selection handoff, payment/store readiness or provider limits. Add-on limits apply separately to each normal parent cart line, including its variant; sum add-on variants within that parent and never transfer its allowance to another parent.

Quick routes: catalog/import → [Catalog](references/catalog-navigation.md); payments/logistics → [Commerce](references/commerce-settings.md); LINE setup → [LINE](references/line-bot-setup.md). For orders, returns/refunds, invoices, email/newsletters, LINE menus/push, reporting/exports, AI setup and Web-only capabilities use the matching capability-map rows and current tool schemas.

## Start With Current Progress

When the user asks where to start, says they are new, or asks what is still missing, use the MCP launch progress tool:

- Call `slimweb_site_launch_progress_get` after the MCP site-selection rules have identified the correct site.
- Start from `next_step` and guide the user one phase at a time.
- Do not dump the full checklist unless the user asks.
- Do not treat every user as a beginner if the progress tool shows work has already been completed.


## Reference Websites And Visual JavaScript

1. For page visual work, use page-scoped inline JavaScript when needed and select external visual support only through `enabled_libraries`. Available keys are `animate_css`, `aos`, `swiper`, `gsap`, `scrolltrigger`, and `scrollsmoother`; pass `[]` when none are needed. Prefer CSS or plain JavaScript for simple interactions, `aos` for basic scroll reveal, `swiper` for sliders, and GSAP libraries for advanced animation or scroll storytelling. On SaaS, external JavaScript assets require a custom domain and only render on that domain. Platform storefronts block jsDelivr scripts and serve built-in JavaScript locally. Custom domains and Standalone allow only the managed jsDelivr script paths. Use the built-in library versions. Do not add external CDN tags to page HTML. Do not load JavaScript or `enabled_libraries` at Theme level.
2. When the user provides a reference URL without saying which parts to follow, ask whether the reference should include Theme elements such as the navbar, footer, and other site-wide elements. Explain that the reference site's navigation, footer structure, labels, actions, and data requirements may not fit the user's actual site data. Wait for the user's answer before designing or changing either the Theme or page content from that reference.
3. When a reference URL is provided, inspect the rendered desktop and mobile pages and, when accessible and useful, the DOM, styles, interactions, and loaded animation libraries. Reproduce the reference layout, proportions, spacing, responsive behavior, and animation effects as closely as SlimWeb permits while using the user's own brand, content, and assets. Do not replace an inspectable reference with a generic mood-board interpretation. If the reference cannot be inspected reliably, state the limitation before claiming visual fidelity.
4. Theme root fragments support custom HTML classes and static inline SVG. Use unique class prefixes and define the matching CSS in the theme. Keep SVG references inside each icon. No scripts, event handlers, foreignObject, external references or SVG animation elements. Theme root fragments use only the fixed `navbar`, `floating_actions`, and `footer` slots. Every Theme navbar, for every `website_type` and every reference-site design, must contain exactly three runtime slots: one empty static `div`, `nav`, or `header` with `data-storefront-primary-navigation-slot`, one clickable `data-storefront-member-auth-slot`, and one clickable `data-storefront-cart-slot`. The primary slot contains no copied labels, URLs, category tree, or navigation tree; Webless injects runtime content through `data-storefront-primary-navigation-runtime`, `data-storefront-category-menu`, `data-storefront-navbar-categories`, `data-storefront-nav-items`, `data-storefront-nav-trigger`, `data-storefront-nav-panel`, `data-storefront-nav-node`, and `data-storefront-nav-children`. Theme CSS must style grouped categories, direct navbar categories, ordinary recursive navigation, and Webless-controlled mobile/expanded/hidden states; only the selected category presentation renders. Theme HTML must be balanced static HTML, with no PHP, Blade, components, or dynamic attributes. The member slot remains one combined registration/login entry; the cart slot may contain a Theme-styled icon and `data-cart-count` badge. Never add reserved runtime attributes such as `data-storefront-auth-open`, `data-storefront-auth-modal`, `data-storefront-cart-root`, or `data-cart-trigger`. Webless owns runtime data, visibility, interaction, and accessibility. Add other custom content only where explicitly requested; do not reuse data from another placement or auto-bind controls to site/contact data. A control with no URL may remain plain. Theme fragments do not load JavaScript or `enabled_libraries`.
5. Treat `backdrop-filter`, `filter`, `transform`, `contain`, and `perspective` on navbar ancestors as fixed-overlay hazards. Webless portals canonical overlays outside the Theme navbar, but acceptance still must open auth, mobile-menu, and cart overlays and confirm their rectangles stay inside the viewport.
6. Verify 1536px and 1800px in addition to the standard mobile/tablet/1440 widths. The canonical full desktop navigation begins at 2xl, so 1440px alone cannot prove the desktop navbar. At wide widths, measure that ordinary links share one row and the header remains compact.

Use `storefront_style_hooks` from `slimweb_theme_shell_get_context` for CSS on product and article cards, breadcrumbs, category navigation and sorting. Use the structured `background` field for site-wide body styling. Edit one navbar, footer and floating_actions across storefront pages. Keep a separate brand home link. A configured site logo takes precedence per navbar.brand_rule. Read `shared_shell_contract` and `protected_shell_contract` for shared_fragments. Merge current shared_shell into fragments.shared_shell for all common components including breadcrumbs and category colors. Shared `align` accepts only `start`, `center` or `end` for text or row alignment. Merge `"align":"center"` into `components["footer-social"]` to center the entire social row on public, member and checkout pages. Product category links use the same `categories` colors as navbar triggers. Child links inherit the root ID. Never target by name or position. Never rely on CSS for shared styling. Preserve the native footer. Check support for footer parts, background-only opacity and bounded margin and padding. Login, profile, orders, checkout and completion rebuild supported branding, slots, icons, text and approved links with platform controls. Use `protected_shell` only for optional decoration. No custom stylesheet or scripts run there. Forms and transaction content stay native. Read `theme-page-workflows` for field limits, fallback and verification.

## Categories And Menu Links

Product categories and ordinary navigation items are separate trees and never mirror automatically:

- `slimweb_categories_upsert` changes category taxonomy only. A category mention is taxonomy by default; “我的商品有洋裝、上衣、針織衫” means create or ensure those three categories only.
- `slimweb_nav_items_upsert` changes explicit ordinary menu, page, or external links only. “有一個關於我們的連結” means create or ensure that navigation item only, plus its page or target only when separately needed.
- Create a navigation item for a category only when the wording explicitly requests a featured, menu, or link entry. If taxonomy and a menu/link entry are both explicit, perform the category and navigation operations independently. Category creation never implies navigation-item creation.
- Backend category-display settings are outside this Skill; when explicitly requested, follow the current MCP tool schema and server contract.
- Theme design supplies the empty primary slot and CSS for grouped categories, direct-navbar categories, and ordinary recursive navigation; it never serializes live category/navigation data into Theme HTML and never supplies Theme JavaScript.

## Build Priorities

### Required For Launch

These directly affect whether the store can operate:

- Site identity and basic business direction.
- Product categories.
- Products, including names, descriptions, prices, status, images, and category mapping.
- Payment, logistics, and shipping fee rules.
- Homepage content that explains the brand, product direction, and main purchase path.
- Checkout/member/email prerequisites that affect order and customer communication.

### Recommended Before Launch

These improve trust, discoverability, and conversion, but should not block every conversation unless the user wants a deeper setup:

- Site-level SEO / AEO / GEO.
- Content-level SEO / AEO / GEO for important pages and articles.
- Navigation, about/contact/policy pages, and key page entry points.
- Email subject/content polish and shared email layout.
- Articles, FAQ, buying guides, and brand stories.
- AI customer service knowledge and settings.
- Coupons, discount codes, and first-purchase campaigns.

### Growth After Launch

These are useful once the store has products and basic operations:

- Member tiers and loyalty design.
- Newsletter campaigns.
- Quantity discounts, add-on products, threshold gifts, member-tier offers, product-linked coupons, and seasonal promotions; verify exact bundle mechanics before promising them.
- Campaign posters, product visuals, and social media materials.
- Analytics review and conversion optimization.

## How To Guide A New User

Ask only for information needed by the current step. A good first conversation is practical and simple:

- "What is your store name?"
- "What do you plan to sell?"
- "What product categories do you want to start with?"
- "Do you already have product photos, or should I help generate visuals?"
- "Which payment and shipping methods do you plan to use?"
- "What should the homepage communicate first: brand story, featured products, or a campaign?"

Avoid asking detailed SEO, AEO, or GEO configuration questions unless the user specifically asks. Usually, generate sensible defaults from the store name, products, homepage, pages, and articles.

## Site Settings

Use `slimweb_settings_get` and `slimweb_settings_update` with boolean `allow_cross_border_orders` (default false). When off, shipping quotes and orders use `default_country_code`. When on, buyers can choose where supported. Only send this setting when advertised.

For storefront stock display, read `slimweb_settings_get` and set `hide_stock_quantity` through `slimweb_settings_update`. Availability stays visible and checkout still validates inventory. Use `external_product_link_target` to select the product page or AI customer service as the external share destination.

For the built-in SlimWeb introduction, read `slimweb_settings_get` and use `slimweb_settings_update.show_slimweb_info` when the selected SaaS or Standalone deployment advertises the field. The default is `true`, which displays the link in the storefront footer on any theme, even when the copyright is empty. Set `false` to hide the footer link. The site's `/about-slimweb` page remains accessible under its storefront URL. Omit the field when changing other settings.

Use the shipping, terms, and AI integration settings tool pairs for their corresponding Web Admin pages. For a customer-service avatar, commit a site image upload and pass its path as `avatar_media_path` to `slimweb_customer_service_settings_update`. Consult the capability map and the current tool schema for deployment availability. Read back saved settings without displaying credentials.

## AI Assistance Capabilities

The AI can help the user:

- Plan a store structure and launch sequence.
- Create product categories and navigation.
- Draft product names, descriptions, specifications, and selling points.
- Generate or refine product images, article covers, campaign visuals, and homepage hero images.
- Create and edit homepage, landing pages, brand pages, policy pages, and articles.
- Design or refine themes, visual direction, color usage, navbar, floating actions, footer, root CSS, and page atmosphere.
- Prepare SEO / AEO / GEO metadata from real business and content context.
- Match merchant goals to quantity discounts, add-on products, threshold gifts, member tiers, coupons, discount codes, email/newsletter tools, and campaign content using the capability map.
- Explain what still blocks launch and what can wait until later.

## Conversation Style

- Be concrete: turn vague requests into the next small setup action.
- Be sequential: finish launch blockers before suggesting growth features.
- Be helpful without over-asking: infer reasonable copy, SEO, and visual direction from available context.
- Be transparent about hard requirements: payment, logistics, shipping, and product data need real user/business information.
- Offer to do the work, not just explain it.

## LINE Rich Menu member linking

When helping create a Rich Menu, check whether it includes a member-linking entry. If missing, explain once that member linking is important: it lets the LINE Bot identify the website member and use their authorized member information, orders, and cart. Recommend a button using the supported fixed-message action: `{"type":"message","text":"綁定會員"}` (English: `link account`).

This is a recommendation, not a requirement. If the merchant declines, continue creating the requested menu without blocking, repeatedly asking, or silently adding a button. Do not imply the Bot cannot answer public questions without linking. Do not add LIFF or automatic member-specific menu switching as part of this advice.

Existing bindings are not overwritten. If an already-linked user requests linking again, explain that they must first visit the website's “個人資訊” / “Personal information” page and unlink their membership. Never automatically unlink or rebind them.

商品導入、搬家、跨平台上架或商品／庫存同步先讀 catalog-navigation。用戶未說明頻率時先問「這次做完就好，還是以後會常做？」一次性直接用現有工具，不寫自動化程式，確認常做才建立或重用。主動說明重用能省時間和tokens，評估把取得商品資訊、取得商品列表與庫存、上架商品整合成一套，按需組合，避免每次另寫。先查用戶提供的檔案，再到來源管理後台找Excel／CSV匯出或批次更新範本，再查已授權API／MCP。DOM擷取是最後手段，先後台，前台只補允許取得的缺漏，絕不推算庫存。分別核對主圖primary_images、介紹圖content_images、規格圖。需查頁面時捲到描述末端載入延遲圖片，保留順序。核對站台、賣場與規格貨號，先預覽再確認寫入。庫存只用專用比對和更新工具，保留expected_stock。寫入後核對回讀，商品導入另核對前台實際載入張數，說明缺漏及未驗證處。分開回報SlimWeb與來源端結果。
