# FIXES
Nothing here is live. The owner says GO first. Built and tested on commit 3102131 (12-23, 12:46 UTC) of branch channel-videos.

## Apply
```
git fetch origin channel-videos && git checkout -B channel-videos FETCH_HEAD
git apply --3way fixes.patch
git add -A && git commit -m "deep audit fixes 2026-12-23" && git push origin HEAD:channel-videos
```
- If a file conflicts: dates, IDs and USED marks from the live file win, the rules from the patch win. `changed_files/` holds every changed file complete, for comparing.
- Apply AFTER swap_task_ids.py, as its own commit, so each can be undone alone.
- Undo: `git revert <commit>` and push.

## What changes
| File | Change | Why |
|---|---|---|
| fox_kit finish.py, finish_goat.py | Captions centre y 1340 (was 1400 since 12:02 UTC, 1500 to 1600 before). Hook centre 330 (was 215). Max width 800 px | YouTube's title, Instagram's grid |
| captions60.py | `CAP_MAXW`, `CAP_DIGITS=1` shows numbers as digits | Viewers who don't read English numbers fast |
| gate60.py | Accepts 540x960 and 1080x1920, 17 to 27 s. New: caption position, bright ending | It rejected every current film |
| script_gate.py | 42 to 80 words, no forced "Well,", stock phrases banned. `GATE_CLASSIC=1` = the old rules | It rejected the three best scripts |
| COMMON.md | Clock change rule, Windsor plan rule, Zapier cost rule | Nobody had written them down |
| sb_make.md | Right switches, category 24, tags, description order, old playbooks removed | Six descriptions in six styles, one film in the wrong category |
| ashen_make.md | Text position, word sheets, description order | |
| compile.md | Reel cover, "show in feed", Reel text shape, Windsor check first | |
| stats.md, schedule.md | Backup sources, clock change, crowded days | |
| topic_queue.md | Three more ShoeBilly topics (the morning run added two), order to 12-29 | The list ran dry on 12-27 |
| word_sheets.md | New: 15 films written out | |
| script_packs.md | "Next:" lines removed | The strategy bans them |
| covers/ | Two Instagram covers | Hook was cut in the grid |
| Old playbooks | Marked RETIRED | Jobs still obeyed them |

## What does not change
STRATEGY_V2.md, both running bets, posting times, the voice, the look of ShoeBilly, anything on YouTube. While SB-1 runs, the ShoeBilly job keeps the old script gate switched on.

## Tested
- Applies on 3102131, also after the task IDs were swapped, and gives exactly the tested files.
- The goat finisher ran start to end with stand-in pictures: captions at y 1292 to 1380, all gate checks pass.
- New gate: the goat and shoe thief as first made fail the caption check. Jeans, soda can, bottle cap pass everything.
- ShoeBilly captions at 540x960 with the switches off: pixel for pixel the same as before.
- Digits: 28 of 28 cases.
- Script gate: goat, shoe thief, grapes and all 15 new scripts pass.
- Not tested: finish.py (shoe film) in a full run, only that it is valid. A full render with the changes on. Autocomplete for plane windows, school buses and tennis balls.
