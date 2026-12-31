# Historical render-distance comparison with a genuine discriminating candidate
Current actual isolated native Beta 1.7.3 data (not player rendering) covers 70 contiguous section inputs, 2,293,760 block IDs. All chunk hashes and sizes independently rechecked by root, all five candidate fixed-axis paths reconstructed directly from raw states and validated against static grid/fog models. The stronger candidate is Seed42 eye X12,550,784.5,Y95.5,Z8.5, looking +X. Its next solid voxel in the measured horizontal axial ray is X12,550,825 at 40.5 blocks from the candidate eye, block ID2. Nothing solid occurs earlier on that measured ray. This is a mathematical ray through returned native data, not a guarantee that a legitimate player can stand at that pose or see that solid block.

| Actual native option | Ordinary air fog end (blocks) | Native render-grid span (blocks) | Renderer mesh slots | Computed axial candidate |
|---|---:|---:|---:|---|
| Far (stock default) | 256 | 416 | 5,408 | Hit inside static grid/fog |
| Normal | 128 | 272 | 2,312 | Hit inside static grid/fog |
| Short | 64 | 144 | 648 | Hit inside static grid/fog |
| Tiny | 32 | 80 | 200 | Hit outside static grid and fog |

Grid size/mesh slot count is not actual loaded chunk count, throughput or visible radius. Fog depends on camera environment; use ordinary air with unchanged setting/pose, confirm no water/lava. Exact native render cache differs from world accessor. No render-distance FPS/stability measurements from an actual authorized client exist. Source: `03_WORK/NATIVE_TECHNICAL/beta_render_history/NATIVE_BETA_FORMATION_AND_RENDER_GEOMETRY_RECEIPT.json`; root `ROOT_BETA_FORMATION_RAY_RECHECK.json`.

## Actual capture only if authorized client is available
1. Match exact official version and seed; create or use separate authorized read-only/isolated film copy. Do not alter user worlds/browser.
2. Use genuine in-game coordinate or observer receipts, confirm candidate eye coordinates and yaw direction. If the candidate is not reachable in the actual game, select a nearby honest obtainable pose; record the change and re-evaluate the raw analysis rather than fabricate alignment.
3. Fixed camera, no overlays except authentic HUD/debug information plus clearly external source annotation. Use Far vs Tiny options natively, one variable changed, same world/coordinates, no hidden cuts during the option change. Stable render-distance settings must have actual native frame measurements, not static fog calculations alone.
4. Capture at least 5 seconds of genuine known setting, then the real setting change, then genuine settled native view and new setting receipt. Actual build, coordinate and render distance must be independently confirmed. If the image doesn't change as predicted, preserve the negative result and update scene interpretation.
5. Compare native telemetry/continuous decoded frames. The candidate's predicted ray geometry is an inspiration for S02/S03—not evidence of player reachability, actual viewpoint, or frame visibility. Never replace missing footage with a rendered imitation.
6. Use Far only if stable and authentic; record actual frame timing and compare Normal/Short/Tiny as supported. Do not describe the largest numeric client option as measured stable performance unless actual trials passed.

## Original story connection
A small visible radius can make a real landscape seem endless or absent. The exact contrast motivates the question, but appearance from one fixed perspective cannot settle the later finite lookup, renderer-input/cache or collision question. Distinct proof steps, not repeated scenic turns.
