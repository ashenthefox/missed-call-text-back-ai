# HARSH REVIEW
Everything wrong with the YouTube, schedule and Instagram operation on 2026-12-23, worst first. Each item branches: proof, why it hurts, what is underneath it, the fix, who does it.
"Patch" = already fixed in fixes/fixes.patch, tested, waiting for your GO. "You" = no tool can do it.

## A. Can stop the machine

**A1. Windsor is a trial and probably ends about 2026-12-26.**
- Proof: the account shows plan TRIAL. Its first logged action is 2026-11-26. Windsor's own page says the trial is 30 days, then a free plan with one source and one account.
- What breaks, in order
  - Ashen or ShoeBilly numbers disappear (one YouTube account stays).
  - Instagram disappears: it is a second source. Reels are only posted through Windsor today.
  - The 7:37 AM job reads "no data" and could call the feed dead when only the plan ended.
- Underneath: three jobs depend on one free trial, and no file mentioned it.
- Fix: patch adds the rule to COMMON.md. Free route: Ashen stays on Windsor, ShoeBilly numbers come from Zernio (tested today, including the retention curve), Instagram gets connected in Zernio.
- You: connect Instagram @ashenthefoxy inside Zernio. It is the free second account. Do not let Windsor charge you by accident.
- Not known: the exact hour, and which account Windsor keeps by default.

**A2. The new account and the old account must never both run the daily tasks.**
- Proof: tasks are stubs that read GitHub. Two sets = two uploads.
- Fix: turn the 5 old ones off first, then GO on the new one.

## B. Costs you viewers today

**B1. The new fox films put their captions under YouTube's own title.**
- Proof, measured on the files: goat captions at y 1500 to 1632 of 1920, shoe thief 1372 to 1544. The highest published position for the channel name is about y 1459.
- Why it hurts: the words are the only thing a muted viewer gets, and most of Ashen's tracked viewers live where English isn't the first language.
- State: the old account changed the kit to centre y 1400 at 12:02Z after your message. My patch uses 1340, because 1400 leaves almost no room. Tested end to end: captions land at 1292 to 1380.
- **12 Grapes had the same fault** at 11:54 UTC: captions at y 1545 to 1625. The Shorts chat found and fixed it itself at 12:10 UTC, nothing to paste. Before and after: pictures/grapes_captions_before_after.jpg.
- Check: the goat goes public 12-24 7:00 AM New York. Look at it on your phone. If the words touch the title, it was not re-uploaded.

**B2. The numbered series is liked less than anything before it.**
- Proof: "Street / Everyday Object Secrets #N" has a median of 7.7 likes per 1,000 views (6 Shorts). The 16 before it: 13.5. A shuffle test gives about 2 in 1,000 odds of that by luck. I found it while comparing many things, so call it a strong hint, not proof.
- Views did not change (about 1,240 either way), so the views alone hide it.
- What could be underneath
  - The label makes a title look like homework (56 to 70 characters, half of it packaging).
  - The recipe changed the same day: shorter, faster cuts, "Well," in second place, "and that is why" at the end.
  - Topics got duller: grates and wires instead of Curie's notebooks (38.5 likes per 1,000) or the Pringles inventor (21.5).
  - These three changed together, so nobody can say which one it is.
- Fix: do not break the running test. At the SB-1 read, judge likes per 1,000 next to views, and make "no series label, human story" the first challenger.

**B3. An example of a rule nobody tested: "never fade to black".**
- The jobs treat it as important, and I believed it too until I measured it.
- 27 of the 49 finished films fade to black. Manhole Covers does. Your four best-watched ShoeBilly films all do.
- Films that fade are watched to 81% (middle value of 17), films that end bright to 68% (only 4 films, some longer). So no harm is visible.
- Keep ending bright, because the running test did and it looks cleaner. Spend no more effort on it.
- The lesson: before a rule goes into a file, count.

**B4. Two Ashen Shorts went public in the same minute, twice.**
- 12-20 18:30: camels and the New Year ball. 12-21 18:30: the headless chicken and the computer bug.
- Why it hurts: they split the first hour, and neither can be read as a test.
- Fix: patch lists the coming collisions (12-26 and 12-28) and moves the 12-27 story to 12-30.

**B5. Every ShoeBilly film is still 540x960.** YouTube gives small uploads fewer bits. Fox films are already 1080x1920. Change it at the SB-1 read, not before, or upscale only (same look, safer).

**B6. It plays quieter than its neighbours.** -16 LUFS against YouTube's -14 target, about 2 dB. The fox films are at -15. Change at the read.

## C. Makes the work worse without anyone noticing

**C1. The quality gate rejected everything current.** It wanted 540x960 and 26 seconds minimum. The rules say 25 seconds maximum, and fox films are 1080x1920. Jobs passed only by overriding it. Patch: right sizes, right lengths, two new checks.

**C2. The script gate forced bad writing.** Sentence two had to start with But, You see, Well, Now, Then or So.
- Result: 13 of 22 scripts say "Well," there. A viewer who sees two of your Shorts hears the template.
- It also rejected your three best scripts (goat, shoe thief, grapes).
- Patch: rule removed for new work, "that is why", "honestly", "secret done, next" banned. The old rule stays switched on for SB-1 only, so that test stays clean.

**C3. Dead rulebooks were still required reading.** The ShoeBilly job told Claude to read two old playbooks that say 80 to 95 words and 29 seconds, next to a strategy that says 20 to 25 seconds. Patch: marked RETIRED and dropped from the reading list.

**C4. A rule that lives only in a report is not a rule.** The safe area, the category, the tags and the export switches all died this way. Patch: written into the job files.

**C5. The bets are too small to decide what they claim to decide.**
- 1 of your 24 object Shorts broke 6,000. If nothing changes at all, 10 Shorts still have a 35% chance to contain one. So "any Short over 6k = keep" can say yes by luck one time in three.
- If a new idea truly doubled your breakout rate, 10 Shorts would still miss it 42% of the time.
- The fox trial decides on 2 videos, during a period when the feed was broken.
- What to use instead: likes per 1,000, % still watching at second 1 and second 5, average % viewed. They give an answer from each video, not one video in twenty.

- Even those don't agree with each other. This morning's retention numbers say the storm drain film holds people best between seconds 4 and 6. It is also your least liked film. People can watch something to the end and not care. So look at both.

**C6. Best time, emoji and title length do nothing measurable.** 12:30 median 1,237, 18:30 median 1,240. Title length against views: 0.04 (zero is no link). Stop spending effort there. Only two things showed a link: shorter films get watched further (-0.68), and the topic decides the rare breakout.

**C7. Your best video is one of the plainest.** Manhole Covers (31,899) is darker and greyer than most of the set. Colour did not make it win. A question everybody has asked did, with the answer visible in seconds.

## D. The shop window (only you can change these)

**D1. ShoeBilly's About text is "minecraft furry :3".** A stranger who liked a Manhole Short lands there. 65,000 views gave 22 subscribers.
**D2. Ashen's About text says you make every video by hand in 2 to 3 hours.** For the Claude-made Shorts that is not true. Three of the newest comments on your OLD meme videos already call them AI slop. When the same people find the new ones, an honest line in the About text takes the power out of it.
**D3. Instagram's bio is "UwU", with 0 followers.** Nothing says what the account is.
Ready texts: 9_PROFILE_TEXTS_AND_REPLIES.md.
**D4. Two ChatGPT Minecraft edits are still public on ShoeBilly** (4,355 and 1,611 views). They bring the wrong subscribers to an object channel. Your decision: private or leave. Never delete.
**D5. A comment on Ashen warns about AI voices of real SMP players.** It is a fair warning, not hate. Real people's voices need their permission. Decide about that video ("Could Prime FlameFrags Beat WW2 Germany?", VpTK0dK3kSc) yourself.

## E. Small, real, cheap

- E1. Watches 10:10 is filed under People & Blogs, no tags. Six public ShoeBilly Shorts have no tags. Tags barely matter, the category slightly.
- E2. The chicken's description starts with "Sources:". That first line is the only part people see.
- E3. The jeans caption said "Eighteen seventies" as words. For viewers in Manila or Bangkok "1870s" is instant. Patch: digit captions for Ashen, 28 of 28 test cases right.
- E4. "K F C" appears spaced on screen, because the voice needed it that way. The `say` field exists for that.
- E5. Text inside the 3D scene uses Blender's default font while captions use Montserrat. Two typefaces in one frame looks like two people made it.
- E6. Signs in the scene were cut at the top in the bottle cap ("TOO TIGHT", "1892") and the chicken ("NO HEAD!", "540").
- E7. The chicken's counter sat on "DAYS ALIVE 1" for about ten seconds. A counter that doesn't count is a broken promise.
- E8. ShoeBilly has no spare video. If the 5:23 AM job fails, that day is empty. Today it was scheduled at 7:14 AM for 12:30 PM, about five hours ahead.
- E9. Only three ShoeBilly topics were left (plug, pizza, pencil), two of them marked weak, at one Short a day: empty on 12-27. This morning's run added golf ball dimples and the bumps on F and J. The patch adds round plane windows, yellow school buses and fuzzy tennis balls, and finished words for all of them.
- E10. Four one-line rules contradict the best jokes, first of all "never a gag in the last 2 seconds". See 5_HUMOR.md, section 5.

## F. What is actually good (keep your hands off)
- Every fact has two opened sources, and hedges are written down. Rare, and worth more than speed.
- The fox: big eyes, one odd prop, a readable face at thumb size.
- The goat script. 64 words, seven surprises, no filler, and a last line people will repeat.
- One strategy file, dated changes, and a rule that numbers are never invented.
- Never deleting anything.
