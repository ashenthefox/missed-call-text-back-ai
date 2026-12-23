# Claude's Shorts Workflow, Step by Step (to duplicate for another channel)

This is the exact process behind the ShoeBilly_ channel: vertical 3D animated "fact" Shorts, 60 fps,
made 100 percent by code in a Linux box. No credentials are in this bundle.

## 0. What you need
- A Linux machine (or cloud sandbox) with 2+ CPU cores, 8 GB RAM, 5+ GB free disk, ffmpeg, Python 3.11+.
  A GPU is NOT needed (Cycles CPU + OIDN denoiser). One 29 s short renders in about 65 min on 2 cores.
- Python env 1 (render): `python -m venv venv && venv/bin/pip install bpy==5.3.0 numpy soundfile`
  (bpy is Blender as a pip wheel, headless).
- Python env 2 (voice): `python -m venv venv_tts && venv_tts/bin/pip install chatterbox-tts==0.1.7 faster-whisper==1.2.1 soundfile numpy`
- System python with `pillow numpy` for assembly (`/usr/bin/python3`).
- Assets: Poly Haven (CC0) models, textures and HDRIs, fetched by `zshorts.py` (needs a User-Agent header or you get 403).
- ChatGPT cannot run Blender itself. Use ChatGPT to WRITE the scripts (prompts in section 9), then run them on your own machine or a cloud VM.

## 1. Folder layout
```
work/
  scripts/  zshorts.py scene_*.py assemble60b.py captions60.py cb_vo.py align_words.py
  voN/      lines.json -> vo.wav timings.json words.json   (one folder per short)
  out/      <scene>_meta.json, frames folder, final mp4
  assets/   Poly Haven cache (auto)
  venv/ venv_tts/
```

## 2. Pick the topic (rules)
- One surprising, checkable fact with a twist. Hook in the first 2 seconds, twist or payoff at the end.
- Verify every number against 2+ sources (Guinness, Wikipedia, Live Science, IEEE...). If sources conflict, leave that number out.
- No dates/figures you cannot source. Numbers in the voice script are spelled as words ("nineteen oh one").
- Keep a state file (published.json) so you never repeat a topic and post max 1 per day.

## 3. Script (65 to 95 words, 26 to 48 s)
Structure used every time (7 beats, one line each, one camera shot each):
1 hook, 2 context, 3 key number, 4 detail, 5 record/proof, 6 the twist setup, 7 punchline.
Write it as `voN/lines.json`:
```json
[{"id":"hook","text":"A lightbulb in a California fire station has been burning since nineteen oh one.","gap":0.40}, ...]
```
`gap` = seconds of silence after the line.

## 4. Voice
`source venv_tts/bin/activate; python3 scripts/cb_vo.py voN 0.35 0.5 0.7 7`
Args: exaggeration 0.35, cfg 0.5, temperature 0.7, seed 7 (Chatterbox, MIT licence, runs on CPU).
It synthesizes line by line, lays them on a timeline, masters (EQ, compressor, loudnorm -16 LUFS) and writes
`vo.wav`, `timings.json` (per line) and `words.json` (Whisper word times).
The Whisper step sometimes crashes (PyAV version). Then run `python3 scripts/align_words.py voN` (uses ffmpeg to decode).
Whisper writes numerals ("1901", "1 ,000") and splits words ("hand -blown"): the scene script finds words through an ALIAS map
with a fallback offset inside the line, so check `words.json` and fix by hand if a cue lands wrong.

## 5. Scene script (Blender bpy) - the core
Copy `short_bulb.py` (newest, real CC0 model) or `short_barrel.py` and edit. It has three modes:
- `plan` : prints shot lengths and writes `out/<x>_meta.json` (shots, glow cues, zoom/shake cues). Run this first.
- `stills out W H spp frame...` : renders QA frames. ALWAYS do this and look at every shot before the full render.
- `anim out W H spp [start end]` : renders the frame range (resumable: `use_overwrite=False`).
Run: `source venv/bin/activate; python3 scripts/short_bulb.py plan`

Key design rules (learned the hard way):
- The HERO object must be a detailed real model (Poly Haven CC0), never primitive shapes. Check it in a test still.
- Shot = voice line. Cuts happen 0.10 s before each line starts. 7 shots, 3 to 7 s each, camera always moving (dolly + tiny shake).
- Colour highlight: emissive glow in the object's own colour (peak about 0.9), 3D emissive text for numbers that pop in with an overshoot scale.
- Portrait 9:16: horizontal frame width at distance d is about d*20.25/lens (20 mm sensor). Keep all 3D text inside it.
- Lens 30 to 32 mm, DOF on, AgX "Punchy" look, motion blur off (blur is faked at assembly).
- Render settings: Cycles CPU, 4 samples, OIDN denoise FAST, 540x960, 30 fps timeline, persistent data. 

## 6. Render
`nohup python3 scripts/short_bulb.py anim out/sb_frames 540 960 4 1 868 > out/render.log 2>&1 &`
About 4.4 s per frame. Resume after any crash by re-running the same command (existing frames are skipped).

## 7. Assemble to 60 fps with captions and sound
`/usr/bin/python3 scripts/assemble60b.py out/sb_frames voN out/short.mp4 540 960 out/sbulb_meta.json`
What it does: ffmpeg motion-interpolates each shot 30 to 60 fps, adds drift zoom, smash zooms on the number cues, screen shake,
whip blur at cuts, glow bloom, word-by-word captions (captions60.py), a boom on the last word, and masters to about -16 LUFS.
A "Broken pipe" muxer message is harmless; look for the final `WROTE ... LUFS` line.
If the disk is full the captions step fails: delete `/tmp/asm60_*` and rerun.

## 8. Quality gate before upload (all must pass)
- 60 fps, 26 to 48 s, loudness about -16 LUFS, 9:16, hook visible by 2 s.
- Nothing clipped at the frame edges, text readable, hero object detailed.
- View 12 frames spread through the video. Facts in captions match the verified sources.

## 9. Publish
- Host the mp4 at a public URL (a git branch + raw.githubusercontent.com worked).
- Upload with a scheduler API (we used Zernio's `posts_create_post`): YouTube, title, description with sources, tags,
  Entertainment category (id 24), not made for kids, scheduled time, unique idempotency key.
- Check the list of existing posts first so you never double post. Confirm "paid promotion: No" and the AI-disclosure setting in YouTube Studio yourself (the API cannot set paid promotion).
- Log it in published.json and take the topic out of the idea bank.

## 10. Daily automation
One scheduled message per day into the same chat that already has the files. Fresh sessions have no files, so they fail.
If the chat sits idle for days the chain breaks and must be re-armed.

## 11. Prompts to give ChatGPT (to recreate this for another channel)
A. Topic + script:
"You write 28 second YouTube Shorts fact scripts. Give me 10 topics about <YOUR NICHE> where each has a surprising, verifiable fact and a twist.
For the chosen one write 7 short lines (hook, context, key number, detail, proof, twist setup, punchline), 65 to 95 words, numbers spelled as words,
and list the sources for every number. Output JSON: [{id,text,gap}]."
B. Scene script:
"I am attaching zshorts.py and short_bulb.py. Write a new Blender 5 bpy script in exactly this structure (plan / stills / anim modes) for this script and its
timings.json/words.json. Use a real Poly Haven CC0 model as the hero (give the asset id), 7 shots, one per line, camera dolly per shot, emissive 3D text on number words,
and glow cues that pulse on key words. Keep text inside the 9:16 frame (frame width = distance*20.25/lens)."
C. Debugging loop: paste the traceback and the contact sheet description; ask for a minimal patch only.

## 12. Files in this bundle
scripts/zshorts.py (helpers: Poly Haven downloads, props, sky, ground, look, sun, cloning), short_bulb.py, short_barrel.py, short_manhole.py,
short_window.py (four finished scenes to copy from), assemble60b.py, captions60.py, cb_vo.py, align_words.py, run_sm.sh (range re-render helper).
Scene scripts expect the folder layout above and `vo8`-style voice folders.
