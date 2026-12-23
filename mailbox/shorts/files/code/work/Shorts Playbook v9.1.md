# PLAYBOOK v9 (2026-12-08) — pass the seed test, then expand

Built from: the channel's own numbers, YouTube's published statements, Google/Kuaishou recommender papers, Zack D. Films teardowns. Extends RULES_v7 + V8 two-slot addendum; does not replace them. Rules marked [TEST] are hypotheses, judged on the 24 h verdict below.

## 1. What our own data says (Zernio, 9 Shorts, 2026-11-26 to 12-07)
| Short | Length | Views | x floor (1.2k) |
|---|---|---|---|
| Manhole covers round | 23 s | 31,890 | 26x |
| Fire hydrant cap code | 25 s | 2,495 | 2x |
| Oil barrel 42 gal | 34 s | 1,398 | 1.2x |
| Tape measure hook | 27 s | 1,240 | 1x |
| Airplane window hole | 22 s | 1,237 | 1x |
| Ducks crossed ocean | 27 s | 1,228 | 1x |
| Lightbulb never died | 29 s | 1,193 | 1x |
| Microwave candy bar | 30 s | 1,139 | 0.95x |

- Seven of eight sit at 1.1-1.4k (one at 2.5k). That is a **seed batch**: every upload is shown to roughly 1,200 viewers; if viewers stay, the system expands, if not it stops. This matches the Google "Online Matching" bandit paper (fresh videos get a small exploration slice, then an exploit agent amplifies the ones with good reward) and YouTube's own description (seed audience, then wider).
- Manhole: day 1 = 1,486 views, day 2 = 29,994, then flat (+1.9k over the next 9 days). Expansion happens inside about 24 h and has almost no tail. The 24 h number is the verdict.
- Raw views are censored: every failure reads ~1.2k whatever the cause, so views alone cannot tell us WHY. Need Studio "viewed vs swiped away" and average % viewed per Short (Zernio returns impressions 0 / completion 0 for YouTube).
- Hit rate 1/8. Beta(2,8) posterior: mean 0.20, 90% interval 0.04-0.43. Too wide to call any format "proven"; keep testing, keep the manhole structure as the control.
- Expected views per Short = 1.2k x (1 + 24p). p=0.125 -> 4.8k; p=0.30 -> 9.8k; p=0.50 -> 15.6k. At 2/day over 90 days: 0.86M / 1.77M / 2.81M. Raising p (and the size of a hit) is the lever. Posting more only multiplies p.

## 2. How the platform ranks (cite when in doubt)
- YouTube: Shorts ranked on "performance and viewer personalization"; signals = % who chose to view (vs swiped away), average view duration, average % viewed, likes, post-watch surveys. No click-through rate in the Shorts feed.
- Views count from the first frame (since 2025-03-31, loops count again; from 2026-08-24 all formats). Earnings/YPP use ENGAGED views. So passive loops inflate the public count but the algorithm still reads swipe and watch behaviour.
- Google's ranking papers: multi-objective (engagement AND satisfaction: likes, dismissals, surveys); selection bias is corrected. Likes per view matter. Zack's "How Food Turns Into Poop" 25.7M views / 1.06M likes = 4.1% like rate; manhole = 1.2%.
- Duration bias (Zhan 2022, Kuaishou, Renmin): raw watch time favours long videos, so systems normalise per length. A short that is fully watched and replayed beats a longer one abandoned halfway.
- Kuaishou short-video dataset: about 30% of views end within 3 seconds. Third-party benchmarks (vendor claims, no official numbers): 3 s hold 50-58% average, 60-70% good, 75%+ outlier.
- Recency: since late 2025, Shorts older than about 28-30 days lose most impressions (MrBeast retention director, Dec 2025). No evergreen backlog; each upload's first 24-48 h is the whole game.
- 2026 policy: July (generic/repetitive content), Oct 1 (originality/re-uploads). Vary structures, looks, perspective lines.

## 3. Zack D. Films, copied precisely
- "How Stitches Work" 253M views, 31 s: question stated in the first second; video stops the instant it answers; title is a few words plus exactly one emoji; description EMPTY.
- ~29-31 s, 3D, one stylised subject, close-ups/inside-body reactions, shot every ~2.5 s, ~168 wpm.
- Topics that scale: body and everyday-curiosity ("How food turns into poop", "How Jeopardy matches player heights"), always "How/Why/What happens" phrased as the question people already ask.
- ~4.9 uploads/day (vidIQ 136 in 28 days), ~4,100 Shorts since 2021, avg ~20M views each.

## 4. The v9 rules
1. **Hook = the question people already type** ("Why are X Y?", "How does X work?", "What happens if..."). <=7 words, spoken in the first 0.5 s. Title identical to the hook + one emoji (search-matchable).
2. **Answer inside sentence 2**, one line. No setup. (Manhole: 2 sentences total.)
3. **One "aha" demo in the first 8 s** that proves the answer visually (square falls through, tyre turns black). If the aha is not visible, pick another idea.
4. **Length 24-30 s**, ~160 wpm, 65-80 words. [TEST: our top 3 were 22-25 s; Zack ~31 s; viral median 19 s]
5. **Cadence**: >= 11 shots, average shot <= 2.9 s; something moves in every shot; 3D text on the key word. (gate60.py reports `cadence`, enforce with GATE_V9=1.)
6. **Loop**: last visual state equals the first frame; last line recasts the hook. Replays add watch % above 100% (vidIQ/Fellman: 97% -> 187% after looping).
7. **Escalation in three beats** (small fact -> bigger number -> twist), twist last. No call to action. Closing comment question allowed inside the twist line. [TEST: comments 21 on manhole]
8. **Packaging**: title <=50 chars, ONE emoji; description = one-line restatement + sources + 3-4 hashtags (our policy proof, not Zack's empty description) [TEST vs empty description later].
9. **Variation guard**: rotate the 4 script shapes (Question-Answer, Myth-Fact, Number-Reveal, Before-After) and 7 looks; no two same shapes in a row; add one first-person-perspective line per script (policy).
10. **Universality filter** when picking ideas: would a stranger have wondered this before? (manhole/tires/barrels yes; Phoebus cartel no). Score 0-3, need >=2.

## 5. Verdict and learning loop
- At 24 h read views (Zernio) and, when available, Studio viewed %, avg view duration, avg % viewed.
- PASS >= 5x floor (>=6k); NEAR 2-5x; FAIL < 2x.
- PASS -> within 24 h ship two siblings with the SAME structure on a different object; do not change the format.
- NEAR -> change exactly one variable.
- FAIL -> record the likely cause (hook, aha, length, universality).
- Pause a category after 8 consecutive FAILs; revisit hit rate every 20 shorts.
- Studio screenshot (viewed vs swiped, avg % viewed) for the last 10 Shorts is the single most valuable missing input.

## 6. 100-point pre-upload rubric (all >= 85 to ship)
Hook is the searchable question 15 | spoken within 0.5 s 10 | answer in sentence 2 10 | aha visible by 8 s 15 | cadence 10 | loop 10 | twist last 5 | universality 10 | sources >=2 5 | look new 5 | title/emoji 5.

## 7. Facts that are third-party (not official) and flagged
All hook-retention percentages, "viewed vs swiped 70-90%" ranges, the 28-30 day recency drop and YPP thresholds come from vendors or creators; YouTube publishes no benchmarks. Use as hypotheses only.

## 8. v9.1 evidence addendum (research pass 2026-12-08; own data + official + studies)
**Own data (Zernio, 9 YouTube Shorts, read 2026-12-08)**
- Seed floor is content-independent: 7 of 9 shorts sit at 1,193-1,398 views (hydrant 2,495). Only manhole broke out: day 1 = 1,486, day 2 = 29,994 (cumulative), then +700, +580, +200... Final 31,890. **~94% of its lifetime views came in one burst inside ~30 h.** The verdict is therefore knowable at 24-30 h and later growth is negligible. Check at +26 h, not +7 days.
- Question hook alone does not win: tape measure, airplane windows and oil barrel all used it (answer in sentence 2) and stayed at the floor. Manhole differs by being a famous riddle every adult has already heard (maximum universality) and a one-line logical aha. n=1, so treat as hypothesis.
- Watch item: Apollo 13 (slot 2, 12-07 18:30 ET) had 32 views at ~13 h versus ~1.2k for every earlier short. Re-read at 24 h. If still <300, the 18:30 slot is suspect (stats lag or weaker seed) and the tire test would be confounded.

**Base rates (vidIQ July 2026, n = 367,243 Shorts channels, observational)**
- Per Short: 56.6% reach 1,000 views at 30 days; 20.9% reach 10,000. Median first-ten uploads stay flat (1,362 first, 1,275 fifth, 1,344 tenth): practice alone does not lift the floor, structural change does.
- Our 1 in 9 at >=10k (11%) is inside the noise of 20.9%. Expect roughly one in five to hit 10k+ at the same quality; breakouts of 100k+ are much rarer and unreported.

**Official YouTube statements (Shorts product lead, Creator Insider Aug 2023; as quoted by OutlierKit/SEJ)**
- Seed test: finds a set of people who may enjoy the Short; traffic then grows or tapers. Early views are exploratory.
- No posting-count threshold unlocks anything; time of day is not something they optimise for; hashtags not required; no ideal length ("as long as the story needs").
- Views count on play (Mar 31 2025); only engaged views count for earnings. Shorts-feed views are ~99.9% so the thumbnail does not matter for discovery.
- Oct 1 2026: re-uploaded content from other creators is demoted. Original content is safe.

**Research papers on fresh-content exploration (YouTube Online Matching bandit; SocRipple; item-centric exploration)**
- Fresh items get a dedicated exploration quota. The seed group is chosen, early engagers define who the video ripples out to next. Implication: a clear, single-niche signal in the first frame and topic helps the system find the right early engagers. Mixing unrelated lanes may blur it (hypothesis, not proven).

**Case evidence (vendor/creator reported, weak but consistent)**
- Vida de Bloco: three Shorts stuck near 1,850 until the first frame became a face already reacting with the title overlaid; chose-to-view rose 63.8% -> 82.2%; one Short then took 152k views in 48 h. A mid-video "subscribe" prompt dropped retention at second 21, so it was removed and a one-word comment ask used instead (2,972 comments vs 4).
- Entertainment channel (AIR, 2026): halving uploads from 99 to 50 per quarter raised views per video 77% while total views fell only 10.5%. Fewer, stronger uploads kept most of the reach.
- Zack D. Films (secondhand teardown): top Short 31 s, question stated in the first second, ends the moment the answer lands, ~1.4 views per viewer, title one emoji, empty description. Production reportedly ~$1,000 per video, ~40 projects a week, 50+ staff: we cannot match volume, so we must win on idea selection and per-short quality.
- OverseerOS hook study (4,148 million-view hooks): Shorts hooks carry a question mark 23.7% vs 11.7% long-form, but once channel mix is controlled the difference disappears. Question hooks are not magic; clarity and curiosity are.

**New hard rules from this pass**
11. **Cap at 2 Shorts/day.** YouTube says no frequency threshold exists; two independent signals (AIR case, our flat floor) say per-short quality beats volume. Third daily slot only if a PASS appears and a sibling is ready.
12. **Verdict clock = +26 h.** Read Zernio at 26 h. PASS >=6k, NEAR 2.4-6k, FAIL <2.4k. A short that has not burst by +30 h will not.
13. **No call to action mid-video, ever.** End on the twist question only (comment prompt).
14. **First frame = hero already doing the surprising thing, with the hook text on top.** Nobody sees a cover in the feed.
15. **Universality gate raised:** only ideas that are a famous riddle or an everyday "why" most adults have wondered; score 3 required, not 2.
16. **Lane purity check:** before the next A/B round, compare lane A vs B results at n>=6 each; if B (people) is not beating A, stop mixing lanes to keep the niche signal clean.
17. **Ask for Studio screenshots** (viewed vs swiped, avg % viewed) for the manhole and two floor Shorts: that is the only way to learn WHY manhole burst.
