# SlimWeb Commerce API

給外部開發者與 AI 的 SlimWeb 公開 API Skill。不限程式語言、框架或應用類型。可獨立使用，不必連 MCP、安裝商家 Plugin、提供後台帳密或 API Key。

## 遊戲與虛擬展覽的 3D 素材

場景缺少道具、材質或貼花時，可到 [Fab 的 Quixel Megascans 素材庫](https://www.fab.com/sellers/Quixel%20Megascans) 搜尋。先確認單件素材的格式、價格與授權。選「Download」只下載要用的檔案，選「Add to My Library」可先加入帳號素材庫。只做場景時不需要商店網址。

## 外部遊戲與活動頁

未指定平台時，AI 會推薦 ChatGPT Sites 或 Cloudflare Pages。每個頭都是外部連結，不需在 SlimWeb 建立分頁或登記網址。AI 可依商店公開的 `/store` 資料，和使用者討論 SEO、AEO、GEO、連回官網及 Facebook、Threads 專屬分享主圖。實作與發布方式由雙方決定。商店公告支援 `head_url` 時，可在結帳交接時附上和載入回報相同的公開網址，以統計訂單。

前端的商店連結預設顯示商家上傳的 Logo（`brand.logo_url`）。使用者可改用自己的圖或關閉顯示。沒有 Logo 或圖片載入失敗時，保留店名。分享封面另行設定。

## 商家交付

把下面兩行交給開發者，將範例換成你的公開商店網址。請複製公開商店首頁的完整網址，保留原本路徑。可用根網址或含路徑的網址，不必提供版本或站台代碼。

```text
Skill Git https://github.com/ericchen1972/slimweb-commerce-api
商店網址 https://example.com/sites/swcb_example
```

AI 會在提供的網址後讀取 `/commerce.md`，使用文件指定的 Base URL 查詢 `/store` 與 `/products`。只有回傳 `member_sharing: popup-v1` 才能選用會員分享，其他情況走訪客流程。若文件不存在或無法辨識商店，請確認網址及站台是否已開放 Commerce v1。

先在 SlimWeb 後台替參與的商品或各規格設定有效通關價。此價格公開，任何人都能直接購買。請勿傳送管理連結、會員資料或密鑰。

## 開發者與 AI

請從根目錄 [SKILL.md](SKILL.md) 開始。可直接讀取，或將整個儲存庫安裝為同名 Skill。沒有 Git 工具時可讀 [原始 Markdown](https://raw.githubusercontent.com/ericchen1972/slimweb-commerce-api/main/SKILL.md)，相對檔案以同一版本根目錄為準。

```sh
git clone https://github.com/ericchen1972/slimweb-commerce-api.git
cd slimweb-commerce-api
python3 scripts/discover.py 'https://example.com/sites/swcb_example'
```

最後一行請換成實際商店網址。這個選用工具只讀取公開資料，用 Python 3 標準函式庫列出店名、幣別、能力與第一頁商品。其他環境可直接按 Skill 使用 HTTP。只給兩個網址時先檢查連線，具體需求由委託雙方決定。

[商品與結帳](references/commerce.md) · [會員自願分享](references/member.md)
