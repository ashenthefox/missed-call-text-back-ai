# THE OPERATION (map; the files it points to are the truth)

## Channels
| Channel | What | Posting route | Ids |
|---|---|---|---|
| @shoebilly_67 (ShoeBilly) | daily "why does this object..." 3D Shorts, 12:30 PM ET; fox stories 18:30 ET | Zernio `posts_create_post` | Zernio account 6b099843ce60fbbd120eeddd, Windsor 125650 |
| @ashenthefox (Ashen) | weird TRUE stories with the fox; owner's own Minecraft long videos on Saturdays | Zapier `youtube_upload_video` (backup Windsor `youtube_upload_video`) | Zapier connection 0225b841-d0ca-89b9-b759-ef399e0af8a8, Windsor 211184 |
| Instagram @ashenthefoxy | Reels of the Ashen/fox videos, max 1 per run | Windsor `create_video_post` (trial ends about 12-26; then connect it in Zernio, owner does that) | 17841424232669532 |
| TikTok | not connected yet; owner connects it | Zernio | - |

## Where the truth lives (branch channel-videos)
- `state/STRATEGY_V2.md` = the law. One bet per channel. Hit checklist. Change only in the Sunday review, max 1 per channel per week.
- `state/goals.md`, `state/decisions.md`, `state/next_brief.md` (rewrite it at the end of every run, max 12 lines).
- `state/jobs/COMMON.md` then `sb_make.md`, `ashen_make.md`, `compile.md`, `stats.md`, `compare.md`, `schedule.md`.
- `state/topic_queue.md` (next topics), `state/script_packs.md`, `state/ashen/published.json`, `state/shoebilly_published.json`.
- `state/ashen/ZACH_FINAL_ANALYSIS.md` = 15-point toolkit for scripts and looks.
- `reports/` = what happened; `state/learning_log.md` = one line per run.
- `export_v2/shorts_export/` = render pipeline. `export_v2/fox_kit/` = ready-made characters. `shorts/` = finished mp4s.

## Quality bar (all must hold)
Title 10 words or fewer, one emoji. Frame 0 = face or counter doing something, caption visible. Answer SHOWN by 5 s; from 3 to 7 s the hero acts it out. First sentence has the topic keyword. One gag, never in the last 2 s. 20-25 s, loops to frame 0, no call to action. 2 opened sources per fact. Gate, then look at 8+ frames, then mute test. Captions/faces above y 1498 of 1920 and left of x 950.

## Hard lines
- Characters are ready-made models only. Never sculpt a person or animal. The grey fox and first black fox are banned.
- Never publish `cTzL6UvfnK0`. Never touch `dXON4bNTdmc` (owner's long video, public Sat 12-26 14:10Z).
- Never upload mayor-farts, creeper or any old ChatGPT-made video unless the owner names it.
- Do not restore the 30 loops set private. Do not delete and re-upload low-view videos.
- Never film or generate Minecraft content inside a scheduled job.
- Unknown number = write UNKNOWN.
- Reply to real comments only, truthfully; never delete comments.

## Traps the old agent hit
- A zero-view Shorts fault: run the feed gate in compile.md 5a before spending a premium video.
- Upload limits (429 from Zapier, Windsor quota resets midnight Pacific): check the private list before retrying, never upload twice.
- For private videos Windsor "published_at" is the upload time, not the schedule.
- Zernio API v1 ends 2027-03-07; use the v2 MCP.
- On a small machine never run two renders, or render + voice, at once.
