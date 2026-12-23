> RETIRED 2026-12-20. History only. state/STRATEGY_V2.md replaced every rule in this file. Jobs must not read or follow it.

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

## 9. v9.2 fold-in of the deep research report (2026-12-08)
**Calibration (do not over-react):** our ~1.2k floor equals vidIQ's median first Short (1,362); manhole (31,890) is 3.6x the median best-of-first-ten (8,832). With a 20.9% 10k rate, 1 hit in 9 happens by chance about 41% of the time: no evidence we are below average, none that we are above. Judge against our own median.

**Proven/official (high confidence):** Shorts rank per viewer on choose-to-view vs swipe, average view duration, average % viewed, likes, surveys. Upload time, gaps and cadence carry no ranking weight (TeamYouTube FAQ, Sep 2026). Re-uploads lose reach (1 Oct 2026). Videos can get most views a month or more after upload.
**Null within-channel (low value, keep for consistency only):** emoji, title length, hashtags, tags.
**Real levers:** frame 0 and the first line (viewed vs swiped), topic curiosity already attached to the subject (famous riddles, strange true events), retention and loops, number of independent attempts, and 12 h+ gaps (OverseerOS: <3 h gap median 14.2k vs 22.4k at 12-48 h; our slots are 6 h apart, to be reported at day 14, not changed).
**Vendor claims to ignore:** seed batch of 200-500, "swipe <30% = 4x", 48 h decay paper, 50-60 s Shorts get 22x.

**Zack teardown, verified (vidIQ 7 Dec 2026):** 30.0M subs, ~4.9 uploads/day, median length 0:35, last 48 Shorts range 0.89M-31.5M (35x spread). Top: "The Stray Bullet That Changed Direction" 31.5M (strange true event), "Why Revolving Doors Have Side Doors" 11.7M (everyday-object why), "How Microwaves Work" 3.5M. Emoji matches the emotion (curiosity, dread, sympathy). Pipeline: Blender add-on for one-click assets, shared asset library, templates for every stage, Cascadeur, After Effects, EmberGen. Hook wording, shot counts, tags and comment behaviour are NOT public. Lane implication: people/strange-true-event lane has the higher ceiling, object lane the steadier floor.

**Policy:** 16 Jul 2026 inauthentic-content split (generic/repetitive templates; unsatisfying content; AI personas on sensitive topics). Vary environment, camera grammar and script shape; keep research visibly original. Animated, non-photorealistic content: AI disclosure sits in the description and does not change reach. From 2027-02-01: 10M Shorts views per 90 days for Shorts revenue.

**Compute note:** the report suggests EEVEE at 1080x1920. EEVEE fails in this sandbox (no EGL), so we stay on Cycles CPU + OIDN at 540x960 and compensate with fewer, better-framed shots. Revisit if a GPU/EGL environment appears.

**Experiment plan (alternate A/B, judge on continuous metrics not "reached 10k"):**
1. Baseline: Studio viewed-vs-swiped, average % viewed, shown-in-feed for all Shorts (needs the user; Chrome is not connected).
2. Frame 0 motion-first vs static opening: 12-20 per arm, adopt at +5 pts viewed.
3. Topic gate (>=10/15) vs generic why: 20-30 per arm, adopt if median ratio >= 1.5x.
4. People lane vs object lane: 20 per arm (the running A/B already does this).
5. Loop ending vs comment-question ending: APV +5 pts.
6. 20-22 s vs 28-30 s cut.
7. Multi-language audio (ES/PT) later; wordless-first visuals help.
8. 1/day vs 2/day crossover is OPTIONAL and only on the user's request.
Hit-rate tests (20% to 30%) need ~290 Shorts per arm, so never judge on hit rate.

**Pre-publish checklist (all must be true)**
- [ ] topic_gate sum >= 10 (riddle_fame >= 2, visual_payoff >= 2); 2+ non-Wikipedia sources per fact
- [ ] frame 0 = hero already moving doing the surprising thing, legible muted
- [ ] line 1 is the riddle (<= 7 words); line 2 gives a partial answer that opens a second loop
- [ ] payoff by ~70% of runtime; last frame loops into frame 0; twist last; no mid-video CTA
- [ ] 26-34 s; a cut or camera move every ~2 s; captions with current word highlighted; 3D text on key words
- [ ] clear natural voice (not a real person's); no claimable music
- [ ] 9:16, public, not made for kids, containsSyntheticMedia false, Entertainment (24)
- [ ] Title Case + one emotion emoji; description = question + sources
- [ ] look differs from last two and from the other short that day; gate passes (GATE_V9=1)
- [ ] logged in published.json with frame0 and topic_gate_total; 26 h verdict scheduled

**Top siblings to produce after a hit (mechanism: everyday object whose shape/feature solves a hidden problem):** pencils hexagonal, stop signs octagons, honeycomb hexagons, coin ridges, pen-cap hole, soda can dome, egg shape, bubble roundness (full 50-idea list is in the research report; 8 pitches with available Poly Haven heroes are already in idea_bank A33-A40).


## 10. v9.3 census addendum (2026-12-08): copy the booming mechanics, not the videos

**What the census really delivered:** about 60 channels named, about 40 with dated subscriber counts, but full 48-upload data for only 2 (Zack D. Films, His Story). Upload times, tags, descriptions, pinned comments, first frames and loops are not visible from public trackers for any channel. So this section keeps only what is measured and drops the rest. The 200-channel table is not achievable without the YouTube Data API (needs an API key from the user; not assumed).

**Who is actually booming (and what transfers)**
- Zack D. Films: 30.0M subs, about 4.9 uploads a day, median 4.87M views over the last 48 Shorts, 50% reached 5M+, 10% reached 10M+, best 6.5x median. All titles end in exactly one emoji; median length 0:35.
- His Story: 8.5 uploads a day at 1:47 median; 28-day subscriber gain fell from +920K (Oct) to +180K (early Dec). Volume did not protect growth. We do not copy volume.
- Low Poly Shorts: 1.29M subs from only 99 videos (about 1 per 2-3 days). Proves that a few strong Shorts can carry a channel.
- Zack-style copycats (NYKentertain survival/game tricks, Zeck Felms parody) grew by keeping the look and changing the topic angle. Our angle: everyday-object hidden reasons plus true stories.

**What moves views inside Zack's own data (n=48, small, descriptive)**
| Family | Median views |
|---|---|
| Animal sympathy / rescue (n=3) | about 9.7M |
| Survival / hypothetical (n=2) | about 7.6M |
| Body and animal mechanism (n=5) | about 7.1M |
| Fiction / folktale tags (n=4) | about 5.9M |
| History / economic mechanism (n=5) | about 5.4M |
| Craft or trick how-to (n=4) | about 4.9M |
| Strange true people stories (n=12) | about 4.5M (one 31.5M outlier) |
| Everyday object how/why (n=7) | about 3.5M, heavy upper tail (revolving doors 11.7M, chainsaw pants 8.9M) |
| Abstract psychology / business (n=6) | about 3.4M (lowest) |
Within the object family the winners had a physical stake (safety, danger). Weak true-story subtype: "person faked X" pranks.

**Null levers (do not chase):** length between 22 and 60 s, How/Why/statement openers, posting time of day (YouTube's Shorts lead: not something they optimise for, except news), daily volume. Our slots, 2/day cap and lengths stay as they are.

**Copied structures:** one emotion emoji at the end of every title; cold open on the consequence or anomaly; shot change about every 2.5 s; fast narration; re-using a winning mechanism within days; a recognisable visual signature. We already do all of these.

**Newly adopted (rules 11-15 in RULES_v7.md amendment):** family tagging and logging; lane B filter (no prank stories, no psychology); siblings must vary object, look and scene structure (originality and monetization policy); evidence-grade discipline.

**Policy facts to respect (official):** from 1 Oct 2026 channels that re-upload or lightly edit others' clips lose Shorts reach; the July 2026 Generic or Repetitive Content rule targets interchangeable templated videos; stylised animation does not need the AI label; from 1 Feb 2027 Shorts revenue sharing needs 10M qualified Shorts views over 90 days.

**Experiments (no extra work, run inside the existing A/B lane test):** the family tag lets us compare E1 vs E2/E4 vs E7 retrospectively. Judge on log(views at 26 h and 72 h) against the channel median, never on hit rate (a 20% to 40% hit-rate difference needs about 81 shorts per arm). The census suggested 10 tests; only these are free: (1) E1 siblings vs other families, (2) animal/body vs object, (3) physical-anomaly story vs other people stories, (4) 12:30 vs 18:30 (expect null; reported anyway). Do not run emoji-less titles, a watermark or a second-language channel without the user.

**New pitches:** idea_bank A41-A46 and A48 (object, E1/E6) and B25-B27 (people, E5) were added from the census topic list with topic_gate scores; heroes are unconfirmed (the daily chain checks Poly Haven and drops any topic without a usable model).


## 11. v9.4 API census (2026-12-09): 68 channels pulled with the YouTube Data API, "booming" subset analysed

Method: yt.py (read-only API, key kept outside the repo) pulled the last 50 uploads per channel; kept Shorts <= 90 s; judged by MEDIAN views of uploads >= 14 days old (not hits). 29 channels qualified; most small "3D science" copycats (17-160 subs) sit at about 1k median views, i.e. exactly our floor, so copying Zack's look alone gives no lift.

**Booming Zack-adjacent channels (median views per Short, subs, cadence, length)**
- Low Poly Shorts: 5.9M median, 1.33M subs, about 1 Short per 6 days, 39 s, posts 23:00 UTC (6 PM ET). Top: "You've Never Touched Anything" 54.5M, "Why You Shouldn't Point Lasers At Planes" 25M. No emoji. Body/danger/"you" topics. Music credit lines in the description.
- ZawPolyShorts: 3.7M median on 175k subs, about 1 per 8 days, 18 s, cat POV ("What Your Cat Thinks When You Leave The House?" 21M).
- LowPolyPaws: 808k median, 247k subs, 1.4 per day, 20 s, fixed cat template ("What Your Cat Thinks When ...?"), floor about 215k, best 4.2M. Proof that a repeatable relatable template can hold a high floor.
- Zeck Felms: 1.8M median, 20 s, "<Place> Mistakes You Should Know" + 😨 format (20.8M best).
- Nicklies (Korean game-animation memes): 857k median, 11-26 s, 13:00 UTC.
- Mark Rober (12.7M median, 50 s) and Kurzgesagt Shorts (1.4M, 72 s) are brand-carried and not copyable.
- Zack D. Films (last 50): 5 fixed UTC posting hours (13, 15, 18, 20, 22), no tags, empty descriptions, median 35 s.

**Patterns shared by the high-median channels (descriptive, n = 5 channels, not causal)**
1. Low volume does not hurt: the top three post 1 every 6-8 days or less. High median came from concept quality, not frequency.
2. Second-person, viewer-centred titles ("You", "Your") appear more among each channel's top quartile than its bottom quartile for 4 of 5 hit-type channels (Low Poly Shorts 50% vs 25%, NicklIes 33% vs 0%). Question titles likewise (Low Poly Shorts 58% vs 8%).
3. Topics are universal and personal: the viewer's own body, their pet, a risk they take (lasers at planes, sleep paralysis, "You've never touched anything").
4. Shorter than ours: four of five hit-type channels run 18-24 s (Low Poly Shorts 39 s). Within each channel top and bottom quartiles had about equal length, so length alone is not the lever, but our 26-48 s may be longer than needed for single-idea Shorts.
5. Titles carry the packaging: tags empty on nearly all, descriptions empty or credits only. Do not spend effort on tags.
6. Emoji is not universal: Low Poly Shorts uses none and has the highest median; Zack and Zeck Felms use exactly one. Keep one emoji (no evidence either way within channel).

**Adopted (rules 16-18 in RULES_v7.md amendment)**
- 16: at least half of pitches use the viewer in the title ("you/your") or a direct question.
- 17: one test short per 7 days at 20-24 s with ONE idea and no recap, tagged "test_len20" in published.json (the length gate for that short is 18-34 s; GATE_V9 cadence still applies). Judge by 26 h views vs our median, n too small to conclude before about 8 tests.
- 18: do not increase volume and do not copy posting times (Zack's 5 slots and Low Poly Shorts's one slot differ).


## 12. v9.5 deeper-research addendum (2026-12-09) and EXTREME-RISK TEST MODE

**User order (2026-12-09):** the @shoebilly_67 channel is an extreme risk test; every short is an experiment. Implemented as RULES amendment items 19-22.

**Main finding of the deep dive:** the booming niche channels do not win on the 3D look. The viewer is in the first frame and the first line; each Short is one claim that contradicts what you expect about you, your body, your pet or an object you touch daily, paid off with one visual surprise. Copies of one hit had a median of about 1.5k views (26 copies, observed 24 Oct 2026), so the idea alone does not transfer: execution of the first second and the title decide. Our 1.1-1.4k floor is the test batch, not a penalty.

**What is official (YouTube):** feed tests small audiences first and widens only when viewers choose to watch (Sherman, Creator Insider, Aug 2023); Studio shows "viewed vs swiped away" / "stayed to watch"; since 31 Mar 2025 public Shorts views count every start and replay while engaged views (past the first seconds, no loops) drive YPP; 1 Oct 2026 originality update cuts reach for re-uploads; Shorts series exists since 23 Sep 2026 but only for YPP members; no magic length; time of day only matters for news. Monetization: Shorts revenue sharing needs 10M qualified Shorts views per 90 days from 1 Feb 2027, and new YPP applicants need 8,000 watch hours or 20M qualified Shorts views per 90 days (YouTube blog, 10 Aug 2026), about 222k a day; plan for 20M.

**What is only third-party or anecdote (do not treat as law):** Galloway 2023 (33 channels, 5,400 Shorts): under 60% viewed-vs-swiped rarely did well, best 70-90%; all "X% retention at 3 s" blog numbers have no dataset; the Shorts bonus pilot and the July 2026 policy rename were not confirmed at primary sources; one pair (14M vs 37k on the same template) suggests an insulting ending hurts, a single case.

**Length:** aggregate data favours longer, newest booming niche channels run 18-24 s; both fit "share of video held x length". For us: object riddles 20-28 s, true stories 30-40 s with a midpoint reversal.

**40 title shapes (fill with our own topics):** Why Your [object] Has a Tiny [feature] / The [feature] on Your [object] Is There to Save Your Life / Never Do This With Your [object] / What Happens If You [action]? / You've Been Using Your [object] Wrong / Your [object] Is Secretly [role] / Why You Should Never [habit] / This Is Why [object] Is Always [colour] / What Your [body part] Does When You [action] / [Place] Mistakes You Should Know / Can You Survive [scenario]? / The [object] That [saved/harmed] [N] People / How One [mistake] Destroyed a [structure] / What If [object] Didn't Have [feature]? / The Real Reason [object] [behaves so] / Your [pet] Thinks You're [adjective] When You [action] / Why [animal] Never [behaviour] / The Hidden [part] Inside Your [object] / Trick to [win/avoid] [situation] Every Time / Why You Can't [action] / You Are [counterintuitive fact] / Don't [ordinary action] / Why [thing] Is Unexpectedly [size] / The Day a [object] Almost [disaster] / This [object] Was Built Wrong on Purpose / Nobody Noticed This [structure] Was Wrong for [N] Years / Why Your [object] Has [N] [parts] / What Happens Inside You When You [action] / The [unlikely person] Who [saved/broke] [huge thing] / The [unit] Mistake That [crashed/sank] a [vehicle] / Why You Should Let [counterintuitive permission] / How You're Accidentally [damaging] Your [thing] / If You See This on Your [object], [action] / Why [job] Always [odd behaviour] / The Only [object] That [unique property] / Why [object] Can't Be [opposite] / What [animal] Sees When You [action] / Why Doctors Say Never [action] / Why [object] Is Never [expected property] / Never [action] Near [object].

**Experiments (3 weeks, about 42 shorts, 2/day):** one variable per short (rule 19). Only large effects are detectable (about 10 points of stayed-to-watch or APV with about 17 shorts per arm); views and hit rate are not. The 8 planned: you-title vs object title; frame 1 in motion vs static reveal; 20-24 s vs 32-38 s; warm vs neutral ending (log only); loop-back vs hard end; body/danger vs everyday object topics; pinned question vs none; sibling within 48 h of a 5x hit (descriptive). Pre-register: read at 24 h, 72 h, 7 d; never move the goalposts.

**Gaps:** top-15 lists were complete only for ZawPolyShorts; first-frame, retention and comment data of other channels is not observable from outside.


## 13. Transferable learnings for the main channel (test-bed log)

Purpose (user, 2026-12-09): @shoebilly_67 is the test bed for a much bigger channel. Add a dated line here after every clear result (variable, n, effect, confidence). Empty until the first tests finish (earliest verdicts: tire short 2026-12-11).

- 2026-12-09 (first Studio viewed-vs-swiped readings, user screenshots, n=2): manhole (31.9k views, loops) stayed-to-watch 74.9% / swiped 25.1%, avg view 100.1%, 15.3k unique viewers for 31.9k views (2.1 views each), engaged views 15.5k (49% of views), +11 subs; jerrycan at 7h45m: stayed 40.8% / swiped 59.2%, avg view 52.1%, engaged views 223 of 536 (42%), 0 subs. Gap = 34 pts of stayed-to-watch. Reading: the floor shorts lose the viewer in the first seconds (hook or packaging), the hit holds three quarters and loops. Benchmark for every readout: target stayed >= 65% and engaged/views ratio >= 45%; below 50% stayed is a hook failure regardless of topic. Confidence: n=2, jerrycan is 7.75 h old, retention curve not processed yet. Portable: yes (viewed-vs-swiped is the Shorts metric YouTube surfaces).

- 2026-12-09 (second Studio batch: Pringles Engagement/Reach, manhole Audience; n=3 shorts with viewed-vs-swiped). Pringles (13 h 44 m, 1.1k views, plateau by ~5 h): stayed 37.5% / swiped 62.4%, engaged views 427 (39% of views), traffic 96.9% Shorts feed / 2.4% search. Manhole: 99.8% new viewers, 0.2% casual, <0.1% regular. Findings, in order of confidence:
  1. The pass/fail gate is the swipe rate in the seed batch, not average view %. Stayed-to-watch: manhole 74.9 / jerrycan 40.8 / Pringles 37.5 (two floor shorts within 3 pts of each other, 35 pts below the hit). Average view % misled us: ducks 90.7% and airplane 82.5% sat at the floor. Confidence: medium (n=3, but both floor shorts agree and the gap is large).
  2. Seed batch is about 1.2k views regardless of content (six mature floor shorts 1,193-1,398, spread 5%). Pringles used its batch up in about 5 h; the 24 h verdict for it will read floor. Predicted, to be checked at 26 h.
  3. The channel has no returning audience: 99.8% of the hit's viewers were new, so there is no halo into the next short. Each short is an independent draw. Subscribers: manhole 11 subs from 15.3k unique viewers (0.07%); 11 of the channel's 15 subs came from it. Series, "part 2" and follow-for-more mechanics have nothing to work on until the audience exists; do not spend script words on them.
  4. The hit was a 2-day burst: unique viewers peaked about 9.6k/day on Nov 29 and were ~0 from Nov 30. Consistent with the 24 h rule: read at 26 h, not later.
  5. Manhole looped: 2.1 views per unique viewer and 100.1% average view. Likes per view 1.2%; Pringles 2.3% (likes are not the gate).
  6. Pringles had a concrete, shocking hook ("buried in the can", 7 words) and still lost 62% in the first seconds, so a strong fact line is not enough. Candidate causes (untested, not facts): frame 1 shows a low-poly human, not the payoff object; no riddle the viewer already knows; people lane. Next 4 days of queue_plan already vary these one at a time; use stayed-to-watch, not views, to read them.
  Measurement rule from now on: primary readout per short = stayed-to-watch at +26 h (user supplies one Engagement-tab screenshot per short); target >= 65%, below 50% = hook failure. Portable: yes.

- 2026-12-09 Zack D. Films all-time top 5 + last 600 shorts (YouTube Data API, public numbers; channel 30.0M subs, 4,340 videos). Top 5: "How Long Are Your Blood Vessels? 🤔" 158.2M (40 s, like 3.9%, 70.9k comments); "Could Ancient Armor Stop Bullets? 🤔" 157.3M (30 s); "Blown Veins 😟 (explained)" 139.0M (30 s); "Bone Grafting Explained 🤔" 124.0M (32 s); "Saws That Stop For Fingers 😱 (How?)" 120.8M (30 s). Top 100: 29 body/medical titles, 10 danger/safety, 61 other. Last 600 shorts (Aug 7 - Dec 8 2026): median 9.7M views, mean 12.3M, 5.8% reach 30M+, worst 1.15M; 4.8 posts/day, five UTC slots (12, 14, 17, 19, 21 h); median title 6 words; 99.7% end with ONE emoji (🤔 152, 😮 124, 😨 55, 🤨 43, 😱 30); 51% start with a question word (How/What/Why/Could/Can/Who/Does); only 4.5% use a parenthesis tag; median like rate 3.3%, median 0.3 comments per 1k views. Length bands (median views): <25 s 7.2M, 25-35 s 9.5M, 35-45 s 9.4M, 45-60 s 12.2M, 60 s+ 12.9M (small n for the long bands). Recent top 8: outlets 79M, toucan beak 77M, cookiecutter shark 63M, Doberman ears 55M, eagle 3D-printed beak 55M, ear water 52M, hide and seek 50M, patent-pending invention 48M: animals, mechanisms, inventions. Thumbnails (frames of the top 5, viewed): one huge subject fills the frame (full-body vein model on flat cyan, armoured man, macro vessel, macro tooth graft, saw blade at a thumb), saturated flat or macro background, one bold white caption of 2-3 words low in frame, a realistic 3D human face on two of five, 1080x1920 masters. Caveat: his floor (1.15M) comes from 30M subscribers; ours is 15 subs with 99.8% new viewers, so his numbers are a style reference, not a forecast. Portable: titles (6 words, one emoji, question opener), 25-45 s, one dominant subject per frame, macro close-ups, body and animal mechanisms. Not portable: medical how-to advice (hard limit), real faces.
- 2026-12-09 Resolution lever (hypothesis, untested): our masters are 540x960; his are 1080x1920. assemble60b.py now upscales the finished composite to 1080x1920 (FINAL_1080=1 default; gate accepts both sizes; a 27 s test encode is 13.6 MB). From the Dec 11 shorts every short ships at 1080x1920, a constant across all experiment arms; shorts before Dec 11 are 540x960, so compare across that date with care.

- 2026-12-09 CORRECTION to the Zack top-5 line above: the YouTube search endpoint (order=viewCount) returned a wrong top list. From the full crawl of 4,310 uploads (4,298 shorts) the true all-time top 5 are: "How Stitches Work 😯" 256.0M (2024-02-24, 32 s, like 3.0%); "How Splinters Get Unstuck 😲" 217.1M (2024-03-05, 31 s); "The Reason The McFlurry Spoon Looks Weird 😮" 167.4M (2022-12-19, 24 s, live-action host plus 3D product, an everyday-object mystery); "How Long Are Your Blood Vessels? 🤔" 158.2M; "Could Ancient Armor Stop Bullets? 🤔" 157.3M. Never rank by the search endpoint again; crawl the uploads playlist. His history: first upload Jun 2021 (long form), first Short 2022-02-10 ("Jeff Bezos' Net Worth VS. Yours" 22.1M), 2022 was live-action explainers (magic tricks explained 129.6M, Titanic 51.8M), 3D anatomy and mechanism explainers took over from late 2023.
  Frames viewed (3 per video, YouTube thumbnail frames; the video stream itself is not reachable from here): Stitches and Splinters open on the payoff close-up (a stitched wound; skin cross-section with a swelling bump), no person in frame, one bright blue gradient backdrop, glowing particles for the mechanism, caption 1-3 words low-centre. McFlurry opens on a person with a mic. Reading (hypothesis): the biggest hits show cause and effect in frame 1 as a macro of the object. Ours: Pringles opened on a person; manhole on the object. Test via the queue (payoff object in frame 1 is already rule 33).

- 2026-12-09 SCREEN-RECORDING ANALYSIS (user's phone recording, 390 s, 6 Zack shorts each looping 2-4x; Whisper words + ffmpeg cuts/loudness + hook frames; n=6, his channel, so style evidence only):
  Shorts: Stitches 32 s/77 words, Splinters 30 s/78, McFlurry 24 s/72, Blood vessels 40 s/119, Armor 30 s/75, Toenails 29 s/81. Speech 2.4-3.05 words/s; voice covers 85-92% of the runtime (almost no silence); playback loudness -14.2 LUFS on all (platform-normalised, so his master level is unknown).
  1. Voice starts at t=0.0-0.2 s in all six. Ours has 0.44 s of silence before the first word in every short (manhole, Pringles, jerrycan all measured), a constant, not the cause of the manhole/Pringles gap, but dead air in the swipe window.
  2. Frame 0 is already the subject in close-up or POV: stitched leg, finger with splinter, blurred McFlurry cup racking to the spoon, a first-person hand holding a gun, macro toes with a nail clipper, full-body figure with vessels overlay. No title card, no intro.
  3. Script template in 4 of 6: "If [X happens] / Have you ever noticed [Y]?" then "you might think / some people think [common belief]" then "but [true twist]", then escalating consequence, ending on a concrete size comparison (distance to the Grand Canyon, "ten times bigger than Central Park", 82 billion clippings). The question or misconception sits in the first 7-9 s.
  4. The last line is written to flow into the first (seamless loop); every video visibly restarts at the first line.
  5. Hard cuts are rare: 1-3 per loop in the 3D ones (avg shot 10-16 s), 6 in the live-action McFlurry (3.4 s). Motion is continuous inside the shot (camera push, subject morph). Detector caveat: dissolves and morphs are not counted as cuts.
  6. Captions: 1-3 words at a time, white bold with shadow, low-centre, change about every 0.5 s; no colour-word highlight in these six. Armor shows a licensed music credit ("Original Sound, contains music from..."), so he uses catalogue music; we stay with our own bed.
  7. Engagement counters seen on screen: Stitches 7.6M likes/25K comments, Vessels 70K comments, Armor 11K, Toenails 17K, McFlurry 20K comments.
  Adopted from the Dec 11 shorts as constants across all arms (rule 35): trim the voice lead silence to <= 0.1 s so the first word lands by 0.1 s; frame 0 = tight close-up of the payoff object (already rule 33); keep seamless loop line. Not adopted: his long shots (our gate keeps avg shot <= 6 s on builds until our own data says otherwise), catalogue music.

- 2026-12-09 "Copy strat" implemented as rule 36 (see RULES_v7). New checks: check_script (title <= 8 words + one trailing emoji, flip_open, loop_flow, premise guard vs 1,500 Zack titles; a near-copy such as "How Do Stitches Work" fails, "Why Are Manhole Covers Round" passes) and gate60 voice_at_frame0. Old shorts fail voice_at_frame0 by design (manhole starts at -91 dB for the first 0.15 s). To read in 7 days: flip_open true vs false stayed-to-watch, n small. Open check: record one of OUR shorts on the phone the same way to compare playback loudness (his six all played at -14.2 LUFS; ours target -16).


## 14. v9.6 Gen Z mode and own-audience numbers (2026-12-09)

**Own audience (Windsor, 30 days):** age 13-17 18.8% (male 14.6), 18-24 14.8 (male 11.3), 25-34 26.6 (male 19.3), 35-44 24.6, 45+ 15.2; male 67.9%, female 31.8%. One third of viewers are already Gen Z, mostly male teens. Source file: state/analytics_2026-12-09.json.

**Own retention (avg view %, views):** manhole 100.1% (31,876), ducks 90.7% (1,234), hydrant 86.0% (2,495), airplane window 82.5% (1,237), candy bar 79.2% (1,123), lightbulb 59.7% (1,194), oil barrel 55.8% (1,398). Interpretation: below about 60% never leaves the floor; 80-90% alone does not break out; the hit looped (100%+) and also got 389 likes. Shares 0-3 and comments 0-4 on every short, so engagement triggers are the gap. Unique viewers, new vs returning viewers and Shorts stayed-to-watch are NOT available through Windsor; the user can read them in Studio.

**Gen Z evidence (third-party 2026 surveys):** comedy and memes 67% and educational how-to 44% of 18-27 US Gen Z short-form viewers (Attest); 72% negative or cautious about AI-generated content (Attest); 65% say personally relevant content matters more than what everyone talks about (YouTube Culture and Trends); 62% of Gen Z viewers watch 6-10 pm (Google intent report); 63% use YouTube daily (Attest). These are survey claims, not causal.

**Plan:** (1) tag every short with family and test variable (rules 19-25); (2) Gen Z register in scripts; (3) comedy reversal or object POV in the last 2 s; (4) gamer/tech/body topics (E11, E2) plus object POV humour (E10); (5) share and comment triggers; (6) cross-post to TikTok and Instagram as soon as the user connects them in Zernio (only YouTube is connected now); (7) log retention, shares and subs per short; (8) read verdicts against own median, never hit rate.

**Risk to watch:** AI backlash. Our voice is synthetic; animation needs no AI label, but avoid anything that feels templated; vary structure per rules 13-14.


## 15. v9.7 outlier scan (2026-12-09): what small channels with giant Shorts actually do

**Method:** YouTube Data API search (12 queries, videos under 75 s, published within 45 days, ordered by views), 414 Shorts from 386 under-300k-subscriber channels. 112 Shorts had 500k+ views. IMPORTANT BIAS: the sample is chosen by view count and search relevance, so counts show which formats exist among hits, NOT true hit rates.

**Biggest small-channel hits in the sample:** "When does a star become a saw?" 59.1M views, 36.9k subs, 20 s; "Why most baby kangaroos never leave the pouch" 40.8M, 46k subs, 49 s; ZawPolyShorts cat POV 7-20M, 18 s; "How a tree becomes a zombie-proof treehouse" 16.5M, 22.9k subs, 67 s; "How a hole on a beach becomes a tsunami tower" 16.5M, 15.2k subs, 64 s; "Your fingers never actually touch (3D zoom to atoms)" 14.9M, 17.4k subs, 63 s; "How a hole in a hill becomes a house" 11.7M, 124k subs, 70 s; "How bulletproof vests actually work" 5.0M, 11.5k subs, 58 s; "Why is there a dark crack on your wooden spoon" 5.9M, 8.1k subs, 62 s (everyday object); "So you built a mechanical watch" 4.6M, 6.7k subs, 65 s. Like rates 0.4-3.4%; comments under 0.1% of views almost everywhere (so low comment counts are normal, not our failure).

**Formats that carry the hits:** (1) "How a [X] becomes [Y]" build/transform, 60-70 s; (2) escalation/comparison "When does X become Y" 20 s; (3) pet/object POV (38 sampled); (4) "How X works" (26 sampled, 17 of 26 over 500k); (5) scale zoom; (6) animal fact. In the sample "Why ...?" titles (46) and "What if" titles (36) were mostly in the low-view tail (median about 1.4k-2k views), which is exactly our current title style.

**Packaging checks (hits vs non-hits among small channels):** you/your 29% vs 39%; question marks 56% vs 54%; emoji 33% vs 44%; tags present 38% vs 54%; median length 38 s vs 42 s. None separates hits, so the visual format and concept matter more than title tricks. Length bands: hit share was 36-39% under 25 s, 17% at 35-50 s, and 30% at 50-75 s (the build/zoom formats), i.e. 35-50 s was the weakest band.

**What changes for us (rule 29):** test build_format, scale_zoom and escalation_format as bold test variables; stop defaulting to "Why ...?" titles; treat you/your titles as a test, not a rule; keep object-explainer shorts but pick "how it works" mechanisms with a process we can animate; aim object riddles at 18-28 s or build formats at 45-65 s, avoid 35-50 s.

**Limits:** search-based, English-weighted sample, selection by views, one 45-day window; per-format counts are small (n=3-46). Not causal.


## 16. v9.8 breakout plan from the deep research report (2026-12-09, wf-911925e4)

**Verdict of the report:** stop spreading single topics across the weak 35-50 s band; run the two formats with the strongest small-channel proof (60-65 s "How a [raw thing] becomes a [structure]" builds, about 20 s escalation ladders) plus the object mystery that already worked (manhole 31.9k, 100.1% average view = loops). Each with the payoff object in frame 1, a seamless loop and a built-in comment trigger. Judge on Studio viewed-vs-swiped and engaged views.

**Calibration:** vidIQ (July 2026, 448,413 new channels): the typical first Short gets about 1.4k views in 30 days, the best of a new channel's first ten about 8.8k, 48% of channels have one reach 10k. Our 1.2k floor is normal, a "hit" for us = about 10x median. Our connector shows 0 shares and 32 comments across 12 Shorts (21 on manhole): the missing piece is a share and comment trigger (rule 26).

**Facts and conflicts (3P unless noted):** (a) Views count every start and replay since 2025-03-31; "engaged views" (no loops) is what YPP uses [OFFICIAL via 3P]. (b) Loops: blogs claim a boost, a summary of YouTube staff says they do not optimise for two loops; treat a loop as rewatch satisfaction, not a hack. (c) The "70% viewed = viral" thresholds are not YouTube's; compare our own shorts to each other. (d) Length: Virlo (10,827 Shorts, Oct 2026) under-15 s 1.08x, 60-90 s 0.95x; OverseerOS (16,537) 16-30 s beat 31-60 s in 57%; our scan: 35-50 s weakest, builds at 50-75 s do well. Rule: short formats <= 25 s, builds 60-65 s, avoid 35-50 s. (e) Policy: "Generic or Repetitive Content" names template-like and repetitive scenarios incl. animals in exaggerated peril; the 1 Oct 2026 Shorts change cuts reach for re-uploaded clips and "template-based bulk changes". Each short must change >= 3 of setting, palette, camera, structure, character, sound. (f) AI label not required for clearly unrealistic animation. (g) Gen Z (Attest Feb 2026, n=1,000 US 18-27): 41% dislike AI content, 31% wary, 28% positive; 67% enjoy comedy/memes vs 44% educational. Statista Apr 2026 (n=500, US 13-17): comedy is the #1 YouTube genre, gaming #2; male teens prefer Shorts. UCLA 2026: relatable stories, live action above animation. Do not confuse with Rival Technologies' 72% (took action against a brand over AI ads).

**What the best small channels do (copy sheet, 25 mechanics):** 1 payoff object at 0.0 s, no logo or intro. 2 seamless loop (last frame = first). 3 raw-to-structure build arc 60-65 s. 4 numbered escalation ladder <= 25 s. 5 skip 35-50 s. 6 second-person POV titles ("Your cat..."). 7 warm last line, never insult the viewer (same template: 14M warm vs 37K insulting). 8 bigger-number contrast beats smaller (100 cans 15.9M vs 20 beers 181K, near-identical script). 9 mid-video reversal at 55-60% of runtime. 10 end on the reveal, no CTA. 11 siblings after a hit. 12 few uploads, high polish can win (ZawPolyShorts 23 videos 175k subs; Low Poly Shorts 99 videos 1.29M). 13 original music identity (we use own SFX and a synthesized bed). 14 an honest hand-made line only if true (we say "3D animated in Blender", never "no AI"). 15 disclaimer on danger content. 16 comedy derail ending (Zeck Felms). 17 recurring character as signature (vary scenarios). 18 modular asset kit and physics helpers. 19 burned-in captions (muted plays become engaged views). 20 myth-bust statement that invites correction. 21 guessable number in the first 3 s. 22 judge at 7 days (3,000 views day 1 became 15.9M in one case). 23 cross-post to TikTok and IG. 24 merch only after scale. 25 high cadence is not copyable solo.

**Channel table (stats are 3P, Nov-Dec 2026):** Zack D. Films 30M subs, median 4.87M over the last 48 uploads, emoji titles, recurring characters, modular prefab assets; Low Poly Shorts 1.29M subs in about 17 months, 99 videos, original credited music, 1.2M TikTok; ZawPolyShorts 23 videos, median 9.7M, cat POV 15-20 s, warm last line; DiloPolyShorts median 968k, same template ranged 37k-14M (tone decides); NYKentertain life hacks and survival scenarios with an "entertainment purposes" disclaimer; Zeck Felms parody comedy, top short 94M; His Story animated stories (low reliability). Not observable from outside: retention curves, viewed-vs-swiped, traffic sources, how many shorts preceded the first hit.

**Beat sheets.** BUILD 65 s: 0-1 raw material hit with sound; 1-3 hook line on screen; 3-15 step 1; 15-35 steps 2-3 with a hard cut every 2-4 s; 35-40 reversal ("but water floods in"); 40-58 completion; 58-63 wide reveal plus one stat; 63-65 camera pushes back to the frame-1 composition. ESCALATION 20 s: 0-1 s rung 1 with counter and unit; a rung about every 2 s (8-9 rungs); rung 6-7 is the danger line; last rung absurd; hard cut back to rung 1. ESCALATION 65 s: 12 rungs, one micro-fact each, fake ending at rung 10 then two more. ZOOM 20 s: 5 levels x 3 s + 5 s payoff, scale bar always visible; 65 s: 10 levels, snap out to frame 1. POV 15-22 s: behaviour, "you think X", "actually Y", warm last line. Captions 2-4 words, centred lower-middle, highlight the number or noun. Sound: own SFX per visual event, optional original bed at -18 dB under voice, one signature sting at the reveal.
First builds, shot by shot: SODA CAN (A91, Dec 11): S1 macro aluminium disc on die, punch slams; S2 cup springs up, text "1 second"; S3 side cutaway redraw and ironing rings thin the wall, gauge on screen; S4 dome, trim, neck (fast cuts); S5 reversal: empty can crushes under a finger; S6 filled and sealed, pressure arrows push out, finger fails; S7 camera pulls into the base dome that matches the frame-1 disc. SKYSCRAPER HOLE (Dec 16): S1 drill bites asphalt; S2 x-ray cutaway to bedrock; S3 casing, drill, slurry; S4 rebar cage; S5 tremie concrete rising (reversal "they pour concrete into water"); S6 pile caps, columns, tower time-lapse; S7 top-down dive back to the drill bit.

**Experiments (state/queue_plan.json has the day-by-day assignment and arm definitions):** E1 build vs object mystery, E2 20 s vs 62 s escalation, E3 silent visual first 1.5 s vs voice question, E4 loop vs hard end, E5 warm vs flat last line, E6 statement title vs "Why...?", E7 guessable number vs none, E8 big word-cards vs standard captions, E9 SFX only vs synthesized bed, E10 human vs synthetic voice (BLOCKED: needs the user's voice), E11 time of day (covered by slot comparison), E12 sibling of a winner (conditional). Decision rules in RULES item 32. Realism: n is 2-4 per arm.

**Top 25 first (hook, answer, proof, twist, loop-back):** 1 soda can build; 2 skyscraper hole; 3 breeze to hurricane (Beaufort 0-12, hurricane force from 64 kt, back to the leaf); 4 phone screen zoom (no white, RGB subpixels); 5 coin ridges (anti-shaving, now a touch cue); 6 pen cap hole (ISO 11540 airflow); 7 space rock ladder (Chelyabinsk about 19 m, about 500 kt; DART); 8 woodpecker (2022: skull as stiff hammer); 9 wombat cubes (2021 Soft Matter); 10 sand to glass bottle (about 1540 C; cullet lowers it); 11 stick drift (Hall-effect fix); 12 can't tickle yourself (1998 robot study); 13 finger wrinkles (nerves, grip debated); 14 mosquito six tools; 15 tunnel machine; 16 seatbelt lock; 17 cartridge blowing myth; 18 train ballast; 19 hail ladder (record 8.0 in, Vivian SD 2010); 20 vinyl groove; 21 bulletproof glass; 22 knuckle crack (MRI 2015; Unger Ig Nobel 2009); 23 cat's eyes (1934); 24 Citicorp tower (1978, no fatalities); 25 cat slow blink (2020 study). Every number is UNVERIFIED until the chain checks two non-Wikipedia sources.

**Caveats:** channel-level view counts for the small channels come from our own API scan; fan wikis and cached snippets are low reliability; experiment arms are tiny; the report did not verify the 150 facts.

**Key sources (full list in the report):** YouTube Help "Monetization policies" (Generic or Repetitive Content) https://support.google.com/youtube/answer/1311392 ; Virlo length study https://virlo.ai/data/how-long-should-a-youtube-short-be ; OverseerOS https://www.overseeros.com/blog/best-youtube-shorts-length ; Attest Gen Z https://www.askattest.com/blog/research/gen-z-media-consumption ; Rob Fore viral model teardown https://robfore.com/blog/viral-video-model-experiment/ ; Statista teens genre https://www.statista.com/statistics/1662649/us-youtube-content-genre-viewed-by-gen-z-teens/ .
