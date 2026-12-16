# Ashen short: propane smell (slot 2026-12-19 18:30 ET)
- Topic from idea bank A37; sources CDC/NIOSH ethyl mercaptan, Ferrellgas, Suburban Propane, CT PURA, Elgas, Bob Vila, Wikipedia. Hedged "People describe ... rotten eggs, cabbage, or even skunk".
- Script gate passed first time (hook 18 words, pivot ~6.2 s). Only number is "one" so the 3D number text is "1 ADDED".
- Voice: b1 WER 0.125 on "mercaptan" (ASR mishears a rare chemical word). Accepted after word alignment found all 91 words; verify final transcript.
- Plan assert failed: cut at "add" and "sulfur" only 0.56 s apart. Fix: cut S2b on "companies" instead.
- Stills: text fixed at y=-0.9 clipped when cameras orbit -> reused per-shot placement along the camera line (rule now doubled-checked on 2 videos). Text rotation sign: use atan2(dx,-dy) without a minus or the text slants. Props too big (cabbage covered tank) -> radius 0.2-0.25, closer to the tank. NO SMELL navy on orange had low contrast -> white.

## Finish
- Gate PASS, remux -0.8 dB, black 0, freeze 0, transcript matches (ASR split 'mercaptan' only). Uploaded Tdzc0vZgRfE private, scheduled 12-19 18:30 ET. Known flaws: tank close-ups clip the 3D text ('SILENT', 'ADDED' partly cut); cabbage is a plain green ball.
