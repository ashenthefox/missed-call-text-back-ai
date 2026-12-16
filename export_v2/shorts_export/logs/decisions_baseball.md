# Decision log - Ashen short "baseball" (slot 2026-12-18 18:30 ET)

## 1. Channel and slot
- Ashen scheduled: 12-15 Christmas lights, 12-16 New Year ball, 12-17 spray can -> next free slot 12-18 (user confirmed 12-17 shows Scheduled in Studio).
## 2. Topic
- Shortlist from idea bank (all score 19-20): baseball stitches (A01), propane smell (A37), snooze nine minutes (A36), birds on wires (A35), YKK zippers (A26), Slinky (A25).
- REJECTED birds on wires: needs an animal model. REJECTED zippers/Slinky: complex mechanics/physics, not buildable procedurally in the time. REJECTED snooze: needs a clock; keep one clock idea for later.
- PICKED baseball: hero = sphere + parametric seam curve + 216 small stitches (procedural), number 108 is the visual hook, verifiable.
- Verification (2+ independent sources): Wikipedia Baseball (ball): 108 stitches, two saddle-shaped pieces, stitching affects drag/trajectory; Baseball-Reference Bullpen: 108 stitches, red waxed cotton; Rawlings MLB Official Game Ball listing: 108 red stitches; Hibbett: all baseballs stitched by hand because no machine fits the spherical shape; waxpackgods/Alibaba: 108 double stitches = 216 individual stitches.
- Hedge: cheaper balls vary (88-108 stitches in one table) -> hook says "a major league baseball", not "every baseball". Claim "raised seams affect flight" kept general (drag), no pitch-physics claims.
- Script gate run 1: FAIL pivot landed ~4.5 s (needs 4.5-7.2, borderline). Fix: lengthen the HOOK by 3 words (+'on its cover'), not the pivot sentence.
- Script gate run 2: PASS (85 words, hook 16, pivot ~5.5 s, 3-gram overlap 2.4%).
- Voice run 1: line b2 returned WER 0.143 (Whisper heard the homophone 'sew' wrong). Rule is zero word errors -> reworded 'sew' to 'handle' (avoid homophones/ambiguous words in scripts) and regenerated the voice.
- Voice run 2: all 6 lines WER 0.0 on the first attempt, 27.15 s. Settings: Chatterbox default, exaggeration 0.35, cfg 0.5, temp 0.7, seed 7.

## Stills test (15 shots + text shots)
- Hero ball fills 40-60% of frame in all shots; stitches, gold/cyan double-stitch reveal and air streaks read well.
- FAIL 1: number text fixed at world x=0 drifted off-centre/clipped as cameras orbit. Fix: place each text along the camera->ball line, facing the camera, using the camera position at text time +10 frames (inside the shot it will live in, not the one before the cut).
- FAIL 2: text too big (0.75 units) covered the ball. Fix: 0.40 for numbers, 0.12-0.26 for words. Navy text for contrast on the white ball (gold/white vanished).
- Rule: a 3D text object must be re-placed per shot; never hard-code world x.

## Finish + QA
- Render died once when the background session ended; resume re-rendered frames because the converter had replaced PNGs with JPGs. Fix: render the missing range directly (anim ... 798 840). Rule: resume by explicit frame range.
- FOUND PIPELINE BUG: whip cuts showed black bars (20 black frames here, 18 on spray short). Fix in assemble60b_jpg.py: mirror-pad and crop instead of translate. Black frames now 0.
- Gate peak -1.3 -> remux -0.7 dB: -16.6 LUFS, peak -1.9. freeze 0. Transcript matches script word for word. GATE_V9 all PASS.
- Known flaws: "108" text clipped on the closest shot; brief mirrored edge during whip frames.
- Uploaded: id 9LMs18ZtFGc, private, scheduled 2026-12-18 18:30 ET.
