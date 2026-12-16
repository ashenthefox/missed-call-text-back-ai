"""Verify the unzipped folder against MANIFEST_SHA256.txt. usage: python tools/verify_manifest.py"""
import hashlib, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent; bad = 0; n = 0
for line in (root / "MANIFEST_SHA256.txt").read_text(encoding="utf-8").splitlines():
    h, _, rel = line.partition("  ")
    p = root / rel
    if not p.exists(): print("MISSING", rel); bad += 1; continue
    n += 1
    if hashlib.sha256(p.read_bytes()).hexdigest() != h: print("MODIFIED", rel); bad += 1
print(f"{n} files checked, {bad} problems" + ("  (path-rewritten files after setup.py are expected to differ)" if bad else "  ALL OK"))
sys.exit(1 if bad else 0)
