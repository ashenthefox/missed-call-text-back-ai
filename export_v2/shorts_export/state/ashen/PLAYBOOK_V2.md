# AshenTheFox PLAYBOOK V2 (written 2026-12-11 from the Gelo packaging/voice/animation research, task wf-43d6b15a-001c-8e12-a18a-68460fef1c45)

Read this before every short. Facts below are from the research report; numbers marked (start value) are tuning starts, not measurements.

## A. Packaging
TITLE (Shorts): ALL CAPS, 4-10 words, 25-55 characters, ends with "!!!", states the RULE or premise only, NEVER the twist, no emoji. "In this town" may be dropped from the title (Gelo does that on about half of his best Shorts) but the video still opens with "In this town,".
Templates (fill in, never copy his wording): IN THIS TOWN, ___ IS ILLEGAL!!! / NOBODY HERE IS ALLOWED TO ___!!! / IF YOU ___ AFTER SUNSET, YOU BECOME ___!!! / HALF THE TOWN IS ___ AND HALF IS ___!!! / I AM A ___ THAT ___!!! / HERE, YOUR ___ DECIDES YOUR ___!!! / THE MAYOR BANNED ___ AND NOW ___!!! / EVERY ___ IN THIS TOWN IS SECRETLY ___!!!
Best performers in Gelo's sample: short negation rule (13.1M), split-world concept (9.4M), first-person object POV (6.3M), "in this world" rule (5.6M), "IF ___, YOU ___" (4.8-5.3M). "Everyone ... except me" did worse as a Short (3.6M): do not lean on it.
Compilations (after 10-15 shorts): long-form, Title Case with ONE ALL-CAPS word, ellipsis, numbered: "In This Town, Every Chest Is MIMIC... (Compilation #1)".
DESCRIPTION (English, under 300 chars, same boilerplate every time):
 line 1: one-sentence hook restating the rule in different words
 line 2: "Which rule would break you first? Comment your own town rule. The best one becomes an episode."
 line 3: (add links only when the user gives them; never invent links)
 line 4: #minecraft #minecraftanimation #inthistown #shorts   (3-5 hashtags, max)
 last line: "Minecraft is a trademark of Mojang Studios; this fan animation is not affiliated."
PINNED COMMENT: the upload route cannot comment, so write the pinned-comment text into the report for the user: "Rule #N: <one-line rule>. Reply with the rule YOU'D break first. Top reply gets animated."
COVER FRAME: main character's face reacting to the rule in the middle third, rule object visible, max 3-4 caption words, nothing in the bottom 20 percent or the right button column.
SCHEDULE: one short per day at a fixed slot (current 18:30 ET). Gelo's two known uploads were 14:30 Pacific; test 14:00-16:00 ET later. Do not chase volume.

## B. Voice
The user finds the Chatterbox voice too bad. The ready-to-paste TTS direction prompt for the user's own text-to-speech tool is below. If the user supplies line audio (one file per script line, named by line id), use it instead of Chatterbox: skip cb_vo.py, concatenate with the same gaps, then continue with vtune.py only if the user says so.
Rules from the research: one fixed stock voice (never clone a real creator), one line per take, trim silence, speed 1.1x pitch-locked, 0.15 s gaps (0.35 s before a twist), -14 LUFS, SFX just AFTER the stressed word, music 18-22 dB under the voice.

TTS DIRECTION PROMPT:
You are the narrator of "AshenTheFox - In This Town", a Minecraft story Short for viewers aged 16-25. Voice: young-adult male or neutral, like a slightly tired older brother: mid pitch, not deep, not cartoonish. Baseline delivery is dry and deadpan, about 2.6-3 words per second. You stay calm while the world is absurd; that contrast is the joke. Rules: (1) The first line states the town rule in one breath, flat and matter-of-fact, with a tiny lift on the key noun. (2) Gag lines are quick and clipped, no dramatic pauses; stress the punch word slightly louder, not slower. (3) Before a twist, drop to a near-whisper for exactly one short line, then pause. (4) On the twist or panic beat, jump to hyper: faster, higher, almost breathless, for one or two lines only, then snap back to deadpan for the final line. (5) Never laugh at your own jokes, never stretch words, never add filler like "um" or "so". (6) Read numbers and names clearly. (7) Each line is a separate take.

## C. Character animation (the walk was BAD: diagnosis of mc_blink.py anim())
What the old code does: pure sine swing (amp 34 deg), arms exactly in step with legs (no lag), body bob only 0.03*|sin| blocks (about half a pixel), no hip/shoulder twist, no weight shift, and the step frequency is tied to speed with a fixed factor (f = speed*3.2) so slow walkers (speed 0.6-0.9) shuffle in slow motion and feet slide. The 1.15x voice stretch in assembly also slows every motion by 15 percent.
Fix list (implement in anim() for kind walk/run/hwalk before rendering):
 1. Derive the step rate from speed so feet do not slide: stride per step L = 2*leg_len*sin(amp) (leg 0.75 block, amp 30 deg gives L about 0.75). Step period T = L / speed. Leg angle = amp*sin(pi*lt/T). Never let T exceed 0.7 s or drop below 0.28 s; clamp speed instead.
 2. Walk: 15 frames per step at 30 fps (0.5 s), full cycle 30 frames, arms +/-30 deg in opposition, legs +/-25-30 deg. Run: 6-8 frames per step, arms +/-60-75 deg, legs +/-50-60 deg, forward lean 8-12 deg, bob 0.12-0.15 block.
 3. Bob twice per cycle: dz = bob*(1 - abs(sin(phase)))-style, bob = 0.06 block for walk (start value), lowest just after contact, highest at passing. Head bob 2 frames later.
 4. Arms lag legs by 1-2 frames (use phase offset of about 0.1 rad) and add a slight elbow-less secondary drift: +/-3 deg random-free sine at 2x frequency.
 5. Hips/shoulders counter-rotate 3-6 deg yaw (upper vs legs).
 6. Add weight shift: tiny sideways root sway of 0.02 block at the step frequency.
 7. Starts and stops: 2-4 frame anticipation dip before moving, 1-3 frame overshoot settle on stops; ease the speed in and out over 0.25 s instead of constant speed from frame 0.
 8. Idle: chest breathing 1-2 percent scale or 0.01 block over 60-90 frames, no frozen poses.
 9. Compensate the assembly STRETCH: motion is slowed by STRETCH, so raise walk cadence by the same factor in the render (or render with VO timings already slowed).
MOTION REVIEW (REQUIRED, the old reviews only looked at stills and missed this): for every walk/run shot render a frame strip of 12 consecutive frames at low-res and look at feet planting, arm swing and bob; view the final assembled video as 3 contact strips of 24 consecutive frames from each of 3 different walking shots; watch for sliding feet, same-side arm/leg swing, stiff torso, floating. Fix before the full render.

## D. Face reactions (user rule, 2026-12-11)
Everyone EXCEPT Ashen (roster key milo) gets timed face reactions; Ashen's face stays fixed, no glow or eye-glint.

## E. VOICE LOCK (user's own cloned voice) - added 2026-12-11
- Reference: /home/claude/work/voice/ashen_ref.wav (user's recording, cleaned, 24 kHz mono, 19.5 s). Raw: voice/user_voice_raw.mp3.
- Measured: ~3.3 words/s, median f0 206 Hz, pauses .2-.5 s. Clone test matched pitch (208.6 Hz).
- Generate: `CB_REF=/home/claude/work/voice/ashen_ref.wav CB_WPS=3.6 CB_MAXSTRETCH=1.4 CB_TRIES=3 CB_WORDS=0 venv_tts/bin/python scripts/cb_vo.py <voice_dir> 0.55 0.5 0.75 7` (about 45-50 min for 24 lines). Run `scripts/align_words.py <dir>` if the align step dies.
- NO 1.15 slowdown any more: assemble with STRETCH=1.0 and render with the SAME vo dir. Skip vtune unless the user asks.
- Chatterbox only has an energy knob, so whispers and screams are milder than the user's real voice. If the user dislikes it, ask for per-line audio (/home/claude/work/user_voice/).

## F. LOOK VARIATION (user complaint: "same feels, copy pasted") - added 2026-12-11
- Every short gets a NEW world theme, new sign texts, new bubbles, new gags. Never re-use the same props or "feel" lines in a row. Re-theme via KINDS.update in a mkNAME.py patch (desert/sand/orange for shrink short), SKY colors, sun angle/colour, recolor FOOT/GEYES props.
- Premise should create a visual rule (scale, colour, physics) not just a speech rule.
- Scale gag is built in: A(..., sc=.4) or scs=[(t0,s0),(t1,s1)...] (eased, little overshoot). Bubbles follow scale. `bt=(a,b)` shows a bubble only in that time window.
- Walk: new formula in anim() (see mkshrink.py): cadence from speed, foot-plant bob, arm lag, hip twist. Motion strip was checked 2026-12-11.
- Shot grammar: per-phrase camera, include low macro cameras for tiny people, ring-of-giants POV, rise/whip variety. Keep one cam per phrase max.
- Template chain: mc_charge.py (skibidi) -> mkshrink.py -> mc_shrink.py; script shrink_script.py; shots shrink_shots.py; assembler copy shrink_assemble.py (must import the NEW script module).

## G. STRATEGY vs Gelo (2026-12-12, from the Gelo reports + gelo2 pace data + Ashen analytics)
- Pacing already matches Gelo (his 0.75 cuts/s, median shot 1.2 s; ours ~0.67 cuts/s). Packaging matches. Gaps: premise strength, length (his 110-134 s vs our 65 s), volume (his team ~6/day, ours 1/day), recurring cast + moral ending.
- Never reuse his story premises (his analysed stories: nobody steps on the ground, says their name, poops, uses hands, red forbidden, fridge, haunted son). Copy TEMPLATES only: short negation rule, split-world, first-person object, "if X you Y".
- Pick each premise by: visual in 1 second, rule in <=6 words, obvious "so what happens?" question. Write 10, score, pick the top. Next lane: split-world ("half the town ...").
- Ending should loop into the opener (rewatches); end on the moral beat, not a dead CTA.
- Analytics rule: read each short at 48 h (3 s hold, avg view %, end retention, subs). No big format changes before 5 shorts have data. Then run ONE test at a time (length 100 s, or Title Case vs caps, or slot).
- Ashen channel baseline 2026-12-12: 28-day 23.3K views, +57/-32 subs, all from the Aug-Sep skibidi/aura ~10 s clips (loop at >100% view %). The In-this-town shorts had no data yet at that time.
- Compilation #1 after 10-15 shorts. Do not chase 6/day.

## H. REVIVAL CONTEXT (user 2026-12-12: "whole 1440 sub revival, not a test")
- Ashen = ~1,444 subs (1,946 gained - 502 lost). Built Aug-Oct on 10-12 s looped meme Shorts: median ~6.6k views, hits = stayed-to-watch >=70%. The 10 Shorts longer than 12 s: median ~100 views.
- Nov collapse came right after a format switch (pause, 14 uploads in a week, 21-51 s videos, new titles): reach fell (impressions ~1,200 -> 344), retention did not. Our 65 s stories are another big switch: treat the first 5 as the real risk.
- ShoeBilly lessons that transfer: every Short gets a seed test (~1.2k views there); expansion happens within ~24 h with almost no tail, so the 24 h number is the verdict; hit rate 1/8; the metric that predicts expansion is % viewed vs swiped away (needs Studio screenshots from the user); strange-true/people stories had the higher ceiling, objects the steadier floor; vary look and script shape (inauthentic-content policy).
- Gate for every Ashen short: frame 1 = the rule happening (no establishing shot), rule spoken by 1.5 s, first 3 s must make a swiper stop. Report viewed-vs-swiped at 24 h.

## I. STORY ENGINE (user 2026-12-12; full analysis in state/ashen/GELO_STORY_ANALYSIS_2026-12-12.md)
- Our shrink + skibidi shorts reuse ONE 24-slot skeleton and the same "lonely giant" reveal; several lines were too close to Gelo's wording. FIX: every short drops 2-3 slots and reorders one; every line, name and catchphrase is new.
- BANNED (never write again): "We moved in on a <day> and nobody told us the rule", "Pip the baker", "The town surrounded me. Since you ...", "Then I got it", "It was never angry", "And the mayor?", "Something felt off", "They say if anyone ... wakes up", "Like and subscribe. Or ...", "A giant hand grabbed him", the "lonely giant" reveal.
- One reveal type per short, never repeated: game, body, hunger, grief/love, mayor scam, loophole, countdown, inside-an-object. Rotate genre: comedy / mystery / gross-out / sports / tear-jerker.
- Per gag line: new prop + angle + location; 6+ locations per story; close-ups with face changes; lighting follows mood. Sentences about 5 words, one image each.
- OPEN DECISIONS for the user: delivery speed (Gelo 5 w/s vs our 3.3) and length (110-135 s vs 65 s).

## J. EXTENDED GELO ANALYSIS RULES (2026-12-12, part 2 of state/ashen/GELO_STORY_ANALYSIS_2026-12-12.md)
- Plant 3-5 clues in the opening gags and pay each off later; one gag must secretly be the twist.
- Sound: short (~0.2 s) hit in the gap after most sentences at ~voice level (Gelo 37/min at -18 dB; ours was 18/min at -25 dB); keep ~15% of runtime as gap; bed ~12 dB under voice.
- Delivery: rule line + "nothing happened" deadpan; energy on reveal line + panic beat; 3-4 dB volume swing between lines.
- Visuals: ~30% close-ups with face changes, 10+ locations, one aerial top-down, one extreme low angle, one meaningful prop insert (calendar, clock). Colour one key noun in ~40% of captions, rotating colours.

## K. CHATGPT EXTRACTION RULES (2026-12-12, part 3 of state/ashen/GELO_STORY_ANALYSIS_2026-12-12.md)
- Keep the ban on his catchphrases (17 of 40 Spanish Shorts have a fan quoting them in a top-2 comment: fans link them to him). Make OUR OWN recurring line and OUR OWN recurring character (not a mayor, baker, or love interest of his) and repeat them in every short so fans can quote them.
- Premise mix: alternate a funny rule gag, an emotional payoff (love, friendship, parent and child, loss) and an "I'm an object" POV. His "Nobody can X" peaked 12-17 Oct and is 0 of his latest 20; his recent hits are love, friendship, ageing, a crush. No "Nobody can X" for now.
- Length default 60-95 s. Do NOT go above 95 s unless the user says so (1M+ copycats are 34-100 s, median 58 s). A 2:30 test needs the user's yes. Speed (his 5 w/s vs our 3.3) is still an open question for the user.
- Comment fuel: one recognisable community reference or one arguable loophole per short. The delivery message always includes a pinned-comment line asking for the next rule (the user posts it; never post comments ourselves).
- Before picking a premise read state/ashen/gelo_premises_taken.txt and avoid anything that matches or rhymes. The Spanish channel runs about 3 days ahead of the English one; English copycats follow within days.
- Cadence: one short a day. Volume alone shows no growth in the copycat sample (10 of 24 channels under 10 subs per video).
- Minecraft lane context: largest "in this town" Minecraft channel found has 11.4k subs, three at 3k-11k upload every day or two. The window is weeks; do not skip a day.

## L. SECOND DEEP PASS RULES (2026-12-12, part 4 of state/ashen/GELO_STORY_ANALYSIS_2026-12-12.md)
- LENGTH DECISION (user 2026-12-12: "Default one"): next short defaults to 60-95 s, about 230-330 words at ~3.5 words per second. No 2:30 test unless the user asks.
- Beat timing (% of runtime): world gags at most 12-14% (about 3 gags); rule stated by 15%; "moved in" + hero breaks the rule by 18-20%; consequences to 30%; clues 30-37%; victim 35-46%; mayor scene 47-57%; reveal 66-75%; motive 74-82%; resolution 80-92%; comeuppance 92-96%; outro 97-100%. Our shrink short was late (rule broken at 36%, victim at 53%, gags 0-30%): fix.
- Hook: caption from frame 1; premise spoken in 2.5 s or less; first shot a wide/medium world gag with the rule visible; 2-3 cuts in the first 3 s; first complete gag by 3 s.
- Cuts: hard cuts only (no flash, no fade); about 0.75 per second; median shot 1.3 s; cut 0-120 ms before the first word; about 30% of cuts on a caption-chunk start; about 90% of shots a new composition (returns 10% or less).
- Camera: 60% linear push-in at about 5%/s (5-6% total), 15% pan/tilt, 15% static, 6% pull-out; 3-4 punch zooms a minute; shake in about 10% of shots. Our shrink short already matches these: do not re-tune cut rate, zoom or mix.
- Framing: head at y 25-45% of the frame, above the caption; nothing important below 55% or in the right icon column; x 33-67% in 3 of 4 shots. Captions centred at y about 0.71 (ours was 0.78): one line, 1-3 words, one keyword in a meaning-matched colour on about 40% of chunks. Check against the Shorts title bar on the next short.
- Mix per shot: wide 30 / medium 25 / MCU 10 / close-up 13 / prop insert 13 / ECU 3 / aerial 3 %; eye level 60, low 22, high 13, top-down 3, dutch 2 %. One expression-change close-up in emotional stories (for Minecraft: head turn, mob close-up, or text bubble).
- Light: reveal act (60-75%) at dusk or night, luminance about 0.25-0.35; resolution lifted to 0.4+.
- Ending: comeuppance as a sad-face close-up or a sign 4-6 s before the end; fixed outro shot with the hero centre-front; animated blue thumbs-up about 1.5 s before the end ("Like" blue, "subscribe" yellow); last cut 0.6-1.8 s before the end; not a loop.
- Writing: mix 3-5 word and 10-14 word lines (ours were 65% five words or fewer); name the Thursday victim and repeat the name 2-4 times; one specific number; narrator reports, characters rarely speak; pauses of 0.3-0.8 s for 5-15% of the runtime.

## M. OWN-VIDEO AUDIT RULES (2026-12-12, state/ashen/OWN_VIDEO_AUDIT_2026-12-12.md)
- Our three shorts are one skeleton (24-25 identical slots, 54% shared phrases poop vs skibidi, same giant reveal, same baker, same mayor). Each new short needs a NEW slot list/order, a new reveal type, new victim and antagonist role, new world; run a 3-gram overlap check against all earlier scripts before voicing (stop above 5% shared).
- Hero (Ashen skin, near black) is unreadable in walks: add rim light/contrast on arms, bigger arm swing and bob, 3/4 side angle; review a 12-frame strip of every walk before the full render.
- Idle actors must breathe/sway/turn; no held raised arms.
- Captions: split or shrink any chunk wider than 980 px at 1080 (skibidi had 1121 px, cut off); colour about 40% of chunks; centre y about 0.71.
- Framing: head at 25-45% down; ground under 25% of the frame; no text prop cut by the frame; fix blown-out white interiors.
- Camera: about 15% pan/tilt, median shot about 1.3 s (poop/skibidi were 0.97 s with 24-31% under 0.8 s).
- 8-10 locations per short.

### E2. VOICE PITCH (user order 2026-12-12: "fix the voice pitch a bit to match Gelo's pitch")
After cb_vo + align, BEFORE mixing SFX/music: pitch-shift the voice DOWN 2.0 semitones, duration unchanged, so timings stay valid:
`ffmpeg -y -i <48k voice>.wav -af "rubberband=pitch=0.8909:formant=preserved:pitchq=quality" v48_low.wav`, then rescale to the original RMS, then vo.wav = voice_low + 0.30*sfx, then sit_audio_music.py. Measured (pyin, voiced loud frames): Gelo median about 210 Hz, our raw Chatterbox voice about 241 Hz. Do not clone Gelo's voice; this only moves pitch. Never shift more than 2.5 st without the user's say.

### N. EXPRESSION RULE (user order 2026-12-12, OVERRIDES section D face rule)
Stop editing/swapping facial expressions (no timed face textures: wide/red/scared/etc.). Faces stay as the skin. Get the emotion from Gelo-style body expressiveness (big pose changes, head tilts, arm throws, shakes, squash, camera punch-ins) PLUS emanata: comic symbols floating by the head (sweat drops, anger veins, !, ?, stink lines, sparkles, hearts, spiral dizzy, Z's). Build an emanata prop pool (small textured planes, billboarded, pop-in/pop-out with a scale bounce) and time it to the voice. Ashen (milo) keeps the fixed face as before and may also get emanata.

### O. HYBRID FORMAT (user order 2026-12-12, REPLACES the "In this town" story format in sections A/G/I for NEW shorts)
User: AshenTheFox is now a HYBRID. FACTS ONLY (no invented stories), including HISTORY like Zack D. Films. Length 30-45 s. Mayor-farts short is ON HOLD (not uploaded until the user says).
FROM ShoeBilly/Zack D: render pipeline + blender quality (keep improving it), idea selection and Zack D structure (hook in first 2 s, consequence-first, fixed repeatable format, satisfying ending, color-highlight glow on the object being named, 3D number text, smash zooms), verified facts.
FROM Ashen: Minecraft builds/structures/animation/characters, camera work (section L targets), voice (E + E2 pitch, LOCKED), SFX (must get MORE REALISTIC: layered foley, noise+resonance, reverb tail, no raw sine beeps).
1. TOPICS (never same category twice in a row): how things work; hidden meaning of everyday objects; animal facts; strange TRUE history / corporate disasters; wacky-but-true. NO fiction. NO tragedy/gore/real private people; real history events OK, no living people named in a bad light. Pitch 12, score 0-3 Visual/Hook/Verifiable/Twist/Fresh, pick 11+/15. Every fact and number verified from 2 credible sources, then a second fact-check pass; drop anything unconfirmed. Log in ASHEN_LOG.md, never repeat a premise.
2. SCRIPT: 90-130 words (about 3.5 words/s with 5-10% pauses) = 30-45 s. First line is the hook and states the surprising fact; keep the "In this town ..." opener as the spoken frame where it fits ("In this town, every fire hydrant is colour-coded. Here is why."). One mini-twist at about 60-70%, a satisfying last line. No banned lines (I, K). 3-gram check against all earlier scripts (<5%).
3. VISUALS: every fact is DEMONSTRATED inside a Minecraft-block town/build (scale models, cutaways, cross-sections, timelines as build rows, labelled signs/number props). Ashen (milo, fixed face) narrates on-screen as the guide; side cast reacts via section N (body + emanata, no face edits). 6-8 locations/set pieces, camera per section L (head 25-45% down, ~0.75 cuts/s, 15% pan/tilt, hard cuts), captions y .71 with 1-3 words and ~40% coloured keywords.
4. TITLE (not decided by the user, my call, reported): ALL CAPS, ends "!!!", no emoji, built from search phrasing of the fact (e.g. "IN THIS TOWN, FIRE HYDRANTS ARE COLOR CODED!!!"). Description: hook + comment prompt + #minecraft #minecraftanimation #facts #shorts + Mojang disclaimer + sources line.
5. QUALITY: test render stills with higher quality (BOUNCES=2, OIDN denoise) vs the fast LIT=1 setting at 405x720 and keep the best that fits about 3 h of render (900-1350 frames). 1080x1920 30 fps final. Voice, music (TEMPOREX), loudness -14 LUFS as before.
6. First hybrid short is built interactively with the user (shown BEFORE upload). Later shorts: the daily task builds and uploads (private, scheduled 18:30 ET, one per day).

### O+. USER UPDATE 2026-12-12 (OVERRIDES the rest of O where it conflicts)
- NO MORE "In this town" opener, and no town premise. The IDEA is a ShoeBilly / Zack D. Films idea: take pitches from state/idea_bank.json (lanes: object, people, ...) and the 5 categories (how things work, hidden meaning of objects, animal facts, strange true history, wacky-but-true). Hook = the fact itself ("The first computer bug was a real bug.").
- MOSTLY NON-FICTION like ShoeBilly: true facts/history. An invented story is the rare exception: labeled (fiction), max 1 in 7.
- Look stays the Ashen hybrid: Minecraft-block world, Ashen narrates, fixed face, emanata, Gelo-style body expressiveness.
- Different structure every short (myth-bust, countdown, timeline, cutaway, before/after...). Never the same twice in a row.
- 2026-12-12: creeper short SHELVED at 160/914 frames (work/creep_frames, mc_creep.py, vo_creep_real kept). First hybrid short = "first computer bug was a real moth" (Harvard Mark II, 9 Sep 1947; Edison used "bug" in 1878; Hopper did not make the find). Verified: Smithsonian NMAH, JSTOR Daily, Computer History Museum, IEEE Spectrum, Computerworld.
- Backup queue (verified): wombat cube poop (Soft Matter 2021), Great Stink 1858, jeans watch pocket, gas smell (mercaptan), 108 baseball stitches.

## O++. USER UPDATE 2026-12-13 (voice clarity + upload rule)
- UPLOAD RULE: always upload every new finished short (from chat AND the schedule), private + publish_at 18:30 ET, max 1/day, never twice. Do NOT wait for approval. Still never upload the shelved creeper or the on-hold mayor-farts short.
- VOICE CLARITY V2 (user said old voice was "unclear and hazy"; cause: cloned voice was dull, 2-8 kHz band 10-20 dB too weak, pitch-down made it worse). Chain order: Chatterbox -> 48k -> pitch down 2.0 st (rubberband, formant preserved) -> `mc/voice_clarity_v2.sh in.wav out.wav` (highpass 80, -3.5 dB @260, -1.5 @420, +4 @2.8k, +2 @4.8k, exciter 5k, deesser, compressor 3:1) -> vo.wav = voice + 0.30*sfx (peak-normalise to 0.95) -> `sit_audio_music.py <dir> <total_s> <out> music.mp3 15 4` (music 15 dB under voice, 4 dB duck) -> -14 LUFS.
- Voice gate before upload: spectral centroid 1000-1300 Hz, 2-4k band about -9 dB and 4-8k about -15 dB (relative), whisper worst-10% word probability >= 0.65. Moth short: 0.62 -> 0.70, centroid 759 -> 1118 Hz.
- Fast fix for audio-only changes: remux with `ffmpeg -c:v copy` (no re-render).

## O+++. USER UPDATE 2026-12-13 (TREND SYSTEM, from deep research + own-data analysis)
GOAL: ride trends like the Spizee run did, but with ORIGINAL content so the Oct 1 2026 originality update does not cut reach.
SPIZEE POST-MORTEM (39 Sept-Oct Shorts, 693,571 views, 876 subs = 1.26 subs/1k views): the "@spizee" in the title was NOT the engine (7 videos without it: median 16.3k views vs 12.0k with it; the #1 video, 44k, had no @spizee). What drove views: look-alike content for a huge demand reservoir (Spizee ~24M subs, posts <1/month), stacked meme words (skibidi 20 videos median 16.2k, mango 25.4k, become/turn/morph 18.3k), and very short loops (APV>=130% median 26.3k views vs <110% median 10.9k). Top 11 videos = 59% of views. Subscribers barely converted (best: story/character hooks, e.g. Oliver Tree 2.8/1k, Cat eat Lego 2.8/1k). It decayed when demand saturated and the Oct 1 update began cutting channels that mostly remix others.
KEEP: speed (24-72 h), trend + ONE fixed format, loops, meme vocabulary as flavour, a character/story hook (converts subs). NEVER: other creators' footage/likeness/voice, their @handle, remixing, stacked-keyword titles, buying views, deleting/re-uploading.
DAILY 20-MIN TREND SCAN (daily task STEP 2): (1) YouTube Studio Trends tab / Shorts Trends and trending sounds if reachable, WebSearch for "trending Shorts this week", (2) gaming spikes: Roblox fastest-growing/top charts, Minecraft news (Deep Freeze 26.4/Bedrock 26.70 shipped 2026-12-08: ice caves, frostbite zombie), big game launches, (3) meme velocity: Know Your Meme weekly roundup/trending, Daily Dot memes, (4) outliers: vidIQ/ChannelCrawler fastest growing, Zack D. Films/Minecraft animation channels' newest hits, (5) pick ONE trend.
10-MIN VALIDATION (need 6 of 8): rising not peaked; 16-25 fit; supply gap (<10 original Minecraft/animation Shorts on it in 72 h but one outlier proves demand); a TRUE surprising fact angle in 25-40 s; fits the Ashen Minecraft-3D format with no one else's footage; copyright-clean (no creator clips/voice; music = TEMPOREX per user, flag claims); understandable to someone who never heard of the trend; loopable (last line flows into the first).
TREND-FACT FORMATS (best first): "the real story behind [trending thing]"; "[trending game/meme] but it's real history"; relatable Minecraft scenario; nostalgia/post-brainrot fact (Great Meme Reset: Doge etc.). Trend is fuel, the verified fact is the product. Always verify facts with 2 sources.
PACKAGING: title = Title Case, 4-10 words, curiosity statement + ONE emoji (Zack D. Films pattern); NO ALL CAPS, NO "!!!", NO @handles, NO stacked meme words. Frame 1 = the payoff image already on screen + 3-5 burned-in words (it acts as the thumbnail). Hook line under 1.5 s. Captions out of the bottom 15-20%. End on a line that flows into the first line (loop). Length default 25-40 s; every 4th short test 13-20 s or 50-60 s and log it.
STUDIO READ-OUT after each upload at 24 h/72 h/7 d (ask user to relay, or via API): Shown in feed, Stayed to watch, avg view %, traffic source split, new vs returning, subs per 1k engaged views. DEAD CHANNEL TEST (14 days): day 7 - median Shown in feed >=5x baseline (baseline likely <50) = recovering; day 14 - >=10x and Shorts feed >70% of views = revive; if still <50 per Short while ShoeBilly_ is healthy, move the format to a fresh channel and keep Ashen at 1 original Short/week. Do NOT pause (TeamYouTube found no link between breaks and views). User rule stays: always upload.
DAY-0 STUDIO CHECKS (user must do, Claude cannot see them): Copyright column (claims on TEMPOREX Numbers?), Restrictions/AI label, Shown in feed + Stayed to watch per recent Short. Made-for-kids = false is already set on every Claude upload.

## O++++. TREND ENGINE (2026-12-13): read TREND_ROUTINE.md every run
Weekly (Sundays) deep scan builds the 7-day queue in state/ashen/trend_queue.json; monthly (1st) review rebuilds the calendar, learns winners, checks the 14-day pilot rules; every run does a 5-min mini-scan. Calendar = state/ashen/trend_calendar.json, results = state/ashen/trend_ledger.json.
## WINNERS (auto)  (the weekly scan rewrites this: what worked / what did not)
- (empty until the first weekly scan with 48h+ of data after 2026-12-14)

## VOICE OVERRIDE (user order 2026-12-13, supersedes the VOICE step of the daily task prompt)
Use the ShoeBilly default narrator for EVERY Ashen short: NO CB_REF (no cloned voice), NO pitch shift. Command: `CB_WPS=3.6 CB_MAXSTRETCH=1.4 CB_TRIES=3 CB_WORDS=0 venv_tts/bin/python scripts/cb_vo.py <dir> 0.35 0.5 0.7 7`, then align_words, build_words, `mc/voice_clarity_v2.sh v48.wav clear_voice.wav`, mix with SFX/music as before. Gate: whisper worst-10% >= 0.65 on the voice-only file.


## P. SELF-AUDIT 2026-12-13 (ice-caves short + channel data) - FIX LIST, binding for next shorts
1. Neighbour signs clip into frame edges (REA / NT fragments in most shots): one sign per shot, nooks >=12 blocks apart or signs hidden per camera.
2. Daylight open-top scenes wash out "glow" topics: use a dark/dusk sky or low SUN for cave/night/glow facts so emissive blocks read; keep top 25% of frame from being empty sky (tilt camera down).
3. Milo missing or cut at the bottom edge in about half the shots: keep him fully in frame in every shot (cam distance >=4.5 from him).
4. Demos need contrast: rays/bubbles on a dark backdrop, thicker beams, and show the loss (red beam visibly ends) with a number prop.
5. Trend freshness: a trend-linked short must publish within 48 h of finishing; do not queue it behind older shorts (ice caves published 7 days after the Deep Freeze drop).
6. Narrator consistency: one narrator across the channel (user ordered the ShoeBilly default voice 2026-12-13); do not mix clone/default.
7. Hook: first line should be a curiosity gap or number, not a single word.
8. Analytics: API lags 24-48 h; Shorts feed only 59 views in 7 days channel-wide, channel page 188, search 75 (Dec 6-13): feed distribution still dead; need Studio Shown in feed / Stayed to watch from the user.

## Q. STYLE V3 (user order 2026-12-13): LESS CLUTTER, ShoeBilly-style annotations. BINDING for every new Ashen short
Code: `ann_lib.py` (+ `mkice3.py` shows how to splice it into a generated scene before the "timings" marker; `ice3_labels.py` shows usage). Tested on stills 2026-12-13.
1. NO wall/post signs. Hide them (`ob.hide_render=True` in `sign()`), never show a sign texture.
2. Words and numbers are 3D pop-in text: `T3(text, (x,y,z), ct, t0, dur, col, size)` - Anton font, extruded, coloured emission strength 0.85 (higher blows out), dark shadow behind. Pops 0 -> 125% -> 100% on the spoken word (t0 = word time inside the camera). Max 1-3 words per label; auto-shrinks to fit 4.4 blocks wide.
3. Highlight the subject: `FRAME(cx, y, z0, w, h, ct, t0)` glow rectangle; `ARROW(x,y,z,ct,t0)` bobbing arrow. Attach with `LABEL(shot_id, cam_index, [lambda ct: ...])`.
4. ONE focus per camera: max one 3D label + one frame/arrow on screen; no extra props competing. Colour by meaning: red = danger/loss, cyan = ice/water, yellow = key number, white = neutral, purple = "all colours".
5. Label height z about 3-4.5 so it stays inside 9:16; Milo fully in frame (cam dist >= 4.5).
6. Glow-topic scenes: use `NIGHT=1` env (darker blue sky) or a low sun; empty sky band = bad.
7. Still to add when time allows (ShoeBilly extras): smash-zoom, shake and whip cuts in `ice_assemble.py` at the numbers; bloom. Always render a low-res `stills all` sheet of every label shot before the full render.
8. Re-voice/re-render of ice caves in v3 style only if the user asks.

## R. ZACH D. FILMS TOP-30 ALL-TIME TEARDOWN (user upload, analysed 2026-12-13; measured, binding)
Data (30 videos): avg 30.6 s, 85 words, 2.78 words/s (range 2.4-3.5), voice starts at t=0.0, 0.7 s tail after last word, ~7 pauses >0.3 s (max ~0.6 s), all mastered -14 LUFS, loudness range only ~2 LU (flat, no big dynamics). Low-frequency impact/whoosh about 0.3/s (a hit every ~3 s) plus high-band tick/pop about 0.5/s. 1296x2304 or 1080x1920, 30 fps. Hard cuts are rare (avg ~3); it is continuous motion on ONE subject.
1. HOOK: frame 1 is already the macro payoff close-up (wound, tooth, bee, spoon), voice starts instantly, first sentence is one conditional/question: "If you ...", "When a ...", "Have you ever wondered ..." (28/30). No title card, no intro, no logo.
2. VISUAL: one huge subject filling the frame, bright flat saturated gradient background (sky blue, green, white), human/body close-ups; NO wall signs or scene text. Only text = bottom-third word-by-word captions, 2-3 words at a time, white bold with dark outline, current word only.
3. STRUCTURE: setup (what normally happens) -> consequence/twist -> cause-and-effect explanation -> short wrap-up line, last words land with 0.7 s of room. Plain words, no jargon.
4. PACE: ~2.8 wps average, a beat every sentence; Ashen target 2.8-3.2 wps (our 3.6 cap is too fast; prefer 3.0).
5. SOUND (corrected after per-video study): voice dominant; anything else sits 4-5 dB under it. Impacts are RARE (about 2 per video) and land on punch zooms/reveals; small pops on emphasised words. No constant whooshes, no ambience beds.
6. For Ashen: keep ONE subject per shot, captions bottom-third 2-3 words, pop-in 3D text only for a key number/word (max one per shot).

## S. ART + CAMERA RULES FROM THE PER-VIDEO STUDY (full notes: ZACH_TOP30_STUDY.md; binding)
1. Composition: hero dead centre (x 0.5, y 0.5), fills 55-70% of the frame, symmetric; keep the bottom third (y 70-80%) free for captions; nothing important at the edges.
2. Palette: flat sky-blue/cyan gradient backdrop for most topics, warm subject on it; mean saturation ~0.45-0.65, brightness 0.6-0.8. Dark topics = deep navy with ONE bright accent (glow). Colour-code cause vs effect (red = harm, yellow = signal).
3. Structure: macro opening of the payoff subject -> whip/blur transition between 5 and 8.5 s into the explanation -> cutaway/cross-section diagram -> scale or escalation gag (compare against a known object) -> return to the opening subject, resolved.
4. Camera: mostly continuous push-ins on ONE subject (1-5 s slow zoom), only ~3 hard cuts per 30 s; 1-3 punch zooms (x1.5-2 in 0.3 s) at reveals; pull-back wide at the end.
5. Brand in the world (Ashen logo on shirt/props), not as an overlay. Captions bottom third, 2-3 words.
6. Pop-in 3D text is OUR addition (Zach top-30 has none): use only for one key number/word per short.

## T. FULL-DOSSIER OVERRIDES (ZACH_FULL_DOSSIER.md, binding; these beat earlier sound/music rules)
1. SOUND: NO MUSIC BED (Zach top-30 are voice-only; silent tail). Voice at -14 LUFS, about 5 SFX per short on reveals/word emphasis only. Supersedes the TEMPOREX bed rule (also removes the Content ID risk).
2. SCRIPT: 80-90 words at about 2.8 wps (~30 s); hook = ONE sentence of 11-18 words ("If you...", "When a...", "Have you ever wondered..."); a pivot ("But...", "You see,", "Well,") at 5-7 s; 3-5 cause->effect sentences, each a NEW image; one absurd number + one familiar comparison; last line = resolution, no CTA.
3. SHOTS: 1-2 long continuous moves (5-9 s), one burst of 3-6 flash cuts (0.2-0.4 s) with motion blur, one punch zoom at the biggest reveal, a whip at 5-8.5 s, black/white flash bridge, end on pull-back/resolved picture.
4. LOOK: gradient sky backdrop, hero centred, shallow depth of field (centre sharp, edge soft), glossy specular materials, no vignette, soft shadows.

## U. SENTENCE-LEVEL TOOLKIT (from ZACH_SENTENCE_NOTES.md, 30 videos, ~120 sentences studied; binding)
Plan every Ashen short as a sentence table: sentence -> hero object state change -> camera -> highlight colour. Use the 15-point MASTER TOOLKIT at the bottom of ZACH_SENTENCE_NOTES.md. Minimum per short: frame-1 action, belief pose -> world switch at 5-8 s, emissive highlight on the explained object, one 3D arrow or glyph made of the topic material, colour-coded cause/effect, a scale ladder or comparison, bookend ending, silence. Caption chunk every ~0.9 s at y 0.75.

## V. KFC PROOF SHORT LESSONS (first short on the full Zach-derived pipeline; binding)
1. Sky-gradient diorama beats walls: floor-only sets 30 blocks apart on x, no back wall, the day-sky gradient is the backdrop (reads like Zach's gradient stage). Walls looked flat teal.
2. 3D text is readable only from the -y side: every camera must look toward +y. A camera looking back toward -y shows mirrored text (the "HUGE LINES" test).
3. Frame width at distance d with focal f (sensor 36) is d*36/f. Place labels camera-relative (TCL helper in kfc_labels.py) with fill .55-.8 of that width; long words (8-9 letters) are short and wide, so stack words on separate lines.
4. Text style: face extrude .05, shadow extrude .03 at offset (.07,.11,-.08). The old deep shadow (.32) smeared letters when seen from below. Red/orange/purple need emission .4-.5 (they wash to salmon at .85).
5. Check text at full 720x1280 denoised stills: 405x720 noisy stills made good text look garbled.
6. Animated pools (tower, gold stacks) use scale tuples; emission .55 keeps them solid red/gold.
7. Queue = a column receding in y toward the door, not a row along x (the narrow portrait frame cuts rows).
8. Voice gate: whisper-small worst-10% mean can sit near 0.57-0.63 on a word-perfect transcript (brand words, digits, "Kentucky", "chicken"). Check the transcript text too; log the number and continue if the transcript is exact. Whisper also hallucinates "thank you for watching" in the tail: trim raw_words per line to the script token count before build_words.
9. align_words.py can crash in the reconcile step (invalid interval); raw_words.json is already written, so run build_words.py on it.
10. Speed: ~10.5 s/frame at 720x1280 SPP4 DENOISE1 on this scene, 906 frames = 2.6 h. Plan the day around it; one render at a time.
