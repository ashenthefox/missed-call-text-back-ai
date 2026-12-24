# TE report v2 (CLOUD lane B, 2026-12-24)
E1 PASS: upstream ops 17d0dfd5, mailbox 4ad9d83. localize output: copied 479 files, rewrote paths in 30. Fresh engine folder and project-local environments; no Windows claims. Deliberate failure fixture produced "S1 half=False try0 rc=1 left=6 t=0", "STUCK S1", "FAILED S1"; runner exit 1, fixture gate exit 0. FOX_SCRIPT verified.
E2 PASS to T0's expected result: setup rc0, 2m21s; scipy rc0; doctor rc0; selftest rc1 with exactly expected example-video failure. Pinned numpy1.26.4 conflict reproduced; fallback installed required dependencies. Raw:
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
FAIL example video present
PASS import bpy in venv
PASS import chatterbox + faster_whisper + torch
torch 2.6.0+cpu cuda False mps False
DISK free GB: 11.7 | RESULT: 1 FAIL
E3 PASS: STEP=6 exact reference render 115/115 expected frames, 18 shots rc0, missing=[], extra=[], invalid=[]; 141.575s render. First assembly failed JSONDecodeError: Extra data in finish.py line106 because FFmpeg7.1.6 appends summary after loudnorm JSON. Localized-only one-line change json.loads(r[r.rindex("{"):r.rindex("}") + 1]); no picture/audio setting change. Retry rc0 in 100.030s. ffprobe H264 1080x1920 60/1, 1284 frames, AAC 1005 frames, 21.400000s, 11263704 bytes. Preview SHA256 ca2065e9019166a262089a7efd48cc26cfaaa00c1a8cc56b36188b08c684a588. Reference sheet actual (attached T/E3_actual_sheet.jpg) SHA256 abb1a7f2df8d5e7bbafeec13cf62e289d2dd1f0dd4dd2ec11a8b1e47cc749cb3, 88959 bytes, 1296x768. All 11 genuine tiles individually viewed; final grid cell blank by tile layout, not a video frame. Actual reference overall RGB MAE 0.990/255, per-tile MAE 1.066,0.859,0.851,1.531,0.933,1.044,1.009,1.350,1.195,0.930,1.105,0.007. Root independently restored sheet from private Library, verified exact SHA, viewed it. Sparse preview is not a release master. Root did not run second concurrent renderer. All evidence private logs also returned to owner.
NEXT: S2 soda baseline gate and lines pass; published source comparison separately measured. Original Chatterbox local model download retry in progress, no substitution. Windows remains blocked. No channel changes.