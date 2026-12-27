# JUNO V10.3.1 — Windows video production controller

27 December 2026. This is the hardened successor to V10.3. **Portable controller verification is not native Windows or production certification.** Four channel lanes are preserved: ShoeBilly Shorts, Ashen Shorts, Ashen long Minecraft, Meowzzz edits. No video posting, uploads, account changes, scheduling, registry changes or deletion of owner originals are enabled.

## Install on the owner PC

1. Keep every previous Juno version and the owner master archive. Extract the complete owner package into `%USERPROFILE%\Downloads\Juno\JUNO_V10_3_1`, beside the existing version folders.
2. Open `START_JUNO.cmd` normally for the localhost dashboard, or use `START_JUNO.cmd --setup --full-check` from its folder to explicitly run setup.
3. Only after installation and with room for **two retained installations**, run `START_JUNO.cmd --p0` for four native launches with distinct receipts. A disk/RAM/readiness block is not a pass.

This version uses isolated `03_WORK\JUNO_NATIVE_RUNTIME_V10_3_1`, `03_WORK\J10_3_1_clean` and `Jobs_V10_3_1`. It prefers its own usable portable interpreter, then earlier versions. Close other versions before starting. To roll back, close this controller and open the previous unmodified launcher.

## Public source checkout

The controller template contains the entire production controller **except the already-existing embedded binary bootstrap asset archive**. It is not a reduced feature set. The accompanying builder constructs the byte-exact, tested single-file controller using the matching owner payload from a local V10.3, V10.2, V10.1 or V10 Section9 controller, without running the previous controller or fetching anything online. The launcher verifies/builds it automatically. The private full package already includes the generated controller.

For a nonstandard location, run `python -I build_local.py --previous PATH_TO_LOCAL_CONTROLLER.py`. The builder rejects a changed destination, wrong payload, modified template or wrong final digest. It never overwrites a prior file. The generated controller is excluded from Git. Neither private media, raw voice, owner archive nor sensitive receipts are pushed to the public fork.

## What changed since V10.3

- Every failed FFmpeg transfer is set aside independently (including interrupted and incorrect-hash attempts); each retry uses an exclusive new temporary file. The validated archive alone can be promoted and extracted. A previously correct cached archive requires no network.
- On Windows, a nonempty but incompatible virtual environment is quarantined and recreated at the exact required interpreter version, rather than repeatedly failing after the existence probe. Launch checks still enforce 64-bit Python 3.11 or later, with a role-version pin.
- All prior functions/classes (114), exact pinned resource constants, lane definitions, engine-reference manifest and the embedded resource digest are preserved. Isolated runtime, clean test and job directories prevent replacing V10.3 work.
- A public-source local builder verifies the template, locally held archive and exact generated controller SHA-256, rejecting invalid or linked paths; no prior code executes during assembly.
- One regression runner creates fresh synthetic media in a temporary path containing spaces and a non-ASCII character, runs focused and earlier test suites, then cleans only its own synthetic fixtures.

## Preserved V10.3 reliability features

- Candidate-only runtime selection, strict path and storage guard, independent role readiness checks, RAM monitoring, local all-available-core policy, no stale native proof.
- Read-completion by actual contiguous chunks, source-pair exact hashes, queue deduplication, atomic state/receipt writes, and fail-closed job state transitions.
- Resume identity binds voice, scene plan, source and engine dependencies; unknown movie or frame outputs are preserved, corrupt frames quarantined. Approved partial fox JPEGs recover; original render and assembly/gate are retained.
- Edit preflight rejects content duplicates, examines actual stream durations and decodes selected/all audio. Strict chorus limits and watermark configuration. Real branded ending still requires visual inspection.
- Minecraft cut recovery binds exact script and movie, refusing unowned exports. Real gameplay and sound are still required.
- Independent exact packet timeline and full media decodes. Final sheets include opening seven seconds and last 60 frames; the video, contact sheet and validation receipt are hash-bound. No synthetic media is considered a real channel film.
- No frame-quality/performance shortcut was introduced. The owner master archive, installed dependencies, model checkpoints and existing channel jobs remain untouched.

## Reproduce portable regression suite

Python 3.11+, Pillow, NumPy, FFmpeg and FFprobe on a controlled test host. The fixture runner makes test patterns and test tones, not production content. It requires the verified generated controller or an authorized local prior controller to assemble it.

```sh
python run_regressions.py
```

The historical source-audit helper is included separately; it needs the original complete tree metadata and source workspace. Windows API and native role bootstrap are simulated in portable tests. Actual FFmpeg media checks and HTTP dashboard tests are executed. OpenCV conversion fault coverage uses an adapter where native OpenCV is unavailable.

## Release gates

- P0 native Windows: **BLOCKED** until four real native launches, actual installed master checks, model/dependency checks and all four readiness receipts pass.
- P1 production: **BLOCKED** until four real finished videos, actual gameplay, voice, renders, approved edit and branding, visual gates and interrupted render recovery are proved on the owner PC.
- P2: controller/preflight/receipt lifecycle improved; live topic and factual/visual acceptance remains necessary.
- P3: **HOLD** until native profiling and frame-exact comparisons are available.
- P4: **DISABLED** — no daily publishing or scheduling changes.

See `VERIFICATION.md` for actual run evidence and source coverage limits.
