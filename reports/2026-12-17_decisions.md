# Decisions report 2026-12-17 (run 09:03 UTC)

Read-only on channels. Only state/decisions.md and this file were written.

## Sources and field notes
- Windsor `get_data`, connector youtube, accounts 125650 (ShoeBilly) and 211184 (Ashen), `date_preset=last_29d`, cache_age empty. `get_fields` was called first (83 fields).
- Per video: id, title, privacy, published_at, `video_view_count` (lifetime, used for multiples), `views` and `engaged_views` and `average_view_percentage` and `subscribers_gained` (29-day window), length, content type.
- Shown-in-feed / viewed-vs-swiped field: NONE. The `views` field description says Shorts stayed-to-watch, impressions and CTR are not available. Value written: UNKNOWN. Zernio analytics (posts_list, analytics_get_analytics, youtube, from 2026-11-20, 19 posts) gives impressions 0, reelsSkipRate 0, completionRate 0 on every post: treated as not provided. Zernio views match Windsor lifetime views (e.g. manhole 31,899; hydrant 2,497).
- Zernio posts_list status=scheduled, platform=youtube: 0 posts. ShoeBilly has nothing queued.
- Eligible = public Shorts (content type shorts), age 72 h or more at 2026-12-17 09:03Z. Trailing 14 = the 14 most recent eligible by published_at. Private and videoOnDemand items excluded. Older Ashen Shorts (Aug to Oct) are outside the trailing 14 and not age-comparable.
- Upload day for cadence = America/New_York date (slots 12:30 and 18:30 ET = 17:30Z and 23:30Z).
- Window `views` for Shorts less than a few days old lag the Data API lifetime count; that is why lifetime is used.

## 1. Medians and outliers
- ShoeBilly median over trailing 14 = 1,215.5 (OUTLIER >= 3,646.5, BREAKOUT >= 6,077.5).
- Ashen median over trailing 14 = 111 (OUTLIER >= 333, BREAKOUT >= 555).

| channel | id | hook text | multiple | class | length | series | lane |
|---|---|---|---|---|---|---|---|
| ShoeBilly | jBEwyvSkuEc | Why Are Manhole Covers Round? | 26.24x BREAKOUT (outside trailing 14, 31,899 views) | street/utility hardware, design-shape question | 23 s | none printed on title; state category everyday-objects | object (look L1-dusk-lot, hook 5 words, 68 script words) |
| ShoeBilly | uF2w6J52pPc | They Forgot Who FlameFrags Was | 3.58x OUTLIER (4,353 views) | gaming edit, third-party footage per description | 16 s | UNKNOWN (no state entry, no make report) | UNKNOWN |
| Ashen | veI6uO9OXIg | @spizee TAKE POOP | 4.37x OUTLIER (485 views, 275 engaged) | legacy Spizee morph clip | 11 s | UNKNOWN | UNKNOWN |

Make reports present (reports/2026-12-16_make_*.md) cover only Pen Caps (ShoeBilly) and Snowflake (Ashen); neither is old enough to judge.

## 2. Variants
See state/decisions.md. Search results used (titles and URLs only, pages not opened):
- Stop signs: mutcd.fhwa.dot.gov/kno-history.htm; 99percentinvisible.org red-white-sometimes-blue article; mentalfloss.com why-do-stop-signs-have-eight-sides; slashgear.com 2190898.
- Power-line marker balls: snopes.com/articles/388945; popsci.com what-are-those-orange-balls-on-some-power-lines; mentalfloss.com colored-balls-power-lines-reason; cpr.org 2019/08/12.
- Storm drain grates: rosap.ntl.bts.gov/view/dot/75194; txdot.gov manual 18.3.9; usbr.gov PAP-0374; Princeton maelabs infra_20.
- Railroad ballast: mentalfloss.com why-train-tracks-are-built-on-rocks; gizmodo.com why-you-always-see-crushed-stones-alongside-railroad-tr; en.wikipedia.org Track_ballast.
- Traffic cone base: only trafficsafetystore.com blog and patents found; no variant written.

## 3. Ashen lane test
No Ashen explainer is eligible. Public: wNvk9xkCzVw (Christmas lights, published 2026-12-15 23:30Z, 72 h at 12-18 23:30Z), siXZ1boaN84 (KFC, public 2026-12-16 09:03Z, 72 h at 12-19 09:03Z; early vs its state slot). Private and scheduled: PhBxTf_NWf4 spray can (12-17), 9LMs18ZtFGc baseball (12-18), Tdzc0vZgRfE propane (12-19), 0Rr_bGHv_dk NYE ball (12-20), fuYXOeDrsuI computer bug (12-21), rY3ETS4_tqI ice caves (12-22), kkHaWoHBqLM snowflake (12-23). published.json has no lane field, so lane membership is UNKNOWN. Median and avg view % per lane: not computable. Winner: NOT YET.

## 4. Retire list
Threshold 0.7x. ShoeBilly under 850.8: iOt_kxPQ1y0 Apollo 13 (93). Ashen under 77.7: El-IzIE7Nws 34, Fb2HR6irp84 27, kzCYqvPA4EE 60, 4oy_cj7suGQ 55, bd40fEdJoQQ 64 (five different concepts; the Spizee/too-sigma class has 2). No class has 3 attempts. Retire list: empty.

## 5. Cadence (ShoeBilly)
| ET day | uploads | views per Short |
|---|---|---|
| 11-26 | 1 | 2,497 |
| 11-27 | 1 | 1,398 |
| 11-28 | 1 | 31,899 |
| 11-29 | 1 | 1,237 |
| 12-04 | 1 | 1,193 |
| 12-05 | 1 | 1,236 |
| 12-06 | 1 | 1,222 |
| 12-07 | 2 | 1,391 / 93 |
| 12-08 | 3 | 1,301 / 4,353 / 1,209 |
| 12-09 | 2 | 1,196 / 1,098 |
| 12-10 | 3 | 1,603 (20:37 ET) / 1,064 / 1,204 |
| 12-16 | 2 | 1,111 / 1,150 (too young, excluded) |

1-upload days: n=7, median 1,237 (mean 5,812; excl. manhole median 1,236.5, n=6). 2+ days: n=10, median 1,206.5 (mean 1,451; excl. FlameFrags median 1,204, n=9). Ratio 0.975 (2+ over 1). Days with no upload: 11-30 to 12-03, 12-11 to 12-15. Recommendation: keep 2/day (per-Short median unchanged, daily total higher). No other upload-day split (slot 1 vs slot 2) was tested.

## 6. Subs per 1,000 views, trailing 14 Shorts
ShoeBilly: 9 subs (FlameFrags 3, tires 1, curie 1, jerrycan 1, pringles 1, tape 1, ducks 1) over 19,400 views = 0.464. Manhole (outside window): 11 subs / 31,899 = 0.345. Ashen: 0 subs over 2,252 views = 0.000. Targets 0.8 (30 days), 1.5 (180 days). Subscribers gained is a 29-day window figure per video.

## 7. Series
"Street Object Secrets": 0 titles carry it; next is #1. Pen Caps (12-16) and Watches (12-16) were published without it.

## Targets
| target | value | note |
|---|---|---|
| chose-to-view >= 70% | UNKNOWN | no field; manual Studio 12-09: manhole 74.9, pringles 37.5, jerrycan 40.8 |
| avg view % 85-90+ (< 35 s) | ShoeBilly t14 median 68.11, 4/14 at 85+; Ashen t14 median 100.01, 10/14 at 85+ | Ashen values over 100 come from replays |
| 72 h views vs median | UNKNOWN (lifetime only) | |
| subs per 1,000 | ShoeBilly 0.464, Ashen 0.000 | |

## Data checks and gaps
- ShoeBilly Apollo 13 (iOt_kxPQ1y0) at 93 views is the only sub-0.7x result.
- state/ashen/published.json marks the 3 In-This-Town videos as intentionally private; they are excluded as non-public. KFC is public early vs its state slot (from the 12-17 daily report).
- Windsor zero-view rows for videos under about 2 days old: window views 0, lifetime non-zero.

## Per-video data (all eligible and too-young Shorts in the analysis)

### ShoeBilly (125650), median 1215.5

| id | title | published (UTC) | age h | lifetime views | multiple | engaged (29d) | avg view % | subs (29d) | len s | status |
|---|---|---|---|---|---|---|---|---|---|---|
| sOBPm8vppUg | Why Pen Caps Have A Tiny Hole | 2026-12-16 23:30 | 9.6 | 1111 | n/a | UNKNOWN | UNKNOWN | 0 | 24 | TOO YOUNG (72 h at 12-19 23:30Z) |
| lMsoPUmmbDc | Why Watches In Ads Always Show 10:10 | 2026-12-16 17:30 | 15.6 | 1150 | n/a | UNKNOWN | UNKNOWN | 0 | 30 | TOO YOUNG (72 h at 12-19 17:30Z) |
| BVR-XhVKCpU | Wemmbu Went Beyond the Nether | 2026-12-11 01:37 | 151 | 1603 | 1.32x | 827 | 95.81 | 0 | 16 | ok; in trailing 14 |
| 9O-8l27nU4o | Why Are Tires Black? | 2026-12-10 23:30 | 154 | 1064 | 0.88x | 480 | 64.73 | 1 | 29 | ok; in trailing 14 |
| -8MWyd_DJdI | He Drank Bacteria To Prove A Point | 2026-12-10 17:30 | 160 | 1204 | 0.99x | 464 | 49.16 | 0 | 33 | ok; in trailing 14 |
| -CvLSfjP3zA | Curie's Notebooks Are Still Radioactive | 2026-12-09 23:30 | 178 | 1196 | 0.98x | 525 | 97.48 | 1 | 32 | ok; in trailing 14 |
| 9b_NPDgskec | Why Streetlights Are Orange | 2026-12-09 17:30 | 184 | 1098 | 0.90x | 398 | 53.47 | 0 | 32 | ok; in trailing 14 |
| 5wqMbuOljOg | Why It's Called a Jerrycan Is Wild | 2026-12-08 23:30 | 202 | 1301 | 1.07x | 639 | 52.72 | 1 | 32 | ok; in trailing 14 |
| uF2w6J52pPc | They Forgot Who FlameFrags Was | 2026-12-08 17:30 | 208 | 4353 | 3.58x | 2182 | 99.52 | 3 | 16 | OUTLIER; in trailing 14 |
| ONy1vsrcHJs | The Pringles Inventor Is Buried in the Can | 2026-12-08 17:30 | 208 | 1209 | 0.99x | 461 | 66.7 | 1 | 27 | ok; in trailing 14 |
| iOt_kxPQ1y0 | Apollo 13 Was Saved By Duct Tape | 2026-12-07 23:30 | 226 | 93 | 0.08x | 34 | 39.21 | 0 | 30 | ok; in trailing 14 |
| W8nJCX3FaPo | Why Does a Tape Measure Hook Wobble? | 2026-12-07 17:30 | 232 | 1391 | 1.14x | 684 | 69.52 | 1 | 27 | ok; in trailing 14 |
| KUqnWOWfEu0 | The Melted Candy Bar That Invented Microwaves | 2026-12-06 17:30 | 256 | 1222 | 1.01x | 489 | 77.94 | 0 | 30 | ok; in trailing 14 |
| 9nkcuhHgEIQ | The Ducks That Crossed an Ocean | 2026-12-05 17:30 | 280 | 1236 | 1.02x | 474 | 91.28 | 1 | 27 | ok; in trailing 14 |
| draY2Rjtn3s | The Lightbulb That Never Died | 2026-12-04 17:30 | 304 | 1193 | 0.98x | 345 | 59.66 | 0 | 29 | ok; in trailing 14 |
| Rzd_X7KuiLw | Why Airplane Windows Have A Tiny Hole | 2026-11-29 17:30 | 424 | 1237 | 1.02x | 501 | 82.51 | 0 | 22 | ok; in trailing 14 |
| jBEwyvSkuEc | Why Are Manhole Covers Round? | 2026-11-28 17:30 | 448 | 31899 | 26.24x | 15588 | 100.11 | 11 | 23 | BREAKOUT; outside trailing 14 |
| 4vPk-Z3T80M | Why Oil Barrels Hold 42 Gallons | 2026-11-27 17:30 | 472 | 1398 | 1.15x | 743 | 55.8 | 1 | 34 | ok; outside trailing 14 |
| r78gmXtXu34 | The Secret Code On Fire Hydrants | 2026-11-26 17:30 | 496 | 2497 | 2.05x | 1336 | 86.01 | 2 | 25 | ok; outside trailing 14 |

### AshenTheFox (211184), median 111

| id | title | published (UTC) | age h | lifetime views | multiple | engaged (29d) | avg view % | subs (29d) | len s | status |
|---|---|---|---|---|---|---|---|---|---|---|
| El-IzIE7Nws | Too Sigma For Gravity | 2026-12-10 01:30 | 176 | 34 | 0.31x | 18 | 103.21 | 0 | 11 | ok; in trailing 14 |
| Fb2HR6irp84 | Why the Hollow Wheel Loses | 2026-12-08 08:00 | 217 | 27 | 0.24x | 12 | 40.78 | 0 | 27 | ok; in trailing 14 |
| kzCYqvPA4EE | @spizee SKIBIDI KFC?! | 2026-12-05 00:21 | 297 | 60 | 0.54x | 28 | 142.98 | 0 | 11 | ok; in trailing 14 |
| veI6uO9OXIg | @spizee TAKE POOP | 2026-11-24 03:33 | 558 | 485 | 4.37x | 275 | 80.96 | 0 | 11 | OUTLIER; in trailing 14 |
| AgV4lGeIjHY | @spizee SKIBIDI TRY CHICKEN WING | 2026-11-22 16:17 | 593 | 296 | 2.67x | 91 | 138.39 | 0 | 11 | ok; in trailing 14 |
| 8vtm_80oBFI | @spizee BECOME SKIBIDI SIGMA?! | 2026-11-22 01:10 | 608 | 131 | 1.18x | 43 | 108.62 | 0 | 11 | ok; in trailing 14 |
| 4oy_cj7suGQ | What If You Put Lunge 1,000 On a Spear? | 2026-11-21 13:16 | 620 | 55 | 0.50x | 30 | 26.13 | 0 | 51 | ok; in trailing 14 |
| bd40fEdJoQQ | Mixing Paint #asmr | 2026-11-21 09:28 | 624 | 64 | 0.58x | 35 | 79.16 | 0 | 11 | ok; in trailing 14 |
| kX9UrTdw0Z8 | EPIC! Minecraft vs Fortnite vs Roblox War | 2026-11-18 14:35 | 690 | 92 | 0.83x | 40 | 92.68 | 0 | 21 | ok; in trailing 14 |
| RL_D3fi5NtI | @spizee MORPH SIGMA GIGACHAD | 2026-11-16 15:48 | 737 | 127 | 1.14x | 28 | 102.07 | 0 | 11 | ok; in trailing 14 |
| kqKsxQkJFYc | MASSIVE MINECRAFT WAR | 2026-11-16 12:31 | 741 | 95 | 0.86x | 21 | 97.95 | 0 | 11 | ok; in trailing 14 |
| JhgH-KLoSR0 | EPIC! MASSIVE MINECRAFT VS ROBLOX WAR | 2026-11-15 13:31 | 764 | 331 | 2.98x | 29 | 111.67 | 0 | 21 | ok; in trailing 14 |
| odUljFEWLvU | @spizee Became a Cat | 2026-11-14 11:23 | 790 | 212 | 1.91x | 23 | 94.3 | 0 | 11 | ok; in trailing 14 |
| QW2tRn48U0c | Spizee Eat Planet Earth | 2026-11-13 11:47 | 813 | 243 | 2.19x | 25 | 177.07 | 0 | 11 | ok; in trailing 14 |
| YkHieFpsfvs | @spizee STEAL A BRAINROT | 2026-11-12 12:30 | 837 | 330 | 2.97x | 20 | 81.28 | 0 | 11 | ok; outside trailing 14 |
| 5C7Ttf-sSqM | MINECRAFT VS ROBLOX WAR | 2026-11-12 07:04 | 842 | 156 | 1.41x | 11 | 151.76 | 0 | 21 | ok; outside trailing 14 |
