# MYTH AND THE MINECRAFT VIDEOS

## 0. NEWEST: Claude is filming the episode itself (2026-12-23)
Your order: "Yo try this: you play and make the episode yourself! So now raw footage from you too."
- **How:** a self-made camera mod films the real game frame by frame at 1920x1080, 30 fps. A script walks, fights, opens chests and talks as Ashen, with your skin.
- **Where it stood at 15:21 UTC:** all 13 chapters filmed, narration being voiced, first cut 16.4 minutes, two extra scenes being added (12_AFTER_THE_KITS.md).
- **Don't interrupt it.** When it says the episode is finished, use the message in 06_RESCUE_PROMPTS.md. Its footage and workspace do not move.
- **Code:** the filming tool is in Mace Rescue ALL.zip, folder 11_film_rig. Full manual: MACE_DEEP_HANDOFF.md.
- Sections 7.1 to 7.3 below (you install, you film) are only needed if you don't like its footage.

**Check these before it goes public**
1. **Music.** It downloaded Kevin MacLeod tracks, not the songs from your permission list (those files never reached Drive). That is allowed, but every track used needs its credit line: `"Title" Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0`.
2. **Meme sounds.** Vine boom, metal pipe and others come from myinstants.com. You asked for popular sounds. Nobody there proves who owns them. If YouTube's check complains, swap that one sound.
3. **Honesty.** Say it is a scripted story with bots. Don't write "I played this for 10 hours" or anything like it.
4. **Your eyes.** Watch it once completely before you give it a date. Look for: walking into walls, enemies standing still, a voice without a speaker, the ending in the lava.
Source chat: "Minecraft mace video plan" (101 turns). Full plan: docs/Myth video production plan.pdf.

## 1. The deal
The owner plays Minecraft alone and films. VexBot bots play everyone else. Claude does research, map, story, voices, edit, music, thumbnail, title and description. No mic, no friends on camera. It must feel like a real SMP.
Runtime target: 24 to 27 minutes. Planned date: Sat 2027-01-09, 09:10 New York time. It moves if not ready.

## 2. Setup
| Item | Value |
|---|---|
| Game | Minecraft Java 1.21.11, Fabric |
| Mods needed | Fabric API, **VexBot 3.3.55**, Flashback 0.39.10 (extra camera angles, only needed if you film yourself) |
| World | "Kingsfall SMP", seed 1234 |
| Menu | Press **G**. If nothing happens: `/trigger director` |
| Laptop | Acer Aspire 5, Intel graphics, 16 GB RAM. 720p fullscreen, Fast graphics, render distance 6 to 8, no shaders, 4 GB for Minecraft |
| Lag | G, Tools, Fewer people |
| Angles | Flashback records a replay. The owner exports the angles. An export was never tested |

## 3. Current map: v3. Forget v1 and v2
The file is only in the old chat. Drive has v2 and "OLD MYTH Map Pack (use v2)", both outdated.

**Install:** delete the old Kingsfall SMP world, `vexbot_skins` and `vexbot_teamskins`. Put the world in `.minecraft/saves` and both skin folders in `.minecraft`. Open it, press G, Start the story.

**Story:** Kingsfall has one law: one mace. A guard in full netherite dies in one hit to a second mace, Myth, held by a player called Nobody. Ashen has three days to find it or be banned. The truth: King Varro is an admin. He typed Myth in, and he is Nobody. The clue is in chat from scene 1: "KingVarro left the game" shows just before "Nobody joined the game".

**13 chapters:** 1 A guard dies, 2 The vault, 3 The square, 4 Trial chamber, 5 Pip's hut, 6 The Pit, 7 Outlaw, 8 The anvil, 9 Sunrise, 10 Check the chat, 11 For Pip, 12 The Fall, 13 The ending.

**Cast:** Ashen (owner), KingVarro (raccoon king), Nobody (faceless silver), Pip (`notpip`, duck), SableKnight, Garrick, Oddly, 27 guards, 12 rebels, 8 townsfolk and a crowd of 20.

**The Myth mace (copy exactly):** Sharpness 10, Density 5, Breach 5, Wind Burst 2, Fire Aspect 5, Looting 5, Unbreaking 10, Mending 10, Curse of Vanishing. The name fades purple, one colour per letter: M `#8A2BFA`, y `#7F3CF5`, t `#724DC2`, h `#594F5D`.
Ashen **keeps Myth** at the end. The king's mace, The Crown, burns in the lava.

## 4. Owner's rules for the map (each one came from a complaint)
- Nobody types in chat. Voices play out loud in game from whoever is talking (182 lines). Only join/leave messages show.
- One continuous story. Walk everywhere. No random teleports.
- Never clear, swap or add items. Start with iron and earn the rest. No early netherite.
- Bots drop loot: potions, gapples, totems, pearls, trimmed diamond.
- When a fight ends, everyone stops. Allies never attack him.
- No flips between creative and survival.
- Hide command output.
- No unbreakable armor. It glitches how armor renders.
- Feather Falling on boots. Trims on all armor. Totems on some bots.
- Enemies carry no shields (he does not stun-slam). Elytra only right before the final fight.
- Good, non-generic skins from a skin site (MineSkin), not self-made.
- Ashen's voice: a bit mentally unstable, funny, deadpan, attached to Myth. Not cringe.

**Tested:** chapters 1 to 11 on foot with an automatic player, saving and reopening mid-story, all mods together.
**Tested since (12-23, in the real game):** elytra flight from the castle to the tower, about 8 seconds, the last 3 of 3 checked flights landed. The last fight and the ending, played through once.
**Not tested:** a full ominous trial, a Flashback export, fps on his laptop.
**Known bug in v3:** with a full inventory you can't pick up Myth's loot, the elytra or the rockets. Throw things away before chapter 11.
**VexBot:** 3.3.57 is out, 3.3.55 shows an "Update available" box for the first seconds.

**VexBot facts found while building:** `wander` draws a green ring on the ground. Bots spam join messages unless silent mode is on. `vexbot settings updates off` hides the update message. A bot ally hit on purpose for 9 seconds did not fight back once teamed. Loot comes from an `entities/player.json` loot table that checks tags.

## 5. "I Became Minecraft's Tuffest Player" (finished)
`dXON4bNTdmc`, 2:03, public Sat 12-26 14:10 UTC. Do not touch it.
- Narrator: the owner's own cloned voice, made from his Fish Audio file ("kira"). He made that clone of himself. An earlier phone recording was replaced.
- Music: Local Forecast - Elevator, Kevin MacLeod (CC BY 4.0, credit in the description). Sounds from Mixkit and Minecraft, not generated.
- Word-by-word pop captions, Montserrat 900. Ending: 5 silent seconds, "subscribe ;3", then a very short jumpscare.
- Live thumbnail: massive-tongue selfie, "why is everyone screaming". Backups: red "he was hungry", a daylight version, and the in-your-face "why is he looking at me".
- He rejected the polished 3D poster. His taste: cursed, deadpan, lower-case, his real skin and footage, as much bait as YouTube allows without lying. Playbook: `state/MC_THUMBNAIL_PLAYBOOK.md`.

## 6. Music for Myth
He says he has permission for the songs in his "KM Music" playlist, **except The Zone**. Cody Martin's songs are free to use. The song per scene is in the doc and in `state/ashen/music.md`.

Before any song goes in:
1. The audio files must be in Drive, folder `music`.
2. A screenshot of each yes, from the real owner. Amellifera, BBBMost, Berserker Voyage, Qiuvox and CubeCat1908 look like re-uploaders.
3. Hollow Knight and Silksong: the free licence covers videos of those games, so a Minecraft video needs its own yes.
4. Epidemic songs need an active plan linked to AshenTheFox.
5. Upload private first and read the copyright check.

## 7. What happens next (the old plan, if you film yourself)
1. Owner installs v3 and films chapter 1, with screen recording and Flashback both on.
2. He sends the clip. Claude checks bots, voices, fps and angles before he films the rest.
3. Film at 1080p or higher, one file per chapter, named like `06_pit_take2`. Game sound on, game music off. Two or three takes of each fight. Hold still 3 seconds at the start and end. Survival mode only.
4. Claude edits, narrates and makes the thumbnail. The narration script is in the doc.
5. Description: credit VexBot, call it a scripted story, never claim the bots are real players.

Draft thumbnail idea: a glitched mace in a hotbar slot with a stack count of 0.

## 8. The series after Myth (from his own list)
Keep Kingsfall standing and Nobody unresolved.
Why I Blew Up The Kingsfall SMP, Illegal Chestplate, Farlands (3 parts), Proxy, Hacker vs 1,000, Combat Grandmaster, Almost Banned, Hacking Hardcore, Duped 4,294,967,296 Items, Hacker vs 10,000, Searching for a Player That Doesn't Exist. Also exploits and redstone.
