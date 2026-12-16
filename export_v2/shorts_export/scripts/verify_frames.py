"""verify_frames.py <frames_dir> <N> [w h] - also requires the .provenance.json stamp that zshorts.render writes (stale-frame guard). Every frame f_0001..f_N must exist, be a decodable PNG of the right size (adapted from the ChatGPT repo's
frame-sequence verification). Run it before assemble60b.py; a missing or half-written frame becomes a visible glitch in the final video.
Lists missing/corrupt frames and exits 1 so you can re-run only those ranges (renders are resumable)."""
import sys, os
from PIL import Image
d, N = sys.argv[1], int(sys.argv[2]); size = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (540, 960)
missing, bad = [], []
for f in range(1, N + 1):
    p = os.path.join(d, f"f_{f:04d}.png")
    if not os.path.isfile(p): missing.append(f); continue
    try:
        with Image.open(p) as im: assert im.size == size and im.format == "PNG"; im.load()
    except Exception: bad.append(f)
print(f"FRAMES expected={N} missing={len(missing)} corrupt={len(bad)}")
if missing: print("missing:", missing[:40], "..." if len(missing) > 40 else "")
if bad: print("corrupt:", bad[:40])
prov = os.path.join(d, ".provenance.json"); stale = not os.path.isfile(prov)
print("PROVENANCE", "missing - frames were not written by zshorts.render, cannot prove they match the current scene" if stale else "present")
sys.exit(1 if missing or bad or stale else 0)
