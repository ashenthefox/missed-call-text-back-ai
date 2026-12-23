# PIXELS AND LETTERS
Every visual choice on the finished Shorts, down to the number, with the reason and the thing that breaks it. Measured on 49 finished files and read from the code. Sizes are for 1080 x 1920; halve them for 540 x 960.

## 1. The map of the screen
- 1.1 Top strip, y 0 to 280
  - The app draws search, camera and the back arrow here. Nothing readable goes in.
  - Instagram's profile grid (3:4) also cuts everything above y 240.
- 1.2 Hook line, centre y 330
  - Old value 215. At 215 the grid sliced "BURNED 30 TIMES?!" through the middle.
  - Lowest allowed value: 300. Highest: 420, below that it sits on the fox's ears.
- 1.3 The face, y 450 to 1250
  - Eyes at about 45% of the height. In the goat's first frame they sit at y 900.
  - Eyes are the only thing allowed to be bigger than the text.
- 1.4 Captions, centre y 1340
  - Lowest pixel at 1450 or higher up. YouTube's channel name starts between y 1459 and 1620, depending on whose measurement you take. Google's ad template is the strictest: nothing important below y 1248.
  - ShoeBilly sits at 1264 to 1364 and is fine.
- 1.5 Button column, right of x 900, from about y 800 down
  - Captions are at most 800 px wide, so they run from x 140 to 940. A few pixels may touch the column at full width. 86% width (the old setting, 929 px) went well under it.
- 1.6 Bottom, y 1460 to 1920
  - Channel name, title, sound, progress bar. Use it for floor, snow, shadow. Never for a word, a hand or a payoff.

## 2. Captions, letter by letter
- 2.1 Typeface: Montserrat, variable file, set to ExtraBold
  - Why: round, wide letters that survive a small phone. Zack D. Films uses a similar bold, rounded look.
  - What breaks it: if the font file is missing, the code picks another font silently. Check the first frame.
- 2.2 Size
  - ShoeBilly: 13% of the width = 140 px. Fox films: the same card at 92%.
  - Too wide? It shrinks 8% at a time until it fits. A long word like TWENTY-FOUR therefore looks smaller than its neighbours. Digits solve that.
- 2.3 Words per card: 3 at most, usually 1 or 2
  - A card ends at a full stop, comma, question mark or the end of a script line.
  - So the slash marks in the word sheets are not decoration: they decide where the eye rests.
- 2.4 Case: all capitals. One exception after the patch: the s in 1870s stays small, because 1870S reads like a size.
- 2.5 Punctuation: . , ! ? ; : are removed from the captions
  - Apostrophes stay (WASN'T). Hyphens stay.
  - The hook at the top may keep ?! because it is a drawing, not a caption.
- 2.6 Colour
  - Word being spoken: yellow. ShoeBilly 255,225,26 (#FFE11A), fox films 255,222,30 (#FFDE1E).
  - The others: pure white.
  - Outline: black, 16% of the letter size (22 px at 140). It is what keeps white readable on snow.
  - Shadow: 2 right and 4 down at small size, now scaled with the picture. 59% black.
- 2.7 Movement
  - Each new word pops: 82%, then 108%, then 100%, one step per 1/24 second.
  - ShoeBilly's pop grows from the top edge, not the centre, so it seems to drop. Keep it, it is part of the look.
  - Fox films: starts 16% bigger and settles in about a tenth of a second.
- 2.8 Timing
  - The first card is on screen from frame 0. A silent, empty first frame is a lost viewer.
  - A card stays through any pause shorter than 1.2 s. Longer pauses clear the screen 0.18 s after the word. Before a punchline, that empty screen IS the drum roll.
- 2.9 Numbers
  - Old: EIGHTEEN | SEVENTIES. New option: 1870s. Switch: CAP_DIGITS=1.
  - It only changes what is shown. The voice still says the words.
  - On for Ashen. Off for ShoeBilly until SB-1 is read.
  - It leaves small words alone where digits look silly ("one of them", "one very lonely coin").

## 3. The hook and the later on-screen text
- 3.1 Colour code: yellow = the hook and counters. White = a fact. Light blue (120,220,255) = a plan or a trick. Red dot = live.
- 3.2 Size: 88 px for a sentence, 150 for two short words, 104 for years and places, 170 for a counter.
- 3.3 Tilt: 3 degrees for the hook, minus 3 for "THE PLAN". Facts stay straight. Tilt means attitude.
- 3.4 Wobble: 6 px up and down on the hook only.
- 3.5 Outline 14% of the size in near-black 12,10,20, not pure black. It sits softer on a night sky.
- 3.6 ?! only on the hook, only once per film. A second one is shouting.
- 3.7 Counters must move
  - Good: goat 1 to 30 in 1.7 seconds, speeding up, a pop per step, the last one 45% bigger.
  - Bad: chicken "DAYS ALIVE 1" for ten seconds.
- 3.8 Width: never over 800 px. Every hook in state/word_sheets.md was measured. The longest are at 798.

## 4. Colour and light
- 4.1 Final grade, fox films: contrast 1.07, saturation 1.30, gamma 1.02
- 4.2 ShoeBilly: contrast 1.06, saturation 1.12, soft dark corners. "Vivid": contrast 1.14, saturation 1.9, no dark corners.
  - Vivid is close to the edge. Never put 1.9 on top of a scene that is already bright: skin, straw and orange fur clip first.
- 4.3 What the numbers say
  - Goat .44 saturation, .60 brightness. Manhole Covers .23 and .24, and it is the record holder.
  - So colour does not earn views. It makes the character likable and the thumbnail readable. Use it for that.
- 4.4 One hero colour per film: red sneaker, orange flame, straw gold. If two things glow, neither does.
- 4.5 Light: warm key from the front, blue and purple rim from behind. The rim is what separates a black fox from a night sky. Without it he is two eyes in the dark.
- 4.6 Glow (bloom) only on what is really bright: flame, lamp, screen. Threshold 205 of 255.

## 5. Camera and cuts
- 5.1 Lens 25 to 36 mm, close. Wide lens plus close face = big eyes, funny without trying.
- 5.2 Average shot: goat 1.6 s, ShoeBilly 1.7 to 2.1 s. First cut at about 1 second.
- 5.3 Second 4 rule: between seconds 3 and 7 the answer happens. No history, no year, no name.
- 5.4 Whip pan: 9 frames, 40% of the width. Use it to change place, never to hide an empty shot.
- 5.5 Punch zoom: 5 to 12% and gone in a tenth of a second, always on a sound.
- 5.6 Shake: the most liked comment on your best video is "Why the camera shaking like that". Shake only when something hits something.
- 5.7 Drift: ShoeBilly pushes in 3.5% through every shot. Small enough that nobody names it.

## 6. The fox
- 6.1 Ready-made models only. Your words: "Yo don't make the fox model yourself it looks creepy."
- 6.2 Seven eye pictures: open, left, right, down, shock, smug, blink
  - Blink every 2 to 4 seconds or he turns into a toy.
  - Eyes move first, head follows.
- 6.3 One odd prop per film: marshmallow stick, red sneaker, coin. The prop is the joke before a word is said.
- 6.4 Black fur needs a light background right behind the ears.
- 6.5 Never again: the grey fox, the first black fox (cTzL6UvfnK0), visible claws, teeth in a neutral face.

## 7. First frame, last frame
- 7.1 First frame checklist: face, prop, hook, one bright thing, no logo. Cover it with your thumb: can you still tell what is weird?
- 7.2 Last frame: the same picture as the first
  - Level 1: same picture (what the goat does; difference 4 on a scale where 60 to 137 is a hard jump).
  - Level 2: same picture, new meaning. The emu behind the fox is now wearing his hat.
  - Level 2 is worth the extra render: it makes the second watch different from the first.
- 7.3 End on a bright picture, not on black. (Taste and consistency. Measured: films that fade are not watched less.) Never a logo. Never "thanks for watching".

## 8. File settings
- Fox films: 1080x1920, 60 fps, H.264 High, quality 20, sound 192 kbps. Goat: 46 MB for 22 seconds. Windsor's limit is 100 MB, the job's own limit 90.
- ShoeBilly: 540x960, 60 fps, quality 16, about 9 MB.
- 60 fps is a look here, not a need. Movement is drawn at 30 and the frames between are calculated. If hands or whiskers smear, that is why.

## 9. Two-minute eye check before any upload
1. Watch it muted on a phone at half brightness. Can you retell it?
2. Pause at 0.0, 1.0, 4.0 and the last frame. One idea in each?
3. Look at the corners of every sign. Anything cut?
4. Read only the yellow words. Do they make a sentence?
5. Watch it three times in a row. Does the loop click, or bump?
