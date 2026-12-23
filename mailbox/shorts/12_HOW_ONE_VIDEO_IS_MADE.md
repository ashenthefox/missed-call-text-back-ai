# HOW ONE VIDEO IS MADE, EVERY CHOICE
Written from the last two finished films (shoe thief, straw goat) and the running one (12 grapes). Typical cost: 4 to 6 hours on 2 processor cores, of which 2 to 2.5 hours are the final render.

## 1. Pick the story (20 to 40 min)
1. Ask what people type right now. Google and YouTube autocomplete, for the US and for the countries that watch (Philippines, Mexico, Thailand).
   `curl "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=en&gl=US&q=..."` (leave `ds=yt` out for Google).
2. Keep it only if all are true: it is TRUE, it can be SHOWN, a stranger gets it with the sound off, and the answer surprises.
3. Seasonal topic: it must be public 2 to 4 days before the peak, because search needs time.
4. Open two sources. Not search snippets, the pages. Write the links in the script file.
5. When sources disagree, write around it. Example: the 12 grapes started in the 1880s or in 1909, so the line only says farmers "helped it spread".
6. Check it isn't used: both published.json files, topic_queue.md, script_packs.md.

## 2. Write it (30 min)
- 60 to 75 words, 20 to 25 seconds. One idea per sentence. 3 to 11 words each.
- Sentence 1 = the strange fact with the search word in it. No greeting, no question about the viewer.
- Seconds 3 to 7 = the answer HAPPENS on screen. No names, dates or places before second 7.
- One gag, never in the last 2 seconds.
- Last line sends the eye back to the first picture. Never "subscribe".
- Read it aloud against the picture list. If a sentence has no picture, cut the sentence.

## 3. Voice (10 to 20 min of computing)
- Chatterbox, built-in voice, exaggeration 0.35, cfg 0.5, temperature 0.7, seed 7. Up to 3 takes per line, the best one wins.
- Whisper listens to every take. More than 20% wrong words = new take.
- Hard words get a respelling in the "say" field ("Gavle" needed one). The caption keeps the real spelling.
- Each line is stretched 0.93 to 1.12 so the speed stays even. Silence before the first word is cut to under 0.1 s.
- **The picture is cut to the voice, never the other way round.**

## 4. Shot list
- 9 to 13 shots in 20 to 25 s. New shot on a new sentence.
- For each shot write: what CHANGES, where the camera is, what the fox feels. "Fox looks at X" is not a shot.
- Shot 1 is the poster: huge face, one wrong thing, one hook sticker.
- Make 3 different first frames as stills, put them side by side at phone size, take the strangest.

## 5. Build
- Characters: `ready.find("word")` in the free library, 8,500 models. Whole model, never assembled. Colour is painted into its own texture. Bones: body, head, ears, tail, paws.
- Objects and places may be built by hand.
- Emotions come from painted eye states (open, left, right, down, shock, smug, blink), ears, head tilt, squash. Not from a mouth.
- Props the fox holds hang on the neck bone, so they move with him.
- Every shot gets one warm key light, one blue and one purple light from behind. The purple edge is what makes a black fox readable.

## 6. Check before the long render (this step saves the day)
1. **Stills, 360x640,** 2 to 3 per shot, on one sheet. Fix. Second round.
2. **Motion preview,** every third frame at 216x384. Takes 5 to 15 minutes. Watch cuts, framing, caption overlap.
3. **Zoom to 200%** on faces, elbows, cuffs, hands, doors. Five faults in the shoe film were only visible there.
4. Ask three times "why would a stranger swipe": at 1.5 s, 5 s, 12 s. Fix it now.

## 7. Final render
- 720x1280, 4 samples, denoised, 30 frames a second. Fast shots also get REAL in-between frames (HALF=1). Slow shots are interpolated to 60.
- Runs in the background, one process, resumes by itself: run the same command again and it only makes missing frames.
- To redo one shot: delete its frames, run again.
- Look at frames from every shot while it runs, not after.

## 8. Finish
- Upscale to 1080x1920, sharpen, light glow, captions, HUD, sounds, voice, colour. All in one script per film (`finish_*.py`).
- Sounds are made in code, about 15 kinds. No music.

## 9. Check the finished file
| Check | Pass |
|---|---|
| Whisper transcript of the final file | Every word right |
| Loudness | About -15 LUFS, peak at or under -1.5 |
| First frame, full size | Hook sticker fully inside, face readable |
| Sheet of 12+ frames | No text over a face, no cut-off text, no clipping |
| Frozen picture | Never over 0.5 s |
| Mute test | Understandable without sound |
| Next to the best earlier film | Not flatter, greyer or emptier |

`gate60.py` says FAIL for size and duration on 1080p films under 26 s. That is expected. Any other FAIL is real.

## 10. Upload, once
1. Put the mp4 on GitHub, use the link with the commit number, download it back and compare.
2. Ashen: Zapier, private, publish time, category 24, not for kids, no subscriber ping, Spanish and Filipino titles. Zapier says 429: Windsor, one time.
3. Before any retry look at the channel's private list. **An error message does not prove the upload failed.**
4. Read it back in Windsor: private, right time, no twin.

## 11. Write it down
published.json, next_brief.md, a short report, the frame sheet, one line in learning_log.md. If a date moved, change EVERY file that repeats it. On 12-23 eight lines still had old dates.
