# BLENDER MODELS + RENDERING SIDE (Claude's pipeline) - read this first

Everything 3D is built **procedurally in Python (bpy)**, no hand-made .blend files. Each short = one script `scripts/short_<slug>.py` that builds the scene, keys every animation and renders frames. The shared library is `scripts/zshorts.py` (scene reset, look, sky, ground, textures, render loop, glow helpers). Start from a recent working script: `short_baseball.py` (sphere + 216 stitches), `short_clock1010.py` (watch + moving hands), `short_propane.py` (tank + particles), `short_spray.py` (cutaway can + liquid). Never edit a template in place; copy it.

## Run (from this folder; 2 CPU cores, no GPU)
env: `PY_BPY=<python with bpy 5.x>  PY_TTS=<python with chatterbox+faster-whisper>`
- `python tools/cycle.py <slug> gate|lines|voice|words|plan|stills <frames..>|render|status|finish`
- scene script modes: `plan` (writes out/s<slug>_meta.json, no Blender) | `stills <out> <w> <h> <spp> <frames..>` | `anim <out> <w> <h> <spp> [start end]`
- Resume a render by an explicit range: `python scripts/short_<slug>.py anim <slug>_frames 540 960 4 <start> <end>` (the cycle.py resume can re-render everything if PNGs were already converted to JPG).

## Render settings (zshorts.reset / look)
Cycles CPU, 540x960, 4 samples, OIDN denoise, `denoising_quality=FAST`, input passes RGB, `use_persistent_data=True`, `use_overwrite=False` (resume), caustics off, max_bounces 6, glossy 4, no motion blur (the 60 fps assembler adds motion). EEVEE does not work headless here (no EGL). ~3.7-4.5 s/frame; a 28 s short = 840-890 frames = about 55-62 min. Stills: same script, 1 frame each, about 3-6 s.
Sky: `z.sky("assets/ph/dikhololo_night_1k.hdr", 0.55)`. Floor: `z.ground(z.ph_tex("asphalt_02"))`. Wall: teal box. Lights: warm area key (-3.2,-4.5,4.2) 260W, cool fill (3.6,-3.5,2.6) 150W, top (0,1.5,6) 120W. Look = "ShoeBilly": teal wall, dark asphalt, saturated hero.

## Scene recipe (every short)
1. **Timing from words, not guesses.** `<slug>_vo/words.json` + `timings.json` give word times. `W_(line, "word", fallback)` returns the spoken time. Every cut, glow, number pop and animation is tied to a word.
2. **Shots:** 14-17 per 28 s (one cut every 1.5-3 s), each cut 0.12 s before the word the picture explains. Assert every shot > 0.7 s. Camera = object + `TRACK_TO` aim empty keyed every frame; slow push-in 0.3-0.5 units; lens 28 mm wide / 30 mm close; DOF on (f/8 wide, f/5.5 close).
3. **Hero size 40-60% of frame height.** Coverage = 2 x distance x 18 / lens (mm). Compute it.
4. **Motion on the object, never the camera.** Hero rotates/bobs (root empty), parts animate (hands, needle, particles, liquid). Camera shake fails the gate.
5. **3D number text** (`num()`): extruded text, pops over 4 frames to 1.25x, settles to 1.0x. Must fit 9:16: at 28 mm and 3.0 distance visible width is only about 2.0 units -> size 0.2-0.4. **Place each text on the camera side of the hero, facing the camera** (compute camera position at text time + 10 frames from the shot table, put the text on the line camera->hero, rotate to face it). Never hard-code world x: cameras orbit and clip it.
6. **Highlights:** emission pulse (peak about 1.8, never blown out) on the part the narrator names; colour-change (red -> gold/cyan) for emphasised words.
7. **Materials real, not placeholder:** PBR metals, glossy paint, translucent liquid (alpha 0.55). Water must be clean translucent blue; no noise/camo texture (it shimmers and looks dirty).
8. **Particles** = many small spheres with per-frame keyed location/scale (life, rise, fade by scale). Cheap and deterministic.
9. **Cutaway:** boolean-hollow shell + boolean box cut; contents inside (liquid, ball).
10. **Bug rules learned:** call `bpy.context.view_layer.update()` before computing `matrix_parent_inverse`; parent every part to a root empty and animate the root; Blender 5 actions are slotted (no `action.fcurves`) - compute animated positions from your own tables instead of reading fcurves; avoid homophones in scripts (TTS check mishears them).

## Stills test (mandatory before the 1-hour render)
`cycle.py <slug> stills <frames>` -> `<slug>_sheet.jpg`. One still per shot + one per number/text. Check: hero size, clipping, text inside frame and readable (contrast!), empty space, floating parts, materials. Real fixes this caught: hero too small, wrong logo position, text clipped, props covering hero, text slanted (rotation sign), dark-on-dark text.

## Assembly + QA (after render)
`cycle.py <slug> finish` -> `scripts/assemble60b_jpg.py`: 30->60 fps (ffmpeg minterpolate), drift/smash zooms, whip cuts (**mirror-padded, no black bars**), bloom, boom, SFX, yellow karaoke captions; then `scripts/gate60.py` (run with `GATE_V9=1`). Then my own checks: ffprobe (540x960, 60 fps), ebur128 (-16 LUFS, peak <= -1.5 dBFS; if over, remux audio -0.7 dB with `-c:v copy`), freezedetect (0), blackframe (0), silencedetect (tail only), view 12 frames, transcript = script.

## Where the models are (all procedural)
- baseball: sphere R=1, parametric seam curve (alpha 0.4), 216 stitch cylinders in 2 materials, needle, air streaks.
- watch (clock1010): cylinders (case, dial), 12 box markers, 3 hands on pivot empties, strap boxes, smile/frown arc curves, sparkle spheres.
- propane tank: cylinder + two scaled domes + collar torus + valve wheel, puff spheres, expanding translucent gas sphere, egg/cabbage/skunk props.
- spray can, jerrycan, pringles, tyre, hydrant, etc.: see `scripts/short_*.py` (Poly Haven models in `assets/ph` where used).

## Hard "never"s
No Minecraft, no music, no cloned voice/pitch shift, no two renders at once, no raw render as a deliverable, no black frames, no "Final" without the QA numbers.
