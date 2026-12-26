# Juno V10 verification

Windows acceptance and all four finished films remain pending. This release contains code, tests and a summary. No production assets, personal paths, source inventory or private logs are included.

Run from this directory with Python 3.11+, Pillow, FFmpeg and ffprobe.

    python test_section9.py
    python p0_tests.py JUNO_V10.py
    python compare.py ../JUNO_V9_P0/JUNO_V9.py

Linux results from the release controller

- 9 section 9 tests and 14 P0 tests passed. Routing tests use fixtures. The native platform test checks that Linux cannot report Windows success.
- The 21-second synthetic clip failed the original duration check and passed both configured profiles. A 1,050-frame reference yielded opening frames 0–419 and ending frames 990–1049.
- Blender rendered 16 stills from a reference timing fixture. One shot had clipped lettering. This example did not receive production approval.
- The fox runner validated a 13-shot, 666-frame plan. A separate single-frame 720×1280 animation test resumed without rewriting that frame. Full fox export remains unverified.
- Minecraft dispatch with synthetic test modules reproduced a loudness JSON error and passed after the working-copy fix. The test export decoded as 240 frames at 1280×720. No gameplay was filmed.
- The legacy V3 mock still expects a ready signal with missing evidence. That assertion failed. The newer simulation checks for a block and passed.
- The four-launch native Windows test requires the full local master and adequate disk space. The recovered Linux subset lacked 683 manifest entries and did not meet the 20 GiB Shorts requirement.

Integration scripts require the localized owner engines and render environment. Pass shorts_export to object_check.py, fox_kit to fox_check.py, rig.py to rig_check.py, and shorts_export plus a local 1080×1920 60 fps reference to real_checks.py. Keep generated diagnostic files private.
