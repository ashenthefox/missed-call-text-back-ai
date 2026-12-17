# Compile (manual, 2026-12-17 10:30Z, run from the chat)
Sources: Windsor youtube last_29d (cache 78 min old), Zernio posts_list, branch state/reports, decision job 09:03Z.
## Shipped / state
- Decision job 04:03 ET ran OK (11.7 KB report). ShoeBilly slot-1 make job fired 10:23Z (running, ~90 min). Ashen make 13:03Z, slot-2 make 16:41Z.
- ShoeBilly Watches 10:10: 1,150 views at ~16 h; Pen Caps: 1,111 at ~11 h. Both are already at the ~1.1-1.4k seed ceiling (made BEFORE the new first-3-seconds rules). Engaged views/avg % not processed yet (0). Re-read at 72 h.
- Ashen public explainers (Christmas lights, KFC) have 2 views each: Ashen explainers get almost no feed distribution so far; median Ashen 111 views.
## Proof that swipe-away is the gate (state/shoebilly_published.json studio field, manual Studio read 2026-12-09)
- Manhole Covers viewed 74.9% (swiped 25.1) -> 31.9k views.
- Pringles 37.5% viewed -> 1.2k; Jerrycan 40.8% viewed -> 1.3k.
- So flat Shorts lose ~60% of feed impressions in the first seconds; the breakout lost 25%. Matches Galloway benchmark (under 60% rarely performs, 70-90% breakout). Target for every new Short: viewed 70%+ (needs Studio read; Windsor cannot).
## Risks
- ZERO buffer: Zernio has 0 scheduled YouTube posts, state has 0 future ShoeBilly slots. If a make job fails, that slot is empty. Ashen has a 7-day private queue.
- Disk on the chat workspace 2.4 GB free.
## Changes for next runs
1. Every new Short: Studio viewed % must be recorded by the user or UNKNOWN (ask user once per day for a phone screenshot of the 3 newest Shorts' 'How viewers engaged' card; Windsor cannot).
2. Keep first-3-seconds + riddle rules (already in make prompts).
3. Consider batching a 3-day buffer: have slot-1 job also pre-make tomorrow's Short if time allows (not done yet; needs user OK for extra render load).
