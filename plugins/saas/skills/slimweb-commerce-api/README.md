# SlimWeb Commerce API

給外部開發者與 AI 的 SlimWeb SaaS 公開 API Skill。不限程式語言、框架或應用類型。可獨立使用，不必連 MCP、安裝商家 Plugin、提供後台帳密或 API Key。

## 商家交付

把下面兩行交給開發者，將範例換成你的公開商店網址。建議複製含 `/sites/…` 的前台網址。若提供自訂網域首頁，需能從同網域連結辨識唯一商店。

```text
Skill Git https://github.com/ericchen1972/slimweb-commerce-api
商店網址 https://example.com/sites/swcb_example
```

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
