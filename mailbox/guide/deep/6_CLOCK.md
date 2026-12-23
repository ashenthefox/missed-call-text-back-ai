# THE CLOCK
All times New York unless it says otherwise. Checked against the live task list on 2026-12-23.

## 1. A normal day
| Time | What | If it fails |
|---|---|---|
| 5:23 AM | ShoeBilly film is made and scheduled for 12:30 PM | Empty slot. Nothing replaces it |
| 7:37 AM | Compile: health, numbers, replies to comments, Reel, next brief | No Reel, no replies. Films are safe |
| 8:03 AM | Fox story is made for a later day (Sun Mon Wed Fri, plus Thu 12-24) | One story less. There are days of slack |
| 12:30 PM | ShoeBilly goes public | Zernio posts it, no Claude needed |
| 6:30 PM | Ashen goes public (Sun Mon Wed Fri) | YouTube itself does it, no account needed |
| 7:17 PM | Numbers are written down | A gap in the table |
| Sat 8:47 PM | Weekly comparison | Sunday's review is thinner |

- Longest run seen: 1 hour 52 minutes (today's ShoeBilly, start to scheduled). Fox story on 12-21: 1 hour 35.
- So 5:23 AM leaves 5 hours of air before 12:30. 8:03 is safe because it works days ahead.
- Two runs at once (5:23 still going at 7:37) are fine. Two runs pushing GitHub in the same second: the second one gets refused and must fetch and push again. The rule is in COMMON.md.

## 2. What the same minute means for a viewer
| New York (winter) | UTC | Manila | Bangkok | Mexico City | London |
|---|---|---|---|---|---|
| 12:30 PM ShoeBilly | 17:30 | 1:30 AM next day | 12:30 AM next day | 11:30 AM | 5:30 PM |
| 6:30 PM Ashen | 23:30 | 7:30 AM next day | 6:30 AM next day | 5:30 PM | 11:30 PM |
| 7:00 AM search topics | 12:00 | 8:00 PM | 7:00 PM | 6:00 AM | 12:00 PM |
| 9:10 AM long videos | 14:10 | 10:10 PM | 9:10 PM | 8:10 AM | 2:10 PM |

- Your own PC clock is the Bangkok column: your recording from 12-22 is named 17-31-33 and was saved at 10:33 UTC.
- Reading it
  - Ashen at 6:30 PM lands on breakfast in Manila and the way home in Mexico. Good.
  - 7:00 AM lands on prime time in Asia. Untested for normal stories, first test is the goat.
  - Hours do little for Shorts: your 12:30 and 6:30 medians differ by 3 views.

## 3. Clock changes
- US: 2027-03-14. New York times stay, UTC times move: 12:30 = 16:30Z, 18:30 = 22:30Z, 09:10 = 13:10Z.
- Manila, Bangkok and Mexico City don't change. For them everything arrives one hour earlier.
- London: 2027-03-28. Two weeks in between are off by one hour.
- Trap: old reports contain "23:30Z". Copying that after March puts a film one hour late. Patch puts the rule in COMMON.md and schedule.md.

## 4. Calendar
| Date | What | Watch |
|---|---|---|
| Wed 12-23 | 12:30 soda can (scheduled). Cats are made | 5:35 PM: a one-time task checks if the feed is alive |
| Thu 12-24 | 7:00 AM **goat** on Ashen. 7:37 its Reel. 8:03 Inky is made | Captions high enough on your phone? |
| Fri 12-25 | 6:30 PM **shoe thief** on Ashen. Emus are made | |
| Sat 12-26 | 9:10 AM **your long video**. 12:30 ShoeBilly. 6:30 PM **cats** on ShoeBilly | Three releases in one day. About now Windsor may shrink |
| Sun 12-27 | 6:30 PM **Inky** on Ashen. Weekly review | ShoeBilly's old topic list would have ended here |
| Mon 12-28 | 7:00 AM **12 grapes** on Ashen (captions already fixed). 6:30 PM **emus** on ShoeBilly | Patch keeps other stories off this day |
| Fri 01-01 | Fox trial is read (cats + emus) | Two films decide little. See 1_HARSH_REVIEW C5 |
| about Sun 01-03 | SB-1 is read (10 Shorts) | Look at likes per 1,000 too |
| Tue 01-05 | Ashen is read. Noon: Zapier starts counting calls | Keep Zapier for uploads only |
| Fri 01-08 | Teaser from your footage, if you gave it | |
| Sat 01-09 | 9:10 AM **Myth** | Moves if you are not ready |
| Sun 01-10, Wed 01-13 | Clips from Myth | |
| Tue 01-12, Thu 01-21 | Fixed stop rules for Ashen | |
| Sat 01-23, 02-06 | Next long videos | |
| Mon 02-01 | YouTube partner rules change | Read them again before applying |
| Sun 03-07 | Zernio's old connection ends | The tool may ask to be reconnected |
| Sun 03-14 | US clocks change | Section 3 |

## 5. The task tonight that can hurt you
- Name: "Is the Shorts feed alive? Launch or hold tonight's videos", 5:35 PM, lives in the old Zach chat.
- It was written this morning, when cats and shoe thief were planned for tonight. Both have moved since.
- If the feed is dead, it says "move that video 24 hours". The shoe thief is on Friday, so it would land on Saturday, the day of your long video and the cats: four releases in one day.
- Update 12:46 UTC: the morning run wrote "nothing premium is due tonight, so move nothing" into the brief this task reads. The danger is small now.
- If you still see it move a date, tell that chat: `Leave every date as it is. Only write down whether the feed is alive.`

## 6. Changing something without breaking something
- One film moves: tell Claude the title and the new day. It changes YouTube (or Zernio), published.json and the brief together.
- One day off: do nothing at 5:23, the slot stays empty, no harm.
- All off: pause the 5 tasks. Everything already scheduled still goes public.
- Never: delete a task (its ID is written in the files), change an hour inside the task only (the file will change it back the next morning).

## 7. Moving to the new account, by the clock
- Safe window: 8:00 PM to 4:30 AM, not Saturday.
- Inside it: old five OFF, new five created, IDs swapped by the script, one push. About ten minutes of work, most of it waiting.
- Proof next morning: 5:23 the new one runs, exactly one ShoeBilly Short at 12:30, one report in GitHub.
- If something is wrong at 6 AM: turn the new five off, the old five on. You lose nothing.
