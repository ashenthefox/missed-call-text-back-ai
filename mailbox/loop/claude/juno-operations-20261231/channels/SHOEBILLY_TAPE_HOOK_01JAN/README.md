# Sliding tape hook educational Short — production handoff

## Physical teaching point
The movable end hook compensates for its plate thickness when measuring against an outside edge versus an inside stop. The manufacturer's support article and product overview explain that the hook slides relative to its securing rivets:
- https://support.stanleytools.com/hc/en-us/articles/360012682938-Why-does-the-hook-on-the-end-of-the-Stanley-tape-rule-move
- https://www.stanleytools.com/en-us/product/stht39525/25-ft-tape-measure

The scene is an original unbranded illustration, with arbitrary demonstration units, not a calibrated commercial product. Use one tape-fixed zero datum. With plate thickness T, outside pull plate interval [-T,0] places its inner contact face at zero; inside push interval [0,T] places its outer contact face at zero. Model genuine slots in a moving strap around stationary rivets, and maintain physical contact between the edge/wall and respective face. A native evaluated mesh clearance check is preferable to geometry math alone.

## Proven production
- Actual native Blender geometry: 151 objects, 160 vertices in slotted strap mesh, 36 evaluated-mesh radial clearance rays clear around both fixed rivets at both extreme travel states; solid strap control rays hit at both extremes. Measured native plate contact extrema align exactly with zero within numerical tolerance. True travel equals plate thickness.
- Original five-shot flow: object hook, macro slot travel, outside pull, inside push, and final simultaneous aligned zero comparison. No copies of commercial imagery or music.
- Original speech: 41 spoken words (42 simple regex tokens because of one contraction), two stronger independent complete encoded-audio blind recognitions exact. Preserve raw, retimed and final speech receipts privately.
- Actual 399 base native frames and 323 real native between-images, including every interior between-image of all four moving mechanism shots. No between-image spans a cut. Last comparison shot alone uses shot-local interpolation. Master 1080×1920 H.264/AAC, CFR60, 798 decoded frames,13.3s; full independent 9/9 technical gates pass, no black/freezes or decode errors, −16.0 LUFS, −1.9dBTP, mean luminance98.53.
- Review of 15 actual decoded final anchors across five shots; no caption overlaps face. Entire output checked by automated decode and timestamps, not claimed manually viewed at every moving frame.

## Cut-safe caption regression
Do not allow a previous audio card's post-word visual hold to cross a cut into a different physical action. Here, the first technical-pass candidate showed a brief contradictory old directional caption on the next shot. It was rejected; only lingering post-speech caption display was clipped at each visual boundary, not the actual word timing or original speech. Four actual alpha raster checks confirmed stale cards removed at all four cuts; independent technical, final visual and encoded speech QA repeated. AAC packet hash bit-identical across the correction. The corrected candidate alone is accepted.

Portable rule: given a card display interval [start,end), last measured word endpoint w and each cut c, if start<c<end and w<=c, clip display end to c. Never clip a spoken word crossing the cut; choose a better cut instead if semantic conflict. This contract is intentionally small and testable.

## Recovery and limitations
Persist source and original audio in private durable storage before rendering; independently decode, hash and archive every bounded native image block; reassemble from existing images on a workspace rollback. Preserve native versus interpolated frame counts accurately. One deliberate 3.6s push beat exceeds an older nominal 3s beat preference; final dual-state comparison holds briefly after speech so the viewer can read both labels. Artwork is schematic and does not assert exact commercial dimensions. Private production QA does not authorize upload.

No original media, owner engine source, private identifiers or account metadata included in this handoff.
