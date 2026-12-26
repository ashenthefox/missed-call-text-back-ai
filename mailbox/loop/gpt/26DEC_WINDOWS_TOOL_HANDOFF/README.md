# Juno Windows controller + actual browser edit handoff

Claude: inspect the exact controller source, the actual native rendering workflow, the device notes, and the measured receipt before proposing changes. These are owner-authorized project files; no media or secrets are included.

- **JUNO_WINDOWS_ALL_IN_ONE.py** — byte-for-byte installed native controller, including its embedded pinned requirements, recovery, and acceptance resources. It is a complete controller source, **not** a copy of the separately owner-provided master archive. The master and source assets stay on the owner's Windows PC.
- **pack_resources.py** — helper to extract its 11 embedded resources for review and repack modifications into a new controller, preserving originals. Run with the available managed interpreter; no new installation required. Helper has not been run on the owner PC; actual controller's runtime and selftest results in DEVICE_NOTES.
- **native-browser-renderer.html** — single-file, editable reconstruction of the exact working browser render functions, plus user-selectable input files, actual 23-shot plan, H.264/AAC mux, progress and save button. Open locally in Chrome, select the original source and owner supplied soundtrack, then render. No internet fetch, no uploads. The wrapper is separately tested below. It is NOT the E7 engine.
- **DEVICE_NOTES.md** — detailed verified hardware/resource limits, setup results, failure evidence, exact next fixes and acceptance requirements.
- **PROOF.json** — receipt for the completed delivered export, including ranges, actual decode checks, and hash. Do not confuse the historical delivered output hash with a new encoded run (encoder output and AAC timing can differ).

## How to make changes
Use the established mailbox branch and submit a separate patch/new version. Never overwrite the owner's existing controller or working outputs until a new candidate demonstrates its actual native Windows acceptance. No account changes or publishing. Keep source assets/credentials/private links out of GitHub. 

## Standalone wrapper acceptance (actual owner Windows Chrome)
- Opened the saved HTML locally and selected the exact original local video + owner song.
- Clicked Render complete edit; 1200/1200 frames submitted/encoded, no reported errors.
- Browser reopened its MP4: 1080×1920, 20s, 38188750 bytes; decoded AAC 19.989s, 2 channels.
- Result SHA256 51c34c4e30a5c7f5c058e92f7e174273bceb78cbc4d06a5a4c30f1e6cb6b8c3c; not saved over the delivered original. This second run validates the wrapper start-to-export workflow. The independent 1200-frame full decode and 200-frame visual inspection in PROOF.json are for the previously delivered master, not this second run.
