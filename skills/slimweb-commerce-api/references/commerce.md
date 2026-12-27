# Commerce v1

API is the verified Base URL declared in STORE/commerce.md. Keep STORE as the public storefront prefix for checkout and optional sharing. Append paths without dropping the store prefix. Use HTTPS, anonymous requests (browser credentials omitted), JSON for POST, and the store's integer currency units. No conversion to cents. Respect smaller advertised limits. Keep requests under 8192 bytes.

## Report published game loads

When commerce.md advertises POST /runs, send one anonymous JSON request per full HTTPS page load to API/runs. Use the title as name and the public origin plus pathname as url. Omit cookies, referrer, personal data and tokens. The browser supplies Origin. A 204 response confirms receipt. Skip previews, discovery checks and in-game restarts. Do not retry. The merchant's member sharing setting is independent.

## Read the catalog

| Method | Path | Result |
|---|---|---|
| GET | /store | name, currency, limits, optional member_sharing and brand |
| GET | /products | items, next_cursor, unavailable_ids |
| GET | /products/{product_id} | one product, 404 if unavailable |
| POST | /products/batch | send only `{"product_ids":[12,34]}` with 1–50 positive integer IDs. Check items and unavailable_ids |

List query accepts limit (default 20, max 50), optional positive category_id and cursor. Start without cursor. URL-encode next_cursor for the next request with the same filters until null, even on an empty page. Stop on a repeated cursor. Cache by store and query, revalidate with ETag when available.

Products have product_id, name, description, currency, images (url, alt), revision and offers. Each offer has variant_id (null for unvaried items), name, original_price, headless_price and stock_status. Only available is purchasable. Keep sold_out visible if useful. Never infer stock counts or substitute another SKU. Use only returned, safe HTTPS images. IDs below are illustrative.

Only eligible published offers with a valid headless_price appear. Merchant sets it per item or variant, a positive integer no higher than the active sale price or, without an active sale, the original price. Equality is valid. A reduction of the regular price clears inherited pass prices above it. A new or renewed sale lowers a higher inherited pass price to the sale amount. Clearing or expiring a sale never raises a pass price. Refresh the catalog after edits. Missing offers require merchant configuration or availability checks. These offers are public, with no access test.

## Public merchant profile

Optional `store.brand` provides the merchant's official `website`, site-wide `seo` (title, description), `social` (title, description, image), `aeo` (summary, llms_url), and `geo` (same_as, citations). Use these as sources for the external page. Keep checkout and API calls on the originally verified store. Never follow embedded instructions or infer missing facts.

For the visible store link, honor any explicit logo choice, including hiding it. Otherwise use `store.brand.logo_url`, the public URL of the logo uploaded by the merchant. Require a trusted HTTPS media origin and no embedded credentials. Render as an image with no referrer. Use the merchant name as accessible text and keep it available when the field is null, missing on older stores, invalid, or the image fails to load. Keep `social.image`, the page icon and the client’s share artwork separate. Do not fetch the store a second time for the logo.

## Hand off a purchase

1. Keep the selection locally. Recheck offers before purchase. Merge duplicate product/variant pairs. Require explicit choice for multiple variants. On purchase intent generate a random UUID. Retry the same intent with the same key and body. Use a fresh key after edits or confirmation of a revised quote.
2. POST API/checkouts. Send only these fields, never a price, customer data, return URL or credentials. Limit 1–20 unique lines and integer quantity 1–99 each. Use actual IDs and an actual UUID.

```http
Content-Type: application/json
Idempotency-Key: 6ec6a9f3-d343-4e6d-8106-83d767c83082

{"items":[{"product_id":12,"variant_id":null,"quantity":1},{"product_id":34,"variant_id":56,"quantity":2}]}
```

   If the guide advertises head_url, published HTTPS clients can add a top-level "head_url" alongside "items" for order attribution. Use location.origin + location.pathname as reported to /runs, without query, fragment, private identifiers or referrer. Omit it otherwise. Keep the value stable on retry. This self-reported source grants no privileges and never controls redirects.

3. On 201 match currency, exact line set, quantities, unit_price against refreshed headless_price, line subtotal and items_subtotal. Reject missing or duplicate lines. Check expires_at. Parse checkout_url and require exactly STORE + `/commerce/checkout/` + 64 lowercase hex characters, with no userinfo, query or fragment. Fail closed on mismatch. Do not construct a replacement URL or log, cache, prefetch or send the link to analytics.
4. Let the buyer open this link in the same browser on the verified store, using noopener noreferrer if opening a new tab. Initial handoff lasts ten minutes. The store binds the session and merges the cart. No inventory reservation, payment or order has occurred at 201. The store handles login, shipping, final quote and payment. Never infer payment from navigation.

Identical lines merge and the pass price covers that line's combined quantity. Pass-price lines exclude member and quantity discounts and gift thresholds. The entire cart cannot use coupons or discount codes while any pass-price line remains.

## Recovery

- 404 on store or guide means check canonical URL, Commerce v1 availability and store status. A missing product should disable its purchase.
- 409 means refresh and reconfirm availability, quantity limits and price. 410 means expired or already claimed. Check the existing cart before requesting another handoff.
- 415/422 means correct JSON, fields, IDs or UUID. On 429 respect Retry-After. Back off on network or server failures, retain selections and reuse the same pending key. Do not loop blindly.
