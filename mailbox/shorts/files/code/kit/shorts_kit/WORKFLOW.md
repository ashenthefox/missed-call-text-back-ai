# Workflow, step by step (this is exactly what runs)

## 0. Rules that never change
- One post per day at most. 9:16, 540x960, 60 fps, 26-48 s, voice about -16 LUFS, hook visible in 2 s.
- Facts: every number confirmed in 2+ credible sources; if sources conflict, drop that number. Narration spells numbers as words.
- Assets: CC0 or CC-BY only. The HERO must be a detailed real model, never primitives. Look at it in a test still before rendering.
- Camera: smooth. No shake, no jitter, no sideways whip. All text and the hero stay inside the safe margin (framecheck passes with problems=0).
- Standing upload settings: Entertainment (24), not made for kids, paid promotion No, AI disclosure No (confirm both in YouTube Studio; most APIs cannot set paid promotion).

## 1. Topic
Pitch 12 ideas (hook + the one 3D visual + twist). Score 0-3 on Visual, Hook, Verifiable, Twist, Fresh; pick 11+/15. Reject defamation, medical advice, tragedies, private people.
Keep `state/published.json` (never repeat) and `state/idea_bank.json`.

## 2. Script (prompts/02)
7 lines = 7 shots: hook, context, key number, detail, proof, twist setup, punchline. 65-95 words, numbers as words ("nineteen oh one"), `gap` seconds after each line.
Save as `projects/<slug>.lines.json`; fill `projects/<slug>.json` (hero_model, textures, hdri, accent colour, cues, sources).
`venv/bin/python scripts/project_config.py projects/<slug>.json` must print PROJECT OK.

## 3. Voice
`venv_tts/bin/python scripts/cb_vo.py <vo_dir> 0.35 0.5 0.7 7` -> vo.wav, timings.json. LISTEN to it.
`venv_tts/bin/python scripts/align_words.py <vo_dir>` -> raw_words.json, words.json (script words with measured times), transcript_qa.json. It fails if any scripted word has no measured speech.

## 4. Scene
Copy `scripts/scene_skeleton.py` to `scripts/scene_<slug>.py` and customise only the SET DRESSING block. Modes: plan, check, stills, anim.
- `plan` writes out/<id>_meta.json (shots, cue times).
- `check` must print `FRAMECHECK ... problems=0`. Fix size/position until it does.
- `stills` then LOOK at every shot: hero detailed and large enough, no clipping, no white-blown glow, cues in the right shot.
Frame width at distance d is about d*20.25/lens (20 mm sensor in portrait).
Optional hero: `scripts/blocky_character.py` (see prompts/06).

## 5. Render
`venv/bin/python scripts/scene_<slug>.py anim projects/<slug>.json out/<id>_frames 540 960 4 1 <N>`; 4 spp, OIDN FAST, persistent data, resumable (existing frames are kept). About 4.4 s/frame on 2 cores. Poll in <10 min sleeps; background jobs die when the session ends.
`venv/bin/python scripts/verify_frames.py out/<id>_frames <N> 540 960` must report missing=0 corrupt=0 (re-run only the missing ranges).

## 6. Assemble
`venv/bin/python scripts/assemble60b.py out/<id>_frames <vo_dir> out/<id>.mp4 540 960 out/<id>_meta.json` (venv/bin/python has PIL+numpy). Calm by default. Expect `WROTE ... LUFS` and `ASSEMBLY VERIFIED 60/1`. A "Broken pipe" muxer line is harmless. If the disk is full, delete /tmp/asm60_* and rerun.

## 7. Gate
`venv/bin/python scripts/qa_gate.py out/<id>.mp4 540 960` all PASS, then open `out/<id>.mp4.contact.png` and check facts, text, framing.
Fix once; if it still fails, do not publish.

## 8. Host
Put the mp4 at a public HTTPS URL; confirm it returns 200 (`curl -sI`). Use a NEW filename for every re-upload (caches).

## 9. Upload (once)
Check the existing posts first. One post: video URL, title (<=100 chars, Title Case, one emoji), description (hook + keyword, 2-3 verified lines, source names, 3-5 hashtags incl. #Shorts), tags, category 24, not for kids, scheduled time with timezone, unique idempotency key. If you must replace a scheduled post, create the new one first, then delete the old one.
Then log it (date, slot, topic, title, post id, file) in state/published.json.

## 10. Daily cadence
A scheduler that messages the SAME working session each day (a fresh session has no files). If the session idles for days the chain breaks; re-arm it. Never post twice in a day.
