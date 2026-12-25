# Optional popup-v1

Offer only when GET API/store returns member_sharing = popup-v1 and the client has an HTTPS browser context. Preserve guest use. This is optional, consented personalization, never authentication, payment proof or eligibility verification.

1. On user click open STORE + `/commerce/authorize?products=12,34` with 1–10 distinct current public product IDs. Retain the popup handle and opener for this exchange. Use only one pending request. Do not supply a callback or redirect URL. The merchant handles login and consent.
2. Generate one fresh cryptographically random lowercase UUID state. Install a message listener and send the following object every 500 ms to that popup with targetOrigin equal to the verified HTTPS store origin (scheme and host, no path). Never use a wildcard. Use the exact requested IDs and same state each time.

```json
{"type":"slimweb.request.v1","state":"<uuid>","products":[12,34]}
```

3. Require event.source to equal this popup, event.origin to exactly equal the trusted store origin, type to equal slimweb.member.v1 and state to match. Ignore unrelated messages. Stop timers and remove listeners on response, closure, timeout or teardown. If blocked, isolated, denied or expired, continue as guest. Retry only on a new user action. The store alone handles its CSRF-protected share POST.
4. result null means refusal. Otherwise validate name and purchases, each with a requested product_id, name, date and quantity. Show plain text only. At most 30 recent eligible paid lines for requested products are returned. Exclusions include cancelled, returned and refunded orders. Empty results do not prove no purchases. There is no lifetime spend or continuous access.
5. Keep the snapshot in memory only. Clear on disconnect, navigation or short expiry. Do not log it or send it to analytics. Use the same browser and store for checkout. The active merchant session determines the buyer.
