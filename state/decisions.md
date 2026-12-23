# decisions.md (rewritten daily 08:00Z by the decision job; make jobs read it first)
Updated 2026-12-17 09:03Z. Full numbers: reports/2026-12-17_decisions.md. Judge Shorts only at 72 h+. Multiples use lifetime views (Windsor video_view_count); true 72 h views are UNKNOWN.
QUEUE ALERT: Zernio shows 0 scheduled YouTube posts for ShoeBilly and state has 0 future slots. Fill 17:30Z and 23:30Z slots first.

## ShoeBilly OUTLIER VARIANTS (make next, different object, same shape)
Channel median (trailing 14 eligible Shorts) = 1,215.5 views. OUTLIER >= 3x = 3,646; BREAKOUT >= 5x = 6,078.
BREAKOUT jBEwyvSkuEc "Why Are Manhole Covers Round?" 31,899 views = 26.2x. Class: street/utility hardware, design-shape question with a safety/engineering answer. Hook 5 words, 23 s, lane object, series label not on title. (It is outside the trailing 14; still the only breakout.)
Variants to make next (all must obey the topic_queue.md measured findings: new visual at 3-5 s, loop, series number + next tease in last line). Sources below came from web search and were NOT opened; make job must open and confirm 2 before scripting. Search demand for each phrasing is UNKNOWN (no autocomplete tool in this job): check it, prefer the higher-demand phrasing.
1. "Why Are Stop Signs Octagons? | Street Object Secrets #1" - sources: https://mutcd.fhwa.dot.gov/kno-history.htm ; https://99percentinvisible.org/article/red-white-sometimes-blue-how-safety-shaped-the-octagonal-stop-sign/ (spare: Mental Floss "why do stop signs have eight sides").
2. "Why Do Power Lines Have Orange Balls? | Street Object Secrets #2" - sources: https://www.snopes.com/articles/388945/red-balls-power-lines/ ; https://www.popsci.com/technology/what-are-those-orange-balls-on-some-power-lines/ (spare: Mental Floss colored-balls article).
3. "Why Do Storm Drain Grates Look Like That? | Street Object Secrets #3" (bike-safe grate vanes) - sources: https://rosap.ntl.bts.gov/view/dot/75194 (Bicycle-Safe Grate Inlets Study) ; https://www.txdot.gov/manuals/des/rdw/chapter-18-bicycle-facilities-/18-3-elements-of-design/18-3-9-drainage-considerations.html . The exact spoken fact is unverified; only script it if both sources state it.
Reserve (transport class): railroad track gravel (Mental Floss "why train tracks are built on rocks"; Gizmodo). Traffic-cone base search found only vendor blogs and patents: no usable source yet.
OUTLIER uF2w6J52pPc "They Forgot Who FlameFrags Was" 4,353 views = 3.58x, 16 s, 99.5% avg viewed. No state entry or make report: series/lane UNKNOWN. Its description credits third-party footage and music, so it is not a pipeline object Short. Variants: 4 same-format Shorts already sit private (5gEqNEZlWoU, KtdLd1XSOCk, 1gFJDMyiJUs, 5rbj_W5t2s4; 0-2 views). Publishing them is the owner's call; the decision job cannot.
Series: "Street Object Secrets" (end of title, number on screen). Episodes carrying the name so far: 0. The next one is #1. Keep the name exact.

## Ashen lanes
Channel median (trailing 14 eligible Shorts) = 111 views. Eligible Shorts per lane: kitchen/household 0, winter/holiday/safety 0, street/transport/hardware 0. Public explainers are too young: wNvk9xkCzVw Christmas lights (72 h at 12-18 23:30Z) and siXZ1boaN84 KFC (72 h at 12-19 09:03Z). Lane winner: NOT YET (needs 3+ eligible per lane and a 1.5x gap).
Make jobs: add a "lane" field (kitchen | winter | street) to every new state/ashen/published.json entry; none has one today (lane UNKNOWN for all 6 explainers).
OUTLIER veI6uO9OXIg "@spizee TAKE POOP" 485 views = 4.37x, 11 s, 81% avg viewed, legacy Spizee format (no make report; series/lane UNKNOWN). Low absolute number. Shape variants, NOT queued (the Ashen make job runs the explainer lanes; owner decides if a make slot goes here): "@spizee TAKE CANDY", "@spizee TAKE LEGO", "@spizee TAKE MANGO". Sources: none needed (own format).
Near misses: JhgH-KLoSR0 2.98x, YkHieFpsfvs 2.97x (not outliers).

## Cadence note
ShoeBilly per-Short median views (ET upload day, 72 h+ Shorts): 1-upload days 1,237 (n=7, days 11-26..29, 12-04..06); 2+-upload days 1,206.5 (n=10, days 12-07..10). Ratio 1.03x. Without the manhole outlier and the FlameFrags outlier: 1,236.5 vs 1,204 (1.03x). Recommendation: KEEP 2/day. Per-Short views do not fall on 2+ days, so daily total roughly doubles. Caveat: n is small and the eras differ (pre/post v9 look). The earlier note that 2-3 post days fell to 740-1,150 per Short is not reproduced. Re-test at n >= 10 per group; switch to 1/day only if the 2+ median is under 0.8x the 1-upload median.

## Retire rules
Retire a concept or object class after 3 attempts under 0.7x channel median at 72 h+ (ShoeBilly under 851 views; Ashen under 77.7).
RETIRE NOW: none. Closest: ShoeBilly "story/people" Apollo 13 = 1 attempt (93 views, 0.08x). Ashen "@spizee too-sigma/KFC" = 2 attempts (34, 60); one more under 78 retires it.

## Targets and measured values (2026-12-17)
- Subs per 1,000 views, trailing 14 Shorts: ShoeBilly 0.46 (9 subs / 19,400 views; manhole alone 0.34); Ashen 0.00 (0 / 2,252). Targets 0.8 (30 days) and 1.5 (180 days): both channels below 0.8.
- Avg view % (target 85-90+ for Shorts under 35 s): ShoeBilly trailing-14 median 68.1%, 4 of 14 at 85+; Ashen median 100.0%, 10 of 14 at 85+ (loops push it over 100, tiny views).
- Chose-to-view (target 70%+): UNKNOWN. Windsor youtube has no shown-in-feed or viewed-vs-swiped field (checked get_fields); Zernio returns impressions, reelsSkipRate, completionRate = 0 for YouTube. Last manual Studio values (2026-12-09): manhole 74.9%, pringles 37.5%, jerrycan 40.8%.
- 72 h views vs median (3x / 5x): UNKNOWN as a 72 h figure; lifetime multiples used. Watches (1,150 at 15.6 h) and Pen Caps (1,111 at 9.6 h) are TOO YOUNG: read them at 12-19 17:30Z and 23:30Z.
- Series count: Street Object Secrets 0 episodes; Ashen state series: sb3d_explainer 6, hybrid_facts 4 (1 superseded), in_this_town 3 (private), too_sigma 1.

## 2026-12-18 (compile, batch 2 transcripts): see state/topic_queue.md MEASURED FINDINGS PART 4 (rules 17-26) and reports/2026-12-18_transcripts_batch2_analysis.md. These apply on top of OUTLIER VARIANTS: a variant still follows rules 17-22 (first-frame gate, story spine with a doubt beat, novelty check, metadata alignment).

## 2026-12-18 AM compile (7:50 ET)
- ShoeBilly trailing-14 public Shorts aged 72 h+ (Windsor 29 d): median 1,215.5 views (unchanged). Manhole 31,899 (26x) stays the only breakout. Too young for verdicts: Watches 10:10 (43 h, 1,224), Pen Caps (37 h, 1,223), Stop Signs #1 (19 h, 1,411), Power Lines #2 (13 h, 1,097). All four sit in the flat 1.1-1.4k band at 13-43 h. Verdict clock: Stop Signs 26 h read 12-19 13:30 ET; 72 h verdicts 12-20 (Stop Signs 17:30Z, Power Lines 23:30Z). Storm Drain Grates #3 public 12-18 17:30Z, 26 h read 12-19 19:30Z.
- Ashen explainers are at 4-6 views each at 13-61 h (Christmas Lights 6, KFC 4, Spray Paint 5); older Spizee loops still draw 838k views in 29 d with 0 subs (channel total 4 subs). 12-20 gate: median under 50 at 72 h -> BRIDGE hooks (nichebending, verified facts). Ashen queue holds 6 scheduled private videos: 12-18 baseball, 12-19 propane, 12-20 NYE ball (all made before the regen, mixed old style), 12-21 computer bug, 12-22 ice caves v2, 12-24 zipper (#1 of Ashen Secrets). Judge test T3 only on Ashen Secrets #1 onward.
- Rules: MEASURED FINDINGS PART 5 (rules 29-35) added to state/topic_queue.md; T4 REVISED (no file-name slug, no tag stuffing: YouTube's own liaison says neither matters). New tests T7 (series binge: do neighbor episodes rise after a 3x outlier), T8 (26 h vs 72 h second-wave read; EARLY WIN = over 2.5k at 26 h). Long-form pilot gate: 2027-01-05 compile (rule 34).
- Retention (Windsor): only Manhole has a full curve; the 12-16/17 Shorts return no retention rows yet (lag). Manhole relative retention 0.76 at 1%, 0.78 at 5-10%, 0.73 at 20%, 0.72 at 25%, 0.76 at 50%, 0.79 at 75%, 0.89 at 100%; average viewed 100.1%.
- Buffer: Zernio shows the storm-drain post scheduled; ShoeBilly slot 1 job (05:23 ET) makes the next slot daily and last ran OK (10:23Z, 61 min). Ashen make job fires 13:03Z today.

## 2026-12-19 PM compile (9:30 pm ET)
- ShoeBilly median 1,215.5 (unchanged). Stop Signs 1,599 at about 33 h (1.32x), Power Lines 1,123 at about 27 h (0.92x), Storm Drain 1,213 at about 9 h (1.00x): flat band again, no outlier, Package B rules 17-22 not proven yet (need 5 Shorts at 72 h+). Retention rows for these still lag (UNKNOWN).
- Ashen explainers 1-9 views at 27-85 h: gate for 12-20 (median under 50 at 72 h) will fail, so the 12-20 compile switches to BRIDGE hooks and rule 48 title refresh. Not acted on yet.
- Rules 82-83 added (hook layers, first 5 seconds plan). Buffer: Zernio has 0 scheduled by design (slot 1 job makes same-day 17:30Z slot, fires 10:23Z).

## 2026-12-19 ASHEN CLEANUP (user granted full approval to unlist/delete, 12-19)
Measured (Windsor, Ashen 211184, 139 public videos): 1,110,405 lifetime views, 3 subs gained and 2 lost in the 29 d window; views by video: 12 under 50, 36 at 50-499, 41 at 500-4,999, 50 at 5,000+. Lost subs came from 'WOW! Minecraft Cat And SIGMA VERITY' (87 views) and 'Can Wifies Catch Epstein?' (64 views).
DONE 12-19 (reversible, set to PRIVATE, nothing deleted): Fr46mBFAuFs 'Can Wifies Catch Epstein?', LbS5k2pxf7k 'Freaky Sukuna vs Epstein vs Skibidi Toilet Part 1' (shock/real-person titles = YouTube 'off-putting content' risk), n4U9oopZtPU (lost a sub). Can be restored by setting privacy_status public.
TIER B (staged TEST, not done): about 100 near-identical '@spizee ...' brainrot loops give 1.1M views and 0.00 subs per 1k; hypothesis = audience mismatch plus 'repetitive template content' channel-level risk keeps explainers at 5 views. Hypothesis is UNMEASURED. Plan: at the 12-20 verdict, if Ashen explainer median stays under 50 at 72 h, set the 30 lowest-viewed loops private (not delete), wait 7 days, read explainer views vs the 5-view baseline; if no change after 7 days restore nothing is lost (views from those 30 are small), then continue in batches of 30 only while explainers improve. Quota: 50 units per call.

## 2026-12-19 AM compile (7:30 ET)
- ShoeBilly median 1,215.5; new three Shorts flat (1,605 / 1,190 / 1,223); measured plateau within about 9 h. Ashen explainers 4-11 views; 12-20 gate will fail; Tier B at the 12-20 compile.
- T19 (slot-time test) proposed for 12-21. Ashen fox series starts 12-20 13:03Z.

## 2026-12-20 PM compile: TIER B DONE
30 brainrot loops private (ids in reports/2026-12-20_compile_PM.md). 7-day read 12-27. ShoeBilly Train Tracks #4 776 at 9 h (0.63x), first under 0.7x.

## 2026-12-20 cloud compile 12:54Z
SB-1 n=1/10, A-1 n=0/5, no read due. ShoeBilly trailing-14 median 1,229, subs/1k 0.52. Weekly review: no STRATEGY_V2 change (bets too young).

## 2026-12-21 AM compile (cloud 12:37Z)
SB-1 n=2/10 (bottle cap fills 17:30Z), A-1 n=1/5. No read due. ShoeBilly trailing-14 median 1,231, Shorts feed 96.4%, subs/1k 0.41 (29 d). Ashen new uploads 1-11 views, camels 2 at 13 h. Added Ashen pack L6 Pig War. No STRATEGY_V2 change.

## 2026-12-22 (owner's chat): ASHEN REACH DIAGNOSIS + FOX TRIAL
Same @spizee format: median 7,832 views before 10-20 (n=68), 263.5 after 10-26 (n=14), swipe rate similar (49 vs 43%). The break predates the 3D episodes, so better episodes alone are unlikely to repair it. Same-pipeline explainers: 2-27 views on Ashen, 1.1k-1.6k on ShoeBilly. Decision: next 2 fox stories run on ShoeBilly 18:30 ET as extras (rules and read in STRATEGY_V2 section 5). Correction: the claim that old loops earned about 0 subs per 1k was wrong (Studio export: 1.1-2.1 per 1k); SUPERSEDED the same day: do not restore the 30 loops, see below.

### 2026-12-22 addendum: likely cause and what to do with the old catalogue
Likely cause = YouTube's 2026-10-01 Shorts originality change (details and sources in STRATEGY_V2 section 5). Owner fact (memory, stated earlier): the Spizee videos are AI REMIXES of Spizee into brainrot, and he wants the audience moved away from Spizee. At the 12-27 read: if new uploads still get no SHORTS traffic, set the remaining public @spizee videos private in batches of 30 (reversible, about 50 quota units per call), logging every id. Whether hiding old videos speeds up re-evaluation is NOT documented by YouTube.

### 2026-12-22 LONG-FORM: owner's own Minecraft video 'Myth: The Minecraft Mace That Shouldn't Exist' (about 24-27 min, he plays, made in another chat)
Allowed on Ashen as an owner upload: it is original, so it fits the recovery path. It is NOT a Shorts bet and is excluded from every Shorts median and from A-1. Do not touch, hide or retitle it. The jobs keep making no Minecraft Shorts of their own.

## 2026-12-22 AM compile (cloud 12:37Z)
SB-1 n=3/10, A-1 n=2/5 (paused), fox trial 0/2. No read due. ShoeBilly trailing-14 median 1,244, subs/1k 0.38 (29 d). Ashen feed indicator: 8 SHORTS views on uploads since 12-15. Chicken Reel posted (17878900818639533). A chat session parked 3 Ashen videos to 2027-12-31 at 12:22Z and uploaded goldfish vWrM0dqar1Y; left untouched. No STRATEGY_V2 change.

### 2026-12-22 LONG-FORM #1 SCHEDULED: 'I Became Minecraft's Tuffest Player' (owner's video, dXON4bNTdmc)
Slot: Sat 2026-12-26 09:10 ET (moved from 14:00 ET, see schedule.md), the free Saturday exactly two weeks before Myth (2027-01-09), so the every-other-Saturday rhythm starts here and no Ashen Short shares the day. Uploaded via Zapier (Gaming, not for kids, es + fil titles, notify on). Thumbnail (4th version, 2026-12-23): 'super diabolical' request. Live: Ashen's REAL skin (owner sent the file) calmly feeding a golden shovel of tiny screaming players into the giant Yara Yara mouth, red sky, bar 'he was hungry'. LESSON for owner videos: cursed + deadpan, one absurd action you get in half a second, his own skin, footage and pictures; no pretty posters, no busy text. Runner-up kept: the in-your-face grin with 'why is he looking at me' (candidate for a swap if views are weak at day 3-7). Not part of A-1, SB-1, the fox trial or any Shorts median. It is also the baseline for Myth: read views, traffic sources and average % viewed at day 3, 7, 14, 28; judge at day 28.
Compile 12-26 or 12-27: confirm it went public. If Windsor shows it still private after 14:40Z on 12-26, or blocked, write that first in the report; do not re-upload.

### 2026-12-23 SEO + THUMBNAIL PASS on dXON4bNTdmc (owner: 'perfect seo, perfect everything, final')
- Title kept: 'I Became Minecraft's Tuffest Player'. YouTube autocomplete shows a whole family 'i became minecraft's greatest / strongest / deadliest ...'. Brackets such as '(ft. Yara Yara)' were considered and dropped: returbe 63k-video study, brackets 9.9% outliers vs 11.1% average.
- Description: first line now carries the real searches ('yara yara minecraft', 'vexbot', PvP bots). Hashtags #minecraft #yarayara #vexbot. Tags are only misspellings and names (YouTube Help: minimal role).
- Thumbnail: letters raised to about 10% of the picture height (CollabPals: 9%+ counts as big words, 66 of 100 wins), fox lifted from the dark background.
- Autocomplete evidence 2026-12-23 (ds=yt, US): 'yara yara minecraft' + 9 variants, 'vexbot minecraft', 'vexbot maps', 'tuff yara yara', 'minecraft mace pvp / smp / guide' (useful for Myth's title and description).
2026-12-23 | OWNER ORDER | Characters are complete ready-made models only, never sculpted or assembled by Claude ('it looks creepy'). Reversal trigger: only the owner.
2026-12-23 | REACH | Premium videos wait (max to 12-27) while a channel's Shorts feed is DEAD, measured on canaries (compile.md 5a). Evidence that a wasted launch never recovers is weak (one creator reposted and stayed at 0), so the hold is capped. Reversal: two ALIVE days in a row, or 12-27.

## 2026-12-23 AM compile (cloud 12:37Z)
No bet reached N, no tree run, no STRATEGY_V2 change. SB-1: 4 of 10 made, 3 public: coin ridges 1,196, bottle cap 1,339, jeans 3 at 19 h (feed fault suspected; soda can goes public today 17:30Z). A-1: 0 of 5 clean (shoe thief 12-25 is n=1, per compile.md 3d). Fox trial 0 of 2. ShoeBilly trailing-14 median 1,220, subs/1k 0.37. Ashen feed indicator 8 SHORTS views on uploads since 12-15 (unchanged). Feed gate: BOTH DEAD. No premium video is due today, none moved. Retention (7 pre-bet and bet Shorts): rel5 0.36-0.57 against a 0.65 target; coin ridges loses the most at 4-6 s (0.23).
