# PRODUCTION RUNBOOK (one short, start to finish)

> 2026-12-23: technique only. Where this file says 80-95 words, 26-48 s, a pivot word, 14+ shots or a comment question in the description, STRATEGY_V2 wins: 42-80 words, 20-25 s, answer on screen by second 5, no question, no CTA.

See scripts/SCENE_AUTHORING_GUIDE.md first (contract for meta JSON, shots, cameras).
Template sets: scripts/short_nye.py (fully procedural: crystal ball, clock, ship, fireworks, bulbs; ~1.5 s/frame) and scripts/short_xl.py (Poly Haven bulb model + custom filament; ~5.7 s/frame). Copy one, change sets/props/timeline.

## 0. Orient
Time in ET; read both published.json; decide due channel(s) (02). Check `df -h .` (need > 1 GB for a short, otherwise delete only your own old frame dirs). `ps` must show no render/voice/assemble running.

## 1. Premise and facts
Mass-familiar object, surprising visual mechanism, a number and a comparison, 2 credible non-Wikipedia sources per number. Web-search each claim. Write down sources in the script module docstring. Prefer seasonal hooks for Ashen (see TREND_ROUTINE). Avoid health/finance/legal advice and tragedies.

## 2. Script module `mc/<slug>_script.py`
`SCRIPT = [('hook',[ph1,ph2]),('b1',[...]),...,('end',[...])]` copy mc/nye_script.py. 7 lines: hook (11-18 words, a why-question/strange claim), b1 pivot (Well/But/Now/Then/So/You see), b2-b5 cause-effect, end (payoff, not a question, no CTA). 80-95 words total (about 88 gives ~29 s). Spell numbers as words ("nineteen oh seven", "twelve thousand") so TTS reads them. Gate: `python tools/cycle.py <slug> gate` must PASS. If it fails, edit the script.

## 3. Voice + word timings
`python tools/cycle.py <slug> voice` (Chatterbox, default narrator exag 0.35 cfg 0.5 temp 0.7 seed 7; ~6-8 min on 2 cores). Then `python tools/cycle.py <slug> words` -> <slug>_vo/words.json. whisper may write numerals ("1907", "33") and hallucinate junk after the last word on silence: mc/align_robust.py (generic) maps those back to script tokens and interpolates. Check the printed word list; times must increase.

## 4. Scene script `scripts/short_<slug>.py`
Structure (see short_nye.py): timing variables from words (`W_(line, word, default)`), `CUT` dict of shots (each cut = a spoken word, min 0.7 s apart), `plan` mode writes out/s<slug>_meta.json (order, shots, glows, nums, zoom, whip, boom, cuts, demo [start,len]). Sets are built at x = 0, 40, 80... so one Blender scene holds all locations; each shot has its own camera with TRACK_TO + DOF; 3D pop-in texts via `num()`; emissive glows; per-object keyframes for animation. 14+ shots, hero 40-60% of frame, frame 0 already shows the weird thing, cuts every 1.5-2.5 s, no shake.
Camera math for portrait 540x960: sensor 36 mm maps to the 960 side, so horizontal coverage = 2*d*10.125/lens and vertical = 2*d*18/lens. To make an object of width w fill 80% of the width: d = (w/0.8)*lens/20.25.
Run `python tools/cycle.py <slug> plan` and check shot timings (N frames, durations).

## 5. Test stills (never skip)
`python tools/cycle.py <slug> stills <one frame per shot...>` (360x640, spp 6, ~1 min). LOOK at the contact sheet. Fix: dark/murky, tiny hero, cropped text, objects visible before their reveal (keyframe scale 0.001 until reveal), emission blown to white (lower strength 9 not 30), tiles/text not readable. Re-render only the changed frames.

## 6. Render
`python tools/cycle.py <slug> render` starts the Cycles render (540x960, 4 spp, OIDN FAST) and the PNG->JPG converter. Poll `status` (sleeps < 10 min). Resumes if restarted. Never start another render meanwhile.

## 7. Assemble and QA
`python tools/cycle.py <slug> finish` : stops converter, converts leftovers, assembles 60 fps (minterpolate, smash zooms, whip cuts, bloom, SFX, -16 LUFS voice mix, karaoke captions) -> <slug>_final.mp4, runs gate60 (GATE_V9=1). All checks must PASS (duration 26-48, loudness, peak, hook moves, frames unique, no frozen picture, no shake, demo moves, cadence v9). Then extract ~16 frames with `ffmpeg -ss T -i final.mp4 -frames:v 1 -vf scale=180:320` into one contact sheet and LOOK at it (captions readable? text clipped? last seconds ok?). Fail = improve and re-run, do not upload.

## 8. Upload (once) and log
Title Case 4-10 words + ONE emoji. Description = hook sentence, a comment-prompt question, 3-4 hashtags (#shorts + topic), a "Sources:" line. Category 24, made for kids false, private + publish_at (Zapier/API) or scheduled_for (Zernio). Confirm the response echoes the schedule. Append to published.json (video_id, title, publish_at as UTC ISO, slug, gate), update trend_queue/idea_bank/ASHEN_LOG, keep the final mp4 in ROOT/shorts_out/, and send a <150-word report. Upload route: 03 (A API, B Studio checklist, C connectors).

## 9. Cleanup
Delete only your own `<slug>_frames`, `<slug>_st`, sheets. Keep the final mp4 and the vo folder only if space allows.
