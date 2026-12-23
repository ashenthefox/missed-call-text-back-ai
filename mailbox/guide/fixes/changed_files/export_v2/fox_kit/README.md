# FOX KIT v4 (2026-12-23). OWNER ORDER: never make a character model yourself, it looks creepy.
Every fox, person and animal is a COMPLETE ready-made CC0 1.0 model from https://mint.gg/free-3d-models (AI-made by Mint, free for commercial use, no credit needed). Allowed edits: paint its own texture, give it bones. Forbidden: sculpting a character, building one from spheres, adding eyes, lids, limbs or fur to one. Look at cast.jpg first. The old foxes (grey, and the 'v3' black one with glued-on eyeballs) are banned.
Files: foxv4.py Ashen = 'Cartoon Fox', black coat, 7 painted eye states. manv4.py = 'Cartoon Old Man' (grumpy, shock face, one red shoe, one sock). ready.py = everything else: Prop(slug,height).add(...) for copies, Toy(slug,height,neck) for anything that must nod, hop or squash, find('regex') to search 8,500 models, get(slug) downloads. world.py = night sky, grass, trees, hedges, houses, porch, moon, shoes, light beam (scenery and objects made by us are fine). DO NOT use class Man in world.py.
Already in dl/: 3 cats, parachute, cargo plane, crate, rat (Borneo cats); emu, army truck, soldier (Emu War); octopus, aquarium, security guard (Inky); ferret, scientist (Fermilab); squirrel, monitor (Nasdaq).
## Install (once per run)
cp -r <checkout>/export_v2/fox_kit /home/claude/fox_kit ; cd /home/claude/fox_kit ; cp example/run_all.py example/finish.py . ; cp example/shoefox.py <slug>.py
Fix the bpy python path in run_all.py ($PY_BPY from setup.py) and the script name it calls. System python needs numpy, opencv, Pillow, scipy.
## Make a Short
1. Script, voice and words as always (tools/cycle.py). Set VO in <slug>.py and finish.py.
2. In <slug>.py: CUTS on spoken words, END_T, one function per shot, each builds only its own set. `plan` writes plan.json.
3. Fox().pose(f, loc, yaw, hips, lean, head=(pitch,roll,yaw), eye='open|left|right|down|shock|smug|blink', ears 0-1, tail=(lift,sway,curl), feet, sq). He has no hands: he carries things in his mouth (parent to fox.neck at MOUTH in shoefox.py) or on his head (TOPZ). He moves by hopping: hips z = abs(sin) and sq .92-1.08 together. Yaw 0 faces the camera; keep yaw within +-65 so the face shows. Toy().pose has the same arguments without eyes, ears, tail.
   Eyes tell the joke: open = innocent, left/right = nervous, shock = caught, smug = got away with it, blink = 3-4 frames.
4. Light: night_world(), rim(1.3-2) always (black coat), one warm AREA key, something colourful behind him.
5. ALWAYS stills first, then a motion check: STEP=3 python3 run_all.py /home/claude/fox_kit/anim_lo 180 320 2 -  (2 min) + finish.py anim_lo preview.mp4 prev. Look at every 4th frame. Fix. Then render.
6. Final: setsid nohup python3 run_all.py /home/claude/fox_kit/final 720 1280 4 <fast shots that need real 60 fps> (7-8 s a frame on 2 cores; if the run is short on time use 540 960 3, about 4 s). Poll until final.log says ALLDONE.
7. finish.py final out.mp4 = 1080x1920, 60 fps, captions, HUD, sound. Rewrite hud(), CNT, YS, WHIP, SMASH and the add(...) sounds per story. Captions never cover the hero object.
## Text placement (measured 2026-12-23, 1080x1920)
Captions centre y 1340, never below 1450, max 800 px wide. Hook and counter centre y 330, never above 280. Both finish files already do this. The app draws the channel name and title below about y 1460, buttons right of about x 900, and Instagram's grid cuts everything above y 240 and below y 1680.
## Rules
Works with the sound off. One hero object with one unique colour. Last frame = first frame, and the first frame only makes full sense after the ending. If a character looks even a little creepy, swap the model; do not repair it.
## Mistakes already made once (do not repeat)
- A character stood in front of a closed door and the door swung through him. If someone comes out of a house use hollow() from example/shoefox.py (real doorway, warm hall) and start him 1 m behind the door.
- Arms raised above about 85 degrees tear the old man's sleeves. Shock pose that works: arm pitch -85, fore pitch -62 (hands beside his cheeks).
- Zoom to 200 % on every face, armpit, elbow, cuff and foot in the stills. Small dark cracks and blocky leftovers over the eyes are what reads as creepy.
- Ready-made models are one solid mesh: arms are often glued to the body. Prefer models with the arms already away from the body, or keep the arm still and move the whole character.
## Second worked example: example/goatfilm.py + example/finish_goat.py + goatlib.py (2026-12-23, better than shoefox.py, copy this one)
goatlib.py: Fire(points, parent) = cartoon flames that light up, Snowfall, snowground, town() = snowy Swedish street, Goat = a ready-made model re-covered in straw. goatfilm.py: 13 shots in 22 s, 30 linked copies with a rising counter, helicopter with a spinning rotor cut out of the model, a prop held in the mouth. Whole film was directed in stills (2 rounds), then STEP=3 at 216x384 (3 min) and only then rendered.

## SAFE AREA
See 'Text placement' above: one set of numbers. (The first version of this note said caption centre 1400; 1340 keeps the lowest pixel above the highest published position of the channel name, y 1459.) Faces also stay out of the bottom 460 px and the right 130 px. The goat and the shoe thief first shipped with captions at y 1545 to 1600: do not copy those old numbers.
