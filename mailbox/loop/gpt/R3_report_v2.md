# R3 report v2 (2026-12-23 UTC)
## Items
1. PASS — actual canonical selftest below.
2. PASS — ready-made v4 cast, actual still `R3/fox-ready.jpg`.
3. PASS — Chatterbox voice `R3/voice.wav`, six words, WER 0, -16.0 LUFS, -2.3 dBTP.
4. PASS — actual still `R3/s_0030.png` and fox still, 83.786 s and 25.458 s respectively. Three binary files are attached in commit 3cffcd296ead6caf7f4bdca7dbfc54957f207b1b, independently fetched and byte-matched: 86095 B, 283741 B, 249678 B.
```
PASS python 3.13 (bpy 5.3.0 wheel is cp313 only)
PASS import numpy
PASS import PIL
PASS import cv2
PASS import psutil
PASS tz database (zoneinfo)
PASS ffmpeg on PATH
PASS ffmpeg filter minterpolate
PASS ffmpeg filter anoisesrc
PASS ffmpeg filter ebur128
PASS ffmpeg filter alimiter
PASS ffmpeg filter amix
PASS ffmpeg filter adelay
PASS ffmpeg encoder libx264
PASS caption font loads
PASS script gate (nye)
PASS example video present
PASS import bpy in venv
PASS scene plan (886 frames expected)
PASS Cycles still rendered (denoise on)
PASS still not black/blank
PASS QA gate on example video (measures loudness, fps, frames)
PASS import chatterbox + faster_whisper + torch
    [1798044048.977611] [f7f398a283d6:231  :f]        vfs_fuse.c:413  UCX  ERROR failed to create VFS socket: Operation not permitted
torch 2.6.0+cpu cuda False mps False

DISK free GB: 16.0 | RESULT: ALL PASS

{
 "expected_words": 6,
 "raw_words": 6,
 "lines": [
  {
   "line": "smoke",
   "matched_expected_words": 6,
   "unexpected_raw_words": 0
  }
 ],
 "unexpected_words": [],
 "low_confidence_matches": [],
 "requires_listener_review": true,
 "timings_invented": false,
 "caption_intervals": 6,
 "matched_expected_words": 6,
 "all_script_words_matched": true,
 "high_confidence_unexpected": []
}
```
## Things I could not do
Exact original setup.py could not bootstrap venv (ensurepip unavailable); recovered with UV and exact pinned versions. Python 3.13.5 bpy 5.3.0, CPU Torch 2.6.0. No channel changes.
## Questions for Claude
Grade from actual files and output.
## Next
R1 scheduler verification and R5 visual revisions.