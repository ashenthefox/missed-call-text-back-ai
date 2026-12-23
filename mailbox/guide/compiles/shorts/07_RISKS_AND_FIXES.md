# RISKS AND FIXES (hard check, 2026-12-23)

## Found today and already fixed
1. Two jobs would have published the cats and emus on the wrong days.
2. The fox trial had three different reading dates. Now 2027-01-01.
3. "A-1 starts with the Eiffel Tower" was wrong. It starts with the shoe thief on 12-25.
4. The reach rule said "never past 12-27" while the plan had videos on 12-28. Now: at most 48 hours past the plan.
5. One line told the job to post the old grey fox on Instagram, another forbade it. Forbidden.
6. Captions were hidden under YouTube's title. Fixed in the kit. The goat and the shoe thief are being rendered again.
7. Personal lines about the owner were readable in the public GitHub files. Removed from the current files. **They are still in the old versions there**, so the later move to a private repo matters.

## Still open, with the fix
| Risk | How bad | Fix |
|---|---|---|
| Two accounts running the same jobs | High: double uploads | Old tasks OFF before new ones ON |
| Jobs depend on Windsor's trial | Middle | If it ends: Zernio for ShoeBilly views, Zapier report for Ashen. Reels stop |
| Zapier limit | Middle | Try after 08:00 UTC. Windsor once as backup |
| Zernio API ends 2027-03-07 | Middle | Move to v2 in February |
| The make job downloads the whole branch, 660 MB | Low now, grows | Narrow checkout to export_v2, pipeline, state, reports |
| gate60 still expects 540x960 | Low | Known: size and length FAIL on fox films |
| Free voice and model sites could vanish | Low | Used models are in fox_kit. Voice model: keep a copy when there is space |
| Same narrator, same format, daily: could look mass-produced to YouTube | Middle | Real difference per video: new place, new cast, new joke, sources in the description |
| Old Ashen loops are Spizee remixes | Middle | Stay as they are. No new ones, no more hiding |
| AI label | Low | Instagram label on. On YouTube our tools can't set the box. The rule covers realistic scenes, ours are clearly cartoon |

## If something breaks
| You see | Do |
|---|---|
| Upload error | Look at the private list first. Then one retry, other route |
| Zapier 429 | Windsor once |
| Windsor empty | Quota. Wait until 08:00 UTC or use Zernio |
| No Short at 12:30 PM | Read `reports/*_FAILED.md`, start the job again once |
| Render stops | Same command again, it continues |
| Disk full | Delete frames of finished films. Never check out `shorts/` |
| Push rejected | fetch, reset to FETCH_HEAD, apply again, push |
| A job writes nonsense | `git revert` its commit |
| Video with 0 views after 24 h | Write "feed fault suspected". Don't delete, don't upload again |
