# What came from the ChatGPT repo (about 10%) and what did not

Source reviewed: github.com/ashenthefox/cpu-shorts-render (hydrant explainer, GitHub-Actions pipeline). Base of this kit is the original (90%) pipeline.

## Adopted
| Idea | Where it lives now |
|---|---|
| Reserve a safe screen margin and verify EVERY frame (it fitted one lens per shot so the hero never leaves an 8% margin) | `scripts/framecheck.py`, `check` mode of the scenes (found a real clipped "1901" in my own short) |
| 3D labels parented inside the camera frustum, width-fitted | `text3d()` in `scene_skeleton.py` |
| Smooth, deterministic camera paths, no jitter | `CAM_SHAKE=0` default, calm `assemble60b.py` |
| Per-line Whisper decoding with the script as prompt, clamped to each line | `scripts/align_words.py` |
| Strict script <-> transcript matching with spelled-number forms; no invented timing | `scripts/reconcile_words.py` (+ year forms "nineteen oh one", "nineteen twenty four") and `align_reconcile.py` |
| Project schema validated before rendering (7 lines, 65-95 words, sources, licence) | `scripts/project_config.py` |
| Frame sequence verification before assembly | `scripts/verify_frames.py` |
| Interpolation completeness + exact frame-count/60 fps probe after assembly | end of `assemble60b.py` |
| Frame-exact cue envelope helpers | `scripts/cue_timeline.py` (reference) |
| Asset content hashes as licence/provenance proof | `scripts/asset_manifest.py` |

## Deliberately NOT adopted
- Its sound effects, loudness routine and voice mastering (kept my own: -16 LUFS voice master, my sfx).
- GitHub Actions workflows, artifact approval flow and the browser "studio" page (this kit runs on one machine with one command).
- Sketchfab downloads (licence risk), Mixamo, Quaternius FBX hero (kept Poly Haven CC0 + the optional blocky character).
- Its hydrant-specific scene code (kept as an idea source only).
