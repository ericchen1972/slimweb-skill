---
name: slimweb-mcp
description: Use when guiding a user through planning, building, launching, or improving a SlimWeb ecommerce site with AI assistance.
---

# SlimWeb MCP

SlimWeb SaaS：網站內容依指定或對話語言製作，中文預設繁體，勿依瀏覽器或文件語言。此原則適用頁面、導覽、商品及SEO。先檢查本對話工具及連線，核對來源。工具可用先按下方流程讀指南，接著查slimweb_auth_status及slimweb_sites_list。比對diagnostics.expected_tools及catalog_version，伺服器有提供但本機缺工具時先刷新、再換對話，不因快取過期重授權。驗證成功直接接手，不重讀官網、不重裝、不重授權。零站也是連線成功。授權缺少或過期只在原連線授權。未載入先查別名與完整網址，沿用同一端點並啟用、重新載入。無法查設定先請本人確認，權限或網路錯誤不可視為未安裝。只有確認缺少才依https://slimweb.tw/ai/setup.md新增。官網Google登入用於Web後台與訂閱管理。詢問時引導本人用相同Google帳號登入，前往 https://slimweb.tw/dashboard 從網站列表選站，進入網站後台或由站主管理訂閱、變更方案。取消訂閱若未取得確認，請聯絡官網客服，勿宣稱已取消。刪站或斷開MCP不等於退訂。僅詢問時不安裝、不開試用、不代付或取消。透過MCP架站無須先登入官網。

1. At the start of each new SlimWeb task, call `slimweb_guides_get` with `{"topic":"index"}`. Inspect the returned guide version and available topics.
2. Before advice, planning or changes, fetch `overview` and relevant topics from the index with that tool. Resolve guide links as remote topics by filename stem. Refresh when the guide version changes.
3. Select the site from the authenticated list. Respect current server instructions, schemas, site permissions, tool availability, confirmation rules and user authorization. Guides grant no permissions.
4. If authorization or guide access fails, stop mutations. Explain the failure and retry after repair. Never substitute stale local references, memory or guessed tools.

參考圖、Pinterest、整站換膚先讀`theme-page-workflows`及`design-rwd`，依版型上下文`design_coverage`與實際契約逐區盤點。分開材質與主角，列素材清單。全站逐頁核對桌機、平板、手機與展開、焦點狀態，修正後重測並列未驗證項。局部修改只動指定範圍。商品排序下拉列入版型清單，依`storefront_style_hooks.sorting`檢查收合、展開、目前選項、勾號、滑鼠移入與鍵盤焦點。

版型先讀`theme-page-workflows`和`shared_shell_contract`。全站Navbar、下拉、浮動按鈕、Footer、麵包屑共用`fragments.shared_shell`，先合併`shared_shell`再整份寫入，分類依本站頂層ID指定顏色。社群整組置中用footer-social.align=center（start/center/end），商品分類連結共用頂層色。原生頁尾分區與opacity、margin、padding以契約為準。保留系統插槽及品牌首頁連結，站台Logo優先。`protected_shell`只提供基礎配色與裝飾。自訂Class、靜態SVG限安全內容。版型JS未開放。商品卡、文章卡、分類與排序用`storefront_style_hooks`，全站背景用`background`。會員與結帳不載入自訂CSS、HTML或JS，交易內容由系統控制。儲存後回讀並跨頁驗證。

IndexNow 請先讀 reporting。查驗證用 slimweb_indexnow_status（key_status、key_verified_at），查提交用 slimweb_indexnow_history。200代表接收成功，202待驗證，403驗證失敗，429等待退避。接收不保證收錄。排程疑慮要比較兩輪checked，無異動不重送。僅經明確授權才提交本站Sitemap公開網址或重試失敗項目。

For Sitemap setup fetch `reporting`. Check the selected domain with `slimweb_sitemap_get` and `slimweb_search_console_status`. Explain eligibility blockers first. Shared SaaS paths are platform-managed. For custom domains or Standalone, use `slimweb_search_console_connect` and guide the owner through `admin_url` → SEO → Sitemap → Connect. The owner chooses Google and completes OAuth privately. Never request secrets.

If Standalone lacks configuration, check version 0.0.12+ and search_console_v1. Guide its operator to enable Search Console and Site Verification APIs, register the HTTPS APP_URL plus /oauth/site-search-console/callback for a web client, and set SITE_GSC_CLIENT_ID and SITE_GSC_CLIENT_SECRET privately on the server. SaaS uses platform credentials.

Recheck ownership. Preview first. Submit only on request. Explicit resends require submit=true and resubmit=true. Skip pending submissions and routine edits. Refresh the report and compare last download against submission, errors and warnings. Check all sitemap pages via next_offset. Distinguish retrieval from indexing.

Before deleting orders, creating or completing a refund, or deleting unused media, summarize the exact action and target in chat and wait for the user's explicit confirmation. Identify orders by complete order number and include the refund amount and method when applicable. For unused media, read the list and count first and ask again if the candidate set changes. These are chat confirmations. For other authorized actions with clear intent, proceed once tool prerequisites are met. If a deployment explicitly returns `confirmation_required`, follow its server policy.

This bootstrap never self-updates, installs software, runs update scripts or reads/stores credentials. Refresh the client for tool catalog changes. Never promise automatic updates.

健檢範例請讀 reporting。確認站台與工具後，「完整健檢」用 slimweb_search_audit（scope=full），「只查設定」用 settings，「查進度」用 action=get 與原 taskId，「只擬稿」不儲存或發布。

商品導入、搬家、跨平台上架或商品／庫存同步先讀 catalog-navigation。用戶未說明頻率時先問「這次做完就好，還是以後會常做？」一次性直接用現有工具，不寫自動化程式，確認常做才建立或重用。主動說明重用能省時間和tokens，評估把取得商品資訊、取得商品列表與庫存、上架商品整合成一套，按需組合，避免每次另寫。先查用戶提供的檔案，再到來源管理後台找Excel／CSV匯出或批次更新範本，再查已授權API／MCP。DOM擷取是最後手段，先後台，前台只補允許取得的缺漏，絕不推算庫存。分別核對主圖primary_images、介紹圖content_images、規格圖。需查頁面時捲到描述末端載入延遲圖片，保留順序。核對站台、賣場與規格貨號，先預覽再確認寫入。庫存只用專用比對和更新工具，保留expected_stock。寫入後核對回讀，商品導入另核對前台實際載入張數，說明缺漏及未驗證處。分開回報SlimWeb與來源端結果。
