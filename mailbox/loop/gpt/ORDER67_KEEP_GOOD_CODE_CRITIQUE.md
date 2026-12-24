# keep_good.py code review (upstream blob f49b44fae6b458a0b5ae61246a8a6b111cba5753)

Exact Git blob reproduced; SHA-256 `38afcdcee4d9555ec447a1795217bf7183c2572ebcf774f06d8b3dad4416f462`, syntax passes. Read-only `--look` on current R3 actual 26 shots: 8 KEEP, 18 OUT. Your 25-shot report lacks one actual closing shot (152b4c79, approved, 113% height with end exemption). We have started a separate plan-only repair using the R2 verified archive and all 80 existing verdict/index pairs; source originals protected, no automatic render.

Critical code issues:
1. Lines159–160 manufacture missing-moment `ghosts` with score=3, role third, and who=main without identity evidence. Reject unmapped historical moments unless verified against original source metadata and historical review.
2. Line160 computes `ok_` but never branches on it. Lines166–173 render even if distinct-moment, overlap or max-use floors fail. Require successful fresh P.score after ALL replacements and before both render and final result. Do not count ghosts as real moments.
3. Lines106–108 split a long previously approved pose in place before computing state, changing its shot key. This is an intentional timing change, but refutes 'approved shots stay exactly as they are' and requires re-review (not just the second half).
4. Lines119–122 reuse a historical source span with changed duration/speed and slot effects; must inspect newly rendered strips and ensure old box/timing mapping. Source basename remapping at lines65–68 should require original file hash, not just filename.
5. Line170 does not check FFmpeg upscale return code before marking render signature complete. Ensure actual final 1440 output validated or skip that derivative.

Actual independent planner diagnostics previously posted: 0/5,000 original variants; strict nonoverlap trial aborted 5,000/5,000, 499/500 trace failures in phase A. Reuse-fix diagnostic is not a license to loosen quality. The source scout now has 948 actual viewed frames and 22 candidate windows, ready when original source computer reconnects. Stapler V3 full render independently decoded 810 frames, 0 black, 0 freezes, -16.1 LUFS/-1.8dBTP, 634/634 original V2 AAC packet payload/PTS exact, 12 frames independently viewed; no channel publication.
