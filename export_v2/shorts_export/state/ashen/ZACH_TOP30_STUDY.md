# Zach D. Films all-time top 30: per-video study (2026-12-13)
Method: every video decoded; optical-flow camera analysis (cuts, zoom-in/out, whips), 12-frame mosaics looked at, 6-colour k-means palette, subject mask centroid/fill/balance, whisper word timings, band-split sound-hit timing. Blind to stems (cannot separate music from voice), so sound claims are about detected transients only.

## Per video (cuts / punch-zooms / what it does)
01 Stitches (31 s, 0 cuts): one macro leg wound on sky-blue; slow push-ins at 1.4 s and 14 s; pull-back at 24-28 s to the whole healed leg walking = resolved wide ending. Palette skin browns + blue sliver.
02 Splinter (30 s, 4 cuts): frame 1 grey wood macro, whip cut at 0.7 s into saturated blue + finger; punch zooms 0.7 and 1.2 s; 6 s skin cross-section with sky strip above; infection = red lump + yellow dots + blue sparks (colour-coded cause); returns to the finger at the end.
03 McFlurry spoon (23 s, 8 cuts): only one with a live host (9 s) + real hands; cuts to clean CG cup on white at 17 s; muted palette (sat 0.31).
04 Blood vessels (39 s, 9 cuts): human + vessel figure on a football field with the brand painted on the turf; vessels unravel across a globe, ends in space (scale escalation gag); punch zoom 6.0 s (strength 3.1).
05 Armor vs bullet (29 s, 3 cuts): slow-motion bullet; red glow ripple on the hit zone (highlight on the object only); logo printed on armor; 7 zoom-ins, punch at 2.0 and 21.4 s.
06 Toenails (29 s, 9 cuts): crowd on pier -> ocean -> underwater -> toenail island next to Central Park (size reference by comparison); teal/blue.
07 Firing squad (27 s, 2 cuts): desert beige + sky; slow-mo bullets; 10 zoom-ins, mostly slow pushes; low saturation 0.25.
08 Blown vein (30 s, 0 cuts): anatomy cutaway, red/blue vessels on sky blue; subject fills 87% of frame (highest); one slow push 1-5 s; ends on the arm with the syringe.
09 AGT magic trick (33 s, 16 cuts): the only live-footage video (dark, sat 0.46 val 0.27); rewind icon graphic at 15 s; cut-heavy.
10 Candy ammo (35 s, 33 cuts): snow-white world, story with characters, close-ups of faces; most cut-heavy; punch at 0-4 s.
11 Bone graft (32 s, 0 cuts): white/pink dental macro, implant screw; calm, clean, zero cuts, 2 pull-backs.
12 Table saw (30 s, 4 cuts): warm wood on bright; the only on-screen warning text "DO NOT ATTEMPT" (small, italic, top); whip at 6.5 s into industrial black close-up.
14 Uvula (31 s, 4 cuts): mouth macro; tiny man with punching bag inside the throat (humour via scale); live host at 30 s; punch at 0.1 s (3.2).
15 Indestructible sword (46 s, 34 cuts): sky-blue/green landscape; escalating what-if ending in explosion + green orb; the longest.
16 Expensive wood (30 s, 3 cuts): red hot iron into tree (fire flash), dark forest greens; punches at 0, 7.6, 9.3 s (2.7-3.2); ends with a presenter character at a counter.
17 Water slide (31 s): most chromatic (green/blue/orange), top-down tube; character wearing the brand shirt.
18 Bells on graves (35 s, 8 cuts): brown soil cutaway with sky strip above; coffin with bell pole; zoom-out 19-25 s reveals the whole system.
19 Trunk escape (26 s, 9 cuts): all dark navy (sat 0.8 val 0.43), single glow-in-the-dark latch = the one bright thing; ends in bright sky/boat.
20 Derma roller (29 s, 0 cuts): pink skin macro, needle holes, yellow droplets; punch zoom at 15.4 s (3.6).
21 Loaded dice (39 s, 8 cuts): warm orange wood, then dramatic red/black light on the die; whip 5.2 s.
22 Skin tag (32 s, 1 cut): skin + sky blue cutaway, pink tissue with vessels; whip 8.1 s; ends with the safe option (ice).
23 Letter E (26 s, 3 cuts): paper/school look, desaturated (0.16); black-and-white archive photos; typographic words EXCELLENT / FAILED as 3D-ish stamps.
24 Pilonidal cyst (31 s, 6 cuts): red wound macro, hair; two back-view characters in brand shirts on blue; whip 6.4 s; punch 14.8 s (2.35).
25 Cartridge trap (25 s, 0 cuts): boot and bullet macro on dark earth; punch 7.9-9.8 s (2.1); olive/brown dark.
26 Tarantula + frog (29 s, 19 cuts): photoreal nature, dark browns; punch 0.2-1.6 s (2.5).
27 Hair strand (24 s, 17 cuts): cyan fills half the frame; hanging objects (SUV, whale) as the weight comparison.
28 Washington's teeth (28 s, 14 cuts): portrait, donkey, dollar bill; pale blue/black.
29 Manure goat (39 s, 8 cuts): earth/olive with blue sky; punch 2.3-3.5 s (2.85).
30 Cactus (24 s, 1 cut): blueprint-grid blue background + hand; cross-section diagram; punch 11.1 s (2.2).
(13 bee: undecodable in the tool, viewed via ffmpeg: skin macro -> white diagram of barbed stinger -> tweezers -> internal anatomy.)

## Art direction (measured over 29 videos)
- Subject centroid x 0.49 (sd 0.04), y 0.51 (sd 0.09): dead centre, symmetric (left/right balance ~0). Subject fills 57% of frame on average (28-87%).
- Mean saturation 0.45, brightness 0.63. About half have a sky-blue/cyan background; warm skin/orange subjects sit on it (complementary). Dark topics (trunk, grave, magic show) go deep navy/black with ONE bright accent.
- Backgrounds flat gradients; secondary elements enter by replacing the frame (scale comparison), not by crowding it.
- Captions: bottom third (~72-78% height), 2-3 words, white with dark outline, one chunk at a time. Almost no other text (2 of 30).
- Brand is placed IN the world (logo on armor, shirt, crate, SUV, turf), never as a watermark overlay.
- Cross-section/cutaway diagram with a sky strip on top appears in 02, 08, 18, 22, 24, 30 = signature explanation shot.
- Recurring beats: macro opening -> whip/blur transition around 5-8.5 s into the explanation -> cause shown with colour-coding -> scale/escalation gag -> return to the opening subject, resolved.

## Sound (blind measurement)
Mastered -14 LUFS, loudness range ~2 LU. Speech about 4-5 dB over gap level. High-band transients 0.27/s, 66% within 0.12 s of a word start (emphasis/pops), only 7% in gaps. Low impacts are rare (about 0.07/s, 2 per video), 27% land on a visual punch-zoom. So sound is sparse: voice first, a few impacts on reveals. (My first-pass claim of a whoosh every 3 s was wrong: that was voice plosives.)
