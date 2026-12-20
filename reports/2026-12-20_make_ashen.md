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
