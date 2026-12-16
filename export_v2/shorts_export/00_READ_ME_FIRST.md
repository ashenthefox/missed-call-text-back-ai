# SHORTS FACTORY: FULL EXPORT v2 (built 2026-12-14) - for ChatGPT running on YOUR computer

Everything needed to run two YouTube Shorts channels:
- **ShoeBilly_** (@shoebilly_67): evergreen "hidden reason" object explainers + strange true stories.
- **AshenTheFox** (@ashenthefox, UCOHZFVF2mzJrue9RUa42kqg): seasonal/trend true-fact explainers (same 3D look, different content).
Both make vertical 3D explainer shorts: 540x960, 60 fps, 26-35 s, hero object, "why" riddle hook, 3D number text, karaoke captions, default narrator voice, SFX, NO music, NO Minecraft.

## Set-up in 5 steps (do once)
1. Unzip anywhere with no weird characters in the path (e.g. C:\shorts_export or ~/shorts_export). Needs: Python 3.13 (64-bit, exactly), ffmpeg on PATH, ~15 GB free disk, 8 GB RAM minimum (16 recommended). An NVIDIA GPU or Apple Silicon is optional (faster renders).
2. Open ChatGPT with computer access (desktop app / agent / Codex-style tool) and give it that folder.
3. Create a ChatGPT Project (or custom instruction) and paste ONLY `00_BOOTSTRAP_PROMPT.txt` (937 characters; instruction boxes truncate long text). The AI reads `01_MASTER_PROMPT.md` from the folder itself every session.
4. Say: "set up". It runs tools/doctor.py, setup.py and tools/selftest.py (must print ALL PASS), and tells you the 1-2 things only you can do (Google sign-in consent for the upload, which Chrome profile has your channels).
5. From then on, whenever you say "run" (or "go", or anything), it does everything: checks what is due for both channels, makes the next short(s), renders, QA-gates, uploads as private + scheduled, logs, and reports. The schedule times are kept in `02_SCHEDULE.md`. No GitHub Actions, no Claude, no scheduler needed.

## Honest status (read 08_OPEN_ITEMS_AND_RISKS.md too)
- The pipeline (script gate, voice, scene template, 60 fps assembler, QA gate) ran end to end on Linux (the New Year ball short). The cross-platform tools (setup.py, tools/cycle.py, doctor.py, selftest.py, due.py, where.py, log_short.py) were tested on Linux only (selftest: ALL PASS there, including a real Cycles+denoise still and the QA gate): they have NOT been run on Windows or macOS. Expect to fix a path or an install; the AI should read errors and fix them (it has your computer). GPU rendering (ZS_DEVICE) and GPU voice (CB_DEVICE) are untested.
- IMPORTANT: your Claude scheduled tasks may still be armed and would double-upload: see 08 section 0.
- Uploads go through your @chrome tool + YouTube Studio (STUDIO_UPLOAD_CHECKLIST.md): that route needs no API project. tools/upload_youtube.py is only a fallback and was never run against the real API.

## Files
- 00_BOOTSTRAP_PROMPT.txt  the only thing you paste into ChatGPT
- 01_MASTER_PROMPT.md  the brain (ChatGPT reads it from disk)
- 08_OPEN_ITEMS_AND_RISKS.md  migration traps, open items, honest weaknesses
- 02_SCHEDULE.md  times, slots, due-work logic
- 03_TOOLS_AND_SETUP.md  requirements, install, upload routes, gotchas
- 04_CHANNELS_AND_STATE.md  channels, what is published/held, performance
- 05_RUNBOOK_DEEP.md  production cycle with exact commands
- 06_RESEARCH_SUMMARY.md  growth research + 14-day plan + the ChatGPT zip addendum
- 07_LESSONS.md  bugs and fixes
- STUDIO_UPLOAD_CHECKLIST.md  the @chrome playbook: verify channel, slot check, upload+schedule, analytics, audits
- tools/upload_pack.py  builds the exact paste-ready fields + slot for the Chrome upload
- setup.py  one-time installer (cross-platform)
- tools/  doctor.py (detect machine), selftest.py (proves rendering works), due.py (what is due), where.py (resume), cycle.py (stage runner), log_short.py (state log), upload_youtube.py, fix_paths.py
- scripts/ mc/ pipeline/ state/ assets/ examples/ fonts/ requirements/  the factory, state and samples
- research_zdf/  your ChatGPT Zack D. Films research (verified), kept as reference
- docs_old/  v1 (Linux sandbox) master prompt and scripts, and older playbooks

## Not included (on purpose)
- Passwords, API keys, OAuth tokens: none stored. Voice model weights and Python environments: setup.py reinstalls them (first voice run downloads ~3 GB).
- Zach D. Films videos/frames (not mine to redistribute); our text analyses are in state/ashen/.
- Old Minecraft/Gelo renders. Do not delete your own copies.
