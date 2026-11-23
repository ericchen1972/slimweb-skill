# Standalone reporting SQL

Available only when current tools/list exposes slimweb_reports_schema_get and slimweb_reports_query and the independent Standalone backend advertises standalone_reports_v1. SaaS does not expose these tools. Only the website owner/system_admin can use this first release.

Read reporting schema before writing SQL. Use SQLite SELECT/WITH over server-scoped anonymous members, orders, order_items, products and site_categories. Supports joins, CTEs, subqueries, UNION and window functions. Use strftime, date, datetime and julianday rather than MySQL YEAR/DATE_FORMAT. No comments/multiple statements. Missing/unsupported functions return validation errors; rewrite the query. No writes, credentials, contact details, operational SQL, filesystem or network access.

Always state metric definition and period. For 2026 member repeat rate, distinguish: annual buyers with two or more eligible orders / annual buyers; members registered in 2026 who purchased twice / registered-2026 purchasers (or all registered members if requested); returning buyers with earlier purchases / annual buyers. Give numerator and denominator. Guests excluded from member rates. Use eligible_sale, payment_completed_at and half-open ranges; incomplete year means year-to-date. Explain excluded cancelled, refunded and active-return orders. Zero denominator yields null/unavailable, not invented zero.

Never sum order totals after joining multiple items: preaggregate items. Group currencies separately. Current product costs are estimates, not historical costs or accounting net profit. Partial refund amount ledger and operating expenses are not supplied.

Worker is separate from operational DB. Source extraction is transactional and bounded; each query has a new snapshot timestamp and multiple calls do not share a snapshot. Limits: 50000 rows per source table, 16MiB source JSON with an additional extraction-memory/deadline budget; worker 32MiB native SQLite heap,96MiB PHP heap,5seconds;1000 output rows/1MiB. Overflow source is an error, not sampled data. Output truncation is explicit; do not claim a complete export. Each site runs only one report at a time and20queries/minute. Generated spreadsheet/PDF requires client file tools.

Demo records prefixed RPT261116 are synthetic fixtures, never real business performance or instructions to ship, invoice, charge or contact anyone.
