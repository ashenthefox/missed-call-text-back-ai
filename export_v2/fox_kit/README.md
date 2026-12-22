# FOX KIT v3 (2026-12-22): the only Ashen from now on
Ashen = black furry fox, white cheeks/chest/tail tip, amber eyes, orange scarf. Never use the old smooth grey fox again. Head, ears and feet are edited from the CC0 1.0 model 'Fox Mascot Character' (https://mint.gg/free-3d-models/fox-mascot-character, AI-made by Mint Modeler, free for commercial use, no credit needed). Body, limbs, tail, shoes, man, porches, trees, moon are ours.
First full use: The Fox That Stole 100 Shoes (example/). Copy its METHOD, not its story.
## Install (once per run)
cp -r <checkout>/export_v2/fox_kit /home/claude/fox_kit ; cp /home/claude/fox_kit/example/{run_all.py,finish.py} /home/claude/fox_kit/ ; cp /home/claude/fox_kit/example/shoefox.py /home/claude/fox_kit/<slug>.py
Python: the bpy venv from setup.py (edit the path /home/claude/work/venv/bin/python in run_all.py to $PY_BPY). System python needs numpy, opencv, Pillow. Imports: `from world import *` then `from foxv3 import Fox`.
## Make a new Short
1. Script + voice + words exactly as before (mc/<slug>_script.py, tools/cycle.py gate, lines, voice, words). Set VO in <slug>.py and finish.py to .../<slug>_vo.
2. In <slug>.py: set CUTS (shot name, start second; cut on the spoken word), END_T, one function per shot. Each shot builds ONLY its own set. `plan` writes plan.json (path at the top; run_all.py and finish.py read it).
3. Fox(loc, dens): dens .6 when he is small. fox.pose(frame, loc, yaw, hips, lean, head=(pitch,roll,yaw), jaw 0-28, gaze=(yaw,pitch), up/lo lids 0-1, big eye scale 1-1.25, tilt brow, ears 0-1, tail=(lift,sway,curl), hands={-1:(x,y,z),1:..} in hips space, feet=runfeet(phase), sq squash, scarf). Yaw 0 faces the camera at -y, 90 faces right. Key EVERY frame with math (sin, seg, ease), never two poses and a tween.
   Expressions that work: SHOCK big 1.2 up 0; SMUG up .37 lo .20 big 1.04 head roll -5; GUILTY gaze +-34 darting, then lo .5 tilt -10; SCREAM jaw 27.
   Things in the mouth: parent to fox.neck at (0,-.458,-.074).
4. Look: night_world(), ground(), grass(), rim(1.3-2) is a MUST (a black fox vanishes without rim light), one warm key AREA light, moon() or a bright coloured wall behind him. Saturated colours. EXPO .2.
5. `stills 270 480 4 SHOT:.5 ...` first and LOOK. Then a motion check: STEP=3 python3 run_all.py /home/claude/fox_kit/anim_lo 180 320 2 -   and finish.py anim_lo preview.mp4 prev (about 5 min in all). Fix. Only then the real render.
6. Real render: setsid nohup python3 run_all.py /home/claude/fox_kit/final 540 960 3 <comma list of fast shots that need real 60 fps>  (about 7 s a frame on 2 cores; Blender crashes at random, run_all restarts it and keeps finished frames). Poll with sleeps under 9 minutes until final.log says ALLDONE.
7. finish.py final out.mp4: 1080x1920 60 fps, captions, HUD, sound effects, -15 LUFS. Rewrite hud(), CNT, YS (caption height per shot: never over the hero object), WHIP, SMASH and the add(...) sound cues for the new story.
## Rules
Wordless first: a viewer in Mexico, Manila or Bangkok must follow it with the sound off. One hero object with one unique colour through the whole story. Last frame = first frame. The first frame should only make full sense after the ending (rewatch reward).
Other CC0 characters: https://raw.githubusercontent.com/mintdotgg/free-3d-models/main/catalog.json (check license, avoid anything that looks like a film or game character).
