# MACE DEEP HANDOFF
Everything about the Minecraft videos made in the chat "Minecraft mace video plan". Newest state wins.

## 1. The two videos
**A. "I Became Minecraft's Tuffest Player"**: finished. `dXON4bNTdmc`, 2:03, public by itself Sat 2026-12-26 14:10 UTC. Edit code: 05_tuffest_edit/v6 (edl.py = the edit, render.py = picture, audio3.py = sound, words.py = caption words, gfx.py = drawing).

**B. "Myth: The Minecraft Mace That Shouldn't Exist"**: 24 to 27 minutes planned, slot Sat 2027-01-09 14:10 UTC. Since 12-23 Claude plays, films, narrates and edits it (section 4).

## 2. What he wants, and what he rejected
Tone: Ashen is a little mentally unstable and funny. He says strange things as if they were normal, and gets attached to Myth. Flat delivery. Lower-case captions. Natural, never "epic narrator", never cringe.

| Rejected | Do instead |
|---|---|
| Self-made music and sounds | Popular ones from the internet |
| The original clip's own music being removed | Keep it |
| Polished 3D poster thumbnail | Cursed selfie style with his real skin and footage |
| Chat dialogue typed by bots | Voices that come out of the characters |
| Items appearing, disappearing or swapping | Start with iron, earn everything, nothing ever cleared |
| Bots attacking between scenes, creative/survival flips, teleports | One continuous walk, everyone peaceful outside fights |
| Unbreakable armor | Unbreaking III, it glitched the armor render |
| No Feather Falling, no trims, generic skins | Feather Falling IV boots, trims on all armor, community skins from MineSkin |
| Shields on enemies | None. Only Pip and the townsfolk have one |
| Elytra early | Only right before the last duel |
| Many small fix rounds | One complete delivery |
Myth stays with him at the end. Nobody stays unresolved and Kingsfall stays standing, because a series follows.

## 3. The map and the story engine (01_myth_source)
- Minecraft Java 1.21.11, Fabric loader 0.20.1, Fabric API 0.141.7, VexBot 3.3.55. World "Kingsfall SMP", seed 1234.
- `src/story_a.py` (gear, loot, voices, scene engine, boss) + `story_b.py` (town and 13 chapters) + `story_c.py` (clock, saving, G menu) are joined into `story.py`, which writes `pack/`.
- Build: `src/dep.sh` (build and push to a running test server), `src/fresh.sh` (clean world), then `pack.py`, `slim.py` for the player zip. World fixes already baked in: `bake.py`, `bake2.py`, `bake3.py`.
- Triggers: `/trigger director set N`. 1 start, 2 what now, 3 retake, 4 skip, 5 lines as text, 6 Ashen's own lines on/off, 11 to 22 tools, **100 + chapter = jump there**.
- State lives in scoreboard `myth`: `#st` chapter, `#ph` (-1 waiting far away, -2 loading, 0 ready, 1 playing), `#t` ticks in the chapter, `#k` step inside it, `#fight`, `#boss`, `#b` Nobody's jump timer.
- Nobody's jump: at `#b` 45 he leaps, at 62 he is placed above you, then he drops where you stood. Hit radius 2.7. Miss = stuck for 42 ticks, that is when you hit him. Damage 9 in the hut, 15 in the Pit, 17 in the duel. In the hut he stops when you are at 7 HP or less ("Not yet.").
- Places: start -482 68 90, Garrick -482 68 106, stage -482 70 46, castle doors -482 89 -10, vault view -487 78 -48, mace display -481.5 80.1 -47.5, trail -543 68 30, shaft -549 71 -51, Pip in the chamber -566 -3 -64, bridge end -594 65 66, hut -608 68 38 (chest -605 68 39, barrel -605 68 36, anvil -611 68 34), open field by the hut -620 69 59, Pit centre -428 65 97, meeting point -482 68 119, elytra -481.5 91 -50.5, tower deck -647 156 66, lava -618..-614 68 71..72.
- Traps found: bots on the same vanilla team cannot be killed by commands, so victims change team first. VexBot's own mace fighting is random, so Nobody is scripted. Bots do not survive a world restart, so the pack rebuilds the scene. A dressed bot needs about 2 seconds before it shows its skin.

### Wanted for v3.1 of the map
1. Make room for story items when the inventory is full.
2. Hide the VexBot update box (`vexbot settings updates off`) and test 3.3.57.
3. King Varro stands behind the vault gate in the dark. Move him to -488 78 -47 and add light.
4. The stairs in the entry shaft are very dark. Add lanterns.

## 4. The film rig: how Claude plays and films (11_film_rig)
**Idea:** the game's clock is taken over. Every picture advances the game by exactly 1/30 second, however slow the computer is. The result is smooth 1080p30 with the real HUD, hand, menus and sound, in step to the sample.

| Part | What it does |
|---|---|
| `mod/src/film` + `mod/build.sh` | Client mod "film". Owns the clock, waits for the server each tick, reads the picture, renders the game sound in step (OpenAL loopback), draws the mouse cursor, free camera, talks to Python on port 7777 |
| `drv.py` | The link. One exchange per game tick |
| `nav.py` | Reads the world into a walkable map and finds routes (A*) |
| `act.py` | "Ashen": walking, looking, zoom key, listening to whoever talks, cut-away shots, menus, sword fighting, Nobody's fight, wind charge + mace dives, healing |
| `ep1.py` to `ep5.py` | The 13 chapters as c1() to c13() |
| `shoot.py A B` | Films chapters A to B, one clip per scene: `raw/NNx.mkv` (picture), `.s16` (sound, 44.1 kHz stereo), `.jsonl` (what happened on which frame) |
| `cut/eng.py`, `cut/mix.py` | Edit engine: segments, zooms, word captions, effects, sound mix |

**Set it up again**
1. Get the game files with `09_client_rig/get.py`, sounds with `getsnd.py`. Java 21, ffmpeg, Xvfb.
2. Get the client mappings, intermediary 1.21.11 and tiny-remapper 0.15.0, run `dev/mk.py`, remap the client jar to `named.jar`, then `mod/build.sh`.
3. Mods folder: vexbot, fabric-api, film.jar, sodium 0.8.15, lithium 0.21.4, ferrite-core 8.2.0. Options: `options.txt`. Skin: `ashen_skin_pack.zip` (slim arms) in resourcepacks.
4. `fresh.sh` installs the map pack, `start.sh` starts the game and enters the world, `python3 shoot.py 1 13` films.
5. `python3 t11.py 7 j +07a` rehearses chapter 7 without pictures (3 times faster than real time) and films only clip 07a.

**Numbers:** 1080p at 30 fps, about 4 to 8 pictures per second on 2 cores, about 300 MB per minute. Town scenes are slowest. All the time goes into drawing pixels, so nothing except a smaller picture makes it faster. No other heavy job may run while filming.

**Learned the hard way**
- Set the game clock hook late. The game replaces it while starting.
- In no-picture mode the game does not work out what the mouse hovers over, so menus need pictures on.
- `keyJump` must be held, a click does nothing.
- He gets hungry like a real player. Out of food he cannot sprint. Eat between clips.
- `save-all` does not exist in singleplayer. The mod has its own save command.
- Under a roof Nobody's fight looks at the ceiling. Go to the open field first.
- Fights near the bridge end up in the river and never finish. `fight()` now swims ashore, does not chase into water, and does not launch near it. Third patrol: fight on the field at -620 69 59.
- A restart of the game empties the chat history, and chapter 10 scrolls through it. Film 6 to 10 in one session.
- Walk to 2 to 3 blocks from whoever talks, or zoom. Farther away looks empty.

## 5. Voice (04_my_voice)
- Narrator = the owner's own voice. He made the "kira" file himself from his voice. Reference: `me/k/ref.wav`, 38 seconds, 24 kHz.
- Model: Chatterbox on CPU (`ChatterboxTTS.from_pretrained('cpu')`). Reference window `DEC_COND_LEN` 8.4 s, exaggeration .4 to .5, cfg .4 or .5, temperature .7, seeds 100 + 17 x take. Two or three takes, keep the one that a speech recogniser (faster-whisper base.en) hears correctly and that is closest to his voice.
- Ashen's live lines in the map: exaggeration .55, cfg .45, temperature .75, 6 decoder steps, reference window 4.5 s.
- Other characters: Kokoro makes a clean sample per character (`vo_ref.py` has voice, speed and pitch for each), Chatterbox acts the lines from it. Settings: Garrick .5, King Varro .4, Sable .5, Pip .85, Oddly .75, Nobody .3.
- Short lines fail alone. They are cut out of a longer sentence (`vo_fix.py`).
- Episode narration text: `episode_narration/narr.py`, 48 lines.

## 6. Picture and sound of the edit
- Captions: Montserrat, weight 900. Narration 66 px, lower-case, centre at y 812, spoken word yellow #FFD91A with a soft glow. Characters 54 px, their name above in 26 px, one colour each: Ashen #5DFF8A, King Varro #FFB52E, Sable #FF7A45, Pip #FFE14A, Oddly #FF5F5F, Nobody #C9D2DC, Garrick #C79A63. Each word pops in when it is said, up to 28% bigger for a tenth of a second.
- The clue ("KingVarro left the game", then "Nobody joined the game") is never pointed out before chapter 10.
- No talking over hits. Silence after Pip dies, 5 seconds.
- Loudness: -14 LUFS, peak below -1 dB. Music drops by about 10 dB whenever anyone speaks.
- Music now: Kevin MacLeod, incompetech.com, CC BY 4.0. Credit line per song: "Title" Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0. His own songs replace these once the files and permissions are there.
- Effects: well-known meme sounds from myinstants.com, Mixkit sounds, and Minecraft's own.

## 7. Thumbnails
- Live one for Tuffest Player: selfie with the massive tongue, "why is everyone screaming". Backups in 07_thumbnails/send and dia, bait, uns.
- Study: 2,468 Minecraft thumbnails. Results in 08. Playbook: GitHub `state/MC_THUMBNAIL_PLAYBOOK.md`.
- Idea for Myth: the real mace in a hotbar slot with a count of 0, or the real tooltip with "sharpness 10" circled.

## 8. Description rules for Myth
Credit VexBot. "Scripted story, the other players are bots." List every song with its credit. Never write that the players are real.

## 9. Series after Myth
His list: Why I Blew Up The Kingsfall SMP; Obtaining Minecraft's Illegal Chestplate; I Went to / Beyond / Destroying The Minecraft Farlands; Proxy: Minecraft's Deadliest Exploit; Minecraft Hacker vs 1,000 Players; Hacker vs Minecraft Combat Grandmaster; I Almost Got Banned on The Kingsfall SMP; Hacking Hardcore Minecraft to Get Revenge; Why I Duped 4,294,967,296 Items; Minecraft Hacker vs 10,000 Players; Searching for a Player That Doesn't Exist. Plus redstone.

## 10. Open
1. Episode state: see STATUS.md.
2. The owner was asked whether he wants a smaller v3 zip for Drive, the connector refuses files over about 7 MB. No answer yet.
3. Music files and proof of permission.
4. He never said what he thinks of map v3.
