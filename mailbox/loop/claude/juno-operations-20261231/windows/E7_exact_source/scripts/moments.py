#!/usr/bin/env python3
"""moments.py - rank the best moments, build contact sheets for the AI to LOOK at.
usage: python scripts/moments.py [--top 48]
writes work/moments.json and work/sheet_<A|H>_<n>.jpg (not part of auto.py any more: review.py does the looking; do not run this by hand)"""
import argparse, subprocess, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy.signal import find_peaks
from common import *

HUE_NAMES = ["red", "red", "gold", "green", "green", "cyan", "blue", "blue", "purple", "purple", "magenta", "red"]

def z(x, med=None, mad=None):
    med = np.median(x) if med is None else med
    mad = (np.median(np.abs(x - np.median(x))) * 1.4826 + 1e-6) if mad is None else mad
    return np.clip((x - med) / mad, -3, 6)

def smooth(x, n):
    return np.convolve(x, np.ones(n) / n, mode="same")

def palette_from(hue_sum):
    s = hue_sum / (hue_sum.sum() + 1e-9)
    fam = {"red": s[[0, 1, 11]].sum(), "purple": s[[8, 9]].sum(), "magenta": s[10], "blue": s[[6, 7]].sum(), "cyan": s[5], "gold": s[2]}
    best = max(fam, key=fam.get)
    return (best if fam[best] > 0.22 else "purple"), {k: round(float(v), 3) for k, v in fam.items()}

def thumb(src, t, out, w=240):
    run(["ffmpeg", "-v", "error", "-y", "-nostdin", "-ss", "%.2f" % max(0, t), "-i", src, "-frames:v", "1", "-vf", "scale=%d:-2" % w, "-q:v", "5", out], check=False)

def sheet(items, name, foot):
    if not items:
        return []
    tw = 240; cols = 5; rows = 4; per = cols * rows; paths = []
    for s in range(0, len(items), per):
        chunk = items[s:s + per]; ims = []
        for it in chunk:
            tp = os.path.join(WORK, "th_%s.jpg" % it["id"]); thumb(foot[it["src"]]["path"], it["peak"], tp, tw)
            im = Image.open(tp).convert("RGB") if os.path.exists(tp) else Image.new("RGB", (tw, 135), (30, 30, 30))
            d = ImageDraw.Draw(im); d.rectangle([0, 0, 150, 13], fill=(0, 0, 0))
            d.text((2, 1), "%s %.0fs sc%.1f%s" % (it["id"], it["peak"], it["score"], " HUD" if it["hud"] else ""), fill=(255, 255, 0))
            ims.append(im)
        th = max(i.size[1] for i in ims)
        sh = Image.new("RGB", (tw * cols, th * ((len(ims) + cols - 1) // cols)), (0, 0, 0))
        for j, im in enumerate(ims):
            sh.paste(im, ((j % cols) * tw, (j // cols) * th))
        p = os.path.join(WORK, "sheet_%s_%d.jpg" % (name, s // per)); sh.save(p, quality=80); paths.append(p)
    return paths

def shot_kinds(pools, foot):
    from concurrent.futures import ThreadPoolExecutor
    allc = [c for p in pools for c in p]; n = max(2, os.cpu_count() or 2)
    with ThreadPoolExecutor(n) as ex: list(ex.map(lambda k: _shot_kinds((allc[k::n],), foot), range(n)))

def _shot_kinds(pools, foot):
    """Tag each candidate from 3 frames spread over the moment:
    army  = many small figures on one dominant ground colour (massive crowd / aerial of a horde)
    third = third-person (the lower corners are NOT frozen like a held item/hand while the world moves)
    boom  = fire / explosion / white-out burst"""
    import tempfile, shutil
    paths = {f["idx"]: f["path"] for f in foot}; tmp = tempfile.mkdtemp()
    for pool in pools:
        for c in pool:
            ims = []
            for fr in (0.1, 0.5, 0.9):
                t = c["t0"] + fr * (c["t1"] - c["t0"]); png = os.path.join(tmp, "k.png")
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "%.3f" % t, "-i", paths[c["src"]], "-frames:v", "1", "-vf", "scale=320:180", png], check=False)
                im = cv2.imread(png) if os.path.exists(png) else None
                if os.path.exists(png):
                    os.remove(png)
                if im is not None:
                    ims.append(im)
            army, boom = [], []
            for im in ims:
                body = im[16:150, :]
                dev = np.abs(body.astype(np.int16) - cv2.medianBlur(body, 17).astype(np.int16)).max(axis=2) > 38
                n, _, st, _ = cv2.connectedComponentsWithStats(dev.astype(np.uint8))
                areas = st[1:, cv2.CC_STAT_AREA]
                nb = int(((areas >= 5) & (areas <= 260)).sum())
                hsv = cv2.cvtColor(body, cv2.COLOR_BGR2HSV)
                m = hsv[..., 1] > 60
                hist = np.bincount((hsv[..., 0][m] // 15).astype(int), minlength=12).astype(float) if m.any() else np.zeros(12)
                dom = float(hist.max() / max(1.0, hist.sum()))
                army.append(nb * dom)
                fire = ((hsv[..., 0] >= 4) & (hsv[..., 0] <= 28) & (hsv[..., 1] > 120) & (hsv[..., 2] > 215)).mean()
                white = (hsv[..., 2] > 245).mean() * (hsv[..., 1] < 40).mean()
                boom.append(float(fire) + 0.5 * float(white))
            third = 0.0   # corner stillness vs world motion over 0.25 s: ~0.1-0.5 first person (frozen held item/hand), >=1.1 third person
            try:
                tm = 0.5 * (c["t0"] + c["t1"]); pr = []
                for dt in (0.0, 0.25):
                    png = os.path.join(tmp, "q.png")
                    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "%.3f" % (tm + dt), "-i", paths[c["src"]], "-frames:v", "1", "-vf", "scale=320:180", png], check=False)
                    pr.append(cv2.cvtColor(cv2.imread(png), cv2.COLOR_BGR2GRAY).astype(np.float32)); os.remove(png)
                d = np.abs(pr[1] - pr[0]); world = float(d[20:110, 60:260].mean()); corners = float(min(d[95:150, 0:70].mean(), d[95:150, 250:320].mean()))
                third = corners / max(world, 1.0) if world >= 3.0 else 0.0   # a near-static or black shot is never "third person"
            except Exception:
                third = 0.0
            c["army"] = round(float(np.mean(army)) if army else 0.0, 1); c["boom"] = round(float(max(boom)) if boom else 0.0, 4); c["third"] = round(third, 2)
    shutil.rmtree(tmp, ignore_errors=True)

def blocked_scan(pools, foot, cfg):
    """OCR a few frames of every candidate moment; any moment that shows a blocked name is flagged (and dropped by plan.py)."""
    import re, difflib, tempfile, shutil
    names = [re.sub(r"[^a-z0-9]", "", n.lower()) for n in cfg.get("blocked_names", []) if n]
    if not names:
        return 0
    if not shutil.which("tesseract"):
        log("blocked_names set but tesseract is not installed: cannot scan. Install tesseract-ocr or pick moments by hand.")
        return -1
    paths = {f["idx"]: f["path"] for f in foot}; hit = 0; tmp = tempfile.mkdtemp()
    for pool in pools:
        for c in pool:
            found = False
            for k, fr in enumerate((0.15, 0.5, 0.85)):
                t = c["t0"] + fr * (c["t1"] - c["t0"]); png = os.path.join(tmp, "f.png")
                subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", "%.3f" % t, "-i", paths[c["src"]], "-frames:v", "1", "-vf", "scale=1920:-2", png], check=False)
                if not os.path.exists(png):
                    continue
                r = subprocess.run(["tesseract", png, "-", "--psm", "11"], capture_output=True, text=True).stdout
                toks = [re.sub(r"[^a-z0-9]", "", w.lower()) for w in r.split()]
                toks = [x for x in toks if len(x) >= 3]
                joined = "".join(toks)
                for n in names:
                    if n in joined or any(difflib.SequenceMatcher(None, n, x).ratio() >= 0.8 for x in toks):
                        found = True
                os.remove(png)
                if found:
                    break
            c["blocked"] = found; hit += int(found)
            if found:
                c["score"] -= 50
    shutil.rmtree(tmp, ignore_errors=True)
    return hit

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--top", type=int, default=48); a = ap.parse_args()
    cfg = load_config(); foot = jload(os.path.join(WORK, "footage.json"))
    if not foot:
        write_result("moments", False, ["work/footage.json missing"], "python scripts/ingest.py"); sys.exit(1)
    F = [np.load(os.path.join(WORK, "features_%d.npz" % f["idx"])) for f in foot]
    allv = lambda k: np.concatenate([f[k] for f in F])
    stats = {k: (np.median(allv(k)), np.median(np.abs(allv(k) - np.median(allv(k)))) * 1.4826 + 1e-6) for k in ("motion", "trans", "rms_db", "sat", "bright", "sharp", "hud")}
    step = foot[0]["step"]; sm = max(3, int(round(1.0 / step)))
    action_c, hero_c = [], []; hue_acc = np.zeros(12)
    for f, ft in zip(foot, F):
        zz = lambda k: z(ft[k], *stats[k])
        hud_hi = (zz("hud") > 1.2).astype(np.float32)
        sd = ft["std"] if "std" in ft.files else np.full(len(ft["motion"]), 60.0, np.float32)
        gui = ft["gui"] if "gui" in ft.files else np.zeros(len(sd), np.float32)
        bad = ((sd < 26) | (ft["val"] < 0.13) | (gui > 0.12)).astype(np.float32)   # + inventory / container screens   # flat colour / blank / near-black frames: never use
        action = smooth(0.38 * zz("motion") + 0.27 * zz("trans") + 0.15 * zz("rms_db") + 0.10 * zz("sat") + 0.10 * zz("bright") - 0.45 * hud_hi - 1.5 * bad, sm)
        hero = smooth(0.50 * zz("sharp") + 0.25 * zz("sat") - 0.60 * np.maximum(0, zz("motion") - 0.4) - 0.8 * hud_hi - 1.5 * bad, sm)
        pk, pr = find_peaks(action, distance=int(3.0 / step), prominence=0.35)
        for p in pk:
            action_c.append(dict(src=f["idx"], peak=float(p * step), t0=float(max(0, p * step - 1.0)), t1=float(min(f["analysed"], p * step + 1.5)),
                                 score=float(action[p]) - (9 if bad[max(0, p - 8):p + 8].mean() > 0.2 else 0), hud=bool(hud_hi[max(0, p - 2):p + 3].mean() > 0.5), hue=ft["hue"][max(0, p - 2):p + 3].mean(axis=0)))
        w = int(2.5 / step); starts = np.arange(0, max(1, len(hero) - w), max(1, int(1.0 / step)))
        ws = np.array([hero[s:s + w].mean() - 0.4 * z(ft["motion"][s:s + w], *stats["motion"]).mean() for s in starts]) if len(starts) else np.array([])
        used = []
        for j in np.argsort(-ws):
            s = starts[j]
            if any(abs(s - u) * step < 6.0 for u in used):
                continue
            used.append(s)
            if len(used) >= 400:
                break
            hero_c.append(dict(src=f["idx"], peak=float((s + w / 2) * step), t0=float(s * step), t1=float((s + w) * step), score=float(ws[j]) - (9 if bad[s:s + w].mean() > 0.2 else 0),
                               hud=bool(hud_hi[s:s + w].mean() > 0.4), hue=ft["hue"][s:s + w].mean(axis=0)))
    action_c = sorted(action_c, key=lambda c: -c["score"])[:a.top]
    hero_c = sorted([c for c in hero_c if not c["hud"]], key=lambda c: -c["score"])[:a.top] or sorted(hero_c, key=lambda c: -c["score"])[:a.top]
    for c in action_c[:24]:
        hue_acc += c["hue"] * max(0.1, c["score"])
    pal, fam = palette_from(hue_acc)
    for pool, pre in ((action_c, "A"), (hero_c, "H")):
        for i, c in enumerate(pool):
            c["id"] = "%s%03d" % (pre, i + 1); c["hue_name"] = HUE_NAMES[int(np.argmax(c["hue"]))]; c["hue"] = [round(float(v), 4) for v in c["hue"]]
    shot_kinds((action_c, hero_c), foot)
    nb = blocked_scan((action_c, hero_c), foot, cfg)
    sheets = sheet(action_c, "A", foot) + sheet(hero_c, "H", foot)
    jdump(dict(palette=pal, palette_shares=fam, action=action_c, hero=hero_c, sheets=sheets), os.path.join(WORK, "moments.json"))
    write_result("moments", True, ["%d action + %d hero moments" % (len(action_c), len(hero_c)), "palette guess: %s %s" % (pal, fam),
                                   "contact sheets: " + ", ".join(os.path.basename(s) for s in sheets),
                                   "blocked-name scan: %s" % ("off (no blocked_names)" if nb == 0 and not cfg.get("blocked_names") else ("tesseract missing" if nb < 0 else "%d moments dropped" % nb)),
                                   "LOOK at every sheet. Prefer cinematic shots (no HUD) with a clear character; reject chat spam, menus, deaths screens"],
                 "python scripts/songs.py      # then write work/picks.json (optional) or go straight to: python scripts/plan.py --auto")

if __name__ == "__main__":
    main()
