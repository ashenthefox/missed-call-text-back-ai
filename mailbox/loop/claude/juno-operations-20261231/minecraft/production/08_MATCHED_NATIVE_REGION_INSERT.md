# Latest matched native region evidence (not final gameplay)
Independent root re-read of all raw arrays returned by official 26.3-pre-2 noise-fill: 524 unique rows, 28,966,912 block-state IDs, 115,867,648 raw bytes, each hash validated and count sums reconciled. The setup is two seeds × 131 total positions per seed across three dimensions × two flag conditions. Noise-fill excludes later generation stages/structures; no persisted gameplay results, collision or client render.

| Dimension / seed | X | Control solid | Debug solid | Debug fluid |
|---|---:|---:|---:|---:|
| Overworld 42 | 2,800,000 | 22,659 | 22,659 | 5,418 water |
| Overworld 42 | 2,820,000 | 35,634 | 0 | 3,492 water + 2,560 lava |
| Overworld 1337 | 2,800,000 | 22,263 | 22,263 | 3,611 water |
| Overworld 1337 | 2,820,000 | 33,367 | 0 | 2,560 lava |
| End 42 | 12,560,000 | 12,751 | 8,092 | 0 |
| End 42 | 12,564,992 | 10,155 | 0 | 0 |
| End 1337 | 12,560,000 | 10,195 | 12,547 | 0 |
| End 1337 | 12,564,992 | 0 | 0 | 0 |
| Nether 42 | 12,560,000 | 17,263 | 15,851 | 5,227 lava |
| Nether 42 | 12,564,992 | 32,768 | 0 | 8,192 lava |
| Nether 1337 | 12,560,000 | 29,290 | 12,630 | 4,993 lava |
| Nether 1337 | 12,564,992 | 16,821 | 0 | 8,192 lava |

All rows Z=0, native chunk origin coordinates. Especially important: an ordinary matched End control at seed 1337, x12,564,992 was already empty. This is a significant negative control that prevents turning this into a misleading simple "debug makes all End empty" narrative. Seed 42 and both Nether/Overworld controls exhibit genuine contrast in the sampled noise-fill stage. The exact onset bracket is still being refined by contiguous chunk samples.

## Replacement dialogue for the matched control beat
"I got the same broad change in the other seed. But there was a catch. In one of those places, the ordinary End was already empty. The fact that an experimental chunk contained no solid blocks didn't automatically tell me that something had been removed by the Farlands setting.

At this other location, however, the difference between the two tests was clear. Both generated terrain at the first point. At the second point, the ordinary test still returned solid blocks, and the experimental noise-fill didn't.

That means I can measure a change in what the generator returns. To call it the end of the visible formation, I still need to see how that change appears in a fully loaded world."

Native shot requirement: keep conditions, exact dimension/seed, Y range and coordinate visible on evidence assets or associated receipt; do not replace the view-distance control with data alone or claim live render FPS. User’s requested title and publication hold preserved.

## Newly found falsifier: the empty-solid terrain can reappear
Seed 1337, official 26.3-pre-2, Overworld, debug condition, X=0:
- Z=−2,900,000: no solid states in the sampled noise-fill chunk.
- Z=−3,000,000: 16,209 solid states return, max solid Y253, 64 of 256 columns carry solids.
This directly rejects a universal monotonic cutoff at positive-X threshold. It must be treated as an essential story turn, not omitted to strengthen the title. The modern story becomes local disappearance, reappearance, and distinct limits. The historical world lookup limit remains a separate, actual result.

Original line for this turn, after the actual native negative-axis comparison: "I had found a place where there were no solid blocks in the experimental terrain. If the change were a simple distance cutoff, a farther sample would still be empty. On another axis, solid terrain was present again." Do not claim the entire recognizable wall reappears until visual evidence confirms it.

## Stronger independently checked native region update: pre-decoration stage
32 complete matched contiguous 48×48 regions, actual resource-backed registries/tag resolution, native biome generation, noise-fill, surface and carvers. Independently re-read and hashed 288 raw arrays; native 23,592,960 states / 94,371,840 raw bytes, all 32 regional sums match nine constituent chunks. Still excludes structures, features, lighting, world-save/loading and client. Native carvers use an explicit null-region fallback; do not imply complete world generation.

At Overworld X=2,820,000,Z=0 debug, both tested seeds have zero non-fluid solids throughout all nine chunks, but fluid remains. At End X=12,564,992,Z=0 debug, both tested seeds have pure air across all 589,824 states in each 48×48×256 region. The matched Nether debug region at that X holds 73,728 lava states and no solids for each seed.

The crucial negative-Z region differs by seed: seed 42 has zero solids in all nine chunks around X0,Z−3,000,000; seed 1337 has 145,596 solids across all nine chunks at the same coordinate and stage (plus water/lava). This is a stronger counterexample to both a distance-only and a universal seed-independent cutoff than the initial one-chunk observation.

Latest original conditional voice line:
"I repeated the test across a larger part of the terrain. The same location was different between the worlds. In one seed, all nine of these experimental chunks contained no solid blocks. In the other, there were solid blocks in every chunk I checked. That is a result I could measure in the generator, but I still needed to see what it meant for the visible terrain."

Release remains held until actual full world/client visual proof of feature extent, and all claimed behaviors are demonstrated. Negative axis findings are source evidence, not visual gameplay yet.

## New independently checked native feature-stage falsifier
Native isolated official decoration restored 153 End-stone states (86+67 across two chunks) in a debug End seed42 3×3 region at X12,564,992, Z0 that was entirely air at earlier pre-decoration stage. The central chunk remained empty; all nine saved with official FEATURES status and exact state-ID readback with independent root raw pre/post/parsed state equality and MCA SHA verification across all 45 debug rows. No ordinary live world/client claim. **Do not** call a pre-decoration all-air region final absence, even if the root diagram is entirely dark. Native decoration can contribute isolated islands. Keep older chart explicitly stage-specific. The true surprise is that multiple layers of generation can change what "empty" means, not simply that a number was reached.
