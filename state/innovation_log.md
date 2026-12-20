# Innovation log (one entry per compile: outlier hunt, trend check, new idea + keep/kill rule, self-critique, result)
## 2026-12-19 start
- NEW IDEA T17: 'Ashen was wrong' misconception series with mascot fox (state/ashen_strategy.md). Keep rule: 3 episodes at 72 h with median >= 300 views OR >= 2 subs per episode; kill rule: 3 episodes under 30 views each.
- NEW IDEA T18: diabolical openers (rule 84). Keep rule: next 5 Shorts per channel average viewed >= the previous 5 by 5 points at 72 h; kill: no change after 5.
## 2026-12-19 AM
- Measured: ShoeBilly Shorts plateau by about 9 h (Storm Drain 1,213 at 9 h, 1,223 at 19 h). Test T19 (slot time 5:30 pm ET for 5 Shorts, keep if median >= 1.3x) proposed, starts 12-21.
- Faceless 500-Short analysis supports rule 82 (voice + text + visual open together).
## 2026-12-20 PM
- Tier B executed (audience-mismatch test, reversible). Read 12-27: keep if any new Ashen Short >= 100 views at 72 h or explainer median doubles; else restore.
- Observation: ShoeBilly infrastructure-object run (stop signs, power lines, storm drain, train tracks) fell from 1.3x to 0.63x: topic fatigue likely; next ShoeBilly picks should switch object class (kitchen/body/animal) per the retire rule.

## 2026-12-20 WATCHED TOP VIDEOS
Sheets: Manhole (10 frames) and Ashen top 6 (thumb frames; YouTube blocks downloads from here). Result in rule 86. Test T20: next 5 ShoeBilly Shorts must have a demo by 5 s; keep if median >=1.3x of last 5 (about 1.6k).

## 2026-12-20 BLOW-UP LEVER (T21)
Manhole (31.9k) pulled 680 SEARCH views (decisions job 12-17): famous searched question + demo = search traffic that keeps compounding, unlike the feed-only Shorts that die in 9 h. Rule: every ShoeBilly title = the exact searched phrase ('Why Do Coins Have Ridges?'), no clever rewording; description repeats it. Test T21: next 5 Shorts; keep if search-source views share rises above 10% of views or any Short passes 3x median. Compile reads traffic_source per Short in Windsor.

## 2026-12-20 CORRECTION (T21 RETRACTED)
Earlier today I logged T21 claiming search traffic drove the Manhole hit. Correct data (Windsor `views` by traffic_source, last 29 d, ShoeBilly): Manhole 31,899 views = 96.6% Shorts feed, 680 search (2.1%). All ShoeBilly: 58,001 Shorts feed, 1,445 search (2.4%), 583 other pages, 74 channel, 25 subscribers. The channel lives or dies on the SHORTS FEED (viewed-vs-swiped), so hook + demo-by-5s (rule 86) is the lever; search-phrase titles are NOT a lever. T21 = dead. WARNING for jobs: Windsor `video_view_count` repeats the lifetime total on every traffic_source row (non-additive); use the `views` field for per-source splits.
