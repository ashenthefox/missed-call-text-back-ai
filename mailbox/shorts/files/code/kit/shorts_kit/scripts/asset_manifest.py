"""asset_manifest.py - writes assets/manifest.json: sha256 + size of every cached asset, with the licence rule. Re-run after each new short and commit it,
so you can prove which CC0/CC-BY files a video used. Poly Haven assets are CC0 (https://polyhaven.com/license). Add attribution lines for any CC-BY asset."""
import os, json, hashlib
root = os.environ.get("ZS_CACHE", "assets"); out = []
for r, _, fs in os.walk(root):
    for f in sorted(fs):
        p = os.path.join(r, f)
        if f == "manifest.json": continue
        out.append({"file": os.path.relpath(p, root), "bytes": os.path.getsize(p), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()})
json.dump({"license_rule": "only CC0 or CC-BY assets; CC-BY needs attribution in the description", "files": out}, open(os.path.join(root, "manifest.json"), "w"), indent=1); print(len(out), "assets hashed")
