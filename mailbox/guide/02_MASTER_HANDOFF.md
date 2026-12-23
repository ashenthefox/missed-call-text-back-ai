# MASTER HANDOFF
Snapshot: 2026-12-23 13:04 UTC, calendar corrected 15:24 UTC. Live state always wins. Read 12_AFTER_THE_KITS.md too.

## 1. What is being run
| Thing | What it is | Who does what |
|---|---|---|
| **ShoeBilly** @shoebilly_67 | 1 Short a day, 12:30 PM New York. 3D "why does this object..." answers | Claude makes and uploads everything |
| **AshenTheFox** @ashenthefox | Revival, about 1.4k subscribers. True animal stories in 3D, 4 a week | Claude makes Shorts. The owner uploads long videos |
| **Instagram** @ashenthefoxy | Reels of the Ashen stories, always after YouTube | The compile job posts, max 1 per run |
| **Myth series** | 24 to 27 min Minecraft videos on AshenTheFox, every other Saturday | Since 12-23 Claude also plays and films (03, section 0). The owner checks and uploads |
| TikTok | Not connected | Owner has to connect it in Zernio |

ShoeBilly started as the test bed: what works there moves to Ashen.

## 2. Where everything lives
| Lives in | What | Survives the old Claude account closing? |
|---|---|---|
| GitHub `pbisjoint/missed-call-text-back-ai`, branch `channel-videos` | Job instructions, strategy, scripts, logs, 3D kit, 48 finished videos (660 MB) | Yes |
| Zernio | ShoeBilly posting and comments | Yes |
| Windsor | Stats for both channels, Ashen edits and backup uploads, Instagram | Yes, but the free trial ends about 12-26. Then one source and one account. See deep/8 |
| Zapier | Ashen uploads (can set translated titles) | Yes |
| YouTube | Everything uploaded, including private + scheduled | Yes |
| Google Drive "FOR CLAUDE" | Raw footage, old map packs | Yes |
| Old Claude account | 5 tasks + 1 one-time task, memory, 4 docs, 1 skill | **No.** Copies are in this pack |
| Old chat workspaces | v3 map + source, cloned voice, edit projects, Shorts work files | Saved in the two kits. **Not saved:** the Myth footage and unfinished episode. See 06 |

## 3. Live calendar
| When (UTC) | New York | What | Runs by itself? |
|---|---|---|---|
| 12-23 17:30 | 12:30 PM | ShoeBilly: soda can bottom (Everyday Object Secrets #4). Scheduled, Zernio post 6b2bbb04c6f1c93e8d7e99d8 | Yes |
| 12-23 22:35 | 5:35 PM | One-time feed check in the old Zach chat | Old account only |
| 12-24 12:00 | 7:00 AM | Ashen: Gavle Goat `KTFZPo9MP-k`, Reel straight after | YouTube yes, Reel needs the compile |
| 12-25 23:30 | 6:30 PM | Ashen: shoe thief `c4dRBkvQHsQ` | Yes |
| 12-26 14:10 | 9:10 AM | Ashen long: I Became Minecraft's Tuffest Player `dXON4bNTdmc` | Yes, never touch |
| 12-26 23:30 | 6:30 PM | ShoeBilly extra: cats with parachutes (L2) | **Not made:** the 12-23 job hit the usage limit |
| 12-27 23:30 | 6:30 PM | Ashen: Inky the octopus (L9) | Made by the 12-24 job |
| 12-28 12:00 | 7:00 AM | Ashen: 12 Grapes Under The Table | 354 of about 1,116 pictures at 12:10 UTC, paused until the goat is re-made |
| 12-28 23:30 | 6:30 PM | ShoeBilly extra: emus (L3) | Made by the 12-25 job |
| 01-09 14:10 | 9:10 AM | Ashen long: Myth | Filmed by 12-23 15:21 UTC, being edited, not uploaded |
| 01-23, 02-06 | 9:10 AM | Next long videos | Not started |

After L9: L10 ferret, L5 Eiffel Tower, L11 squirrel, L7 Wojtek, L6 Pig War.
No Ashen Short on Saturdays. `state/next_brief.md` and `state/jobs/schedule.md` have the latest version of this table.

**12 Grapes:** if `state/ashen/pending_grapes.json` never reaches DONE, the script is `export_v2/fox_kit/example/grape_script.py`, and title, description, tags and translations are in the json. It is a New Year topic, so it is worthless after 12-31.

## 4. The biggest problem right now
**Reach.** Both channels read DEAD in the Shorts feed on 12-23 at 08:04 UTC. The ShoeBilly jeans Short had 3 views after 14.6 hours, against about 1,200 normally. YouTube confirmed a Shorts zero-view fault on 12-21, and the owner sent YouTube a bug report.
- The compile checks this daily ("feed gate") and logs `state/feed_gate.csv`.
- While it is dead, expensive videos wait and search topics still go out.
- ALIVE means: a ShoeBilly Short gets 200+ views, an Ashen Short gets 50+ Shorts-feed views.
- Uploads from December before 12-22 say nothing about quality.

Ashen also fell in late October. The likely cause, not proven, is YouTube's 2026-10-01 cut for channels built on reused content (Spizee remixes). So: originals only, never more than 3 days apart.

## 5. Decisions coming up
| Date | Decision |
|---|---|
| 12-28 | First look at the 30 old loops hidden on 12-20, and at the feed |
| 12-29, or 72 h after the 2nd fox story on a live feed | Do fox stories stay on ShoeBilly? |
| 01-03 | ShoeBilly bet SB-1, read after 10 Shorts (3 published, #4 on 12-23) |
| 01-05 | Ashen bet A-1 and the 30 hidden loops |
| 01-12, 01-21 | Ashen stop rules (`state/jobs/compile.md` 3e) |
| 28 days after each long video | Judge the long video, not before |

## 6. Rules that never move
- Never upload **mayor-farts** (on hold), **creeper** (shelved) or **ChatGPT's videos** unless the owner names them.
- Never publish `cTzL6UvfnK0` (old creepy fox). It is parked at 2027-12-31.
- Private on purpose: the three "In This Town" videos, ice caves v2, old goldfish, zipper, snowflake, and the 30 loops.
- No bought views or fake engagement. No copyrighted characters. No deleting, set private and log why.
- Job-made Shorts: no music, no Minecraft, default narrator voice.
- Characters: complete ready-made CC0 models only. Never sculpt one. The owner called the self-made fox creepy.
- No spending, no new accounts, no typing passwords.
- YouTube upload always comes before the Instagram post.
- Never claim growth that was not measured.

## 7. How the owner likes to work
- Short, blunt messages, on a phone. Has an Acer Aspire 5 laptop (Intel graphics, 16 GB) for Minecraft.
- Wants the complete result in one go, not many small rounds. Every extra round costs money.
- Wants depth plus speed. Rejects shallow work at once and says so in capitals. Treat that as a real defect report.
- Don't open with "I can't". Try the permitted routes first, then say exactly what is blocked.
- Wants new ideas without being asked. Quality over quantity: subscribers matter, not volume.
- Put the channel instructions in GitHub files, so nobody has to edit tasks by hand.

## 8. Still open
1. TikTok: the old connect link was made on the old account. Make a new one in Zernio. Two connected accounts are free. ShoeBilly is one, Instagram should be the second (deep/7, section 6), so TikTok would cost $6 a month. No spending without the owner's yes.
2. Tuffest Player: before Saturday, the owner checks "Restrictions" in Studio for a music claim. The Sunday after: a screenshot of the click rate. Backup thumbnails are ready (03, section 5).
3. Music proof for the Myth video (03, section 6).
4. Myth episode: Claude films and edits it now (03, section 0). The owner watches it once before it gets a date.
5. An empty draft in Zernio, `6b2671650870208d04d901ff`. Harmless.
6. The Zernio API version used now stops on 2027-03-07. Move to v2 before that.
