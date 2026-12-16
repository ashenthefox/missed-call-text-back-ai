# Audit of our own three Ashen "In this town" shorts (2026-12-12)
Videos: nobody can poop v3 (63.2 s), nobody can say anything but skibidi (64.8 s), every lie makes you smaller (67.4 s). Same measuring pipeline as the Gelo pass (part 4). Method: camera and cut detection on 30 fps frames, 5 fps frames for light, 24 frames per video read by eye, two walk motion strips, script comparison, caption width check. Not measured: real 24 h analytics (needs Studio screenshots), voice quality by ear, faces at close zoom in the first two shorts.

## Measured against Gelo
| | poop | skibidi | shrink | Gelo |
|---|---|---|---|---|
| cuts per second | 0.86 | 0.83 | 0.70 | 0.60-0.81 |
| median shot (s) | 0.97 | 0.97 | 1.43 | 1.2-1.4 |
| shots under 0.8 s | 24% | 31% | 13% | 16% |
| push-in shots | 76% | 87% | 62% | 51-77% (63% overall) |
| pan/tilt shots | 2% | 2% | 6% | 17% |
| loudness spread (dB) | 14.8 | 18.6 | 19.4 | 18-19 |
| night dip at 60-80% of runtime | yes (0.21) | yes (0.26) | yes (0.27) | yes |
| coloured keyword captions | not counted | not counted | 9% (8 of 86 chunks) | about 40% |
| words per second | 3.6 | 3.6 | 3.15 | 3.5 |

## Flaws, ranked (evidence)
1. One story told three times. All three scripts use the same 24-25 slot skeleton in the same order (poop and skibidi share 25 of 25 slot ids, shrink 24 of 25). Poop and skibidi share 54% of their 3-word phrases and four whole lines (skibidi is poop with the word swapped); shrink shares 15-16%. Gelo's six stories share 1-14%. "We moved in on a Monday and nobody told us the rule" is in all three (it is on our own ban list). All three end the same way: a giant (zombie) reveal, the same Thursday baker, the same mayor blame, the same CTA joke. This is the "copy pasted" feeling.
2. Same world, same props. Poop and skibidi use the identical street, 36,500 sign, museum, school, barn and night square with only the sign text changed (the FLUSH permit board becomes a SPEAKING permit board). Shrink only re-colours it (sand). About 5 locations per video against Gelo's 10 or more.
3. Story beats too late (shrink): "we moved in" at 30% of the runtime (Gelo 12-19%), victim at 52% (Gelo 35-46%), gags fill 0-30%. Poop: "moved in" at about 22%. The same skeleton means the same lateness.
4. The hero is hard to read. The Ashen skin is near black with dark green: in the walk strips the arms vanish into the body, so the walk reads as a shuffling silhouette against brown wood. The walk has no visible arm swing or bob in 12-frame strips of the shrink and poop shorts (side walk: legs scissor, torso tilts; toward camera: almost static with a small leg alternation). The hero's face is fixed (user rule), so he carries no emotion either.
5. Frozen poses. Background actors hold a pose (raised waving arm, stare) for a full second or more with no secondary motion. They read as statues.
6. Framing and crop. The bottom 30-40% of many frames is bare ground, where the caption sits, while the subject's head is often at 40-60% down (Gelo: 25-45%). Text props are cut by the frame (the 36,500 sign at the top edge, FLUSH PERMIT REQUIRED at the left edge, SKIBIDI bubble at the right edge).
7. Overexposed school. The white school interior blows out to near white in poop and skibidi (22-26 s) and the black hero becomes a pure silhouette.
8. Caption bug. The skibidi chunk "something whispered under" is 1121 px wide on a 1080 px frame and is cut at both sides (confirmed on frame 28.1 s). Widest chunks in the other two: 1015 and 1029 px, close to the edge. Caption centre is at 0.777 of the frame height (Gelo 0.71), nearer the Shorts title bar.
9. Caption colour. Only 9% of shrink caption chunks have a coloured keyword (Gelo about 40%), with 2.4 words per chunk against his 2.0, and 1.29 chunks per second against his 1.5-1.9.
10. Camera sameness (poop and skibidi). 76-87% of shots are the same slow push-in, 2% pan/tilt, cut every 0.97 s with 24-31% of shots under 0.8 s. Too fast and too uniform. Shrink is close to Gelo.
11. Poop mix is flat: loudness spread 14.8 dB against 18-19 for the others and for Gelo.
12. Line rhythm. Lines are 8-9 words each, nearly the same length (only 8-20% are 5 words or fewer).

## What is fine
Night dip in the reveal act, cut rate and shot length (shrink), caption style and word highlighting, pause share (shrink 10.6%, Gelo 4-16%), loudness spread (skibidi, shrink), bubbles and prop signs as a gag layer.

## Fix list (order of value)
1. New skeleton per short: change the slot list and order, a different reveal type (not a giant), a different victim and a new antagonist role. Never reuse a full line from an earlier short. Check with a 3-gram overlap tool before voicing: stop above 5% shared with any earlier short.
2. Beat timing to the Gelo percentages (playbook L): gags to 14%, "moved in" at 18-20%, victim by 35-46%.
3. Hero readability: lighten the hero skin or add a rim light, give the arms contrast against the body, longer arm swing and bob in the walk, and shoot the walk from a 3/4 side angle. Review each walk as a 12-frame strip before rendering all frames.
4. Idle motion for every actor: breathing, sway and head turns on a slow cycle; no held raised arms.
5. New world per short: at least 8-10 locations, new props, new light.
6. Framing: subject head at 25-45% down, ground under 25% of the frame, no text prop cut by the frame, captions at y about 0.71.
7. Caption fixes: shrink font or split any chunk over 980 px, colour about 40% of chunks with a keyword colour that matches its meaning.
8. Camera: 15% pan/tilt, push-in about 60%, median shot about 1.3 s.
9. Fix the white school exposure (lower wall brightness or exposure for interior shots).
10. Mix: keep the loudness spread at 18-19 dB for every short.
