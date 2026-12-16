> NOTE (v2): this procedure was written for a Claude sandbox. Where it names connectors (Zapier, Zernio, Windsor), SendUserMessage, scheduled tasks or `venv/bin/python`, use instead: upload routes in 03_TOOLS_AND_SETUP.md, a normal chat reply, the schedule in 02_SCHEDULE.md, and `python tools/cycle.py <slug> <stage>` (Windows venv python = venv\\Scripts\\python.exe). The content rules still apply.

# VOICE OVERRIDE (user order 2026-12-13, supersedes the VOICE step of the daily task prompt)
Use the ShoeBilly default narrator for EVERY Ashen short: NO CB_REF (no cloned voice), NO pitch shift. Command: `CB_WPS=3.6 CB_MAXSTRETCH=1.4 CB_TRIES=3 CB_WORDS=0 venv_tts/bin/python scripts/cb_vo.py <dir> 0.35 0.5 0.7 7`, then align_words, build_words, `mc/voice_clarity_v2.sh v48.wav clear_voice.wav`, mix with SFX/music as before. Gate: whisper worst-10% >= 0.65 on the voice-only file.

# TREND ROUTINE (permanent engine, created 2026-12-13)
Goal: every week and month the channel rides the right trend for ages 16-25 with ORIGINAL true-fact Minecraft Shorts. Works unattended from the daily task. Files: state/ashen/trend_queue.json (live queue), state/ashen/trend_calendar.json (known recurring events), state/ashen/trend_ledger.json (what was tried and how it did), PLAYBOOK_V2.md O+++ (rules), this file (procedure).
Host checkout /home/claude/host, branch channel-videos ONLY, public repo: push aggregates only. Copy the three state files from /home/claude/work/mc/state_ashen/ to host state/ashen/ after every change (or edit the host copy and mirror back).

## MODE (decide at the start of each daily run, America/New_York date)
- Every run = DAILY MINI-SCAN (5 min).
- Sunday = WEEKLY DEEP SCAN first (about 15 min), then the daily short.
- 1st of the month = MONTHLY REVIEW first, in addition to the weekly scan if it is also Sunday.
- If a scan tool fails, write the failure to the ledger and fall back: queue -> calendar -> idea bank. Never skip the short because the scan failed.

## DAILY MINI-SCAN
1. Read trend_queue.json. Drop items whose window_end has passed. Take the first item with status ready (fact verified by 2 sources, checklist >= 6/8).
2. Quick breaking check (3-4 searches): "trending Shorts this week", Know Your Meme weekly roundup, Minecraft news, biggest new game/Roblox spike. If a NEW trend scores 7+/8, has a verifiable fact, and its window is under 72 h, it jumps the queue (log why). Otherwise use the queue item.
3. If the queue is empty or nothing passes, use an idea-bank evergreen and log "queue empty".
4. After making the short, mark the item used (status used, video_id, date), and append a row to trend_ledger.json (trend, type, length, hook style, title, publish date).

## WEEKLY DEEP SCAN (Sundays), 12-20 searches, produce next 7 days of queue
A. Feedback first (data beats opinion): pull the last 7-14 days for AshenTheFox with Zapier youtube_get_report (video_top; load the schema with ToolSearch; call get_dynamic_properties_schema/list_dynamic_enum_values first; channel UCOHZFVF2mzJrue9RUa42kqg; metrics ["views","averageViewPercentage","likes","shares","subscribersGained"]; analytics lag 24-48 h, so ignore videos under 48 h old). Note: the API does NOT give Shown in feed / Stayed to watch; those come only from Studio (the user relays them). Record per video: trend type, length, hook style, views, avg view %, subs. Write 3 bullets of "what worked / what did not" to the ledger and to PLAYBOOK_V2.md under "## WINNERS (auto)".
B. Scan sources (search each separately, short queries): 1) Know Your Meme weekly meme roundup and trending; Daily Dot memes; 2) gaming: Roblox fastest-growing/top charts (ggrecon, RoMonitor/RoWatcher), Minecraft news/updates (Mojang drop cadence), big game launches and viral indie games, Fortnite/GTA/Poppy Playtime-type events; 3) YouTube: official "Trending Now" blog posts, Studio Trends tab if reachable, vidIQ/ChannelCrawler fastest-growing gaming/Minecraft channels, the newest hits of Zack D. Films, Block Facts, MineGioco and other Minecraft-animation channels (titles and formats only, never copy); 4) culture 16-25: TikTok Creative Center trends, slang of the week, music/film/anime/sports events in the next 7 days; 5) the calendar file: holidays and recurring events in the next 14 days.
C. Shortlist 8-10 trends. Score each with the 8-point checklist (O+++): rising not peaked; 16-25 fit; supply gap; fact hook exists; fits Minecraft-3D format; copyright-clean; understandable cold; loopable. Need 6/8.
D. For every trend that passes, find the TRUE story: 2 credible sources for each number/claim, a second fact-check pass, drop anything unconfirmed. Write the pitch: working title (Title Case, curiosity statement + one emoji), hook line, 5-7 beats, structure type (myth-bust / countdown / timeline / cutaway / before-after; never the same twice in a row), length target, source URLs, window_end (the last day it is still worth shipping), trend_type (see ledger categories below).
E. Build the queue: 7 items for the next 7 days: at least 4 trend-linked, 2 evergreen, 1 flex slot for a breaking trend. Order by window_end (soonest expiring first), spread trend types, no repeat premise. Put every 4th item on a different length (13-20 s or 50-60 s). Keep at most 14 items total.
F. Save trend_queue.json, update ledger, push to the host repo (aggregates only, no secrets), and send the user ONE SendUserMessage: this week's 7 titles with trend and score, the 3 learnings from step A, and one line asking them to relay Studio numbers (Shown in feed, Stayed to watch, Swiped away, traffic split) for the last 3 shorts.

## MONTHLY REVIEW (1st of month)
1. Pull 28-day video_top and video_traffic_source_type (Shorts feed vs other). Compute per trend_type, per length bucket (13-20 / 25-40 / 45-60 s), per structure: median views, median avg view %, subs per 1k views. Keep the 2 winning types, cut the worst.
2. Channel health vs the 14-day pilot rules in PLAYBOOK O+++ (day 7 = 2026-12-21, day 14 = 2026-12-28 for the pilot that starts with the moth short on 2026-12-14): use the user's relayed Studio numbers when present; otherwise use views and Shorts-feed share as a proxy and say so. Recovering / content problem / still dead / move-the-format decisions as written. Never delete or re-upload videos.
3. Build next month's calendar from trend_calendar.json plus fresh lookups (Minecraft drop dates, big releases, holidays, school breaks, sports finals). Add new recurring events found.
4. Prune the idea bank, refresh the evergreen reserve to 10 verified facts, and revise PLAYBOOK_V2.md WINNERS. Send the user a monthly report: best 3 and worst 3 shorts, what changed in the rules, health status, next month's top-5 plan.

## RULES THAT NEVER CHANGE
- ORIGINAL only: no other creator's footage, voice, likeness, @handle, or remix. The trend is fuel; the verified fact is the product; it must make sense cold.
- Plain titles: Title Case + one emoji, no ALL CAPS, no "!!!", no @handles, no stacked meme words.
- Speed: meme/slang trends ship within 24-72 h of detection; game/event trends within 1-2 weeks of the spike; do not chase a trend past its window_end or one already mocked by adults.
- Trend types for the ledger: real_story_behind_trend, trend_but_real_history, relatable_minecraft_scenario, nostalgia_fact, seasonal_fact, evergreen_fact.
- Mix: >= 4 of 7 trend-linked, never 2 identical structures in a row, never repeat a premise.
- Evidence honesty: log what the data showed, never invent numbers. API cannot see impressions.

## PIPELINE V4 OVERRIDE (Zach-derived, user order 2026-12-14; binding, supersedes older voice/music/caption/camera lines)
Read PLAYBOOK_V2.md sections Q, R, S, T, U, V first. Template short = KFC Japan Christmas (state/ashen/lib/: kfc_script.py, kfc_world.txt, kfc_shots.py, kfc_labels.py, mkkfc.py, kfc_sfx.py, kfc_assemble.py, ann_lib.py). Copy them to work/mc/ under new names, edit, run `python3 mkNEW.py`.
1. SCRIPT: write the sentence table (sentence -> hero state change -> camera -> highlight colour). 80-95 words at ~2.8-3.2 wps, hook sentence 11-18 words, 2nd sentence is the pivot (But/Now/Then/You see) landing 5-7 s, cause->effect body, payoff = one number + one familiar comparison, no CTA, no "In this town". Gate: `python3 script_gate.py <script_module>` must print RESULT: PASS before voicing.
2. WORLD: floor-only dioramas on the sky gradient (no back wall), one set per sentence group, spaced 30 blocks apart on x; hero centred, 50-60% of frame; cameras always look toward +y (3D text is only readable from -y).
3. LABELS: camera-relative T3 text (TCL helper) filling 55-80% of frame width (frame width = distance*36/focal), FRAME/ARROW only on the explained object, red/orange/purple emission strength lowered (.4-.5), shadow offset (.07,.11,-.08), extrude .05. Look at stills at 720x1280 before the long render (text quality only shows at full res).
4. AUDIO: voice only, NO music bed. ~8 SFX hits on word onsets (kfc_sfx.py), -14 LUFS, silent tail >= 0.5 s.
5. CAPTIONS: white heavy sans + outline, one 2-3 word chunk at y .75, no colour karaoke (kfc_assemble.py). Transitions in kfc_assemble.py: whip blur + flash at the pivot, punch zoom at reveals, flash bridge.
6. GATES: script_gate.py before voicing; voice gate on voice-only audio (whisper worst-10% >= 0.65; if the transcript is word-perfect but digits/brand words score low, note it and continue); qa_v3.py on the final mp4 must print RESULT: PASS.

## STYLE V3 OVERRIDE (user order 2026-12-13)
Follow PLAYBOOK_V2.md section Q: no wall signs; 3D pop-in text (Anton), glow FRAME/ARROW, one focus per shot, Milo fully in frame. Library: state/ashen/lib/ann_lib.py (copy to work/mc/). Test stills sheet before full render.
