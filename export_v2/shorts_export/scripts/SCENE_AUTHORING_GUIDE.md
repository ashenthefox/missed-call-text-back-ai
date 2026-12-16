# SCENE AUTHORING GUIDE (how to write scripts/short_<slug>.py from scripts/short_nye.py)
The scene file is the only part the AI writes from scratch for each short. Copy `short_nye.py` (fully procedural, ~1.5-2 s/frame) or `short_xl.py` (Poly Haven models, ~5.7 s/frame). Keep the same skeleton, change content.

## Skeleton (in this order; do not reorder)
1. **Header / timing (no bpy yet):** `VO = os.environ["VO_DIR"]`; `T = {line_id: timing}` from `<VO>/timings.json` (fields id,start,end,text); `WD` = words.json. `word(c, after, before, default)` returns the start time (s) of spoken word `c`; `W_(line, c, dflt)` = same restricted to a line, with a fallback time. Every on-screen event (glow, number pop, cut, zoom) is anchored to a SPOKEN WORD time (`t_xxx`).
2. **Shots:** dict `CUT = {"S1": 0.0, "S1b": t_word-0.12, ...}` = shot start times; `ORDER=list(CUT)`; assert each shot is >0.7 s; `SHOT[n]=(first_frame,last_frame)` at 30 fps (frames are 1-based: `fr(t)=round(t*30)+1`). Aim for 14-17 shots in 26-35 s; first shot starts at 0.0; one shot per script line plus cuts on key words.
3. **`plan` mode (must `sys.exit()` BEFORE importing bpy):** print shot table, and write `out/s<slug>_meta.json` with EXACTLY these keys (the assembler/gate read them):
   - `order`: list of shot names; `shots`: {name:[first,last]}; `cuts`: first frames
   - `glows`: [seconds] colour-glow dings (SFX + bloom) at explained-part words
   - `nums`: [seconds] when 3D number/text pops (pop SFX)
   - `zoom`: [[t, dur, peak]] smash zooms (e.g. 0.16, 1.12)
   - `shake`: [] (keep empty: camera shake fails the QA gate); `whip`: shot names that get a whip-cut (usually ORDER[1:])
   - `boom`: seconds of the final low boom; `demo`: [start_s, length_s] a window where the explained mechanism visibly MOVES (QA gate checks motion there)
4. **bpy part:** `z.reset(W,H,fps=30,samples=SPP)`, `z.look(s,mblur=False)`, denoise FAST, `z.sky(hdr, strength)` (HDRI in assets/ph, auto-downloads from Poly Haven if missing), ground, props, lights, materials (`emat` emissive, `pbr` principled), animated by keyframes on 2-frame steps (`for f in range(1,N+1,2)`), 3D text via `num(txt, loc, t_in, hold, size, color)`.
5. **Cameras:** `cam_shot(name, pos_fn, aim_fn, lens, fstop)` per shot, TRACK_TO an aim empty with DOF; pos/aim are functions of (u in 0..1, frame). Always slow push-ins (`mv(p,q)` eases), never shake.
6. **Modes:** `stills <out> <w> <h> <spp> <frames..>` and `anim <out> <w> <h> <spp> [a b]` (render resumes: `use_overwrite=False`).

## Sets
Each scene lives at its own x offset (0, 40, 80, 120, ...) so a "cut" is just a different camera; no object collisions, no shared lighting spill. Keep one hero object 40-60% of frame height in portrait. First frame must already show the weird thing.

## Portrait camera maths
Sensor 36 mm maps to the 960-px side. Horizontal coverage = 2*d*10.125/lens, vertical = 2*d*18/lens (d = distance to subject). Keep 3D text inside the 9:16 safe area (inner 80%); lower number text (z ~1.3 above ground for a hydrant-sized hero) so it is not cropped; the Blender font has no ":" (write "12 AM", not "12:00").

## Mandatory test-before-render loop
`python tools/cycle.py <slug> plan` -> choose ONE frame per shot (middle of each shot) -> `python tools/cycle.py <slug> stills <frames...>` (360x640, 6 spp) -> LOOK at `<slug>_sheet.jpg` (or the PNGs) -> fix dark/murky, tiny hero, cropped text, objects visible before they should appear, emission blown out to white (fireworks emission 9 not 30; ban sign 2.0) -> re-run stills -> only then `render`.

## Bugs seen (details in 07_LESSONS.md)
ico_sphere subdivisions=2 has only 42 vertices (use 3 for >100 picks); objects meant to appear later must be scale-hidden (not just dark); do not use two bright emissives in one frame; keep HDRI strength ~0.75 at night scenes; number text camera distance matters more than size.
