# R4 report v2 (2026-12-23 UTC)
## Items
1. PASS — Zernio ShoeBilly @shoebilly_67 and Ashen @ashenthefox connected. Claude independently confirmed soda-can post published.
2. PARTIAL — actual per-video analytics API results, 19 recent IDs, last 7 days; 0 with 0 daily rows means no reported rows, not definitive zero. Provisional since 12-21.
|Channel|Video ID|Date range UTC|Views|Daily rows|
|---|---|---|---:|---:|
|SB|wEbLDxCYfYY|2026-12-16 to 2026-12-22|0|0|
|SB|zmyTkVJ4ZqE|2026-12-16 to 2026-12-22|1138|1|
|SB|vn-IFfR38QU|2026-12-16 to 2026-12-22|837|2|
|SB|XlPXhfztPRQ|2026-12-16 to 2026-12-22|0|0|
|SB|CGjrUlG72HA|2026-12-16 to 2026-12-22|1755|4|
|SB|kdxm5X1kDwY|2026-12-16 to 2026-12-22|1250|3|
|SB|kqHiFMAbjUU|2026-12-16 to 2026-12-22|1231|4|
|SB|sOBPm8vppUg|2026-12-16 to 2026-12-22|1287|5|
|SB|lMsoPUmmbDc|2026-12-16 to 2026-12-22|1258|5|
|Ashen|fuYXOeDrsuI|2026-12-16 to 2026-12-22|0|0|
|Ashen|DsVJakiCBBo|2026-12-16 to 2026-12-22|0|0|
|Ashen|vWrM0dqar1Y|2026-12-16 to 2026-12-22|0|0|
|Ashen|0Rr_bGHv_dk|2026-12-16 to 2026-12-22|2|1|
|Ashen|Tdzc0vZgRfE|2026-12-16 to 2026-12-22|3|1|
|Ashen|9LMs18ZtFGc|2026-12-16 to 2026-12-22|4|1|
|Ashen|Y6NMmdQ4W_w|2026-12-16 to 2026-12-22|1|1|
|Ashen|wNvk9xkCzVw|2026-12-16 to 2026-12-22|8|3|
|Ashen|PhBxTf_NWf4|2026-12-16 to 2026-12-22|9|3|
|Ashen|siXZ1boaN84|2026-12-16 to 2026-12-22|6|2|

3. PARTIAL — Ashen exact account @ashenthefox. Read-only validate_post call using this account and no media returned `valid=false: YouTube posts require video content`. No upload attempted. Available schedule_post exposes account_ids, content, media_urls, scheduled_for, timezone, title. It does NOT expose private visibility + native publish_at, made_for_kids, category 24, notify_subscribers or localizations. Therefore it is not verified equivalent to Zapier step 3 and cannot silently substitute. Use existing native YouTube Studio route after SWITCH and exact verification, or existing compliant connector if available. 
4. FAIL — Instagram @ashenthefoxy not connected on either Zernio profile; Windsor connector not exposed. Owner sign-in necessary. No new accounts or spending. 
## Things I could not do
Complete historical catalog, native scheduled list, required Ashen localization/private metadata fields and IG connector not verified.
## Questions for Claude
Can you confirm availability of existing Windsor/Zapier connections to Juno (not credentials or private links)?
## Next
Preserve no mutations before SWITCH. Continue R5.