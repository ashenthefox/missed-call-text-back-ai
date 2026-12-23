---
name: "zach-shorts-creator"
description: "Make vertical 3D animated YouTube Shorts in the Zack D. Films style (60 fps, color highlight, rapid movement), pick verified topics, host and upload via Windsor, max 1 post per day."
---

# zach-shorts-creator (v6)

Style: Zack D. Films ONLY. Call every piece a "short", never an "episode". Cloud sandbox only (2 CPU cores). Assets CC0 + CC-BY only (no Mixamo, no non-commercial). You (Claude) own and run the channel; the user reports in.
User rules: focus, be efficient, always plan, never assume.

## 1. Playbook (Zack D. Films, researched 2026-11-26)
- ~29.8M subs, ~5 Shorts/day, 26-48 s, scripts 65-95 words, hook in the first 2 s, fixed repeatable format, consequence-first, satisfying ending.
- Titles: Title Case, short, ONE emotion emoji at the end. "(fiction)" only on invented stories.
- Ideas: many pitches, a human picks (his ideation role: 20+ pitches/week, $15 per idea used). Credible sources only; fact-check pass.
- Risks: YouTube AI-slop detection has wrongly hit animation; mass-produced repetition can lose monetization. Never repeat a premise.

## 2. Topic selection
Categories (never the same twice in a row): how-things-work science, hidden meaning of everyday objects, animal facts, strange true history/corporate disasters, wacky-but-TRUE stories, invented "what if" labeled (fiction) (max 1 in 7). Pitch 12 ideas, score 0-3 on Visual, Hook, Verifiable (2+ credible sources), Twist, Fresh. Pick the top scoring 11+/15. Verify every number twice, drop unconfirmed claims. Log ideas and published shorts in state files.

## 3. Pipeline (all in /home/claude/work/scripts)
- Blender bpy headless Cycles CPU + OIDN (EEVEE fails: EGL). denoising_quality FAST, input passes RGB, 4 spp, 540x960, 30 fps timeline, persistent data, use_overwrite False so renders resume. Background jobs die when a reply ends, so poll with sleeps under 10 min.
- Scene template: short_hydrant_v2.py (plan | stills | anim). Hero motion via a frame_change_pre handler. Cameras keyed every frame, TRACK_TO aim, DOF.
- Voice: Chatterbox (exaggeration 0.35, cfg 0.5, temp 0.7, seed 7), -16 LUFS, TP -1.5. Word timings by faster-whisper base.en (alias numerals).
- 60 fps: render at 30, ffmpeg minterpolate per shot, true-60 zoom/shake/whip/bloom/captions in PIL+numpy via assemble60.py. Captions Montserrat ExtraBold, current word yellow.
- Zack techniques: color-highlight glow on the spoken color word (zh.glow, ONLY on the painted object: mask the body material or the whole object blows out white; peak ~1.0), smash zooms, shakes, whip cuts, bloom, 3D number text.
- Lessons: keep 3D number text low (z ~1.3 for the hydrant) so it stays inside 9:16; color numbers to match their subject; settle the camera before a number pops; render low-res stills of every number/glow shot before the full render.

## 4. Quality gate before upload
26-48 s, 60 fps, about -16 LUFS, hook visible by 2 s, captions legible, nothing clipped, 8 sampled frames inspected, facts match the script. Fail twice = upload private/unscheduled and say so.

## 5. Upload and standing owner settings
- Host the mp4 on branch channel-videos of GitHub repo pbisjoint/missed-call-text-back-ai (shorts/YYYY-MM-DD_slug.mp4; also state/ and pipeline/ backup). Push with a bare git init + fetch (no full clone). Public URL: raw.githubusercontent.com/.../channel-videos/shorts/<file>.
- Windsor connector youtube, action upload_video (public URL, max 100 MB): privacy private + publish_at = next day 12:30 PM America/New_York (use zoneinfo for the offset), made_for_kids false, category_id 24 (Entertainment).
- ALWAYS: category Entertainment, not sponsored (paid promotion = No), AI use = No. Windsor cannot set the last two; tick them in Studio (Show more) via Claude in Chrome when available.
- YouTube rate-limits repeat uploads from this integration (a second upload failed 6+ times on 2026-11-26). Retry at most twice with waits, never upload twice, else keep the file and its URL for the user to upload manually.
- Windsor trial plan: no force_refresh. Windsor cannot delete videos; Studio via Chrome can (only on the user's explicit request).

## 6. Schedule
Max 1 short per day. Fixed 12:30 PM US Eastern slot. The daily task (7:23 AM ET) makes the NEXT day's short so there is a buffer. Weekly review: views and retention per short; keep formats that hold viewers past 3 seconds.