# SCHEDULE (desired state; edit this file to change timing, the next job reconciles it, see COMMON.md rule 3)
| job | trigger id | desired cron | enabled |
| ShoeBilly make+schedule (12:30 ET slot) | trig_018Xhga8bPFfaQA3Pm3hosqQ | CRON_TZ=America/New_York 23 5 * * * | yes |
| Fox stories make+upload (Mon, Wed, Fri, Sun; the cats MADE 12-23 publish on ShoeBilly Sat 12-26 18:30 ET, the emus MADE 12-25 publish on ShoeBilly Mon 12-28 18:30 ET, see ashen_make.md 0a) | trig_01X24GfUJhUHVqvb9NjVCcFq | through 2026-12-25: CRON_TZ=America/New_York 3 8 * * 0,1,3,4,5 (extra Thu 12-24 run: L9 Inky with the fox kit, publishes on Ashen Sun 12-27 23:30Z); from 2026-12-26 on set it back to CRON_TZ=America/New_York 3 8 * * 0,1,3,5 | yes |
| Daily stats report | trig_014KEMaTY6NLuxbp9V1mKxvW | CRON_TZ=America/New_York 17 19 * * * | yes |
| Weekly comparison report (Sat, feeds the Sunday weekly review; was daily until 2026-12-22) | trig_01AxEnR8MRzysRKsCfJkeRjz | CRON_TZ=America/New_York 47 20 * * 6 | yes |
| Daily compile (AM) | trig_01MWeRfM8MS4dvxDYgxBz13z | CRON_TZ=America/New_York 37 7 * * * | yes |
Old in-chat compile chain: retired; the last 3 leftover one-shots were turned OFF on 2026-12-22 (owner let Claude set the schedules). There is no PM compile. Do not re-enable or recreate them.
All recurring jobs run on claude-sonnet-5-6 (owner request 2026-12-22). Publish times and Shorts per week stay frozen until the bet reads (SB-1 about 2027-01-03, A-1 on 2027-01-05, see compile.md 3e).

## Owner long-form on Ashen (owner request 2026-12-22; HE films and uploads, the jobs never do)
FIRST ONE IS ALREADY UPLOADED: Sat 2026-12-26 09:10 America/New_York (14:10Z; moved from 14:00 ET on 2026-12-23), 'I Became Minecraft's Tuffest Player' (2:03, video dXON4bNTdmc, private + publish_at, notify subscribers on, custom thumbnail). Jobs only read its numbers; never move, hide, retitle or repost it.
HOUR CHANGED 2026-12-23 (owner asked for the perfect setup): 09:10 ET instead of 14:00 ET, because 63% of Ashen's tracked views in the last 29 days are Philippines + Thailand (1,221 + 450 of 2,658), where 14:00 ET is 02:00-03:00 at night; 09:10 ET is 22:10 / 21:10 there, 08:10 in Mexico, 14:10 in the UK. Parrot, Wemmbu and MrBeast Gaming also publish around 13:00-16:40Z.
Every other Saturday 09:10 America/New_York after that: 2027-01-09 (Myth: The Minecraft Mace That Shouldn't Exist), 2027-01-23, 2027-02-06. Dates move if he is not ready. Saturday stays free of Ashen Shorts. No Ashen job runs on Saturday.
Promo Shorts cut from HIS footage, only if he has supplied it and the long video's link: Fri 01-08 teaser, Sun 01-10 and Wed 01-13 clips, published 18:30 ET in place of that day's fox story. They count toward no bet or median. No footage supplied = make the normal fox story. Never film, generate or upload other Minecraft content.
Compile: after a long video goes public, report its views, RELATED_VIDEO + YT_SEARCH + SUBSCRIBER views at day 3, 7, 14 and 28; judge it at day 28, not before.

## Clock changes (added 2026-12-23)
The tasks use CRON_TZ=America/New_York and follow the clock change by themselves. Publish times written as Z do not: from 2027-03-14 on, 12:30 ET = 16:30Z, 18:30 ET = 22:30Z, 09:10 ET = 13:10Z. Asia does not change its clocks, so for Manila and Bangkok our videos then arrive one hour EARLIER. The UK changes on 2027-03-28.
## Same-day load to watch
12-26: Ashen long video 09:10 ET + ShoeBilly 12:30 ET + cats on ShoeBilly 18:30 ET. 12-28: 12 Grapes on Ashen 07:00 ET + ShoeBilly 12:30 ET + emus on ShoeBilly 18:30 ET + any new Ashen fox story 18:30 ET. If the 12-27 run has no slot conflict to solve, give its story Wed 12-30 18:30 ET instead of 12-28, so Grapes and emus are read alone.
