> NOTE (v2): this procedure was written for a Claude sandbox. Where it names connectors (Zapier, Zernio, Windsor), SendUserMessage, scheduled tasks or `venv/bin/python`, use instead: upload routes in 03_TOOLS_AND_SETUP.md, a normal chat reply, the schedule in 02_SCHEDULE.md, and `python tools/cycle.py <slug> <stage>` (Windows venv python = venv\\Scripts\\python.exe). The content rules still apply.

# SB3D EXPLAINER PROCEDURE (2026-12-14, USER ORDER: both channels make ShoeBilly-style explainer shorts; NO Minecraft, objects and real models only)
Applies to ShoeBilly_ (@shoebilly_67, Zernio account 6b099843ce60fbbd120eeddd) AND AshenTheFox (@ashenthefox, Zapier connection 0225b841-d0ca-89b9-b759-ef399e0af8a8). Same look, DIFFERENT content, separate schedules.
Why: Dec 8-14 the Shorts feed gave Ashen ~113 views in total (~10 per Minecraft story short) while ShoeBilly object riddles got a ~1.1-1.4k seed each (manhole 31.9k). Test: the Christmas-lights explainer on Ashen. Read result at 24 h/72 h vs 10-view baseline.
## CONTENT SPLIT
- ShoeBilly: evergreen hidden-reason objects and strange true stories (state/idea_bank.json, state/queue_plan.json, pipeline/PLAYBOOK_v9.md lanes). Slot 12:30 PM ET, 1 short/day.
- Ashen: trend/seasonal-linked true-fact explainers (state/ashen/TREND_ROUTINE.md engine, trend_queue.json). Slot 6:30 PM ET, 1 short/day. Never the same premise on both channels.
## LOOK (copy scripts/short_xl.py + mc/xl_script.py as the template)
Poly Haven models (zshorts ph_model; assets/ph cache), dark HDRI or lit backdrop wall (square wall plane so bricks are not squashed), hero 40-60% of frame, emissive glow on the explained part, 3D pop-in number/word text (num()), cuts every 1.5-2.5 s, no camera shake, 540x960, 30 fps render -> 60 fps assemble. Hero shown big in frame 1 and already doing the surprising thing. Test stills (405x720, spp 4) and LOOK AT THEM before the full render; fix murky glass, tiny heroes, cropped text.
## STEPS
1. Script module (SCRIPT = [(id, [phrases])]) -> `cd mc && python3 script_gate.py <module>` must PASS (80-95 words, hook 11-18, pivot Well/But/Now/Then/So/You see, no CTA). 2 credible sources per number.
2. Voice: `python3 mc/<module>.py <vo>`; `CB_WPS=3.0 CB_MAXSTRETCH=1.4 CB_TRIES=3 CB_WORDS=0 venv_tts/bin/python scripts/cb_vo.py <vo> 0.35 0.5 0.7 7`; cp vo.wav v48.wav; `venv_tts/bin/python scripts/align_words.py <vo>`; `python3 mc/build_words.py <vo> <module>`. Default ShoeBilly narrator, no clone, no music.
3. Scene: copy short_xl.py, new set/props/timeline; `VO_DIR=<vo> venv/bin/python scripts/<scene>.py plan`; stills `... stills <dir> 405 720 4 <frames>`; contact sheet `python3 mc/sheet.py <dir> out.jpg 6` (PNG only).
4. Render: `VO_DIR=<vo> nohup venv/bin/python scripts/<scene>.py anim <frames> 540 960 4` (about 5.7 s/frame, ~80 min); run `python3 xl_conv.py`-style PNG->JPG converter alongside (disk is tight); never two renders at once.
5. Assemble (system python3): `python3 scripts/assemble60b_jpg.py <frames> <vo> <final.mp4> 540 960 out/<meta>.json`; gate `GATE_V9=1 python3 scripts/gate60.py <final.mp4> out/<meta>.json <demo_start> <demo_s>` must PASS. Look at a contact sheet of the FINAL video.
6. Upload ONCE: Ashen via Zapier youtube_upload_video; ShoeBilly via Zernio. private + publish_at, category 24, made_for_kids false, Title Case + ONE emoji. Host mp4 on branch channel-videos (shorts/YYYY-MM-DD_slug.mp4), 200 check, log in published.json / ASHEN_LOG.md, push.
## RULES
Per-channel latest publish_at + 1 day (never two on one channel per day). Never delete videos/comments. Only branch channel-videos. Stop on 2 failed gates? No: improve and re-run (user order: fail means improve).
