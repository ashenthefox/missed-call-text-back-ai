# SHORTS OPERATION
The law is `state/STRATEGY_V2.md` on GitHub. This page is the map to it. The folder deep/ goes into every detail: 1 review, 2 pixels, 3 sound, 4 words, 5 humor, 6 clock, 7 Instagram, 8 tools, 9 profile texts, 10 what-ifs, 11 film by film.

## 1. A normal day (New York time)
| Time | Job | File | What it does |
|---|---|---|---|
| 5:23 AM | ShoeBilly make | `state/jobs/sb_make.md` | Makes one Short, posts it for 12:30 PM through Zernio |
| 7:37 AM | Compile | `state/jobs/compile.md` | The brain: feed check, stats, bets, comments, Instagram Reel, refills the queue |
| 8:03 AM | Ashen make | `state/jobs/ashen_make.md` | Mon, Wed, Fri, Sun (plus Thu 12-24). Story video, private with a publish time |
| 7:17 PM | Stats | `state/jobs/stats.md` | Numbers for both channels |
| Sat 8:47 PM | Compare | `state/jobs/compare.md` | Outside channels, feeds the Sunday review |

Every job first reads `state/jobs/COMMON.md` and `state/next_brief.md`, and rewrites `next_brief.md` before it ends. To change what a job does, edit its file. To change a time, edit `state/jobs/schedule.md`.

## 2. The two bets
**SB-1, ShoeBilly, "the famous question":** a question people already type into search, answered with a visible demo by second 5. 10 Shorts, then one decision. The only breakout so far is Manhole Covers at 31.9k. Normal is about 1.2k.
**A-1, Ashen, "weird true story":** a black fox plays in absurd TRUE animal stories. 5 episodes, then one decision. It restarted, because the uploads before 12-22 hit YouTube's fault.
One bet per channel. At most one rule change per channel per week, on Sundays.

## 3. What makes a Short good here
- Title of 10 words or fewer, the exact phrase people search, one emoji.
- First frame is already strange or moving. Make 3 options, compare at phone size.
- **Seconds 3 to 7: the answer happens on screen.** No names, dates or backstory before second 7. This is where viewers left.
- 20 to 25 seconds. The last frame loops into the first. No "subscribe".
- Two opened sources per fact. Hedge anything disputed.
- Works with the sound off. Ashen's viewers are mostly in the Philippines, Mexico and Thailand, so upload with Spanish, Filipino and Thai titles.
- Targets: 70%+ relative retention at 1 s, 65%+ at 5 s, under 10 points lost between 4 and 6 s.

## 4. Making one
- Blender (bpy) on CPU, scripts in `export_v2/shorts_export`. Setup takes 10 to 20 minutes in a fresh workspace: `python3.13 setup.py`, then `tools/doctor.py`.
- Characters: `export_v2/fox_kit`. Read README, look at `cast.jpg`, copy `example/goatfilm.py`.
- Voice: Chatterbox default narrator, 0.35 / 0.5 / 0.7, seed 7. -16 LUFS, peak at or below -1.5 dB. About 5 sound hits, no music.
- Always: stills, then a low-res motion check, then the real render, then the quality gate, then look at 8+ frames.
- Failed the gate twice: upload private and say so.

## 5. Uploading
| Channel | First choice | Backup |
|---|---|---|
| ShoeBilly | Zernio `posts_create_post`, public, scheduled 12:30 PM | none, report it |
| Ashen | Zapier YouTube `upload_video`, private + publish time | Windsor `youtube_upload_video`, once. It cannot set translated titles |
| Instagram | Windsor `instagram_create_video_post`, after YouTube is public, AI label on, cover from state/ashen/covers | Zernio, once the owner has connected Instagram there |

The mp4 goes on GitHub first (`shorts/DATE_slug.mp4`) because these services download it from a public link. Files under 90 MB. Always check what is already scheduled before retrying. Never upload twice.

## 6. Traps already hit
- Windsor: use `views` with `traffic_source`. Never add up `video_view_count`. The daily quota resets at 08:00 UTC and heavy pulls can use it all, so save results and reuse them.
- Zapier says 429 or "throttled": switch to Windsor, once.
- yt-dlp is blocked. Frames from `https://i.ytimg.com/vi/ID/1.jpg` work. Autocomplete from suggestqueries.google.com works.
- Hugging Face 429: wait, then try again.
- Background renders die when the reply ends. Poll with waits under 9 minutes.
- Never check out `shorts/`. It is 660 MB.
- GitHub is where jobs meet. If a push is rejected: fetch, reset to FETCH_HEAD, apply again, push.

## 7. Where to read more (all in the repo)
| Topic | File |
|---|---|
| Zach D. Films, 30 videos, sentence by sentence | `state/ashen/ZACH_FINAL_ANALYSIS.md`, `ZACH_SENTENCE_NOTES.md`, `ZACH_FULL_DOSSIER.md` |
| Gelo Stories | `state/ashen/GELO_*.md`, docs/Gelo teardown |
| Why Ashen fell | `reports/2026-12-22_deep_research.md` |
| Every decision | `state/decisions.md`, `state/learning_log.md` |
| Next topics with sources | `state/topic_queue.md`, `state/script_packs.md` |
| 341 creator transcripts | `reference/` |
| Old rules, history only | `state/archive/` |
| The kit once made for ChatGPT | `export_v2/shorts_export/00` to `09` |

The `zach-shorts-creator` skill in this pack is version 6 and **older than the job files**. Where they disagree, the job files win.
