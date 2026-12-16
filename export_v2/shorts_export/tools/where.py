"""Resume helper: what is in progress, and what is the next stage? usage: python tools/where.py   (read-only)"""
import glob, os, json, pathlib, time, shutil
root = pathlib.Path(__file__).resolve().parent.parent; os.chdir(root)
slugs = sorted({p[:-3] for p in glob.glob("*_vo") + glob.glob("*_frames")})
slugs = [s if not s.endswith("_vo") else s[:-3] for s in glob.glob("*_vo")] + [s[:-7] for s in glob.glob("*_frames")]
for s in sorted(set(slugs)):
    vo, fr = pathlib.Path(f"{s}_vo"), pathlib.Path(f"{s}_frames"); fin = pathlib.Path(f"{s}_final.mp4")
    has = lambda n: (vo / n).exists()
    meta = pathlib.Path(f"out/s{s}_meta.json")
    nxt = "gate" if not pathlib.Path(f"mc/{s}_script.py").exists() else "lines" if not vo.exists() else "voice" if not has("vo.wav") else "words" if not has("words.json") \
        else "plan" if not meta.exists() else "stills/render" if not fr.exists() else None
    total = None
    try: total = max(v[1] for v in json.load(open(meta, encoding="utf-8"))["shots"].values())
    except Exception: pass
    done = len(glob.glob(f"{fr}/*")) if fr.exists() else 0
    log = pathlib.Path(f"{s}_render.log"); age = int(time.time() - log.stat().st_mtime) if log.exists() else None
    if fin.exists(): nxt = "UPLOAD (final exists) then log + cleanup"
    elif total and done >= total: nxt = "finish"
    elif total and done: nxt = f"render resume ({done}/{total} frames; log last written {age}s ago: <120 s means it is still running, do NOT start a second render)"
    print(f"{s}: next = {nxt}")
print("disk free GB:", round(shutil.disk_usage('.').free / 1e9, 1))
if not slugs: print("nothing in progress")
