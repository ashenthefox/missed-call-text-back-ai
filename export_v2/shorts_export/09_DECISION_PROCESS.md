# 09 - THE FULL DECISION PROCESS (every choice, in order)

This is how a short is made from nothing to a scheduled upload, with the rule behind every decision. It is based on the real Ashen short "Why Spray Paint Cans Have A Ball Inside" (2026-12-15). Follow it in order. Never skip a step. Never say "done" without the evidence listed in step 9.

---------------------------------------------------------------------
## 0. THE FIVE PRINCIPLES BEHIND EVERY CHOICE
1. **Measure, don't claim.** Every quality bar has a number and a command that checks it.
2. **Look at it.** Render stills and view them before the long render. Extract frames from the final file and view them.
3. **Use the pipeline in this zip, nothing else.** Improvised pipelines are what produced 30 fps "Final" files with frozen frames.
4. **Facts first.** A wrong fact kills a channel. If two credible sources do not confirm it, cut it or soften it.
5. **Fail loudly.** If a stage fails, fix it and rerun that stage and everything after it. Never ship around a failure.

---------------------------------------------------------------------
## 1. WHICH CHANNEL, WHICH SLOT
1. Run `python tools/due.py`. It says which channel is due and the next free slot.
2. Slots: Ashen publishes 18:30 ET, ShoeBilly 12:30 ET. One short per channel per day, never two on the same slot.
3. Check Studio's **Scheduled** list before choosing the slot (use @chrome). If the day is taken, take the next free day. Never double-book.
4. Check the HOLD list: the mayor-farts short is ON HOLD and the creeper short is SHELVED. Never upload them unless the user says go in chat.
5. Channels share the same format but have different content. Never reuse a topic from either channel's published.json.

---------------------------------------------------------------------
## 2. TOPIC SELECTION
1. Open `state/idea_bank.json`. Filter to unused ideas. Never repeat a premise or a category twice in a row (lanes: how-things-work, hidden meaning of objects, animal facts, strange true history, wacky-but-true).
2. Score each candidate 0-3 on: **Visual** (can one object show it?), **Hook** (can the riddle be asked in one line?), **Verifiable** (2+ credible sources), **Twist** (a surprising payoff), **Fresh** (not done by us or flooding the niche). Pick the highest, 11/15 or more.
3. **Buildable test:** the hero must be made procedurally (cylinder, sphere, box, cone, lathe) or from `assets/ph`. If it needs an animal, a person or a complex machine, pick another topic.
4. **No Minecraft. Objects and real models only. No music.**
5. **Myth test:** avoid topics whose "fact" is contested online (example rejected: the wine bottle punt). Prefer things a manufacturer label, a patent or an engineering source states.
6. **Number test:** the script must contain a number that is true and visual (example: "one ball", "one full minute"). It becomes 3D number text.
7. **Verify twice.** Web-search two independent sources for every claim. Spray can sources: Rust-Oleum label (shake one minute after the rattle starts), US patents 3087707 / 4641974 (agitator ball), Bunnings guidance. Write the sources in a comment at the top of `mc/<slug>_script.py`.
8. **Hedge what you cannot confirm.** Sources said steel ball and glass marble both exist, so the script says "one loose ball", not "steel". Labels vary, so the script says "Most labels say...", not "Every can says...".

---------------------------------------------------------------------
## 3. THE SCRIPT (mc/<slug>_script.py)
Structure, always:
- **Hook (11-18 words), a "Why..." riddle** that names the object. Example (15 words): "Why does a full can of spray paint rattle like that when you shake it?"
- **Pivot sentence** starting with Well / But / Now / Then / So / You see. It answers the riddle. It must land between 4.5 and 7.2 s of the final audio.
- **Body:** one idea per sentence, short. Cause, then consequence, then the rule or number.
- **Last line:** a statement that calls back to the hero. Never a question. No call to action ("subscribe", "follow", "comment").
- **Total 80-95 words** (about 26-30 s). Example ended at 93 words, 27.6 s.
- A number is present. 3-gram overlap with past scripts is under 5%.

How the choices got made on the spray script:
- First draft was 100 words -> trimmed to 93 by cutting adjectives, not facts.
- First gate run: pivot landed at 4.1 s (too early). Fix: lengthen the hook by 3 words ("full", "like that"). Pivot moved to about 5.2 s. Do not fix pivot timing by changing the pivot sentence.
- Phrase breaks (the list inside each line) decide the caption chunks and where the pauses go, so break at natural phrases of 3-6 words.

Run `python tools/cycle.py <slug> gate`. It must print PASS. Never start the voice before it passes.

---------------------------------------------------------------------
## 4. VOICE
1. `cycle.py <slug> lines` writes lines.json. `cycle.py <slug> voice` runs Chatterbox.
2. Settings: default Chatterbox narrator only (no clone, no pitch shift). exaggeration 0.35, cfg 0.5, temperature 0.7, seed 7. Gap after each line 0.30 s, after the hook 0.35 s. Loudness -16 LUFS, true peak -1.5 dB or lower.
3. The runner checks each line by transcription. Every line must come back with 0 word errors. If a line fails, change the seed or reword, never accept it.
4. `cycle.py <slug> words` aligns every word to a time (Whisper + the robust aligner that handles digits and dropped words). Word times drive everything visual.
5. Pauses: 0.25-0.30 s between sentences. Silent tail 0.3 s or less. A 0.5-0.8 s pause after every sentence is a fail (sounds robotic).

---------------------------------------------------------------------
## 5. SCENE DESIGN (scripts/short_<slug>.py)
Start from `short_nye.py` (procedural) or `short_xl.py` (Poly Haven). Copy, never edit the template.

**5.1 The sets.** One set per idea, 40 units apart on the x-axis so lights never spill. Spray short used 4: A closed can (hook), B cutaway can (explanation), C spray test (thin streaks), E spray test (even coat).
**5.2 The look (ShoeBilly style).** Teal wall, dark asphalt floor, 3 area lights (warm key, cool fill, top). Hero in a saturated color. Dark sky at 0.55 strength so the object pops.
**5.3 Hero size.** The hero must fill 40-60% of the frame height. Vertical coverage = 2 x distance x 18 / lens. For a 2.0-tall object at 28 mm lens, distance 3.5 -> 46%. Always compute it, don't eyeball.
**5.4 Cameras.** Lens 28 mm for wides, 30 mm for close-ups. Every camera moves slowly (push in 0.4-0.7 units over the shot). A TRACK_TO aim empty is keyed each frame. Depth of field on, f/8 wide, f/5-6 close.
**5.5 Shots.** A new shot every 1.5-2.5 s. Each shot start time is tied to a spoken word (e.g. "ball" - 0.12 s, "sludge" - 0.15 s). A cut is made on the word that the picture explains. The script asserts every shot is longer than 0.7 s. 15 shots for a 27.6 s short.
**5.6 Cutaway diagram technique.** Show the inside: hollow shell by boolean (outer minus inner), then cut the front half off with a box boolean, so the camera sees a section through the wall. Inside it: translucent liquid (alpha 0.55), opaque settled layer, metal ball. Animate the sludge by scaling z, and the liquid color by keyframing the base color between pale and full.
**5.7 Motion is on the object, never the camera.** The can shakes (rotation and bounce on a parent empty). Camera shake fails the QA gate.
**5.8 3D number text.** Key numbers appear as extruded text on the spoken word ("1 BALL", "1 MIN", "THIN", "EVEN"). Pop in over 4 frames to 1.25x, settle to 1.0x. Text must fit inside 9:16: at 28 mm and 3.0 distance the visible width is only about 2.0 units, so use 5-6 characters at size 0.45-0.6. Place it above the hero, clear of captions (bottom third).
**5.9 Highlights.** The hero part named by the narrator pulses (emission, peak strength about 1.8, never blown out): the ball glows cyan on "ball", "smashes", "minute".
**5.10 Materials.** Real-looking only: tin metal, glossy paint, chrome ball, translucent liquid. No placeholder boxes or blobs.
**5.11 Meta file.** `plan` writes `out/<slug>_meta.json`: shot cuts, glow times, number times, zoom times (smash zooms on key words), whip cuts at every cut, a final boom, and the demo window the gate checks for motion.

---------------------------------------------------------------------
## 6. STILLS TEST (before the long render)
Render one low-res still per shot (360x640, 6 samples, about 3 s each) with `cycle.py <slug> stills <frames...>`. Open the contact sheet. Check each still for: hero size, clipping, text inside frame, nothing empty, nothing floating, believable materials.
Real problems this caught on the spray short (all fixed before the 1-hour render):
- Cutaway can invisible in its own set: parent matrix used before the scene updated. Fix: update the view layer before parenting.
- Can looked like a stubby bottle: radius too large. Fix: radius 0.36, add a cone shoulder, neck and cap.
- Camera too far, hero only 25-30%. Fix: closer, using the formula in 5.3.
- Number text cut off at the top. Fix: aim higher or pull back, check the visible height.
- "EVEN" text outside the shot. Fix: move the camera and aim.
Never start the full render until every still passes.

---------------------------------------------------------------------
## 7. RENDER
- `cycle.py <slug> render` (detached). 540x960, Cycles CPU, 4 samples, OIDN denoise FAST, persistent data, overwrite off so it resumes.
- 2 CPU cores: never two renders at once. Never run anything heavy while it runs. Spray short: 828 frames at about 4.5 s each, about 62 minutes.
- Poll with `cycle.py <slug> status` every 9-10 minutes. Keep the user posted at milestones (start, 60%, done).
- Check free disk before starting (need at least 1 GB). Delete only your own temp files.

---------------------------------------------------------------------
## 8. ASSEMBLY (never skip)
`cycle.py <slug> finish` runs `scripts/assemble60b_jpg.py`: converts frames to JPG, interpolates 30 -> 60 fps, adds zooms on key words, whip transitions on every cut, bloom, a closing boom, procedural SFX, and yellow karaoke captions (Montserrat ExtraBold, current word yellow). Then it runs the gate. A raw render is never a deliverable.

---------------------------------------------------------------------
## 9. QA: THE EVIDENCE YOU MUST SHOW
1. Gate: `gate60.py` with `GATE_V9=1`. All checks must print PASS (60 fps, size, 26-48 s, loudness, peak, hook moves, frames unique, no frozen picture, no shake, demo moves, cadence).
2. Independent checks, run yourself (raw numbers go in the report):
   - `ffprobe`: 540x960, 60/1 fps, duration.
   - `ffmpeg -af ebur128=peak=true`: loudness -16 +/- 1 LUFS and peak -1.5 dBFS or lower.
   - `ffmpeg -vf freezedetect=n=0.003:d=0.3`: zero frozen stretches.
   - `ffmpeg -af silencedetect=n=-45dB:d=0.3`: only the final tail (0.3 s or less).
   - Contact sheet of 12 frames, viewed.
   - Transcribe the final audio and compare it to the script word for word.
3. Decision example: peak was -1.1 dBFS (above the -1.5 bar even though the gate passed). I remuxed the audio 0.6 dB lower without re-rendering the video: -16.5 LUFS, peak -1.8. Always fix a bar miss the cheapest way (audio gain, not a re-render).
4. If the gate fails: fix, rerun that stage and later ones. Fails twice in a row: stop, report exactly what failed, ask the user.
5. Report format: raw selftest output, raw gate output, the numbers above, the frames. No numbers = not done.

---------------------------------------------------------------------
## 10. UPLOAD
1. Only after a full PASS, and never anything on the HOLD list.
2. Title: "Why <Object> <Surprising Thing> <one emoji>", Title Case, one emoji at the end, 5-8 words, true and not clickbait-false. Example: "Why Spray Paint Cans Have A Ball Inside 🎨".
3. Description: 1-2 plain sentences that state the payoff, then 2-3 hashtags (#shorts first). No links, no CTA.
4. Settings: Private + scheduled publish time (the slot from step 1), category Entertainment (24), made for kids = No, not sponsored, AI-use disclosure per checklist, notify subscribers off. Follow `STUDIO_UPLOAD_CHECKLIST.md` with @chrome.
5. Never delete or edit any other video, comment or channel setting.
6. After upload: confirm in Studio's Scheduled list that it shows the right date and time. Then `python tools/log_short.py ...` to record video id, slug, topic, gate result.
7. Next day: read views at 24 h and 72 h and compare to the channel baseline.

---------------------------------------------------------------------
## 11. IF-THEN TABLE
| Situation | Do this |
|---|---|
| Script gate fails on pivot time | Change hook length, not the pivot sentence |
| Voice line has a word error | New seed or reword, rerun that line |
| Fact has only one source | Cut it or soften the wording |
| Still shows hero under 40% | Move the camera closer using the formula |
| Text cut off | Smaller size or shorter text, recheck visible width |
| Render stops | `status`, then rerun render; it resumes (overwrite off) |
| Gate peak/loudness miss | Adjust audio gain and remux, no re-render |
| Frozen frames | Add motion on the object (shake, spin) or a cut, rerender only those frames |
| Disk low | Delete only your own temp files; ask before anything else |
| Studio slot taken | Next free day |
| Anything on HOLD list | Do not upload |

---------------------------------------------------------------------
## 12. NEVER
Never guess a fact. Never skip a stage. Never lower a bar. Never ship a raw render. Never call something "Final" without the evidence in step 9. Never use Minecraft, music, a cloned voice or a pitch shift. Never upload a held or shelved short. Never delete data you did not create. Never run two renders at once.
