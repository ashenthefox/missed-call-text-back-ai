# 2026-12-18 Ashen make: DONE (uploaded private, scheduled)

Video cSIG2gydl1A, "Why Do Zippers Say YKK? | Ashen Secrets #1", private, publish_at 2026-12-24T23:30:00Z (echoed by YouTube). File: shorts/2026-12-18_zipper-ykk.mp4 (15.3 s, 540x960, 60 fps). Slot: published.json had 12-17..12-23 filled, so next free = 12-24.

lane: hardware/gadget (ASHEN REGEN rule in topic_queue.md: one series, no winter/kitchen mixing, overrides day-of-year mod 3 = 1 = winter)
object_class: everyday hardware (zipper)
hook_text: Why do your zippers say YKK on them?
series: Ashen Secrets #1
length_s: 15.3
first_frame: red zipper with gold teeth, slider already zipping up, YKK pull tab visible; captions "WHY DO" at 0.0 s
loop: last line "That is why your zippers say YKK." completes the hook; final shot uses the same camera and slider pose as frame 0
sources: Smithsonian Magazine https://www.smithsonianmag.com/smart-news/one-japanese-company-makes-half-worlds-zippers-180956482/ ; Mental Floss https://www.mentalfloss.com/article/68451/why-do-all-zippers-have-letters-ykk-them (both opened; YKK = Yoshida Kogyo Kabushikigaisha, "Yoshida Manufacturing Shareholding Company"; by one estimate half the zippers on Earth)
search_phrase: YouTube autocomplete "why do zippers" -> "why do zippers have ykk on them"
second3to5_change: at 2.97 s camera swings and the slider reverses, opening the zipper; "YOSHIDA" 3D label pops at 4.3 s (first payoff)

## Script (38 words)
Why do your zippers say YKK on them? / Well, YKK stands for Yoshida Manufacturing, a Japanese company. / By one estimate, it makes half of Earth's zippers. / Secret one done. Next, QR codes. / That is why your zippers say YKK.

## QA
Script gate PASS (GATE_WORDS 35-45, hook 6-18; I re-added the env overrides to mc/script_gate.py and scripts/gate60.py locally; the export lacked them). gate60 GATE_V9 all PASS (duration window 12-15.5, 918 frames, dup 0, frozen 0, hook_move 18.6, cadence 14 shots). Raw -15.9 LUFS / peak -1.0, remuxed -0.7 dB: final -16.6 LUFS, TP -1.8 dBFS. blackdetect and freezedetect empty. 12 sampled frames inspected.
Known flaw: in the last close-up (S6b, about 13.4 s) the camera sees the pull tab from a low angle so YKK is faint; the final wide shot restores it. Look differs from the last 5 Ashen uploads (violet wall, light floor, red zipper, camera arcs instead of push-ins).
Originality: no Zack D. Films elements. Seven billion a year was cut for length; "half" is stated as "by one estimate" as Mental Floss does.
Env notes: setup.py finished; its only self-test FAIL is "example video present" (irrelevant). Voice ran twice (first script was 16.3 s, trimmed). Frames and temp files deleted after upload.
