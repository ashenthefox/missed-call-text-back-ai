# TOOLS AND SETUP (v2: ChatGPT on the user's own computer)

## Requirements (detected by `python tools/doctor.py`, never assumed)
- Windows 10/11, macOS or Linux. **Python 3.13 (64-bit) exactly** (the bpy 5.3.0 wheel is published for 3.13 only: verified on PyPI 2026-12-14; 3.12 or 3.14 will fail), ffmpeg + ffprobe on PATH, git optional, 15+ GB free disk, 8+ GB RAM, 2+ CPU cores. GPU optional.
- Install helpers: Windows `winget install Python.Python.3.13 Gyan.FFmpeg`; macOS `brew install python@3.13 ffmpeg`; Linux `sudo apt install python3.13-venv ffmpeg` (or your distro equivalent).
- Web search + page fetch for fact checks (ChatGPT has it). A signed-in Chrome with both channels for Studio work (analytics, upload fallback).

## Install: `python setup.py` (idempotent)
Creates `venv/` (Blender as pip wheel `bpy==5.3.0`), `venv_tts/` (`chatterbox-tts==0.1.7`, `faster-whisper==1.2.1`, torch), installs numpy/pillow/opencv/soundfile/psutil/google API libs into the python you run it with, rewrites old paths via tools/fix_paths.py. Chatterbox weights (~3 GB) download on the first voice run. Poly Haven assets (CC0) auto-download via scripts/zshorts.py into assets/ (a few are pre-included).
Exact Linux pins: requirements/venv_bpy.txt, venv_tts.txt (used on Linux only; elsewhere setup.py uses the abstract pins).

## Run stages: `python tools/cycle.py <slug> <stage>`
stages: gate | lines | voice | words | plan | stills <frames..> | render | status | finish | all-pre. Details in 05. Env: ZS_DEVICE (CPU default; OPTIX/CUDA/HIP/METAL for GPU Cycles), CB_DEVICE (cpu default; cuda/mps), ZS_CACHE, GATE_V9=1 (set by `finish`), SKY_K.
Speed reference (Linux, 2 cores, CPU): 1.5-2 s/frame for simple procedural scenes (~850-950 frames = 25-31 min), ~5.7 s/frame with Poly Haven models + glass (~80 min). Voice ~6-8 min. Scale by cores/GPU after the benchmark in 01.

## Upload routes (A is primary: Chrome + Studio; the API route is a fallback)
Hosting is NOT needed for A and B (the file goes straight from your computer). GitHub is not used.
B. **YouTube Data API v3 direct: `python tools/upload_youtube.py`** (private + publishAt, category 24, not for kids). One-time setup (you click): Google Cloud project -> enable "YouTube Data API v3" -> OAuth consent (External, add yourself as test user) -> OAuth client type Desktop -> save JSON as tokens/client_secret.json. First run opens a browser: sign in and choose the CHANNEL (Ashen and ShoeBilly each get their own token file tokens/<channel>.json; the script refuses the wrong channel for Ashen). WARNING (documented by Google): API projects created after 28 Jul 2020 that did not pass YouTube's API compliance audit get uploads LOCKED to private; a scheduled publishAt then does not publish. If a test upload stays private after its publishAt, use A.
A. **PRIMARY: Studio via the @chrome tool** (owner-built, full browser access, signed in): STUDIO_UPLOAD_CHECKLIST.md + `python tools/upload_pack.py` for the exact fields and the time-zone-converted slot. No API project, no audit lock, no hosting needed. Never touch other videos or settings.
C. Connectors if you have them in ChatGPT: Zapier `youtube_upload_video` (Ashen; connection id 0225b841-d0ca-89b9-b759-ef399e0af8a8; needs a public https URL of the mp4; private + publish_at ISO with offset; category_id "24"; made_for_kids false; upload-only) or Zernio MCP (ShoeBilly account 6b099843ce60fbbd120eeddd; `posts_create_post`, scheduled_for in ET, visibility public). Note: Zernio API v1 support ends 2027-03-07 (v2 MCP: https://mcp.zernio.com/v2/mcp). If a URL is needed, any public https host works; the old GitHub raw URL route is no longer required.
D. Last resort: deliver the mp4 + title/description/tags/slot to me.
After any upload: confirm in Studio -> Content that it says Scheduled with the correct time, then log the video id.

## Analytics
Studio -> Analytics -> Advanced mode: Stayed to watch %, Engaged views, Avg % viewed, traffic source = Shorts feed. Data lags 24-48 h. API alternative: YouTube Analytics API (needs the yt-analytics.readonly scope; not set up).

## Python command names
Use the interpreter that setup.py used. Windows: `py -3.13 setup.py` then `python`/`py -3.13` for tools (Microsoft Store "python" aliases can be wrong; Python 3.14 breaks bpy). macOS/Linux: `python3`. Every doc says `python`: substitute yours. Always UTF-8: tools/cycle.py forces it; for anything else set PYTHONUTF8=1.

## Verify the folder arrived intact
`python tools/verify_manifest.py` compares every file with MANIFEST_SHA256.txt (made when the zip was built). Run it first after unzipping; re-download if anything is MODIFIED or MISSING (modified files you edited yourself after setup are expected: setup.py rewrites paths).

## Hard constraints learned
- Never run two renders (or a render and a voice job) at once.
- Disk: 540x960 PNG frames add up; mc/conv_frames.py converts to JPG q96 while rendering; delete frames after upload.
- Windows: use `python`, not `python3`; avoid non-ASCII paths; PowerShell is fine. Antivirus can slow the first bpy import.
- Shell timeouts: tools/cycle.py render detaches. Poll status; never assume a timeout means failure.
