# LESSONS (bugs hit and fixes) - read before editing scene code

## Voice / alignment
- Chatterbox default narrator: `CB_WPS=3.0 CB_MAXSTRETCH=1.4 CB_TRIES=3 CB_WORDS=0 ... cb_vo.py <vo> 0.35 0.5 0.7 7`. ~6-8 min for 90 words.
- faster-whisper writes digits ("1907") and splits hyphenated words ("thirty", "-three"); build_words.py then falls back to proportional timing for whole lines. mc/align_robust.py (generic) fixes this by mapping tokens (1907->nineteen/oh/seven, thirty+-three, o+'clock) and interpolating gaps. Always print the word list.
- Whisper hallucinates junk ("Thank you very much", "We will now talk") after the last word on silence; the audio is silent there. Ignore tokens after the script ends.
- Cuts keyed to spoken words must be >= 0.7 s apart (the scene scripts assert this).

## Blender / look
- Use EEVEE? No: EGL fails in the cloud. Cycles CPU + OIDN denoise (quality FAST, input RGB), 4 spp, persistent data.
- ico_sphere subdivisions=2 has only 42 vertices; use 3 (162) for 100 bulbs and finer facets.
- bmesh inset_individual: inner triangles have 3 verts (material 1), ring quads have 4. Per-face colour via noise on object coords (4D W keyframed).
- Emission strength 25-30 blows colours to white; ~9 keeps them. Prohibition-sign/ring emission 5 -> washed out pink; 2 gives red.
- Objects with emission 0 are still visible as black shapes: keyframe scale 0.001 until their reveal.
- Blender's default font has no colon: "12:00" renders "12OO". Use "12 AM".
- Portrait camera coverage: horizontal = 2*d*10.125/lens; check text width (about 0.55-0.62 x size per char) fits; text near top edge gets cropped, keep within the vertical coverage 2*d*18/lens.
- Square wall plane so bricks are not squashed; short shunt lead instead of a thick coil (the coil looked like hands); interior fill + backlights so glass internals are not black; hero 40-60% of frame.
- Sky HDRI dikhololo_night_1k at 0.75 keeps night scenes visible; ground planes per set (size 38) at z=0.
- Camera: TRACK_TO an animated empty, keyframe every frame, DOF f/6-8.

## Pipeline / machine
- Render resumes (use_overwrite False) after a crash; environment restarts can kill background jobs.
- PNG frames fill the disk: converter must run alongside; it leaves the newest 2 PNGs, so convert them manually before assembling (tools/cycle.py finish does).
- assemble60b_jpg.py needs frames named f_0001.jpg ...; gate60.py needs the meta json and demo window (start, seconds) where the hero mechanism moves.
- Loudness: voice+SFX mix at -16 LUFS, true peak <= -1 dBFS (loudnorm TP -3 when needed).
- Sheet tool (mc/sheet.py) only globs *.png.
- Poly Haven returns 403 for the default python User-Agent; zshorts.py sets its own UA. Network may be allowlisted: if downloads fail, ask me to attach the asset.
- Zapier youtube_get_report: sort_by "iews" typo error; omit sort_by.
- Zapier upload returns video_id; for Ashen it echoes scheduled_publish_time (confirm it equals the intended UTC time).

## Content
- Riddle hook + pivot works for ShoeBilly seed batches; manhole-like mass-familiar topics break out.
- Seasonal Ashen: Christmas lights (test), New Year ball; KFC Japan is seasonal (hold).
- Never reuse a premise; verify numbers twice; avoid tragedies (e.g. gas-explosion history) unless clearly handled.
