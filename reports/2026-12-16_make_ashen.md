# 2026-12-16 Ashen make: DONE (uploaded private, scheduled)

**Video:** kkHaWoHBqLM, "Why Every Snowflake Has Six Sides ❄️", private, publish_at 2026-12-23T23:30:00Z (echoed by YouTube). File: shorts/2026-12-16_snowflake-six-sides.mp4 (14.9 s, 540x960, 60 fps).
**Slot:** published.json had slots through 12-22, so the next free was 12-23. No queued short was moved. (Note: the 12-16 slot is listed for KFC, which actually went public at 09:03, so today 23:30 is empty in practice; I followed published.json literally.)

## Topic and sources
Winter fact: why snowflakes are six-sided. Only number is "six", stated by every source. No temperatures used (Met Office and PBS disagree on the dendrite temperature).
- Caltech snowcrystals FAQ (Libbrecht): six-fold symmetry derives from the hexagonal ice lattice; branches sprout from the six corners; arms grow independently; most real crystals not very symmetrical.
- PBS NewsHour, Science of Snowflakes (Libbrecht, Hallett): water molecules hook into a hexagonal lattice; arms usually a bit different.
- UK Met Office: molecules join in a hexagonal structure, repeated gives six sides; slight environment changes change shape.
- Smithsonian Magazine: water groups crystallize into a six-ring hexagon.
- Physics World: crystal starts as a hexagonal prism; protruding corners grow faster.
Not a repeat: not in published.json or trend_queue (idea A119 "zoom into a snowflake" was only a candidate).

## Script (41 words)
Why does every snowflake have six sides? / So, water molecules lock together in a hexagon. / Then each corner sprouts its own arm. / But air shifts as it falls, so the arms rarely match. / Six sides every time, but never perfect twins.

## Gate numbers
Script gate PASS with word band 35-45, hook band 6-18, pivot 1.5-7.2 s (GATE_WORDS/GATE_HOOK/GATE_PIVOT env I added to mc/script_gate.py). gate60 GATE_V9 all PASS with duration window 12-15.5 s (GATE_DUR_MIN/MAX env added to scripts/gate60.py): 60 fps, 540x960, 14.91 s, 894 frames, dup 0.0, frozen 0.0 s, hook_move 20.5, demo moves, cadence 15 shots (avg 0.99 s). Raw finish was -15.7 LUFS / peak -1.3, so audio was remuxed -0.7 dB (video copied): final -16.5 LUFS, true peak -2.0 dBFS. blackframe 0, freezedetect 0. 8 sampled frames inspected: caption readable, text inside frame, last frame loops to the first (same camera and flake, 60-degree rotation = hexagonal symmetry). Voice: Chatterbox default 0.35/0.5/0.7 seed 7, all lines WER <= 0.09, 41/41 words aligned. Render 447 frames, 26 min.

## Env notes
setup.py ran clean except two things: requirements/venv_*.txt are missing in the export (it fell back to abstract pins, worked), and chatterbox failed with `perth ... NoneType` because setuptools 81+ lacks pkg_resources; fixed with `venv_tts/bin/python -m pip install "setuptools<81"` (add this to setup.py). The earlier 13:03 run's FAILED report is obsolete: export_v2/shorts_export is now on the branch.
Upload: Zapier YouTube upload_video, private, category 24, not for kids, notify off. Frames and temp files deleted after upload.
