# 2026-12-16 Ashen make: FAILED (no short made, nothing uploaded)

Run fired 2026-12-16 13:03 UTC (scheduled, cloud sandbox).

## What was checked
- /home/claude/export_v2/shorts_export does not exist (fresh sandbox; only /home/claude/missed-call-text-back-ai is present).
- Restored branch channel-videos (git init + fetch --depth 1 + checkout) into /home/claude/export_v2/restore. It contains pipeline/, state/, reports/, shorts/, HANDOFF.md.
- Today's reports/*_make.md for Ashen: none, so this is not a duplicate run.

## What is missing (exactly)
1. tools/doctor.py, tools/cycle.py, tools/log_short.py are not on the branch and not on main (no tools/ directory anywhere). Step 0 (doctor), step 2 (cycle gate/lines/voice/words/plan/stills/render/finish) and step 4 (log_short) depend on them.
2. scripts/gate60.py with GATE_V9 support: only the older pipeline/gate60.py is on the branch.
3. BLENDER_RENDER_README.md: not on the branch (SB3D_PROCEDURE.md is, but nothing in the repo references cycle.py or doctor.py).
4. The bpy venv (Python 3.13, bpy 5.3.x) and the Chatterbox venv (Python 3.12, chatterbox-tts 0.1.7, faster-whisper, torch 2.6.0): neither exists. `import bpy` fails; `import torch` fails under python3.12.

## What is available
- Python 3.13, python3.12, ffmpeg, 2 cores, 7 GB RAM, ~60 GB free disk, Montserrat fonts, PyPI reachable (bpy 5.3.0/5.3.1 and chatterbox-tts 0.1.7 are listed).
- So the venvs could be rebuilt from PyPI, but the cycle.py / gate / log tooling that defines the Ashen recipe cannot be recovered from this repo. Rebuilding it from the older pipeline/ShoeBilly scripts would be a different format, which the task forbids.

## Fix for future runs
Commit the missing export_v2/shorts_export tree (at least tools/, scripts/gate60.py with GATE_V9, BLENDER_RENDER_README.md) to branch channel-videos, e.g. under export_v2/shorts_export/, and have the task restore from there. Venvs can be rebuilt with:
`python3.13 -m venv venv && venv/bin/pip install bpy==5.3.0 numpy pillow`
`python3.12 -m venv venv_tts && venv_tts/bin/pip install chatterbox-tts==0.1.7 faster-whisper==1.2.1 soundfile numpy torch==2.6.0`
(Rendering ~1 h on 2 cores, so the run must stay alive for that long.)

No video, comment or file was deleted. No upload attempted. The published.json queue is unchanged.
