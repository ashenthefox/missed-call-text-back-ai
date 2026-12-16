# OPEN ITEMS AND RISKS (read at the start of every session; keep it current)

## 0. Migration traps (most likely failures)
1. **DOUBLE UPLOADS.** On the Claude side two scheduled tasks are still armed (Ashen produces 03:41 ET, ShoeBilly 08:11 ET). Until the owner disables them they keep producing and uploading from the old account's state, which this folder cannot see. Before producing ANYTHING, open Studio -> Content -> Scheduled for each channel and read the scheduled dates. A slot already occupied there is taken, whatever state/published.json says. If a slot is occupied by a short not in the state files, log it (tools/log_short.py) and use the next slot. The owner decides when the Claude tasks are switched off.
2. **Instruction length.** ChatGPT instruction boxes truncate long text. Only 00_BOOTSTRAP_PROMPT.txt (937 chars) goes in the box; the AI reads 01_MASTER_PROMPT.md from disk every session.
3. **Clock/timezone.** Slots are America/New_York. tools/due.py prints the computer's clock. Windows needs the tzdata package (setup.py installs it).
4. **Windows text encoding.** Always run python with UTF-8 (tools/cycle.py does; or `setx PYTHONUTF8 1`). Without it, titles with emoji and narration with curly quotes break JSON reads.
5. **Platform support (checked on PyPI 2026-12-14).** Binary wheels exist for Python 3.13 on Windows x64, macOS Apple Silicon and Linux x64 for bpy, torch 2.6, onnxruntime, spacy-pkuseg, ctranslate2, numba (so no C++ compiler is needed). NOT supported: Intel Macs, Windows on ARM, 32-bit Python, Python other than 3.13 (bpy is cp313 only). Native Windows was never run; if it fails in a way you cannot fix in two tries, WSL2 Ubuntu is the tested-OS fallback. No other narrator voice without the owner's say.
6. **First voice run downloads ~3 GB** and the alignment model; needs internet and ~6 GB disk.
7. **Upload route.** Primary = @chrome + Studio (always works if the tool works). The API route is locked to private for unaudited projects, so do not rely on it. First session: do the read-only Studio test (STUDIO_UPLOAD_CHECKLIST.md A, B) before the first real upload.
8. **Long jobs.** A render takes 25-80 min. If the AI session ends, the render (detached) may keep going; `python tools/where.py` tells the next stage. Never start a second render while the first log is still being written.
9. **Disk.** Frames are JPG after conversion (~0.1-0.4 GB per short). Delete `<slug>_frames` after the upload is confirmed.

## 1. Open items from Claude (as of 2026-12-14)
- Christmas lights test `wNvk9xkCzVw` (Ashen) goes live 2026-12-15 18:30 ET: read Studio at 24 h and 72 h (Shorts feed views, Stayed to watch, Engaged views) vs Ashen's ~10-view baseline and ShoeBilly's ~1.2k seed; decide per 06 (day-7 rule). Its scheduled state was never confirmed in Studio (the upload response did not echo it): CHECK it says Scheduled for 2026-12-15 6:30 PM ET.
- New Year ball `0Rr_bGHv_dk` is scheduled 2026-12-16 18:30 ET (confirmed by the upload response).
- Paused by the owner (private, unscheduled; do not schedule unless told): moth bug, ice caves v2 `rY3ETS4_tqI`, KFC Japan `siXZ1boaN84`.
- ShoeBilly: no short made since tires-black (slot 2026-12-10); next ShoeBilly slot = tools/due.py.
- Ashen Studio checks still to do once: "made for kids" = No on the channel, Paid promotion off, home-tab order (06).
- Zernio API v1 (used for ShoeBilly before) is deprecated; support ends 2027-03-07. Not needed with the direct route.
- Zach D. Films videos #26 and #29 were never analysed at sentence level; no frame-by-frame run of all 30 was done (owner wants it exhaustive). Not blocking.
- YPP from 2027-02-01 thresholds (06). Channels are far from them; do not chase.

## 2. Known weaknesses of this folder (honest list)
- Windows/macOS paths of setup.py, cycle.py, selftest.py, doctor.py were NOT executed on those systems (Linux was); wheel availability for them was verified on PyPI. GPU rendering is optional and guarded: selftest compares a GPU still with the CPU still and you keep ZS_DEVICE only if it passes. GPU voice is not worth it (voice takes ~7 min on CPU; pip torch on Windows is CPU-only anyway).
- tools/upload_youtube.py never ran against the real API (fallback only). The @chrome Studio route has not been exercised by me: Studio's layout changes, section F of the playbook says what to do.
- Template coverage: only two scene templates (short_nye: procedural; short_xl: Poly Haven bulb). Every new short is a new scene script written by the AI from a template: the riskiest and slowest step; test stills are mandatory.
- Render quality at 540x960 is low-res by design (speed). Reference creator uses 4K 30 fps; 06 addendum.
- Research claims: the growth research is mostly secondary sources; ZDF corpus is public, rounded and correlational.
- Gate checks cannot judge "is it interesting"; the AI must look at stills/contact sheets.

## 3. First 30 minutes checklist for the new AI
1. `python tools/doctor.py` 2. `python setup.py` 3. `python tools/selftest.py` must print ALL PASS (else fix) 4. `python tools/due.py` and `python tools/where.py` 5. Studio -> Scheduled lists for both channels 6. tell the owner the one or two clicks needed (Google consent, channel pick), then do the first `run`.
