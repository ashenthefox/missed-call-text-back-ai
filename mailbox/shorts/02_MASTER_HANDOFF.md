# MASTER HANDOFF
Snapshot: 2026-12-23 13:10 UTC. Live state always wins over this file.

## 1. What is being run
| Thing | What it is | Who does what |
|---|---|---|
| **ShoeBilly** @shoebilly_67 | 1 Short a day, 12:30 PM New York. 3D "why does this object..." answers | Claude makes and uploads everything |
| **AshenTheFox** @ashenthefox | Revival, about 1.4k subscribers. True animal stories in 3D, 4 a week | Claude makes Shorts. The owner uploads long videos |
| **Instagram** @ashenthefoxy | Reels of the Ashen stories, always after YouTube | The compile job posts, max 1 per run |
| **Myth series** | 24 to 27 min Minecraft videos on AshenTheFox, every other Saturday | Owner plays and films. Claude builds the map, edits, narrates |
| TikTok | Not connected | Owner has to connect it in Zernio |

ShoeBilly started as the test bed: what works there moves to Ashen.

## 2. Where everything lives
| Lives in | What | Survives the old Claude account closing? |
|---|---|---|
| GitHub `pbisjoint/missed-call-text-back-ai`, branch `channel-videos` | Job instructions, strategy, scripts, logs, 3D kit, 48 finished videos (660 MB) | Yes |
| Zernio | ShoeBilly posting and comments | Yes |
| Windsor | Stats for both channels, Ashen edits and backup uploads, Instagram | Yes |
| Zapier | Ashen uploads (can set translated titles) | Yes |
| YouTube | Everything uploaded, including private + scheduled | Yes |
| Google Drive "FOR CLAUDE" | Raw footage, old map packs | Yes |
| Old Claude account | 5 tasks + 1 one-time task, memory, 4 docs, 1 skill | **No.** Copies are in this pack |
| Old chat workspaces | v3 map + source, cloned voice, edit projects | **No.** The Shorts part is in files/. The Minecraft part is not, see 06 |

## 3. Live calendar
See 18_LIVE_STATE.md. `state/next_brief.md` and `state/jobs/schedule.md` on GitHub are always newer.
After Inky (12-27) the Ashen stories are: ferret, Eiffel Tower, squirrel, Wojtek, Pig War. No Ashen Short on Saturdays.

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
| 01-01, or 72 h after the 2nd fox story on a live feed | Do fox stories stay on ShoeBilly? |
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
1. TikTok: the old connect link was made on the old account. Make a new one in Zernio. Two connected accounts are free, billing starts at the third.
2. Tuffest Player: before Saturday, the owner checks "Restrictions" in Studio for a music claim. The Sunday after: a screenshot of the click rate. Backup thumbnails are ready (03, section 5).
3. Music proof for the Myth video (03, section 6).
4. v3 map: owner installs it, films chapter 1, sends the clip.
5. An empty draft in Zernio, `6b2671650870208d04d901ff`. Harmless.
6. The Zernio API version used now stops on 2027-03-07. Move to v2 before that.
