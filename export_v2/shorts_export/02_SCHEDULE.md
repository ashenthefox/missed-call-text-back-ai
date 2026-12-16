# SCHEDULE (kept as times; no scheduler required yet)

All times America/New_York (ET). Use Python zoneinfo for UTC offsets.

| Job | Channel | Production start | Publish slot of the short | Render+assemble time |
|---|---|---|---|---|
| Daily explainer | AshenTheFox | 03:41 ET | 18:30 ET (Ashen next free day) | ~35-80 min |
| Daily explainer | ShoeBilly_ | 08:11 ET | 12:30 ET (ShoeBilly next free day) | ~35-80 min |
| Performance read | both | each run; deeper at 24 h and 72 h after publish | | |
| Trend scan | Ashen | daily mini-scan; Sunday weekly deep scan; 1st of month review (state/ashen/TREND_ROUTINE.md) | | |

Why staggered: both channels share 2 CPU cores, so renders must never overlap (Ashen first).

## Due-work logic (what the AI does when called, at any time)
```
for channel in [Ashen, ShoeBilly]:
    latest = max(publish_at) over published.json entries not marked "user unscheduled"
    next_slot = (latest + 1 day) at the channel slot time
    if next_slot <= now + 2 days and no short already produced for next_slot: DUE
produce at most one DUE short per channel per call, Ashen first
```
Never two shorts on one channel on the same day. publish_at must be in the future. When a scheduler appears later (ChatGPT Tasks, or Windows Task Scheduler / cron / launchd running your AI app), just have it send the single message "run" at 03:41 ET (Ashen) and 08:11 ET (ShoeBilly). Today: no scheduler; you say "run" and the AI uses tools/due.py to decide what is due (Ashen first).

## Current scheduled publishes (as of 2026-12-14, private until slot)
- Ashen: Christmas lights `wNvk9xkCzVw` -> 2026-12-15 18:30 ET; New Year ball `0Rr_bGHv_dk` -> 2026-12-16 18:30 ET. Next Ashen slot to fill: 2026-12-17 18:30 ET.
- Paused by user (private, unscheduled, do NOT reschedule unless told): Ashen moth bug, ice caves v2 (`rY3ETS4_tqI`), KFC Japan Christmas (`siXZ1boaN84`; seasonal, may release Dec 22-24 if user says).
- ShoeBilly: last short published was the tires-black short (slot 2026-12-10 18:30 ET). No ShoeBilly short has been made since the old tasks were deleted on 2026-12-11, so the next ShoeBilly short is due immediately and should take the next free slot at 12:30 ET (Zernio scheduled_for; if the time is in the past, the next free 12:30 ET).

## Machine note
The schedule above was tuned to 2 CPU cores. On your computer, run `python tools/doctor.py` and the stills benchmark (see 01) to get seconds/frame; with a GPU or 8+ cores you may raise to 2 shorts/day per channel only if every short is distinct (06 cadence) and renders never overlap.

## Old schedule history
Old ShoeBilly 04:23 ET task (2 shorts/day) was deleted 2026-12-11, archived in state/shoebilly_tasks_archive_2026-12-11.md. Current plan is 1 short/day per channel because of the 2 shared cores. You may raise ShoeBilly to 2/day only if every short is distinct and renders do not overlap.
