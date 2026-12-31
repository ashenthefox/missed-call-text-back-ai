#!/usr/bin/env python3
"""spot.py - PROTECTED FILE. Finds characters WITHOUT an AI: a Minecraft name tag always floats the same distance above the head and its letters are
always the same size in the game world, so tag height -> body box. Used to pre-fill work/review.json."""
import os, subprocess, sys
import cv2
import numpy as np
from common import *

BODY = 11.6     # player height / capital letter height
GAP = 1.1       # bottom of the letters -> top of the head, in letter heights

def mnmx(im):
    """darkest and brightest channel of every pixel (cv2: about 50x faster than numpy here)"""
    b, g, r = cv2.split(im); return cv2.min(cv2.min(b, g), r), cv2.max(cv2.max(b, g), r)

def tags(img):
    """-> [(x0, y0, x1, y1, letter_height)] of white name tags in a BGR frame (pixels)"""
    h, w = img.shape[:2]; mn, mx = mnmx(img)
    m = cv2.bitwise_and(cv2.inRange(mn, 169, 255), cv2.inRange(cv2.subtract(mx, mn), 0, 41)) // 255
    n, lb, st, ce = cv2.connectedComponentsWithStats(m, connectivity=8); ch = []
    for i in range(1, n):
        x, y, cw, c_h, a = st[i]
        if 5 <= c_h <= h * 0.075 and 1 <= cw <= 1.5 * c_h and a >= 0.18 * cw * c_h and a >= 6:
            ch.append((x, y, cw, c_h))
    ch.sort(); used = set(); out = []
    for i, c in enumerate(ch):
        if i in used: continue
        line = [c]; idx = [i]; end = c[0] + c[2]
        for j in range(i + 1, len(ch)):
            if j in used: continue
            d = ch[j]; H = max(q[3] for q in line)
            if d[0] - end > 1.25 * H: break
            top, bot = np.median([q[1] for q in line]), np.median([q[1] + q[3] for q in line])
            ov = min(bot, d[1] + d[3]) - max(top, d[1])
            if ov >= 0.5 * min(d[3], bot - top) and 0.45 * H <= d[3] <= 1.6 * H and abs((d[1] + d[3] / 2) - (top + bot) / 2) < 0.45 * H:
                line.append(d); idx.append(j); end = max(end, d[0] + d[2])
        if len(line) >= 3:
            hs = np.array([q[3] for q in line], float); H = float(np.percentile(hs[hs <= 1.5 * np.median(hs)], 85)); x0, x1 = line[0][0], end; bot = float(np.median([q[1] + q[3] for q in line]))
            col = m[max(0, int(bot - H)):int(bot + 0.35 * H)].any(axis=0); g_ = int(0.9 * H) + 1   # letters the grouping missed (g, y, broken ones)
            while x1 < w - 1 and col[x1:x1 + g_].any() and x1 - x0 < 17 * H: x1 += int(np.flatnonzero(col[x1:x1 + g_])[-1]) + 1
            while x0 > 1 and col[max(0, x0 - g_):x0].any() and x1 - x0 < 17 * H: x0 -= g_ - int(np.flatnonzero(col[max(0, x0 - g_):x0])[0]) if x0 >= g_ else x0
            if 1.8 * H <= x1 - x0 <= 17 * H:
                used.update(idx); out.append((x0, bot - H, x1, bot, H))
    return out

def dark_plate(img, t):
    """name tags sit on a see-through dark plate: just outside the letters is darker than just outside the plate, or simply dark"""
    x0, y0, x1, y1, H = [int(round(v)) for v in t]; g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); h, w = g.shape
    a = g[max(0, y0):min(h, y1), max(0, x0):min(w, x1)]
    if a.size < 20: return 0.0
    return float(np.percentile(a, 90)) - float(np.percentile(a, 25))

def body(t, w, h):
    x0, y0, x1, y1, H = t; bh = BODY * H; top = y1 + GAP * H; cx = (x0 + x1) / 2; bw = bh * 0.50
    return [(cx - bw / 2) / w, top / h, (cx + bw / 2) / w, (top + bh) / h]

def name_of(img, t):
    """reads the tag with tesseract (optional) -> name or ''"""
    import shutil, tempfile
    if not shutil.which("tesseract"): return ""
    x0, y0, x1, y1, H = t; h, w = img.shape[:2]; c = img[max(0, int(y0 - 0.4 * H)):min(h, int(y1 + 0.5 * H)), max(0, int(x0 - 0.6 * H)):min(w, int(x1 + 0.6 * H))]
    if c.size < 50: return ""
    k = max(1.0, 48.0 / H); g = cv2.resize(c.min(axis=2), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); g = 255 - cv2.threshold(g, 160, 255, cv2.THRESH_BINARY)[1]; g = cv2.copyMakeBorder(g, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    f = tempfile.mktemp(suffix=".png"); cv2.imwrite(f, g)
    try: r = subprocess.run(["tesseract", f, "-", "--psm", "7", "-c", "tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception: r = ""
    os.remove(f); return r if len(r) >= 3 else ""

def best_name(names, known):
    """tag readings are noisy: vote, and snap to a known character when close"""
    import difflib
    names = [n for n in names if n]
    if not names: return ""
    for k in known:
        if any(difflib.SequenceMatcher(None, k.lower(), n.lower()).ratio() > 0.62 for n in names): return k
    return max(set(names), key=lambda n: (names.count(n), len(n)))

def snap(f, box, t0, t1):
    """loose boxes made by hand or by an AI: when the name tag is readable, the top of the head is known exactly -> (corrected box, number of corrected keys)"""
    ks = [k for k in box if t0 - 0.05 <= k[0] <= t1 + 0.05]
    if not ks: return box, 0
    w = min(1280, f["width"]); h = int(round(w * f["height"] / f["width"] / 2)) * 2; d = []
    for k in ks[::max(1, len(ks) // 4)]:
        im = still(f, k[0], w, h)
        if im is None: continue
        bh = k[4] - k[2]; c = []
        for t in tags(im):
            b = body(t, w, h); s = (b[3] - b[1]) / max(1e-3, bh)
            if dark_plate(im, t) > 60 and k[1] - 0.10 * (k[3] - k[1]) < (b[0] + b[2]) / 2 < k[3] + 0.15 * (k[3] - k[1]) and 0.7 < s < 1.45 and abs(b[1] - k[2]) < 0.22 * bh: c.append((abs(b[1] - k[2]), b[1], (b[0] + b[2]) / 2, t[0] > 3 and t[2] < w - 3))
        if c: q = min(c); d.append((k[0], q[1] - k[2], q[2] - (k[1] + k[3]) / 2 if q[3] else 0.0))
    if not d or len(d) < 0.5 * len(ks[::max(1, len(ks) // 4)]): return box, 0
    m = [float(np.median([x[j] for x in d])) for j in (1, 2)]; at = {x[0]: x[1:] for x in d}; asp = f["height"] / f["width"]; opts = []
    for how in ("top", "centre", "tag"):   # three ways to use the tag; the outline that sits on real edges wins
        o = [list(k) for k in box]
        for k in o:
            if not t0 - 0.05 <= k[0] <= t1 + 0.05: continue
            q, dx = at.get(k[0], m); k[2] = round(k[2] + q, 4); c = (k[1] + k[3]) / 2 + dx; H_ = (k[4] - k[2]) * asp   # the tag floats exactly over the middle of the player
            half = {"top": 0, "centre": max(0.20 * H_, min(max(c - k[1], k[3] - c), 0.40 * H_)), "tag": 0.25 * H_}[how]
            if half: k[1], k[3] = round(c - half, 4), round(c + half, 4)
        opts.append(o)
    ims = {}
    for k in ks[::max(1, len(ks) // 3)]: ims[k[0]] = still(f, k[0], 640, int(round(640 * asp / 2)) * 2)
    fit = [np.mean([outline_fit(im, next(k for k in o if k[0] == t)[1:]) for t, im in ims.items() if im is not None] or [0]) for o in opts]; b = int(np.argmax(np.array(fit) + [0.03, 0.0, 0.0]))
    return opts[b], sum(max(abs(p - q) for p, q in zip(a[1:], c[1:])) > 0.01 for a, c in zip(box, opts[b]))

def still(f, t, w, h):
    sk = exact_seek(max(0, t), 30); r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % sk[0], "-t", "%.3f" % (0.12 + sk[1]), "-i", f["path"], "-an", "-vf", sk[2] + "scale=%d:%d" % (w, h), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(r[:w * h * 3], np.uint8).reshape(h, w, 3) if len(r) >= w * h * 3 else None

def outline_fit(im, b):
    """0-1: how much of the cut-out's outline lies on a real edge of the picture (a mask that leaks into wall or floor has long edges where nothing changes)"""
    import style
    H, W = im.shape[:2]; side = (b[3] - b[1]) * H * 1.35; cx, cy = (b[0] + b[2]) / 2 * W, (b[1] + b[3]) / 2 * H; z = 216 / max(8.0, side)
    A = np.float32([[z, 0, 108 - z * cx], [0, z, 108 - z * cy]]); c = cv2.warpAffine(im, A, (216, 216), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    M = style.Matte(1); m = (M.step(c, [(b[0] * W * z + A[0, 2]) / 216, (b[1] * H * z + A[1, 2]) / 216, (b[2] * W * z + A[0, 2]) / 216, (b[3] * H * z + A[1, 2]) / 216]) > 0.5).astype(np.uint8)
    return mask_fit(c, m, M.q)

def mask_fit(c, m, quality):
    """how well the outline of mask m sits on real edges of the picture c (216 px)"""
    if quality < 0.35 or m.sum() < 300: return 0.0
    ed = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; ed[:3] = ed[-3:] = False; ed[:, :3] = ed[:, -3:] = False
    L = cv2.cvtColor(cv2.GaussianBlur(c, (0, 0), 0.8), cv2.COLOR_BGR2LAB).astype(np.float32); g = np.max([np.hypot(cv2.Sobel(L[..., q], cv2.CV_32F, 1, 0), cv2.Sobel(L[..., q], cv2.CV_32F, 0, 1)) for q in range(3)], axis=0); g = cv2.dilate(g, np.ones((3, 3), np.uint8))
    hull = cv2.convexHull(np.column_stack(np.nonzero(m)[::-1]).astype(np.int32)); sol = m.sum() / max(1.0, cv2.contourArea(hull))
    return float(np.clip(g[ed] / 60.0, 0, 1).mean() * min(1.0, 0.55 + 0.6 * sol)) * float(quality)

def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); i = ix * iy
    return i / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i + 1e-9)

def specks(im):
    """tiny white marks spread over the picture: the name tags of an army seen from far away, too small to read one by one"""
    h, w = im.shape[:2]; mn, mx = mnmx(im); m = cv2.bitwise_and(cv2.inRange(mn, 151, 255), cv2.inRange(cv2.subtract(mx, mn), 0, 44)) // 255; s = cv2.connectedComponentsWithStats(m, connectivity=8)[2][1:]
    s = s[(s[:, 3] <= 0.03 * h) & (s[:, 3] >= 2) & (s[:, 2] <= 0.06 * w) & (s[:, 4] >= 3) & (s[:, 1] < 0.86 * h)]
    return len(s) if len({(int(a // (w / 12)), int(b // (h / 8))) for a, b in s[:, :2]}) >= 30 else 0

def scan(f, cfg, fps=4.0):
    """whole file at 4 fps -> character tracks and per-frame tag counts"""
    w = min(1280, f["width"]); h = int(round(w * f["height"] / f["width"] / 2)) * 2; p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", f["path"], "-an", "-vf", "fps=%g:start_time=0:round=up,scale=%d:%d" % (fps, w, h), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    n = w * h * 3; k = 0; live, done, crowd, far = [], [], [], []
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        im = np.frombuffer(b, np.uint8).reshape(h, w, 3); t = k / fps; k += 1
        T = [x for x in tags(im) if dark_plate(im, x) > 60 and x[3] < 0.80 * h]; crowd.append(len(T)); far.append(specks(im) if k % 2 else far[-1]); B = [(body(x, w, h), x) for x in T]
        B = [(q, x) for q, x in B if q[3] - q[1] >= 0.20 and q[1] < 0.75 and q[3] < 1.35 and 0.02 < (q[0] + q[2]) / 2 < 0.98 and not (x[0] < 0.30 * w and x[1] > 0.55 * h and q[3] - q[1] < 0.35)]
        for tr in live: tr["hit"] = False
        for q, x in sorted(B, key=lambda z: -(z[0][3] - z[0][1])):
            c = [(iou(tr["box"][-1][1:], q), tr) for tr in live if not tr["hit"]]; c = max(c, key=lambda z: z[0], default=(0, None))
            if c[0] > 0.18 and 0.6 < (q[3] - q[1]) / (c[1]["box"][-1][4] - c[1]["box"][-1][2]) < 1.7: tr = c[1]
            else: tr = dict(box=[], names=[]); live.append(tr)
            tr["hit"] = True; tr["box"].append([round(t, 3)] + [round(float(v), 4) for v in q])
            
            if len(tr["box"]) in (2, 5) or (q[3] - q[1]) > 1.35 * tr.get("big", 9): tr["names"].append(name_of(im, x)); tr["big"] = q[3] - q[1]
        done += [tr for tr in live if tr["box"][-1][0] < t - 0.3]; live = [tr for tr in live if tr["box"][-1][0] >= t - 0.3]
    p.stdout.close(); p.wait()
    return done + live, crowd, far

def shot_fit(s, aspect=1.0):
    """tests the cut-out of a PLANNED shot exactly as render.py will do it (same crop, same start, frame after frame) -> 0-1"""
    import style
    L = s["t1"] - s["t0"]; S = L * s["speed"]; w = min(960, s["src_w"]); h = int(round(w * s["src_h"] / s["src_w"] / 2)) * 2; nf = max(5, int(round(S * 20))); sk = exact_seek(max(0, s["ss"]), 60); step = S / nf
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % sk[0], "-t", "%.3f" % (S + sk[1] + 0.05), "-i", s["path"], "-an", "-vf", sk[2] + "fps=%.4f:round=up,scale=%d:%d" % (1 / step, w, h), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8); F = F[:len(F) // (w * h * 3) * (w * h * 3)].reshape(-1, h, w, 3); M = style.Matte(); v = []; away = []; sh = int(round(216 / aspect))
    for i, im in enumerate(F[:nf]):
        t = s["ss"] + step * i; cx, cy, cw, ch = style.crop_rect(s["focus"], aspect, s["src_w"], s["src_h"], t); c = im[max(0, int(cy * h)):int((cy + ch) * h), max(0, int(cx * w)):int((cx + cw) * w)]
        if min(c.shape[:2]) < 20: continue
        bb = [style.interp(s["box"], t, k) for k in (1, 2, 3, 4)]   # the name tag shows where the player really is
        near = [abs((q[0] + q[2]) / 2 - (bb[0] + bb[2]) / 2) / max(1e-3, bb[2] - bb[0]) for T in tags(im) if dark_plate(im, T) > 60 for q in [body(T, w, h)] if 0.6 < (q[3] - q[1]) / max(1e-3, bb[3] - bb[1]) < 1.6 and abs(q[1] - bb[1]) < 0.25 * (bb[3] - bb[1])]
        if near and min(near) < 1.5: away.append(min(near))
        c = cv2.resize(c, (216, sh), interpolation=cv2.INTER_AREA); b = [style.interp(s["box"], t, k) for k in (1, 2, 3, 4)]; bx = [(b[0] - cx) / cw, (b[1] - cy) / ch, (b[2] - cx) / cw, (b[3] - cy) / ch]
        m = (M.step(c, bx) > 0.5).astype(np.uint8); f_ = mask_fit(c, m, M.q)
        # a standing player fills the middle of his box from head to feet: a mask that lost the body or ran into the floor does not
        x0, x1 = [int(np.clip((bx[0] + q * (bx[2] - bx[0])) * 216, 0, 215)) for q in (0.30, 0.70)]; rows = [int(np.clip((bx[1] + q * (bx[3] - bx[1])) * sh, 0, sh - 1)) for q in (0.08, 0.90)]; vis = m[rows[0]:rows[1], x0:x1 + 1]
        body_ = float((vis.mean(axis=1) > 0.25).mean()) if vis.size else 0.0; v.append(f_ * min(1.0, body_ / 0.85))
    if len(away) >= 2 and np.percentile(away, 75) > 0.36: return 0.3   # the box stands beside the player
    return (0.5 * float(np.mean(v)) + 0.5 * sorted(v)[len(v) // 4]) if v else 0.0

def draft(cfg):
    """-> work/draft.json: candidate ranges with ids, boxes, roles and ratings, ready to accept or reject"""
    import style
    from review import cutout_quality, trim_at_cuts, grab
    foot = jload(os.path.join(WORK, "footage.json")); sig = str([(f["path"], f["duration"]) for f in foot]); old = jload(os.path.join(WORK, "draft.json"), {})
    if old.get("sig") == sig: return old["items"]
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "moments.py"), "--top", str(int(min(120, 24 + sum(f["duration"] for f in foot) / 12)))], cwd=ROOT, stdout=subprocess.DEVNULL)
    mo = jload(os.path.join(WORK, "moments.json"), {"hero": [], "action": []}); known = [c for c in cfg.get("characters", [])] + ["FlameFrags", "Wemmbu", "ClownPierce", "Spoke"]; items = []
    def add(src, t0, t1, role, rating, box, who, what, scene, iso=0.0, ft=0.0):
        t0, t1 = trim_at_cuts(foot[src], t0, t1)
        if t1 - t0 < 0.5: return
        for o in items:
            if o["src"] == src and min(t1, o["t1"]) - max(t0, o["t0"]) > 0.15:
                if o["t0"] - t0 > 0.5: t1 = o["t0"]
                elif t1 - o["t1"] > 0.5: t0 = o["t1"]
                else: return
        if t1 - t0 < 0.5 or any(o["src"] == src and min(t1, o["t1"]) - max(t0, o["t0"]) > 0.15 for o in items): return
        d = dict(src=src, fit=round(ft, 2), t0=round(t0, 2), t1=round(t1, 2), role=role, rating=int(rating), box=box, who=who or "group", what=what, iso=round(iso, 2))
        if scene: d["scene"] = True
        items.append(d)
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(max(2, os.cpu_count() or 2)); fps_ = 4.0 if sum(f["duration"] for f in foot) < 1200 else 2.0
    scans = dict(zip([f["idx"] for f in foot], pool.map(lambda f: scan(f, cfg, fps_), foot))); segs = []
    act = {}
    for c in mo["action"]:
        if c["score"] > -3 and (c["hud"] or c["boom"] > 0.02): act.setdefault(c["src"], []).append(c["peak"])   # calm cinematic shots are not fights
    any_tags = sum(sum(c >= 1 for c in scans[f["idx"]][1]) for f in foot) >= 8   # name tags are visible in this footage: then they decide what is an army, a fight or empty scenery
    def ntags(i, a, b):
        c = scans[i][1][max(0, int(a * fps_)):int(b * fps_) + 2]; return float(np.mean(c)) if len(c) else 0.0
    def crowded(i, a, b):   # 5 = clear army, 4 = group or a far army, 2 = scenery without people
        c = scans[i][2][max(0, int(a * fps_)):int(b * fps_) + 1]; n = ntags(i, a, b); return 5 if n >= 7 else 4 if n >= 2.5 or (len(c) and np.median(c) >= 220) else 2
    SC = lambda t: [[t, 0.12, 0.0, 0.88, 0.86]]
    for f in foot:   # armies are added below, characters after their cut-outs were tested in parallel
        tr, crowd = scans[f["idx"]][:2]; dur = f["duration"]; i = f["idx"]
        for q in tr:   # characters
            b = q["box"]; a = 0
            while a < len(b) - 1:
                z = a
                while z + 1 < len(b) and b[z + 1][0] - b[a][0] <= 1.5: z += 1
                seg = b[a:z + 1]; a = z if z > a else a + 1
                if len(seg) < 3 and not (len(seg) == 2 and len(b) == 2): continue
                t0, t1 = max(0, seg[0][0] - 0.05), min(dur - 0.05, seg[-1][0] + 0.10); segs.append((i, seg, t0, max(t1, t0 + 0.52), q["names"]))
        c = np.array(crowd); k = 0
        while k < len(c):   # armies: many tags at once
            if c[k] >= 7:
                z = k
                while z + 1 < len(c) and c[z + 1] >= 5 and z - k < 8: z += 1
                if z > k: add(i, k / fps_, min(dur - 0.05, z / fps_ + 0.2), "intro", 5 if c[k:z + 1].mean() > 11 else 4, SC(k / fps_), "group", "army with about %d name tags" % round(c[k:z + 1].mean()), True)
                k = z + 1
            else: k += 1
    spot_ = {}   # writing that stays at exactly the same place for a long time is a logo, subtitle or menu, not a player
    for g in segs:
        k = g[1][len(g[1]) // 2]; key = (g[0], round((k[1] + k[3]) / 2, 2), round(k[2], 2), round(k[4] - k[2], 2)); spot_.setdefault(key, []).append(g)
    near = lambda a, b: a[0] == b[0] and all(abs(p - q) <= 0.011 for p, q in zip(a[1:], b[1:]))
    fixed_ = set()
    for key in spot_:
        gs = [g for k2, v in spot_.items() if near(key, k2) for g in v]
        if len(gs) >= 6 and max(g[3] for g in gs) - min(g[2] for g in gs) > 20: fixed_.update(id(g) for g in spot_[key])
    segs = [g for g in segs if id(g) not in fixed_]
    if len(segs) > 160:   # hours of footage: test the biggest players and everything with the main character's name, not thousands of tiny ones
        mn_ = (cfg.get("characters") or [""])[0]; segs.sort(key=lambda g: -(float(np.median([x[4] - x[2] for x in g[1]])) + 0.5 * bool(mn_ and best_name([n for n in g[4] if n], [mn_]) == mn_))); segs = segs[:160]
    fidx = {f["idx"]: f for f in foot}; isos = list(pool.map(lambda g: cutout_quality(fidx[g[0]], g[1], g[2], g[3], 3)[0], segs))
    def fit(g):   # does the outline sit on real edges, in the start, middle and end of the range?
        f = fidx[g[0]]; v = []
        for u in (0.12, 0.3, 0.5, 0.7, 0.88):
            t = g[2] + u * (g[3] - g[2]); im = still(f, t, 640, int(round(320 * f["height"] / f["width"])) * 2)
            if im is not None: v.append(outline_fit(im, [style.interp(g[1], t, k) for k in (1, 2, 3, 4)]))
        return 0.5 * float(np.mean(v)) + 0.5 * sorted(v)[min(1, len(v) - 1)] if v else 0.0   # one bad moment (a cut, a turn) is forgiven
    fits = list(pool.map(fit, segs)); main_ = (cfg.get("characters") or [""])[0]
    vote = {}
    for g in segs:
        for n in g[4]:
            if n: vote[n] = vote.get(n, 0) + 1
    import difflib
    canon = {}
    for n in sorted(vote, key=lambda n: -vote[n]):   # misread versions of one tag are merged into the most common reading
        hit = [k for k in known + list(dict.fromkeys(canon.values())) if difflib.SequenceMatcher(None, k.lower(), n.lower()).ratio() > 0.60]; canon[n] = hit[0] if hit else n
    for (i, seg, t0, t1, names), iso, ft_ in zip(segs, isos, fits):
        who = best_name([canon[n] for n in names if n], known); sure = not vote or (who and (who in known or sum(v for n, v in vote.items() if canon[n] == who) >= 2))   # a "tag" nobody can read twice is usually a sign, chat or bright blocks
        mid_ = seg[len(seg) // 2]; cut_off = mid_[1] < -0.02 or mid_[3] > 1.02 or mid_[4] > 1.12; size = float(np.median([x[4] - x[2] for x in seg])); fight = any(t0 - 0.3 < p < t1 + 0.3 for p in act.get(i, []))
        add(i, t0, t1, "fight" if fight else "third", (1 if not sure else 1 if ft_ < 0.35 else 2 if cut_off or iso < 0.4 or ft_ < (0.45 if who and who == main_ else 0.70) else min(5, 3 + (size > 0.42) + (iso > 0.8 and ft_ > 0.8))), seg, who, "%s %s, body %d%% of the frame" % (who or "player", "in a fight" if fight else "visible with name tag", round(100 * size)), False, iso, ft_)
    for c in sorted(mo["action"], key=lambda c: -c["score"]):
        if c["score"] > -3: add(c["src"], max(0, c["peak"] - 0.45), min(foot[c["src"]]["duration"] - 0.05, c["peak"] + 0.65), "fight", 4 if c["boom"] > 0.02 and (not any_tags or ntags(c["src"], c["peak"] - 0.45, c["peak"] + 0.65) >= 0.3) else 3 if c["boom"] > 0.02 or not any_tags or ntags(c["src"], c["peak"] - 0.45, c["peak"] + 0.65) >= 0.5 else 2, SC(c["t0"]), "group", "explosion or burst of action" if c["boom"] > 0.02 else "burst of action", True)
    for c in sorted(mo["hero"], key=lambda c: -c["score"]):
        if c["score"] < -3 or c["hud"]: continue
        f = foot[c["src"]]; b0 = [0.40, 0.30, 0.60, 0.88]; t0, t1 = c["t0"], min(c["t1"], c["t0"] + 1.6); kb = [[round(t, 2)] + b0 for t in np.linspace(t0, t1, 3)]
        iso, _ = cutout_quality(f, kb, t0, t1, 3)
        if c["army"] < 25 and iso > 0.85: add(c["src"], t0, t1, "third", 2 if any_tags else 3, kb, "", "character without name tag in the middle (check the box)", False, iso)
        else: add(c["src"], t0, c["t1"], "intro", crowded(c["src"], t0, c["t1"]) if any_tags else 5 if c["army"] > 45 else 4 if c["army"] > 25 else 2, SC(t0), "group", "wide shot, many figures" if (crowded(c["src"], t0, c["t1"]) >= 4 if any_tags else c["army"] > 25) else "wide shot of the world", True)
    items.sort(key=lambda d: (d["src"], d["t0"]))
    for n, d in enumerate(items): d["id"] = "D%03d" % (n + 1)
    jdump(dict(sig=sig, items=items), os.path.join(WORK, "draft.json"))
    return items

if __name__ == "__main__":
    for d in draft(load_config()): print(d["id"], d["src"], d["t0"], d["t1"], d["role"], d["rating"], d["who"], d["iso"], d["what"])
