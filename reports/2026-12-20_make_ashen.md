# 2026-12-20 Ashen make A-1 n=1 (camels): DONE (uploaded private, scheduled)

Video Y6NMmdQ4W_w, "The US Army Imported Camels To Texas 🐪", private, publish_at 2026-12-20T23:30:00Z (echoed by YouTube via Zapier, connection 0225b841-d0ca-89b9-b759-ef399e0af8a8 = the default and only YouTube connection). File: shorts/2026-12-20_camels.mp4 (24.07 s, 540x960, 60 fps; hosting URL returned 206 for a 0-99 range). Slot: lane-C had no earlier episode; non-lane-C explainers already share 12-20 (they may share), so next free lane-C slot = today 23:30Z.
Reading taken: the 12-20 goldfish report above (kept below) has no 'bet: A-1' line, so it does not count; made pack L1 camels (marked USED in state/topic_queue.md before making). Next pack: L4 headless chicken.

bet: A-1
n: 1 of 5 (L1 camels)
pack: L1 CAMELS (state/script_packs.md), title adapted to 'The US Army Imported Camels To Texas'
hook_text: ARMY BOUGHT CAMELS?! (frame 0 caption) with HUD CAMELS 33; spoken hook "The US Army once bought thirty-three camels." (7 words)
length_s: 24.07 (24.0 s voice+tail; cap 27 not approached)
first_frame: fox in a blue cavalry cap, extreme close-up, huge scream expression, a camel head looming behind his shoulder, HUD CAMELS / 33 and the claim caption visible, no logo or title card
face-closeup: yes (fox face fills the frame at 0 s, and the last shot pulls back to the exact same pose)
counter: yes (CAMELS 33 -> 32 at 'died' -> 34 at 'calves'/'landed' -> 33 on the loop frame)
gag: Ashen salutes the camels and the camel spits on his cap (PTOO! caption, cap flies off, fox screams). Spat at 19.4 s; the last line 'Camels in Texas. True story.' starts 21.2 s, so the gag is not in the last 2 s
loop: yes; S7 pulls back to the frame-0 pose, the counter returns to 33; end fade-out removed for this run (NOFADE=1 in assemble60b_jpg.py) so the last frame is a bright frame-0 match. No CTA, no spoken tease.
sources (2+ opened per fact, 2026-12-20): army.mil https://www.army.mil/article/19778 (opened: $30,000 on 3 Mar 1855; first group 33 camels; USS Supply sailed 15 Feb 1856; landed Indianola TX 14 May 1856; 66 camels sold at auction in 1866) ; History Today https://www.historytoday.com/archive/history-matters/rise-and-fall-us-army-camel-corps (opened: $30,000 in 1855; 33 aboard; 34 landed Indianola May 1856, one died, two calves born) ; Wikipedia https://en.wikipedia.org/wiki/United_States_Camel_Corps (opened: 33 acquired; 34 unloaded 14 May 1856 'a net gain of one'; sold at auction 1864 and 66 camels sold 1866). Spoken 'sold them off in the eighteen sixties' is the hedge covering 1864/1866. Skipped: the pack's 'camel is Turkey/Egypt/Tunisia' and '5 Arab and Turkish drivers' details (not spoken).
search_phrase: WebSearch "US Army Camel Corps 1855 Congress $30,000 camels landed Indianola Texas May 1856 USS Supply 34 camels". YouTube autocomplete NOT checked (no autocomplete tool in this run), demand for the exact title phrase UNKNOWN.
mute-test: PASS (frame 0-2 s: fox scream + 'ARMY BOUGHT CAMELS?!' + CAMELS 33 readable with sound off; herd of 33 camels at 1 s; money bag $30,000 at 4 s)
swipe-risks-fixed (ADVERSARIAL REVIEW, one re-render of all 722 frames): at 1.5 s the HUD plates and caption were low-contrast grey-on-lavender (fixed: dark emissive plates, brighter text); at 1.5-2.9 s a stray round gavel block showed in the herd shot (fixed: hidden until the 'sold' shot); at 12-17 s the Texas/sold beats were a static line and the herd (fixed in part: kept short cuts 1.4-2.2 s; the 'sold' beat has the gavel slam + SOLD! stamp); the spit blob was invisible (fixed: bigger emissive blob and the cut to the fox moved to 0.3 s after the spit; blob is still small in the final, see soft spots); the last 0.15 s faded to black which broke the loop (fixed: NOFADE).

## Script (59 words, default Chatterbox narrator 0.35/0.5/0.7 seed 7, hook took 3 attempts, whisper transcript of the final audio matches the script word for word)
The US Army once bought thirty-three camels. / So Congress paid thirty thousand dollars in eighteen fifty-five. / At sea, one camel died, but two calves were born. / In May, eighteen fifty-six, thirty-four camels landed in Texas. / The army sold them off in the eighteen sixties. / Ashen saluted the camels. The camel spat on his hat. / Camels in Texas. True story.
Claim notes: no purpose of the camels is spoken (sources opened did not state it in the pages read). 'died' is shown as the camel tipping over with a halo and a -1 on the counter, no blood. The coin rain, salute and hat-spit are jokes about the fox; the description says so.

## QA
Script gate PASS (GATE_WORDS=56-70 GATE_HOOK=5 GATE_PIVOT=1 GATE_LEN=24). gate60 GATE_V9 all PASS on both renders (60 fps, 540x960, 24.07 s, hook_move 33.7, dup 0, frozen 0, no shake, demo moves, cadence); duration window GATE_DUR_MIN=17 GATE_DUR_MAX=27. Raw audio -15.8 LUFS / peak -1.3 dBFS; remuxed -0.5 dB: final -16.3 LUFS, true peak -1.8 dBFS. freezedetect and blackdetect empty; silence only at phrase gaps and the 1.25 s loop tail. 20 frames sampled twice (0, 0.6, 1.2-5.5 s and the rest, plus 6 frames around the gag) and the stills sheets looked at.
Known soft spots: look is pastel/washed in the sand and sea; the camels are simple and a bit spindly on the ship; the spit blob is small and mostly implied by 'PTOO!' and the flying cap; HUD plates are plain black boxes; the salute arm is a raised grey arm beside the head rather than a hand at the brim; the 'PTOO!' plate smears slightly in the 60 fps interpolation.
Env: setup.py ran clean on the first try (venv_tts resolver conflict then fallback install finished; doctor problems []; the 'example video present' self-test line FAILs and is irrelevant). pkg_resources fixed with setuptools<81. Render ~4.1 s/frame (two renders of 722 frames, 50 min each). Disk 52 GB free. Frames in camels_frames_v1 and camels_frames deleted after upload.
Read at 24 h / 72 h: A-1 reads at n=5 (about 2027-01-02): KEEP if median >= 300 views at 72 h or any >= 1,000.

---
# (earlier same-day report, kept for history: goldfish flagship, made before the V2 revamp, does not count toward A-1)
# 2026-12-20 Ashen make: DONE (uploaded private, scheduled)

Video cmqgBnTHlPc, "Ashen Thought Goldfish Forget In 3 Seconds. He Was Wrong 🦊 #1", private, publish_at 2026-12-23T23:30:00Z (echoed by YouTube via Zapier). File: shorts/2026-12-20_goldfish-memory.mp4 (18.4 s, 540x960, 60 fps). Slot: published.json held 12-20, 12-21, 12-22, 12-24, so next free = 12-23.
Reading taken (nothing unattended-ambiguous): no ASHEN 2.0 make report existed yet (last were 12-16 and 12-18 zipper), so lane rotation starts with the flagship myth-bust (state/ashen_strategy.md episode 1) in the RULE 90 shape (fox face as the hero). Next lane = B skit.

lane: flagship myth-bust ("Ashen Thought ... He Was Wrong"), A/B/C/D rotation starts next with B
episode: 1 (goldfish 3-second memory myth)
mascot: yes, ORIGINAL ash-grey fox with orange scarf, built procedurally in mc/goldfish_script.py + scripts/short_goldfish.py (reusable asset code: fox rig, goldfish, camera-parented HUD helper)
trend-source: n/a (flagship). Trend check done: WebSearch 'trending topics this week YouTube Shorts December 2026' returned only year-end lists (YouTube 2026 recap, GTA VI, World Cup); no safe specific premise found, so trend-premise: none
recurring-character: yes; trend-premise: none
object_class: animal / misconception (goldfish)
hook_text: 3 SECONDS?! (frame 0 caption); spoken hook "Ashen says goldfish forget everything in three seconds." (8 words)
series: Ashen Thought #1
length_s: 18.4. Length rule used: RULE 90 (18-22 s, under 45 words; 44 words) rather than the task's ~24 s default; 27 s cap not approached. Duration gate window set to 17-27 via GATE_DUR_MIN/MAX.
first_frame: extreme close-up of the fox mid-scream, huge eyes, "3 SECONDS?!" caption visible at frame 0, no logo or title card
face-closeup: yes (fox face fills frame at 0 s, again as the closing frame)
loop: last shot (S5) pulls back to the exact frame-0 camera pose and expression (fox scream); caption flips from "3 SECONDS?!" to "WRONG!"; no 'Next:' tease (RULE 91 T25)
sources: https://livescience.com/goldfish-memory.html (opened: 3-second memory is a "complete myth"; goldfish learned to push a red paddle for food and not a blue one; memories last weeks, months, years) ; https://www.discoverwildlife.com/fish/goldfish-memory (opened: "can retain memories for at least three months"; Plymouth lever experiment). Supporting: https://scienceblog.com/goldfish-memory-myth-months-levers-colours/ (opened: odour discrimination retained at least three months).
search_phrase: WebSearch "goldfish memory three seconds myth months study". YouTube autocomplete NOT checked (no autocomplete tool in this run), so demand for the exact phrase is UNKNOWN.
second3to5_change: first payoff at 2.15 s (goldfish presses the red paddle, counter "1"); at 3.3 s hard cut to the fox's shocked face and "WRONG" caption; at 4.9 s cut to the tank with red and blue paddles
gag: Ashen forgot where he put the paddle: the red paddle is sitting on his own head (reveal at 14.7 s, top-down shot). One gag, not in the last 2 s (last line "Ashen was wrong." starts at 16.2 s, 2.2 s before the end).
first5: 0-0.9 s fox scream close-up + caption; 0.9-1.8 s goldfish close-up with GOLDFISH label; 1.8-3.3 s wide: fox smug beside tank, first press and counter 1 at 2.15 s; 3.3-4.9 s fox realisation, WRONG pops at 3.98 s; 4.9 s tank, learned/red paddle.
subscribe-reason: a stranger who watched only this would subscribe to see which myth the always-wrong fox gets corrected on next.
radical: fox-face yes, beats 3 (smirk, scream, 9999), counter yes (1, 3, 10, 100, 9999 game HUD on every camera)
increment: first Ashen Short with a recurring fox face and a game counter, no end tease, frame-0 reaction close-up vs the previous object-only zipper Short (15.3 s, tease "Next, QR codes", no character)
originality QA: palette (mint wall, warm wood, orange fish), camera moves (orbit/push-ins on a character) and set differ from the last 5 Ashen uploads (violet wall zipper, teal/asphalt object Shorts). No Zack D. elements, no copyrighted characters or footage, no music.
opener-tension: confident wrong claim about to be punished (the scream frame promises the correction)
audit/cluster: opening and closing lines are new (no earlier script repeats them); script gate 3-gram overlap 2.4% (<5%)

## Script (44 words, default Chatterbox narrator 0.35/0.5/0.7 seed 7, whisper WER 0 on 4 of 5 lines; hook 0.125 = one extra whisper token, transcript matches)
Ashen says goldfish forget everything in three seconds. / Well, wrong. They learned to push the red paddle for food, not blue. / They can remember things for at least three months. / The goldfish remembers the paddle. Ashen forgot where he put it. / Ashen was wrong.
Claim notes: "red paddle, not blue" and "months" come from the sources; the paddle and the months are two separate findings and the Short does not claim the paddle fish lasted months. HUD counter 1/3/10/100/9999 is a game gag (presses), not a factual claim; the scene's gags are fiction and the description says so.

## QA
gate script PASS; gate60 GATE_V9 all PASS (60 fps, 540x960, 18.4 s, hook_move 27.6, dup 0, frozen 0, no shake, demo moves, cadence). Raw audio -16.0 LUFS / peak -1.2 dBFS; remuxed -0.4 dB: final -16.4 LUFS, peak -1.7 dBFS. blackdetect and freezedetect empty; only silence is the 1.27 s loop tail. 15 frames sampled (0, 0.5, 1.2, 2, 3, 4.2, 5.6, 6.8, 8.5, 10.2, 12.5, 14.4, 15.5, 17, 18.3 s) and the stills contact sheet looked at; frame sheet saved as reports/2026-12-20_make_ashen_stills.jpg.
Fixed in QA: camera-parented HUD copies from other shots were visible (scale keys), WRONG caption overlapped the counter and then clipped the frame edge (re-rendered S2 twice), fox/camera spacing tightened.
Known soft spots: look is pastel and a little washed; fish colour is pale in water; karaoke captions sit lower-middle. Disclosure box AI use = No stays (stylised 3D, non-person narrator).
Env: setup.py needed no fixes (venv_tts first pip pass hit a resolver conflict but the fallback install finished; doctor problems []). Render 40 min CPU. Frames and temp files deleted after upload. Peak/duration gate env: GATE_WORDS=35-50 GATE_HOOK=5 GATE_PIVOT=1 GATE_LEN=24 GATE_DUR_MIN=17 GATE_DUR_MAX=27.
Read at 24 h / 72 h: KEEP if 300 views at 72 h, KILL the failing beat if under 30 (RULE 90). Series T25 (no end tease) is 1 of 3.
