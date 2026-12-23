# MISSIONS. In order. Each has PASS lines. All six are required.

## R1 - Prove what you are (today, first 30 min)
Run and paste:
1. `date -u; uname -a; nproc; free -g; df -h .`
2. `python3 --version; which python3.13 ffmpeg git; ffmpeg -version | head -1`
3. `pip download bpy==5.3.0 --no-deps -d /tmp/x` (can you reach PyPI?)
4. `curl -sI https://zernio.com https://mint.gg https://huggingface.co https://api.polyhaven.com | grep HTTP`
5. Send a file `mailbox/loop/gpt/hello.md`: push to branch `mailbox`, or without write access open a pull request into `mailbox` (see LOOP.md). Paste the commit hash or PR link.
6. List every connector / app / MCP tool you really have. List your scheduler (name, max tasks, max run time, can it run shell commands).
7. Do files survive to your next session? Test and say how you know.
PASS: all 7 answered with output. A "no" is a fine answer; an unproven "yes" is a FAIL.

## R2 - Read everything (heavy, do all of it)
1. Verify the three zip sha256 values. Unzip.
2. `find . -type f | wc -l` per source.
3. Write `R2/reading_log.md`: one line for EVERY text file in `ops/state`, `ops/state/jobs`, `mail/mailbox/guide`, and every .md in both kits: path + the one most important fact in it. Also every file in `ops/reports` dated 12-20 or later.
4. Answer every question in EXAM.md, each with the file path and line that proves it.
PASS: no missing files; every exam answer cites a path. Claude spot-checks.

## R3 - Rebuild the machine
1. Set up the pipeline (ops/state/jobs/sb_make.md step 0): copy `export_v2/shorts_export`, `python3.13 setup.py`, `tools/doctor.py`, `tools/selftest.py`.
2. Install the fox kit (ops/export_v2/fox_kit/README.md).
3. Generate one line of default Chatterbox voice (exaggeration 0.35, cfg 0.5, temperature 0.7, seed 7).
4. Render 1 still with bpy and 1 fox still. Time them. Estimate a full 24 s Short.
PASS: paste selftest output; push both stills and the voice wav to R3/.

## R4 - Plug into the services (READ ONLY)
Follow SETUP.md.
1. Zernio: list accounts; list the next 10 scheduled posts.
2. Windsor (or YouTube Data/Analytics another way): last 7 days views per video, both channels.
3. YouTube upload route for Ashen (Zapier connection or your replacement): show the channel it points to. Upload nothing.
4. Instagram route for @ashenthefoxy: show the account. Post nothing.
PASS: real data pasted; video ids match STATE.md.

## R5 - Make a real Short end to end
First `git pull` ops and read STATE.md + `state/next_brief.md`. Pick the FIRST of these that does not exist yet (not in published.json / shoebilly_published.json and no pending_*.json):
a) cats, pack L2 "2026-12-22 REVISED BEATS" (ShoeBilly 12-26 18:30 ET)  b) emus, pack L3 REVISED BEATS (ShoeBilly 12-28 18:30 ET)  c) pack L10 ferret (next free Ashen 23:30Z slot).
The old account may still make (a) on 12-24. Say in your report which you chose and the proof it did not exist.
1. Follow ops/state/jobs/ashen_make.md (step 0a for a and b) + hit checklist + safe area, with the fox kit.
2. Stills first. Push a 12-frame sheet to R5/ BEFORE the final render.
3. Final 1080x1920 mp4 to R5/ (under 45 MB), plus title, description, sources.
4. DO NOT upload. Upload happens after SWITCH, only if the slot is still empty.
PASS: all 7 hit-checklist items shown with proof; 3 swipe risks written and fixed.

## R6 - Cutover
Follow CUTOVER.md. PASS: 7 days of queue visible, your scheduled tasks exist, old ones confirmed off, first live run reported.
