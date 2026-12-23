# Shorts Kit: vertical 3D fact Shorts, 60 fps, fully scripted

One folder with everything needed to repeat the ShoeBilly_ style (Zack D. Films look) for ANY channel: Blender (bpy) scenes built from real CC0 models,
Chatterbox voice, per-line Whisper timing, 60 fps assembly with captions, safe-margin checks, a final quality gate, and prompts so ChatGPT can drive it.

## What is in here
```
README.md  START_HERE_CHATGPT.md  WORKFLOW.md  TOOLS.md  GPT_MERGE_NOTES.md  ALL_IN_ONE.md (everything in one file for ChatGPT)
run_short.sh                      one command: validate -> voice -> align -> plan -> check -> stills -> render -> verify -> assemble -> gate
projects/                         centennial_light.json + .lines.json  (a complete example project)
prompts/                          00_master_system_prompt ... 06_blocky_hero (paste into ChatGPT)
scripts/
  zshorts.py            Blender helpers: Poly Haven downloads, props, sky, ground, look, sun, clone, render
  scene_skeleton.py     GENERIC 7-shot scene driven by a project JSON (start every new short here)
  short_bulb.py short_barrel.py short_manhole.py short_window.py   four finished reference scenes
  framecheck.py         per-frame safe-margin check for hero + 3D text (from the ChatGPT repo idea)
  blocky_character.py   optional Minecraft-STYLE blocky hero with an original procedural skin + walk/idle cycles
  cb_vo.py              Chatterbox voice -> vo.wav + timings.json (mastered to -16 LUFS)
  align_words.py        per-line Whisper -> raw_words.json -> script-matched words.json
  align_reconcile.py reconcile_words.py   strict script/transcript matching ("1,000" = "one thousand", "1901" = "nineteen oh one")
  cue_timeline.py       frame-exact cue envelopes (reference, from the ChatGPT repo)
  assemble60b.py        30 -> 60 fps per shot, captions, calm camera (default), sound, integrity gate
  captions60.py         word-by-word captions that auto-shrink long words
  project_config.py     validates a project BEFORE you render (7 lines, 65-95 words, sources, CC0/CC-BY, no digits in narration)
  verify_frames.py      every frame present + decodable before assembly
  qa_gate.py            final gate: 60 fps, size, 26-48 s, -16 LUFS, peak, hook moves, contact sheet
  asset_manifest.py     sha256 of every asset used (licence proof)
make_all_in_one.py                rebuilds ALL_IN_ONE.md after you change any file
```

## Where it runs (nobody has to install anything by hand)
`setup.sh` installs everything with one command on any Linux machine with internet (apt, no GPU needed): `uv` fetches the exact Pythons (3.13 for Blender bpy 5.3.0, 3.12 for Chatterbox + Whisper on CPU torch), ffmpeg and the few system libraries come from apt, Poly Haven assets and the voice models download themselves and are cached. `run_short.sh` calls `setup.sh` by itself when `venv/` is missing.

Three ways to run it, pick the first one available (details in `START_HERE_CHATGPT.md`):
- **A. GitHub Actions** (best: fully automatic, no local machine): commit this kit to a repo, open Actions > "Make a short" > Run workflow, choose the project and `preview` or `full`. The MP4, contact sheet and QA report come back as downloadable artifacts. Free 2-core Linux runners are enough; `full` takes about 1.5 to 2 h for a 29 s short.
- **B. Google Colab**: open `Shorts_Kit_Colab.ipynb`, Runtime > Run all. Same `setup.sh` and `run_short.sh`, files appear in the left panel.
- **C. Any Linux box / WSL / Codespace / VM**: `bash setup.sh && bash run_short.sh projects/<slug>.json`.
