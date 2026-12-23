# PIXELS, COLOURS, SOUNDS, TIMING
Read out of the code on 2026-12-23. Two pipelines exist. Coordinates are x, y from the top left.

## A. Two pipelines side by side
| | Object Shorts (ShoeBilly) | Fox films (Ashen) |
|---|---|---|
| Code | `export_v2/shorts_export` | `export_v2/fox_kit` |
| Render | 540x960, 30 fps, 4 samples | 720x1280, 30 fps, 4 samples, plus real in-between frames for fast shots |
| Delivered | 540x960 at 60 fps (fox stories upscaled to 1080x1920) | 1080x1920 at 60 fps |
| Encoder | x264 crf 16 veryfast, AAC 160k | x264 crf 20 medium, high profile, AAC 192k |
| Grade | classic: contrast 1.06, saturation 1.12, vignette. vivid: contrast 1.14, saturation 1.9, gamma 0.92, no vignette | contrast 1.07, saturation 1.30, gamma 1.02 |
| Sharpen | unsharp 5:5:0.5 | blur 1.6, mix 1.45 / -0.45 |
| Loudness | -16 LUFS, peak -1.5 | -15 LUFS, peak -1.6, range 9 |

## B. Safe area on 1080x1920 (new, 2026-12-23)
- Nothing readable below y **1498** (YouTube's channel name and title), right of x **950** (buttons) or above y **150**.
- Caption centre: y **1400** or higher up. On 540x960: 700.
- Google's own template for ads is stricter: 288 top, 672 bottom, 192 right, 48 left.
- The first goat and shoe-thief files broke this (captions at 1545 to 1600). Both are being rendered again.

## C. Captions
| Item | Value |
|---|---|
| Font | Montserrat ExtraBold, capitals, punctuation removed |
| Size | 129 px on 1080 wide. Shrinks 8% at a time until the line is under 928 px |
| Words | Up to 3 per caption, new caption after . , ! ? and at every new sentence |
| Colours | White. The word being spoken: yellow 255,222,30 |
| Outline | Black, 16% of the letter size (about 20 px) |
| Shadow | 2 px right, 4 px down, black at 59% |
| In | 0.03 s before the word, starts at 116% and snaps to 100% in about 0.1 s |
| Out | 0.30 s after the last word, or when the next one starts |

## D. Stickers and counters
| Item | Value |
|---|---|
| Hook sticker | Yellow 255,226,40, turned 3 degrees, centre y 205 to 215, bobs 6 px. Size 88 to 150, **must stay under 960 px wide** |
| When | From frame 0 until shot 2, and again in the last second so the loop closes |
| Outline | Near-black 12,10,20, 14% of the size |
| Place or year tags | White, 92 to 118 px, centre y 215 |
| Counter number | 170 px yellow with a small icon, y 240. Jumps 20% per count, 45% on the last |
| Pop-in | 0.16 s, 28% overshoot |

## E. Camera and cuts
- Lens 35 mm, aperture f/2.4 to 2.8. Closer for faces.
- Camera always moves a little. Never a shake.
- Cut on the first sound of the new sentence.
- Whip cut: 4 frames before and 5 after (at 60 fps), slides up to 40% of the width, blur up to 150 px sideways.
- Smash zoom on hits: 5 to 10% for about 0.1 s.
- Cuts per film: 13 shots in 22.5 s (grapes), 13 in 22.2 s (goat), 9 to 13 is normal.
- Glow: only pixels brighter than 205 of 255, blurred at one sixth size, 55% on top.

## F. Light
- Blender Cycles on the processor, 2 threads, OpenImageDenoise fast, 5 bounces, no caustics.
- Colour: AgX, look "Punchy", exposure +0.2.
- Night sky, top to horizon: 0.010,0.018,0.11 / 0.06,0.05,0.36 / 0.62,0.16,0.50 (navy, violet, pink) with stars.
- Back lights for a black fox: blue 0.36,0.50,1.0 at 260 W from the right, purple 0.80,0.30,1.0 at 150 W from the left. Without them he is a black hole.
- Warm front light 1.0,0.88,0.68.

## G. The fox (Ashen v4)
- Model "Cartoon Fox", mint.gg, CC0. Shape untouched. Height 1.72.
- Coat painted into the texture: black, white cheeks and chest, pink ears, white tail tip.
- 7 painted eye states: open, left, right, down, shock, smug, blink. Kept in `gen4/ashen_*.png`.
- Bones: body, head, two ears, two tail parts, two front paws. Ears limited to 0.30 back, more makes bumps.
- Fur look: roughness 0.72, sheen 0.45. No hair strands.
- No mouth movement, no hands, no scarf. At most one ready-made hat.

## H. Sound, all made in code, no music
| Sound | Used for |
|---|---|
| whoosh 0.32 s, 500 to 5200 Hz | Cuts, 0.14 s before the cut |
| thud 95 Hz | Landings, steps |
| pop 520 Hz | Things appearing, counters. Pitch rises with each count |
| squeak 1500 Hz | Eyes, ears, cute moves |
| bell 392 and 330 Hz, last 262 | Midnight bells |
| firework, rumble, horn, cheer, creak, gasp, click | One job each |
- Base level 0.16 of full. Voice pushes them down up to 45%.
- Very quiet room noise under everything (0.006), so silence never sounds broken.
- Last 900 samples fade, so the loop doesn't click.

## I. Quality gate numbers (`gate60.py`)
60 fps. Loudness within 1.5 of -16. Peak at or under -1. Under 6% repeated frames. No frozen picture over 0.5 s. First second moves. The demo shot moves for 2 s.
Colour goal by eye and number: saturation 0.45 to 0.70 on sampled frames. First frame centre brightness about 115 to 125 of 255.
