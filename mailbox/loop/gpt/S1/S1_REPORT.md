# S1 CLOUD formative polarized plug 7-second preview — NOT RELEASE
No external channel action, no upload or schedule. Exact scene only, canonical localize/setup/scene helpers/assembler. Source mailbox a26b5cd099fed21b9c7f634e35616442bd824730, channel-videos 17d0dfd5fe88151f126b9af9af665f3782de9883. Localizer copied479/rewrote31, setup18 PASS and expected missing-example FAIL, Python3.13.5/bpy5.3.0/Torch2.6.0+cpu. Genuine original English Chatterbox CPU model .35/.5/.7 seed7 with retries when measured WER fails; no speed or pitch change.
## Audio attempts
V1 script22 words, line lengths1.85/1.24/2.63/2.07s; all chosen WER0; timeline8.23s FAIL seven-second requirement. Strict alignment26 raw→22 matched low2, rc0, not fallback.
V2 shorter oops/fit: 18 words; end6.88s, strict18/18 low2, but last line 'Flip him. In he goes.' had WER0.2 for all3 attempts. Rejected.
V3 revoice 'Flip him back, he fits.' chosen seed7 once WER0, strict5/5 low0; preserve first3 original PCM 117960 samples bit-identical, fit39360 samples; strict combined18/18 but blind Y/Why and pronged/prong errors, tail0.68s. Rejected.
V4 revoice hook 'Why is one plug blade wider?' chosen seed7 WER0, strict6/6 low0; preserve all other PCM; combined strict18/18 low0, blind18/18 exact, hook1.64s, max pause1.10s FAIL, tail0.34s. Rejected.
V5 one explicitly approved silence-only 0.15s shift of Oops; PCM slices48720/29640/30720/39360 samples identical; starts .05/2.23/3.785/5.46s. Strict18/18, low0, no invalid intervals; blind exact18/18, hook1.62s, max pause0.90s, last6.66s, tail0.34s. Formative voice acceptance, full BAR pace2.70w/s FAIL.
## Visual preflight and physical geometry
Four separate15-frame still sheets rendered and visually inspected; V1 cropped actor/socket, V2 high angle whole actor, V3 lower contact angle obscured blades and early zoom cropped, V4 reverts V2 with delayed zoom, accepted for formative render only.
Arbitrary scene dimensions, not NEMA measurements: wide blade0.52, narrow0.30 height; matching slots0.64 and0.40; transverse blade width0.14, slot0.23. Wrong wide vs narrow interference0.12; actual wrong max tip0.76000005 vs panelfront0.80, clearance0.04; during roll max tip−0.103845, no panel penetration. Correct final root0.34, tip1.74 vs cavity back1.96; shell back0.76 vs panelfront0.80. Whole single plug face attached, no duplicate or live wiring.
Projected full actor bounding box height min40.82%, median42.41%, max53.92%, 210/210 within40–60. Conservative AABB clipped19/210 during rotations (73–76,83–85,174–185); body bottom >749 native safe-area boundary195/210. Final bbox (22.2,214.3)–(511.0,718.7). Native caption cap-height component medians normalized1080:80px at0s,98px4.5s,97px6.5s; cap passes64px, whole phone-safe gate fails. First source frame1→2 MAE0.073/255, frame1→16(0.5s)2.429/255; initial movement too weak.
## Exact production and QA
210/210 unique 540x960 PNGs decoded; 210 JPG copies q96 prepared; Blender wall4m37.396s. Canonical assemble1m24.756s, 420 output frames, decoder broken-pipe AFTER WROTE; independent FFmpeg full decode emitted zero errors. Raw 540×960 H264 AAC 60/1 420 frames 7.000000s 1417035B SHA256 ac08a1933b6e2b013eca989c35e1ef9bc726d85b40a5e520d08158de058fb49a. Raw integrated −15.9LUFS,truepeak−0.7dBFS FAIL, blackframe count0, freezedetect count0 at0.3s. Silence −40dB≥0.25s:1.967891–2.264898 (0.297007),3.368367–3.826145 (0.457778),4.90932–5.488118 (0.578798). None >1.
Authorized separate gain-only −0.9dB, −16.8LUFS/−1.7dBTP; first remux added AAC padding0.011995s, exact7 version atrim7 and -t7 corrects padding alone. Final gain test 1413155B SHA256 a07d2c1dcf07c2989999c6aaede50fec15f23811f762c70a96fd33f924466d60, compressed video stream identical raw and gain SHA256 e72884ffc3d6f2fcafd71d221dc21ebdec11b4fb5cc26cdf40413db7b41a8023. Both stream durations7.000000s,420 frames. Peak passes corrected; loudness within BAR ±1 but not earlier narrower ±0.3. Not release.
Raw judge unchanged: scene_changes0, first_change7.0 FAIL detector, notwithstanding word-anchored physical cameras; first motion0–1s2.52, motion3–7s5.50, overall4.83; longest still0.8s FAIL, still_share0.348. Hook6 words/1.64s PASS, pause0.92s PASS, words/wps17/2.55 FAIL. Final ASR "Flipping back, he fits" vs script "Flip him back, he fits" = word difference; pre-mix blind18/18 exact but assembled audio not strict. Gain judge still17 words, scene/freeze/pace fail, peak passes. No ship.
## Half-second sheet actually viewed (14 frames)
0: face blue plug, both slots, both blade shafts; caption WHY IS ONE overlaps shell.
0.5: same composition, slight motion, WHY IS ONE.
1.0: BLADE label, two blades look similar from above.
1.5: WIDER, same actor, face visible.
2.0: same held WIDER, poor visual change.
2.5: diagonal full actor rolls, caption UPSIDE, blade broad surface becomes visible.
3.0: inverted actor, DOWN, both slots.
3.5: upside-down approach, blades near slots, DOWN.
4.0: OOPS, wide blade against narrow slot, eyes look low; exact stop invisible due camera foreshortening.
4.5: TOO WIDE, actor still blocked, no distinct pressure/contact cue.
5.0: same TOO WIDE, slight expression but long hold.
5.5: FLIP HIM; begins retract for correction.
6.0: diagonal actor rotates, BACK, partially below frame.
6.5: upright happy plug fully approaches/appears seated, HE FITS, captions cover face.
## Verdict
Actual file completed and verified but formative only: BAR G2/G4a/G9/G11 and output transcript fail; raw G10 peak fails corrected by separate gain test. G13 demonstrative before/after occurs but not clearly legible at contact. Red team: opening too similar and inactive; no visual size contrast on blade shafts at top-down angle; face/caption layers compete; camera cuts don't read as information; roll clipping; dim/monochromatic stage; too much wait before roll; wrong contact looks almost inserted; wrong orientation hold static0.8s; output narration error. Do not publish. Parent owns next choice.
