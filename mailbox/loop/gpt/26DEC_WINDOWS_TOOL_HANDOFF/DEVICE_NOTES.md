# Windows device and failure notes — 26 Dec 2026

## Verified native device
- Windows x64; 8 logical cores. Controller affinity readback: 4/8, cores 0–3, mask 0xf. Child native processes inherit that affinity. Browser-based fallback ran in Chrome, not in this process, so its affinity was not measured/capped.
- Total RAM 7.9 GiB; around 2.0–2.2 GiB available during setup. No configured RAM/GPU cap. Treat resource pressure seriously: native work must preserve responsiveness. Prior device inspection identified an Intel UHD 620; current native GPU probe did not complete, so do not claim verified production GPU acceleration.
- Free staging disk fell from ~26.6 GiB before install to ~15.1 GiB during model work, then ~19.7 GiB after bootstrap. Last dashboard reading 19.6 GiB (controller subsequently disconnected); measure fresh before any large staging.
- Owner workspace is `%USERPROFILE%\Downloads\Juno`. Actual Windows runtime is `03_WORK\JUNO_NATIVE_RUNTIME_26DEC`; original master archive in `MASTER READY`. No admin, no registry setup, no security bypass, no public listener. Use CMD, not PowerShell or an assumed system Python. A portable uv launcher already installed managed CPython 3.13.5 and 3.12.16. Do not reinstall or overwrite without verifying the existing files.
- Native dashboard localhost port 8765; session/csrf secrets are generated at launch and must remain local. Do not publish any session data.
- Chrome's ability to decode and encode the tested H.264 source was proven by the complete 1080×1920 export. AAC MediaRecorder in fragmented MP4 was supported; WebCodecs AudioEncoder AAC support was false. Hardware-preferred VideoEncoder was used; actual acceleration backend not measured. 
- Original edit source was 1280×720, 60 fps, 2,567,683,897 bytes, 8573.57 seconds, 514411 video samples. Output 1080×1920 is upscale/crop, **not** native 1080 source.

## Native controller setup: real observed outcomes
Original controller source: 245,472 UTF-8 bytes, SHA256 `0b58d1c1bb14df016e4382a35be97b906c6d038099ebfa18f2a4cf2e7d3fe39b`.
Owner master: 7,841/7,841 files SHA-verified and extracted, 1,405,848,642 extracted bytes.
FFmpeg official pinned 9.1 archive verified; first run failed `Executable not found: ffmpeg`. Exact known portable ffmpeg.exe and ffprobe.exe were copied into launch CWD (no security changes); executable startup then passed. Original native subprocess executable resolution still needs a robust Windows fix.
- Blender 5.3.0, OpenCV 5.1.0 import PASS.
- Edit environment OpenCV 5.1.0, librosa 1.0.1, numpy 2.3.5 import PASS.
- Torch 2.6.0+cpu, Chatterbox and faster-whisper import PASS.
- Five voice-weight files, 3,191,966,992 bytes hash verified; voice/whisper acceptance commands progressed past execution. The selftest explicitly reports Chatterbox/faster-whisper/Torch imports PASS.
- Master integrity `INTEGRITY RESULT: OK`.
- Native short selftest returned **2 FAIL**, final dashboard was SETUP REQUIRED: `FAIL ffmpeg on PATH -> install ffmpeg`; `FAIL Cycles still rendered (denoise on)`, relative `assets/ph/dikhololo_night_1k.hdr` could not be read.
- **New verified diagnostic:** that HDR is actually present at `ChannelWork/shorts/shorts_export/assets/ph/dikhololo_night_1k.hdr`, 1,745,132 bytes. The controller calls this selftest without an explicit working directory, while the command prompt was launched from `00_START_HERE`. Wrong CWD is the leading explanation; confirm with a scoped rerun at `cwd=X`, not a blind re-download.
- Last dashboard check reported DISCONNECTED after the edit went through the independent browser route. No process continues just because a dashboard was open.

## Claude: priority engineering problems to repair
1. Resolve every executable via verified absolute path. Set case-normalized child PATH, and test shutil.which + nested FFmpeg launches in the exact child environment. Use correct lane working directories, especially X for Shorts. Re-run the genuine selftest with the existing verified HDR, retain its actual output. Do not alter QA criteria or disable Windows security.
2. Separate lane readiness: E7 edit must not depend on TTS weight installation, Blender's unrelated scene selftest, or Minecraft setup. Keep a hard lane-specific acceptance gate.
3. Add a narrow per-job local-source and local-song selection, with sizes and hashes, scoped to Juno and safe filenames. The current edit setup copies **every** media file, can exceed disk, and its go wrapper cannot pass the owner's specific approved --song, --watermark, --chorus flags. AV edit selection should be explicit; no arbitrary shell or unsafe wildcard. Avoid full-archive media copies where verified safe hard links or scoped references are supported.
4. Support the actual E7 visual review and correction loop (full/shot/final sheets, exact file receipts, approved-clip preservation, no silent threshold lowering or no-eyes certification). No draft deliveries; complete full export plus QA.
5. Persist each lane's state, source receipt, logs, frame ranges, and verified outputs under Juno; resume only from matching files, not stale session state. Retain original archives. Respect half-CPU native affinity and disk guards, use GPU only after genuine production tests; do not fabricate availability.
6. Do not turn the local controller into a general remote shell. Keep loopback, strict origins, CSRF, allowed commands, no publishing, no administrative actions. User explicitly requested local tools with CMD; do not create an account, purchase, publish, or delete anything.
7. Browser-tool improvement: generic MP4 indexing across timescales/edit lists, safe AAC fragment muxing, tested source selection, exact beat detection, per-shot visual QA, final full decode independent of renderer, proper source and render provenance. Current reproduced wrapper deliberately restricts to exact tested source shape and hard-coded 1200-frame duration. Do not market it as E7.

## Completed edit
Independent browser render: 23 clips, 20s, 1080x1920, 60 fps, H.264, stereo AAC. 1,200/1,200 frames decoded, zero black frames, zero detected identical-frame runs, black bar max pixel 3/255, 200 final visual frames reviewed. 858 whole-source sparse samples; 1,391 successful dense samples of 1,392 attempted. Original local soundtrack used; no external music fetched. Measured actual file SHA256 and size in PROOF.json. Full file is local to owner; this handoff contains source/notes only, no source footage, music, exported video, personal chat, credentials, or private links. No E7 certificate claimed.
