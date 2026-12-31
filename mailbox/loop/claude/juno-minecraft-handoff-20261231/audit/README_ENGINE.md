# Ashen Minecraft production engine — verified source recovery
Audit: 26 December 2026. Windows source: C:\Users\Max\Downloads\Juno\

## Authoritative engine
- MASTER READY/MASTER_25DEC_UPDATE12_COMPLETE.zip: actual file size 1,315,238,264 bytes; ZIP central directory 7,841 entries, opened and inspected.
- MASTER READY/AFTER UPDATE12 05-04 UTC/MASTER: post-master source overlay, commit 8fd324471e99074dbc7658b54331d17071ec7f15. Consult its OVERLAY_MANIFEST.txt; Chrome renamed two .md files to .txt. Never overwrite the baseline blindly.
- Port-24-Dec/Ashen-Minecraft/UPSTREAM_D765_CANDIDATE: later candidate camera jar, native loot, skin/forge guard, lesson routing, 102-shot EDL and explicit local acceptance requirements. Do not apply all static candidates as if already tested. The later upstream MACE_UPSTREAM_1115_NATIVE_HANDOFF.md identifies preferred proven scene logic; local verification still needed.
- Port-24-Dec/Ashen-Minecraft/ASHEN_MC_RECOVERY_MINIMAL_SOURCE_QA.zip: isolated native recovery and evidence, not a standalone full engine.
- Port-24-Dec/MASTER-Recovery/MASTER recovery - 129 exact engine and Minecraft rig source files.zip: older exact source archive, 130 ZIP entries.
- Port-24-Dec/Runtime-Assets: staged binaries/map/skin, recorded checksums. 7 runtime assets totaling 20,755,886 bytes per owner's checksum receipt. Keep originals.
- The separate root UNSTABLE_SMP_EDIT_ENGINE_ALL_IN_ONE(20261222-140150).txt is the Unstable SMP footage-editing engine, not the Ashen real-game cinematography rig.

## Architecture
RUN.py dispatches real game setup, start/own, enter, film, photo, cut, fresh, stop.
mailbox/tools/rig.py prepares a separate installation; Java 21, Minecraft Java 1.21.11, Python 3.10+, FFmpeg, numpy, Pillow, OpenCV, soundfile, scipy. Fabric Loader 0.20.1, Fabric API 0.141.7, VexBot 3.3.55, Sodium 0.8.15, Lithium 0.21.4, FerriteCore 8.2.0.
mailbox/myth/11_film_rig: base client mod + camera capture, game protocol drv.py, navigation nav.py, act.py gameplay, episodes, cut/eng.py and mix.py.
mailbox/myth/14_newest_24_December: newer movement, combat, armor, datapack, narration, cinematics, tests and director/editor scripts; overlay changes sit on top of older rig.
Real picture and native audio are separate raw MKV and 44.1 kHz stereo signed 16-bit .s16, alongside frame event JSONL. Virtual clock enables smooth capture despite slow hardware.
The exact owner-authored world, voices, skin pack, nonmusical sound assets and original reference media live in Juno; this snapshot does not duplicate them. Do not fetch or regenerate protected songs; reuse only authorized originals if needed.

## Snapshot contents and verification
- source/: 254 exact extracted source/guide files from UPDATE12, SHA-256 and byte length verified during transfer.
- windows_overlays/ and recovery_archives/: 96 exact follow-up files from Windows staged overlays and two recovery archives, likewise verified.
- source_sha256.json and overlays_sha256.json: per-file integrity records.
- master_engine_manifest.json: all 3,288 ZIP entries under mailbox/myth and mailbox/tools (includes excluded binary/media).
- windows_inventory.json: 53 observed folders including root, 1,120 files in the recursive inventory. The final 564 files are recovered Octopus frames and are summarized separately.
- python_syntax_audit.json: 212 Python files parsed; zero syntax errors. This does not prove functionality.
- No installation, world edit, game launch, publishing, or live capture was performed. Windows Chrome exposes files but not a native process shell. Existing source/master are unchanged.
- This is a SOURCE snapshot, not a self-contained playable runtime. Full asset archives remain on Windows and must be accessed when staging the engine. Do not represent it as a complete transferable runtime or new tested video.
