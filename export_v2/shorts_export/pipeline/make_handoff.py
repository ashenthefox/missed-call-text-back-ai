#!/usr/bin/env python3
"""Builds /home/claude/host/HANDOFF.md: ONE self-contained file (playbook + every script + live state) so another AI
(e.g. ChatGPT) can run the same channel pipeline. Re-run after each published short:  python3 pipeline/make_handoff.py"""
import os, json, datetime
H = "/home/claude/host"; S = "/home/claude/work/scripts"
def rd(p): return open(p, encoding="utf-8").read().rstrip() + "\n"
def code(title, path, lang="python"): return f"\n### {title}\n`{os.path.basename(path)}`\n\n````{lang}\n{rd(path)}````\n"

INTRO = """# HANDOFF: run the ShoeBilly_ vertical 3D animated Shorts channel (snapshot @@DATE@@ UTC)

This single file is everything: the strategy, the rules, the exact operating procedure, every script verbatim, and the live state
(published log + idea bank). Built by Claude (Sonnet 5.5) in a cloud sandbox. Latest copy of this file:
https://raw.githubusercontent.com/pbisjoint/missed-call-text-back-ai/channel-videos/HANDOFF.md

## 0. What to tell the AI that receives this (paste this first)
"Read HANDOFF.md fully. You are the producer of a YouTube Shorts channel. Do exactly what section 4 says, one short per day, using the
code in section 7 unchanged unless a test render proves a fix is needed. First run the section 3 environment check and tell me honestly
which tools you have and which you do not. Never assume a tool exists: test it. If a tool is missing, use the fallback in section 3.
Never skip the quality gate (section 5). Never post unverified facts. Plan before acting; be efficient."

## 1. Honest limits (read before promising anything)
- The original runs in a Linux sandbox with: shell, internet allowlist (PyPI, GitHub, polyhaven.com, huggingface.co), 2 CPU cores,
  a 252 GB disk with only ~2.5 GB free (so delete intermediates), Python 3.13 (Blender `bpy` 5.3.0 wheel) and Python 3.12 (Chatterbox TTS + faster-whisper), ffmpeg 6.1.
- One short = ~800 Cycles frames at 540x960, 4 spp (about 4.2 s a frame on 2 cores, ~55 min) plus ~10 min of TTS and ~10 min of assembly.
  Background jobs die when a chat turn ends: keep the turn alive, poll with sleeps under 10 minutes, rendering resumes (frames are skipped if they exist).
- If the receiving AI has NO shell, no internet, or cannot pip-install `bpy`, it cannot render. It can still do topics, scripts, validation,
  captions/titles/descriptions, and the upload payload; give the user the commands from section 3/4 to run the render on their own PC.
  Do not claim to have rendered or uploaded anything that you did not actually execute and verify (check files exist, check the post id).
- Upload used Zernio (a social posting API, YouTube account id below). Zernio cannot set "paid promotion"; the user confirms it says No in YouTube Studio.
- Secrets are NOT in this file: GitHub push access and the Zernio key/connection must be provided by the user.

## 2. Channel facts and standing settings
- Channel: YouTube @shoebilly_67 ("ShoeBilly_"). Style: Zack D. Films (29.9M subs): vertical 9:16, 3D animated fact Shorts, 60 fps, colour-highlight
  on the spoken word, smash zooms, whip cuts, bloom, 3D number text, big captions with the current word coloured.
- Hard rules: max 1 public short per day, slot 12:30 PM America/New_York, upload exactly once, CC0/CC-BY assets only, every number confirmed by
  2 credible non-Wikipedia sources, never repeat a premise, no unverified facts, no copied characters/brands.
- Upload settings every time: Entertainment (categoryId 24), paid promotion No, AI disclosure No (containsSyntheticMedia false), not made for kids,
  visibility public, scheduled 12:30:00 America/New_York. Zernio YouTube accountId 6b099843ce60fbbd120eeddd.
- Title: Title Case, ONE emotion emoji at the end, 30-50 chars (<=100). Description: hook line + keyword, 2-3 verified fact lines with source names,
  3-5 hashtags including #Shorts. Tags list.
- Hosting: GitHub repo pbisjoint/missed-call-text-back-ai, branch `channel-videos` ONLY (never main): shorts/YYYY-MM-DD_slug.mp4, state/published.json,
  state/idea_bank.json, pipeline/*. Public URL pattern https://raw.githubusercontent.com/pbisjoint/missed-call-text-back-ai/channel-videos/shorts/<file>
  (Zernio pulls the video from that URL; confirm it returns HTTP 200 before posting).
- Commit trailer used by Claude (change to your own attribution): Co-Authored-By: ... / Claude-Session: ...

## 2b. Strategy and diagnosis (from the 2026-12-05 analysis doc, condensed; numbers checked then)
- Our five shorts: manhole covers 23 s, 31,720 views, like 1.22%, avg watch 12.3 s (54% of length), hook 5 words; hydrant codes 25 s, 2,492 views, 12.4 s, hook 11;
  oil barrel 34 s, 1,396 views, 10.7 s, hook 10; airplane window 22 s, 1,236 views, 8.2 s, hook 8; centennial bulb 29 s, 521 first-day views, hook 14.
  The 12.7x view gap came from the feed serving it to more people, not from longer watching. 96.6-97.1% of views come from the Shorts feed.
- Our like rate 1.0-1.5% vs Zack median 4.7% (24 recent shorts). Zack views range 271K-14.4M (53x spread): variance is normal. The manhole script
  was the shortest (68 words), shortest hook (5 words) and answered in sentence 2.
- Zack is a staffed studio (ideation 20+ pitches/week, script 65-95 words, researchers reject Wikipedia/blogs as primary, 3D animators in Blender,
  20-45 s clips). Top recent shorts show a physical stunt/experiment; emotional/moral stories earn higher like rate (7.1% vs 4.2%) but not the biggest views.
- Platform rules: Shorts views now count on start/replay; engaged views drive Partner Program pay. Templated/generic/repetitive content and content designed
  to upset or emotionally manipulate is ineligible for monetization (YouTube Help "inauthentic content", TechCrunch 2026-07-20). So: vary look per short,
  every short has its own storyline, people stories must inform not manipulate.
- Plan adopted (RULES v7 below): hook <=7 words; answer in sentence 2, then proof, then one twist; 65-80 words (see length note); demo shot; look cards;
  idea bank of 40 scored pitches; 10-short A/B test of lane A (object riddles) vs lane B (true people/animal stories) in order A B B A A B B A A B, read at 7 days
  (median views and like rate), then ask the user before changing the mix; stay at 1 short/day; log 48 h and 7 d metrics; ask the user for Studio
  "Viewed vs Swiped away" percentages. Description test (plan item 6) was NOT adopted.

## 3. Environment: check, then install (test every tool, never assume)
```bash
# check
python3 --version; ffmpeg -version | head -1; nproc; df -h . | tail -1; python3 -c "import numpy, PIL; print('np/pil ok')"
# Blender as a python module (worked with Python 3.13; large download; other Python versions untested)
python3 -m venv venv && venv/bin/pip install bpy==5.3.0 numpy pillow
# TTS + word timing (separate venv, Python 3.12 worked)
python3.12 -m venv venv_tts && venv_tts/bin/pip install chatterbox-tts==0.1.7 faster-whisper==1.2.1 soundfile numpy torch==2.6.0
# system: ffmpeg (with libx264, minterpolate), fonts Montserrat (captions) -> path used in captions60.py FONTS list; install any Montserrat/Poppins bold TTF and edit FONTS
mkdir -p work/scripts work/assets work/out && cd work   # copy the scripts from section 7 into work/scripts
```
Fallbacks: no `bpy` -> render is impossible there, hand the render to the user's PC (Blender 4.x/5.x also works if you adapt `zshorts.py`; EEVEE failed headless on the sandbox, Cycles CPU works).
No Chatterbox -> any TTS that outputs per-line wav works; then produce `timings.json` ([{id,text,start,end}]) and `words.json` ([{w,s,e}]) in the same format and run the same mastering chain
(highpass 80, EQ, compressor, loudnorm -16 LUFS / TP -1.5). No Zernio -> use YouTube Studio manual upload with the same title/description/tags and scheduling.
Poly Haven downloads need a non-default User-Agent header (default python UA gets 403). Assets: Poly Haven models/HDRIs/textures (CC0, downloaded on demand by zshorts.py into assets/ph),
Quaternius LowPoly animated men (CC0, people lane; assets/q_animatedmen from quaternius.com).

## 4. Operating procedure for ONE day's short (do in order; this is what the daily scheduled run does)
A. Slot: the short publishes TODAY at 12:30 America/New_York. Skip if state/published.json already has today's date. (Claude's chain also reschedules itself the first thing each run; in another system use your own daily trigger.)
B. State: pull the repo; read state/published.json, state/idea_bank.json, pipeline/RULES_v7.md (section 6 below).
C. Disk: if under 3 GB free, delete old render intermediates in work/out (frame folders `*_frames`, qa dirs), never scripts/assets/venvs.
D. Metrics log: for every published.json entry without a "baseline" object that is >=2 days old and lacks metrics_48h (>=7 days, no metrics_7d): pull views, likes, comments (Zernio analytics or YouTube Studio), like_rate = likes/views, average view duration if available; write them into that entry. Ask the user for Studio Viewed vs Swiped away % once per new entry.
E. Topic: `python3 pipeline/check_script.py --schedule` (expected lane A/B and allowed looks) then `--pick` (best eligible pitch). RE-VERIFY every number with 2 credible non-Wikipedia sources (web search); reject failing pitches (status "rejected" + reason). Download the hero model (Poly Haven slug in `hero`) and LOOK at a test frame before building. After picking: mark pitch "used" with date; add >=3 new scored pitches; keep >=30 candidates. Reject defamatory, medical-advice, tragedy-exploiting, private-person topics.
F. Script: write `voN/lines.json` = [{"id","text","gap"}] (hook, then sentences; gaps 0.3 s, hook 0.35). Write `voN/manifest.json` (lane, test_group, look_id, hero, answer_key, demo_shot{desc,start_s,seconds}, facts[{claim,sources[]}], numbers_verified_twice). Run `python3 pipeline/check_script.py voN/lines.json voN/manifest.json` until `RESULT: PASS`.
G. Voice (v2): `venv_tts/bin/python scripts/cb_vo.py voN` (defaults 0.35 0.5 0.7 7; `CB_PRESET=hype` for 0.60/0.35/0.8). It re-generates any take whose words do not match the script (3 tries), evens the pace between lines, masters with two-pass loudnorm, then runs align_words.py itself (script-matched words.json) and writes voice_report.json: READ IT (attempts, wer, tempo). Optional per-line `say` respelling or pronunciations.json for names. Update manifest demo_shot.start_s from timings.
H. Scene: copy scripts/short_ducks.py to a new scene script (it is the latest template; it imports zshorts.py). Change VO, LOOK_ID, shot list, props, 3D text and key moments; follow the look card; calm camera (cam_shot, no shake). Run `venv/bin/python scene.py plan` (writes out/sb_meta.json). ALWAYS render low-res QA stills of every shot first (`stills <outdir> 360 640 12 <frames...>`), LOOK at them, fix clipping/whitish glow/tiny subjects/text cut off, then render full: `nohup venv/bin/python scene.py anim out/<name>_frames 540 960 4 1 <N> > log 2>&1 &` (resumable).
I. Assemble: `CAP_ACCENT=<look caption_accent> python3 scripts/assemble60b.py out/<name>_frames voN out/<name>.mp4 540 960 out/sb_meta.json` (30->60 fps minterpolate, zooms, whips, bloom, captions, sfx, -16 LUFS).
J. Gate: `python3 scripts/gate60.py out/<name>.mp4 out/sb_meta.json <demo_start_s> <demo_seconds>` must print no FAIL; also view ~12 sampled frames (hook visible by 2 s, captions legible, text inside frame, nothing clipped) and re-check facts against the script. Fix once and recheck; if still failing do NOT publish, report.
K. Upload exactly ONCE: copy mp4 to shorts/YYYY-MM-DD_slug.mp4, commit+push to channel-videos, confirm the raw URL is 200. Check the posts list first (no duplicate). Create the post: content, media_items [{type:video,url:RAW_URL}], platforms [{platform:youtube, accountId:6b099843ce60fbbd120eeddd, platformSpecificData:{title, visibility:public, categoryId:"24", madeForKids:false, containsSyntheticMedia:false}}], scheduled_for today 12:30:00 timezone America/New_York (if already past, next day's slot), tags, unique idempotency_key. Never retry with a new key.
L. Log: update state/published.json (date, slug, title, topic, category, slot, zernio_post_id, file, lane, test_group, look_id, hook_words, script_words, answer_key, demo_shot, hero), push, then report: title, post id, slot, sources, gate results, test position (n of 10, group, look), metrics logged, reminder to confirm "Paid promotion: No" in Studio.

## 5. Quality gate (all must hold)
60 fps, 540x960, 26-48 s, -16 LUFS +/-1.5, true peak <= -1 dBFS, hook moves in first second, no duplicate frames, no camera shake, demo shot >= 2.0 s and moving, captions legible, text inside 9:16 frame (portrait horizontal FOV: frame width = distance*20.25/lens), nothing clipped, facts match the script, check_script PASS, look differs from the last two.

## 5b. Lessons learned (do not relearn)
- EEVEE fails headless; Cycles CPU + OIDN, denoising_quality FAST, 4 spp, 540x960 is the working budget. Render low-res stills of every shot first, always.
- Detailed real CC0 hero models (Poly Haven) are mandatory; procedural blobs were rejected by the user ("terrible 3D models"). Check imported model scale: a Poly Haven rock field was 60 m wide and swallowed the camera (black frames). Bisect black renders by hiding objects.
- Glow only on the object's own material colour, peak <= 0.9, never on the whole object (blows out white).
- Text near the camera is blurred by DOF unless the fstop is high or it sits at the focus distance. Keep 3D text inside the 9:16 frame.
- Duck beak axis: model forward is -Y at yaw 0 (faces camera at yaw ~ -25 deg from a camera at -Y).
- Whisper may transcribe numerals ("28,800" -> "28", "1992"); scene scripts use alias lists in word().
- Voice speed is about 2.9 words/s, so 26 s needs >= ~74 words (the validator prints the estimate).
- Background jobs die at the end of a chat turn; keep polling in the same turn. Disk fills: delete old `*_frames`.
- No camera shake; calm cameras. Vary look per short (looks.json). People lane: public/historical figures or animals only, inform, never exploit tragedy.
- Zernio cannot set paid promotion; Windsor upload is rate-limited (not used).

## 6. RULES v7 (verbatim, state/rules)
"""

OPEN = "\n## 7. Code (verbatim). Put each file at the stated name; scripts expect /home/claude/work paths (edit CACHE/ZS_CACHE and the `base` path in check_script.py for your machine).\n"
parts = [INTRO.replace("@@DATE@@", datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")), rd(f"{H}/pipeline/RULES_v7.md"), OPEN,
    code("7.1 Scene helpers (Blender/bpy): reset, sky, sun, ground, props, Poly Haven downloader", f"{S}/zshorts.py"),
    code("7.2 Latest scene template (rubber-duck short; plan | stills | anim)", f"{S}/short_ducks.py"),
    code("7.3 Voice: Chatterbox TTS + mastering + word timings", f"{S}/cb_vo.py"),
    code("7.4 Word alignment (per-line Whisper, reconciled to the script tokens)", f"{S}/align_words.py"),
    code("7.4b Script-token reconciliation", f"{S}/align_reconcile.py"),
    code("7.4c Spoken-form generator for numerals (50%, 21st, $1.5 million, 1990s)", f"{S}/reconcile_words.py"),
    code("7.5 Captions (current word coloured by CAP_ACCENT)", f"{S}/captions60.py"),
    code("7.6 Assembly to 60 fps with zooms, whips, bloom, captions, sfx, loudness", f"{S}/assemble60b.py"),
    code("7.7 Script validator and daily scheduler/picker", f"{H}/pipeline/check_script.py"),
    code("7.8 Video quality gate", f"{S}/gate60.py"),
    "\n## 8. Data\n", code("8.1 Look cards (HDRI, sun, accents; L4 also needs SKY_ROT=300 in the scene script, sun azimuth 250)", f"{H}/pipeline/looks.json", "json"),
    code("8.2 Published log", f"{H}/state/published.json", "json"), code("8.3 Idea bank (scored pitches)", f"{H}/state/idea_bank.json", "json")]
out = "".join(parts)
open(f"{H}/HANDOFF.md", "w", encoding="utf-8").write(out); print("HANDOFF.md", len(out), "bytes")
