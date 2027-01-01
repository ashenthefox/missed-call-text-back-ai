# 3D educational Short: window vent mechanism — production and QA handoff

## Intended teaching point
A typical aircraft passenger window has a non-load-bearing passenger scratch pane, an inner structural pane with a vent in the usual three-pane configuration, and an outer structural pane. Cabin air reaches the gap between structural panes via the inner vent. The outer pane normally bears the pressure difference; the inner structural pane provides redundancy. Illustrate a schematic, not a leak to the outside, pressure simulation, failure test, or certified aircraft-specific construction.

Primary reading:
- Airbus Safety First: https://safetyfirst.airbus.com/under-the-spotlights/?airbus-iframe=true&airbus-post=2055
- UK Air Accidents Investigation Branch, Airbus A321-253NX technical investigation, page 5: https://assets.publishing.service.gov.uk/media/661e3918d4a839725cbd3d78/Airbus_A321-253NX_G-OATW_06-24.pdf#page=5

## Scene design without proprietary code/assets
1. Establish the ordinary object as seen from cabin side; visible small dark hole at lower area.
2. Close camera on the vent; extraction from the passenger viewpoint.
3. Explode the assembly: three differently colored translucent oval panes, with consistent left-to-right physical layer order and independent actual meshes.
4. Show pressure difference symbolically: warm arrows toward outer pane, contrasting lower-pressure marker outside.
5. Move scratch pane aside in a schematic cutaway; make the inner structural vent a real mesh perforation; animate small particles along the pane-normal path into the gap. The outer structural pane remains intact.
6. Re-establish the full assembly and normal loading of intact outer pane.
7. Highlight inner structural pane as backup without implying a second external leak or simulated crash.

Use a single deterministic time function, separate physical and camera state, closed stage lighting, a signed source receipt, exact word timing, and explicit visual/technical approval. No copyrighted video/music, no cloned voice reference, no external proprietary assets shipped here.

## Recovery and production process
- Preserve exact working source and dependency hashes in a private durable backup BEFORE expensive work. External environment rolls can erase temporary workspace files even after rendering completes.
- Generate original speech from an approved TTS service. Decode actual local WAV. Preserve raw files, independent blind recognition results, all discrepant results, and a retiming receipt. Prefer original voice matching over a lookalike, premixed song, or fetched third-party audio.
- Retiming may remove only verified quiet intervals; use pitch-preserving tempo; recheck full actual speech and word timing. Recognizer homophones and compound tokenization are not evidence of different spoken words. Keep raw recognition, document estimated zero-width caption onsets separately. Require stronger independent recognition for ambiguous low-confidence insertions.
- Render native 3D at 30fps using a pinned runtime; use separate true between-images for fast mechanisms if the workflow supports it. Preserve every completed image block with per-image exact SHA and independent image decode. Work in recoverable batches.
- Canonical output assembly smooths shots independently and inserts true between-images only within the same shot. Apply word-driven high-contrast captions and no-face-overlap check; mix original non-musical foley below speech; never omit required final inspection.
- Encode H.264/AAC vertical master. Inspect decoded render anchors from every shot. Run independent full decode/PTS/frame count, black and freeze detection, actual encoded audio loudness/true peak and complete blind final AAC recognition. Keep all known limitations in the proof. Do not claim full moving viewing from isolated anchors, and do not claim every 60fps frame was native if some were interpolated.
- Private production QA is not authorization to publish. Verify account and approved scheduling/release instruction separately.

## Observed completed output
A 13.7-second original educational Short was completed. 411 actual native 540×960 images and 73 actual native between-images were independently decoded, unique within each set, with zero missing/corrupt frames. Output H.264 1080×1920 60fps, 822 frames; remaining 60fps intermediate positions were computed by shot-local interpolation or endpoints. Full decode and nine technical gates passed. Two stronger-model complete blind encoded AAC recognitions each matched all 45 intended words. Actual encoded integrated loudness −16.0 LUFS, true peak −1.9dBTP, mean decoded luma 100.11. Twenty-one actual final frame anchors across seven shots were visually examined; no face-caption overlap according to canonical gate. Minor known presentation limits: three short deliberate beats .933,1.2,1.433s; connected cuts may briefly retain the prior audio-synchronized caption; one narrow dark scene edge, with subject unobscured; frame-anchor review is not equivalent to viewing every moving frame.

This handoff is intentionally not a distribution package. It contains no master MP4, original raw narration, native render PNGs, owner assets, private identifiers, account metadata, or private links.
