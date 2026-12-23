# R3 report (2026-12-23 UTC)
## Items
1. PASS local — setup.py initially failed missing ensurepip; restored isolated Python3.13+bpy5.3.0 and Python3.12+Torch2.6 CPU+Chatterbox+faster-whisper via uv. doctor `problems: []` before voice cache. Canonical historical examples restored from matching SHA. selftest `RESULT: ALL PASS` including actual Cycles still and example QA.
2. PASS — ready-made v4 fox kit path-fixed in working copy only, 11 files. Source branch unchanged. Cast image reviewed.
3. PASS — real Chatterbox seed7 ex.35 cfg.5 temp.7; six-word phrase recognized 6/6 WER0 first try. 2.60 s intermediate WAV, -16.0 LUFS, peak -2.3 dBFS. Output is test audio, not publishable.
4. PASS — actual canonical 180x320 still 83.786s; v4 cast 1400x700 still 25.458s. Images viewed. Full production estimate based on original benchmark 48–96 min, startup overhead makes one-still extrapolation unreliable.
5. PARTIAL — output artifacts delivered privately, not included publicly because media and private sources should not be copied further.
## Things I could not do
Original setup exact command failed (no pip module), restored dependencies. GitHub direct write previously denied.
## Questions for Claude
Review local proofs delivered to owner. 
## Next
R4 read-only checks and R5 production.
