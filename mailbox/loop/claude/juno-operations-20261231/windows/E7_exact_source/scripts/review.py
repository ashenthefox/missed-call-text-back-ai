#!/usr/bin/env python3
"""review.py - PROTECTED FILE. The LOOK stages, with proof of looking.
  python scripts/review.py full     sheets of the WHOLE footage  -> you write work/review.json
  python scripts/review.py shots    close-up of every planned shot, cropped as the viewer sees it -> work/shots.json
  python scripts/review.py final    the finished video -> work/final.json
Every sheet / shot block has a random CODE printed only inside the picture. Copy it into the json: open the picture and read it.
Exit 0 = accepted. Exit 3 = YOU (the AI) still have work: do it yourself, do not ask the owner."""
import hashlib, math, os, secrets, subprocess, sys
import numpy as np, cv2
import floors, fx, style
from common import *
from render import Renderer

ABC = "ACDEFHJKLMNPRTUVWXY34679"
RDIR = os.path.join(WORK, "review")

def new_code():
    return "".join(secrets.choice(ABC) for _ in range(6))

def raw(cmd, w, h):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 8)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.stdout.close(); p.wait()

def label(img, text, xy, scale=0.45, col=(0, 255, 255)):
    cv2.putText(img, text, xy, cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(img, text, xy, cv2.FONT_HERSHEY_SIMPLEX, scale, col, 1, cv2.LINE_AA)

def grid(cells, cols, header):
    h, w = cells[0].shape[:2]; rows = (len(cells) + cols - 1) // cols
    im = np.zeros((rows * h + 44, cols * w, 3), np.uint8)
    for i, c in enumerate(cells):
        y, x = 44 + (i // cols) * h, (i % cols) * w
        im[y:y + h, x:x + w] = c
    label(im, header, (8, 30), 0.8, (255, 255, 255))
    return im

def words_ok(data, name, seen, problems):
    notes = str(data.get("notes", "")).strip()
    if len(notes.split()) < 20:
        problems.append("%s: notes need at least 20 words about what is actually on this sheet" % name)
    elif notes.lower() in seen:
        problems.append("%s: notes are copy-pasted from another sheet" % name)
    seen.add(notes.lower())

# ------------------------------------------------------------- full footage
def review_fps(cfg, foot):
    total = sum(f["duration"] for f in foot)
    fps = 4.0 if total <= 1200 else float(floors.F["review_fps"][0])
    return max(fps, float(floors.F["review_fps"][0]), min(float(cfg.get("review_fps", 0)), 30.0))

def build_full(cfg, code_fn=new_code):
    foot = jload(os.path.join(WORK, "footage.json")); fps = review_fps(cfg, foot)
    os.makedirs(RDIR, exist_ok=True); import spot; items = spot.draft(cfg)
    idx = jload(os.path.join(RDIR, "full_index.json"), {})
    sig = H(str([(f["path"], f["duration"]) for f in foot]) + str(fps) + str([(d["id"], d["t0"]) for d in items]))
    if idx.get("_sig") == sig:
        return idx
    idx = {"_sig": sig, "_fps": fps}; n = 0
    for f in foot:
        cells = []; t_first = 0.0
        def flush():
            nonlocal cells, n
            if not cells:
                return
            n += 1; name = "full_%04d" % n; code = code_fn(); t1 = t_first + len(cells) / fps
            hdr = "%s | file %d %s | %.1f-%.1f s | CODE %s" % (name, f["idx"], os.path.basename(f["path"])[:40], t_first, t1, code)
            cv2.imwrite(os.path.join(RDIR, name + ".jpg"), grid(cells, 8, hdr), [cv2.IMWRITE_JPEG_QUALITY, 85])
            idx[name] = dict(file=f["idx"], t0=t_first, t1=t1, code=H(code)); cells = []
        cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", f["path"], "-an", "-vf",
               "fps=%g:start_time=0:round=up,scale=240:135:force_original_aspect_ratio=decrease,pad=240:135:(ow-iw)/2:(oh-ih)/2" % fps, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
        for k, fr in enumerate(raw(cmd, 240, 135)):
            if not cells:
                t_first = k / fps
            c = fr.copy(); label(c, "%.2f" % (k / fps), (4, 14)); cv2.rectangle(c, (0, 0), (239, 134), (60, 60, 60), 1)
            for q in range(1, 10):   # ruler ticks: 0.1 steps for focus x / y
                cv2.line(c, (q * 24, 128), (q * 24, 134), (0, 200, 255), 1); cv2.line(c, (0, q * 135 // 10), (5, q * 135 // 10), (0, 200, 255), 1)
            for d in items:   # drafts of the engine, drawn on the picture
                if d["src"] == f["idx"] and d["t0"] - 1e-6 <= k / fps < d["t1"]:
                    b = [style.interp(d["box"], k / fps, q) for q in (1, 2, 3, 4)]; col = dict(intro=(255, 160, 0), third=(0, 255, 0), fight=(60, 60, 255))[d["role"]]
                    cv2.rectangle(c, (int(b[0] * 240), int(b[1] * 135)), (int(b[2] * 240), int(b[3] * 135)), col, 1); label(c, d["id"], (150, 14), 0.42, col)
            cells.append(c)
            if len(cells) == 64:
                flush()
        flush()
    jdump(idx, os.path.join(RDIR, "full_index.json"))
    return idx

def box_ok(f, t0, t1, scene=False):
    if not isinstance(f, list) or not f or not all(isinstance(k, list) and len(k) == 5 for k in f):
        return "box must be keyframes [[second, left, top, right, bottom], ...] (fractions 0-1 of the source frame)"
    if [k[0] for k in f] != sorted(k[0] for k in f):
        return "box keyframes must be in time order"
    for k in f:
        if not (-0.2 <= k[1] < k[3] <= 1.2 and -0.3 <= k[2] < k[4] <= 1.3):
            return "box needs left < right and top < bottom, fractions 0-1"
        if not scene and (k[4] - k[2] < 0.10 or k[3] - k[1] < 0.03):
            return "character is too small (box under 10%% of the frame height): use \"scene\": true with a box around the interesting area, or skip it"
    if not scene and (f[0][0] > t0 + 0.35 or f[-1][0] < t1 - 0.35 or any(b[0] - a[0] > 1.05 for a, b in zip(f, f[1:]))):
        return "character box needs keyframes from t0 to t1, at most 1 s apart (every 0.25-0.5 s when it moves)"
    return ""

def no_eyes():
    return bool((jload(os.path.join(WORK, "override.json")) or {}).get("no_eyes"))

def check_full(cfg):
    foot = jload(os.path.join(WORK, "footage.json")); idx = build_full(cfg); import spot
    items = {d["id"]: d for d in spot.draft(cfg)}; rv = jload(os.path.join(WORK, "review.json"), {}); blind = no_eyes()
    for d in items.values(): d.setdefault("iso", 0.0)
    sheets = [k for k in idx if not k.startswith("_")]; problems, keeps, seen = [], [], set()
    if blind:
        rv = {}; keeps = [dict(src=d["src"], t0=d["t0"], t1=d["t1"], role=d["role"], rating=d["rating"], box=d["box"], scene=bool(d.get("scene")), who=d["who"], what=d["what"], auto=True) for d in items.values() if d["rating"] >= 2 and (d.get("scene") or d["iso"] >= 0.55) and not (d["role"] == "intro" and d["rating"] < 3 and sum(q["role"] == "intro" and q["rating"] >= 3 for q in items.values()) >= 3)]   # 2 = filler, used only when nothing better is left
    missing = [s for s in sheets if s not in rv]
    if missing and not blind:
        problems.append("%d of %d sheets not reviewed yet, next: %s" % (len(missing), len(sheets), ", ".join(missing[:6])))
    for s in sheets:
        if s not in rv:
            continue
        d = rv[s]; meta = idx[s]
        if H(str(d.get("code", "")).strip().upper()) != meta["code"]:
            problems.append("%s: wrong code - open the picture and read it" % s); continue
        words_ok(d, s, seen, problems); fixed = []
        judge = d.get("draft", {}); here = [q for q in items.values() if q["src"] == meta["file"] and meta["t0"] - 1e-6 <= q["t0"] < meta["t1"]]
        open_ = [q["id"] for q in here if q["id"] not in judge]
        if open_: problems.append("%s: rate every draft on this sheet 1-5, or 0 = reject: %s" % (s, ", ".join(open_[:14])))
        for q in here:
            v = judge.get(q["id"], 0); v = v if isinstance(v, dict) else dict(rating=v)
            if int(v.get("rating", 0)) > 0:
                n_ = dict(t0=q["t0"], t1=q["t1"], role=q["role"], box=q["box"], who=q["who"], what=q["what"]); n_.update(v)
                if q.get("scene") and "box" not in v: n_["scene"] = True
                n_["auto"] = "box" not in v
                fixed.append(n_)
        for n, k in enumerate(fixed + list(d.get("keep", []))):
            tag = "%s range #%d" % (s, n + 1)
            try:
                t0, t1 = float(k["t0"]), float(k["t1"]); role = k["role"]; rating = int(k["rating"])
            except (KeyError, ValueError, TypeError):
                problems.append(tag + ": needs t0, t1, role, rating, box, what"); continue
            err = ""
            if not (meta["t0"] - 0.3 <= t0 < meta["t1"] and 0.5 <= t1 - t0 + 1e-6 <= 8.0 and t1 <= foot[meta["file"]]["duration"] + 0.1):
                err = "times must start on this sheet, last 0.5-8 s and stay inside the file"
            elif role not in ("intro", "third", "fight") or not 1 <= rating <= 5:
                err = "role = intro|third|fight, rating = 1-5"
            elif len(str(k.get("what", "")).split()) < 3:
                err = "'what' needs at least 3 words"
            else:
                err = box_ok(k.get("box"), t0, t1, bool(k.get("scene")))
            if not err and role == "third" and not k.get("scene") and not str(k.get("who", "")).strip():
                err = "'who' missing: the name on the name tag, or a short description (the edit must drop on the MAIN character)"
            if not err and any(o["src"] == meta["file"] and min(t1, o["t1"]) - max(t0, o["t0"]) > 0.2 for o in keeps):
                err = "overlaps another kept range (reject the draft with 0 when you replace it)"
            if err:
                problems.append("%s: %s" % (tag, err)); continue
            keeps.append(dict(src=meta["file"], t0=t0, t1=t1, role=role, rating=rating, box=k["box"], scene=bool(k.get("scene")), who=str(k.get("who", "")).strip(), what=k["what"], auto=bool(k.get("auto"))))
    cnt = lambda r: sum(k["role"] == r for k in keeps)
    ok, lines, bad = floors.check(floors.material_pairs(cfg) + [("review_fps", idx["_fps"]), ("keeps", len(keeps)), ("kept_seconds", sum(k["t1"] - k["t0"] for k in keeps)),
                                  ("keep_intro", cnt("intro")), ("keep_third", cnt("third")), ("keep_fight", cnt("fight"))])
    if cnt("intro") < 2 or cnt("third") < 2 or cnt("fight") < 4:
        problems.append("cannot build an edit at all: need >= 2 intro, 2 third, 4 fight ranges even with an override")
    if blind: lines.insert(0, "NOT LOOKED AT             no-eyes mode: the footage was chosen by code only")
    passed = ok and not problems
    if passed:
        weak = to_moments(cfg, foot, keeps)
        if weak: lines.append("weak cut-outs (box not tight, or character same colour as the background) - tighten these boxes for a better edit: " + "; ".join(weak[:12]))
    jdump(lines, os.path.join(WORK, "floors_review.json"))
    write_result("review_full", passed, lines + problems[:25],
                 "python scripts/auto.py" if passed else
                 "AI ACTION (do not ask the owner): open EVERY sheet in work/review/, write work/review.json, rerun. The engine already drew its own drafts (green = character, red = fight, orange = wide) with ids: rate each 1-5 or 0 = reject, fix one with {\"rating\":4,\"box\":[...]}, and add what it missed under keep. If you CANNOT open pictures: python scripts/auto.py --no-eyes. Format: {\"full_0001\": {\"code\":\"XXXXXX\",\"notes\":\"20+ words\",\"draft\":{\"D001\":5,\"D002\":0},"
                 "\"keep\":[{\"t0\":1.0,\"t1\":2.5,\"role\":\"fight\",\"rating\":4,\"who\":\"name tag\",\"box\":[[1.0,0.40,0.30,0.55,0.85],[1.8,0.42,0.30,0.57,0.85],[2.5,0.45,0.31,0.60,0.86]],\"what\":\"hero hits the bird\"}]}}. "
                 "If a floor on footage or songs fails, the footage is too thin: ask the owner for more (only if they explicitly accept: add --owner-accepts-below-floor).")
    return passed

def grab(f, t, w=640):
    h = int(round(w * f["height"] / f["width"] / 2)) * 2
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % exact_seek(t)[0], "-t", "%.3f" % (exact_seek(t)[1] + 0.2), "-i", f["path"], "-vf", exact_seek(t)[2] + "scale=%d:%d" % (w, h), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(h, w, 3) if len(r) == w * h * 3 else None

def trim_at_cuts(f, t0, t1):
    """source videos have their own hard cuts: a range must not cross one (the frame interpolation would melt two scenes together)"""
    a = max(0.0, t0 - 0.2); fps = 30.0
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % exact_seek(a, 30)[0], "-t", "%.3f" % (t1 - a + 0.35 + exact_seek(a, 30)[1]), "-i", f["path"], "-an", "-vf", exact_seek(a, 30)[2] + "fps=30,scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    G = np.frombuffer(raw, np.uint8); n = len(G) // (64 * 36)
    if n < 8: return t0, t1
    G = G[:n * 64 * 36].reshape(n, 36, 64).astype(np.float32); G -= G.mean(axis=(1, 2), keepdims=True); d = np.abs(G[1:] - G[:-1]).mean(axis=(1, 2))
    cuts = []
    for i in range(len(d)):
        near = np.r_[d[max(0, i - 5):max(0, i - 1)], d[i + 2:i + 6]]
        if d[i] > 16 and near.size and d[i] > 4.0 * (np.median(near) + 0.6): cuts.append(a + (i + 1) / fps)
    edges = [t0] + [c for c in cuts if t0 - 0.05 < c < t1 + 0.3] + [t1]; best = (t0, t1, 0.0)
    if len(edges) == 2: return t0, t1
    for x, y in zip(edges, edges[1:]):
        x2 = x + 0.05 if x in cuts else x; y2 = min(t1, y - 0.12) if y in cuts else y
        if y2 - x2 > best[2] or best[2] == 0.0: best = (x2, y2, y2 - x2)
    return round(best[0], 3), round(best[1], 3)

def cutout_quality(f, box, t0, t1, nf=7):
    """tries the cut-out on 7 frames -> (quality 0-1, main hue of the character or None)"""
    qs, hs = [], []; w0 = 640; h0 = int(round(w0 * f["height"] / f["width"] / 2)) * 2; beg = t0 + 0.05; st = max(0.05, (t1 - 0.1 - beg) / (nf - 1)); sk = exact_seek(beg, 30)
    raw_ = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % sk[0], "-t", "%.3f" % (t1 - beg + sk[1]), "-i", f["path"], "-an", "-vf", sk[2] + "fps=%.4f:round=up,scale=%d:%d" % (1 / st, w0, h0), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    F7 = np.frombuffer(raw_, np.uint8); F7 = F7[:len(F7) // (w0 * h0 * 3) * (w0 * h0 * 3)].reshape(-1, h0, w0, 3)
    for q_, im in enumerate(F7[:nf]):
        t = beg + st * q_
        b = [style.interp(box, t, c) for c in (1, 2, 3, 4)]; z = style.fit_zoom(b[3] - b[1], 0.66, f["width"], f["height"], 1.0)
        x, y, w, h = style.crop_rect([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2 - 0.055 / z, z], 1.0, f["width"], f["height"], t); HH, WW = im.shape[:2]
        c = im[int(y * HH):int((y + h) * HH), int(x * WW):int((x + w) * WW)]
        if min(c.shape[:2]) < 20: continue
        c = cv2.resize(c, (216, 216)); M = style.Matte(1); m = M.step(c, [(b[0] - x) / w, (b[1] - y) / h, (b[2] - x) / w, (b[3] - y) / h]); qs.append(M.q)
        hv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV); k = (m > 0.6) & (hv[..., 1] > 110) & (hv[..., 2] > 60)
        if k.sum() > 0.22 * (m > 0.6).sum(): a = hv[..., 0][k].astype(np.float32) * np.pi / 90; hs.append(np.exp(1j * a).mean())
    hue = None
    if hs and abs(np.mean(hs)) > 0.45: hue = float(np.degrees(np.angle(np.mean(hs))) % 360)
    return (float(0.5 * np.mean(qs) + 0.5 * np.min(qs)) if qs else 0.0), hue   # one broken frame ruins a shot

def to_moments(cfg, foot, keeps):
    from moments import palette_from, blocked_scan
    fixes = jload(os.path.join(WORK, "box_fixes.json"), {}); cache = jload(os.path.join(WORK, "cutouts.json"), {})
    F_ = {f["idx"]: np.load(os.path.join(WORK, "features_%d.npz" % f["idx"])) for f in foot}
    hero, action, weak = [], [], []; acc = np.zeros(12)
    keeps.sort(key=lambda k: (-k["rating"], k["src"], k["t0"]))
    for k in keeps:
        mid = "K%02d_%05d" % (k["src"], int(round(k["t0"] * 10)))
        if fixes.get(mid, {}).get("drop"):
            continue
        tk = "cut3" + H(str([foot[k["src"]]["path"], k["t0"], k["t1"]]))
        if tk not in cache: cache[tk] = list(trim_at_cuts(foot[k["src"]], k["t0"], k["t1"]))
        k["t0"], k["t1"] = cache[tk]
        if k["t1"] - k["t0"] < 0.35:
            weak.append("%s dropped: the source video cuts to another scene inside it (%s)" % (mid, k["what"])); continue
        ft = F_[k["src"]]; sel = (ft["t"] >= k["t0"]) & (ft["t"] <= k["t1"]); ix = np.flatnonzero(sel)
        if len(ix) > 8:   # the game camera flicks to another view near the start or end (sky, wall): keep only the longer side
            mo_ = ft["motion"][ix]; jump = np.r_[0, np.abs(np.diff(ft["val"][ix])) > 0.08] * (mo_ > 25) * (mo_ > 2.2 * np.median(mo_)); a_, b_ = 0, len(ix)
            for j in np.flatnonzero(jump):
                if j <= 0.4 * len(ix): a_ = max(a_, j)
                elif j >= 0.6 * len(ix): b_ = min(b_, j)
            na, nb = (float(ft["t"][ix[a_]]) + 0.02 if a_ else k["t0"]), (float(ft["t"][ix[b_]]) - 0.03 if b_ < len(ix) else k["t1"])
            if (a_ or b_ < len(ix)) and nb - na >= 0.35: k["t0"], k["t1"] = round(na, 3), round(nb, 3); sel = (ft["t"] >= na) & (ft["t"] <= nb)
        hue = ft["hue"][sel].mean(axis=0) if sel.any() else np.zeros(12)
        acc += hue * k["rating"]; box = fixes.get(mid, {}).get("box") or k["box"]
        m = dict(id=mid, src=k["src"], t0=k["t0"], t1=k["t1"], peak=k["t0"] + 0.18, score=float(k["rating"]), hud=False, hue=[float(x) for x in hue],
                 army=50.0 if k["role"] == "intro" else 0.0, third=1.0 if k["role"] == "third" else 0.0, boom=0.0, role=k["role"], what=k["what"], who=k["who"], iso=0.0, shue=None)
        if k["scene"]:
            m["scene"] = box
        else:
            sk_ = "snap4" + H(str([foot[k["src"]]["path"], k["t0"], k["t1"], box]))
            if k.get("auto") and mid not in fixes: cache[sk_] = box   # drafted from the name tag: already exact
            if sk_ not in cache: import spot; cache[sk_] = spot.snap(foot[k["src"]], box, k["t0"], k["t1"])[0]   # the top of the box goes exactly to the top of the head
            box = cache[sk_]; m["box"] = box; ck = "v4" + H(str([foot[k["src"]]["path"], k["t0"], k["t1"], box]))
            if ck not in cache:
                tb = style.track(foot[k["src"]]["path"], box, k["t0"], k["t1"], foot[k["src"]]["width"], foot[k["src"]]["height"]); cache[ck] = [tb] + list(cutout_quality(foot[k["src"]], tb, k["t0"], k["t1"]))
            m["box"], m["iso"], m["shue"] = cache[ck]
            if len(cache) % 10 == 0: jdump(cache, os.path.join(WORK, "cutouts.json"))   # resumable
            if m["iso"] < 0.5: weak.append("%s at %.1f s of file %d (%s)" % (mid, k["t0"], k["src"], k["what"]))
        (action if k["role"] == "fight" else hero).append(m)
    jdump(cache, os.path.join(WORK, "cutouts.json"))
    blocked_scan((hero, action), foot, cfg)
    pal, fam = palette_from(acc)
    jdump(dict(palette=pal, palette_shares=fam, hero=hero, action=action, sheets=[]), os.path.join(WORK, "moments.json"))
    return weak

# ------------------------------------------------------------- close-up of every planned shot
def shot_key(s):
    return H(str([s["path"], s["ss"], round(s["t1"] - s["t0"], 3), s["speed"], s["focus"], s["box"], s["mode"], s["hue"], s.get("ramp", 0), s.get("rush", 0), s.get("glow", 1)]))[:8]

def build_shots(cfg, code_fn=new_code):
    """every planned shot with the FINAL look (cut-out, colour, camera), plus the raw frame with your box drawn on it"""
    plan = jload(os.path.join(WORK, "plan.json")); fps = max(float(floors.F["strip_fps"][0]), float(cfg.get("strip_fps", 0)))
    foot = {f["idx"]: f for f in jload(os.path.join(WORK, "footage.json"))}; os.makedirs(RDIR, exist_ok=True)
    idx = jload(os.path.join(RDIR, "shots_index.json"), {}); approved = jload(os.path.join(WORK, "shots.json"), {}); todo = []
    for i, s in enumerate(plan["shots"]):
        k = shot_key(s)
        if not (k in idx and k in approved and H(str(approved[k].get("code", "")).upper()) == idx[k]["code"]):
            todo.append((k, i, s))
    for f in os.listdir(RDIR):
        if f.startswith("shots_") and f.endswith(".jpg"):
            os.remove(os.path.join(RDIR, f))
    R = Renderer(dict(plan, hook=None), dict(cfg, render_scale=324.0 / cfg["size"]), fast=True); blocks, n = [], 0
    def flush():
        nonlocal blocks, n
        if blocks:
            n += 1; cv2.imwrite(os.path.join(RDIR, "shots_%03d.jpg" % n), np.vstack(blocks), [cv2.IMWRITE_JPEG_QUALITY, 86]); blocks = []
    for k, i, s in todo:
        code = code_fn(); mid = s["ss"] + (s["t1"] - s["t0"]) * s["speed"] / 2; cell = np.zeros((216, 216, 3), np.uint8); im = grab(foot[s["src"]], mid, 432)
        if im is not None:
            im = cv2.resize(im, (216, int(216 * im.shape[0] / im.shape[1]))); hh = im.shape[0]
            if s["box"]:
                b = [style.interp(s["box"], mid, c) for c in (1, 2, 3, 4)]; cv2.rectangle(im, (int(b[0] * 216), int(b[1] * hh)), (int(b[2] * 216), int(b[3] * hh)), (0, 255, 255), 1)
            cell[20:20 + min(196, hh)] = im[:196]
        label(cell, "raw %.2fs" % mid, (4, 14)); cells = [cell]; a, b = int(math.ceil(s["t0"] * R.fps - 1e-6)), int(math.ceil(s["t1"] * R.fps - 1e-6)); R.first = np.zeros((R.H, R.W, 3), np.uint8); R.open_reader(i)
        for q in range(a, b):
            fr = R.reader.read(); im = R.compose(q, fr) if (q - a) % max(1, int(R.fps / fps)) == 0 else None
            if im is not None: cells.append(cv2.resize(im[(R.H - R.W) // 2:(R.H - R.W) // 2 + R.W], (216, 216)))
        cells += [np.zeros((216, 216, 3), np.uint8)] * ((-len(cells)) % 9)
        blocks.append(grid(cells, 9, "shot %s | moment %s | at %.2f s of the edit | CODE %s" % (k, s["moment"], s["t0"], code)))
        idx[k] = dict(code=H(code), moment=s["moment"]); approved.pop(k, None)
        if sum(x.shape[0] for x in blocks) > 1500:
            flush()
    flush()
    if R.reader: R.reader.close()
    jdump(idx, os.path.join(RDIR, "shots_index.json"))
    return plan, idx

def check_shots(cfg):
    """-> 0 accepted, 3 work left, 4 fixes applied (replan)"""
    plan = jload(os.path.join(WORK, "plan.json")); idx = jload(os.path.join(RDIR, "shots_index.json"), {})
    got = jload(os.path.join(WORK, "shots.json"), {}); fixes = jload(os.path.join(WORK, "box_fixes.json"), {})
    problems, pending, changed = [], [], False
    for s in plan["shots"]:
        k = shot_key(s); d = got.get(k)
        if k not in idx or d is None:
            pending.append(k); continue
        if H(str(d.get("code", "")).strip().upper()) != idx[k]["code"]:
            problems.append("shot %s: wrong code - open work/review/shots_*.jpg and read it" % k); continue
        if len(str(d.get("subject", "")).split()) < 3:
            problems.append("shot %s: 'subject' needs 3+ words: who/what is in frame" % k)
        elif d.get("ok") is not True:
            m = s["moment"]
            if d.get("drop"):
                fixes[m] = dict(drop=True); changed = True
            elif d.get("box") and not box_ok(d["box"], d["box"][0][0], d["box"][-1][0]) and d["box"] != fixes.get(m, {}).get("box"):
                fixes[m] = dict(box=d["box"]); changed = True
            else:
                problems.append("shot %s: ok is not true - give a NEW, tighter \"box\" (keyframes) or \"drop\": true" % k)
    if changed:
        jdump(fixes, os.path.join(WORK, "box_fixes.json"))
        return 4
    if pending:
        problems.insert(0, "%d shots not checked yet: %s" % (len(pending), ", ".join(pending[:8])))
    write_result("review_shots", not problems, problems[:25] or ["all %d shots checked close-up" % len(plan["shots"])],
                 "python scripts/auto.py" if not problems else
                 "AI ACTION: open EVERY work/review/shots_*.jpg. Write work/shots.json {\"<shot id>\": {\"code\":\"..\",\"ok\":true,\"subject\":\"hero with sword centred\"}}. "
                 "Bad cut-out (background stuck to the character, half the character missing), character cut off / empty / repeated / boring => ok:false plus a new tight \"box\":[[second,left,top,right,bottom],...] or \"drop\":true. Then rerun python scripts/auto.py")
    return 0 if not problems else 3

# ------------------------------------------------------------- the finished video
def video_hash(path):
    return sha256(path)[:16]

def build_final(cfg, code_fn=new_code, path=None):
    path = path or os.path.join(OUT, "edit.mp4"); vh = video_hash(path)
    os.makedirs(RDIR, exist_ok=True)
    idx = jload(os.path.join(RDIR, "final_index.json"), {})
    if idx.get("_video") == vh:
        return idx
    fps = max(10.0, float(floors.F["final_fps"][0]), float(cfg.get("final_fps", 0)))
    idx = {"_video": vh, "_fps": fps}; cells, n = [], 0
    def flush():
        nonlocal cells, n
        if cells:
            n += 1; name = "final_%s_%02d" % (vh[:4], n); code = code_fn()
            cv2.imwrite(os.path.join(RDIR, name + ".jpg"), grid(cells, 6, "%s | finished video | CODE %s" % (name, code)), [cv2.IMWRITE_JPEG_QUALITY, 85])
            idx[name] = dict(code=H(code)); cells = []
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-an", "-vf", "fps=%g:start_time=0:round=up,scale=320:320:force_original_aspect_ratio=decrease,pad=320:320:(ow-iw)/2:(oh-ih)/2" % fps, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    for k, fr in enumerate(raw(cmd, 320, 320)):
        c = fr.copy(); label(c, "%.1f" % (k / fps), (4, 314)); cells.append(c)
        if len(cells) == 36:
            flush()
    flush()
    jdump(idx, os.path.join(RDIR, "final_index.json"))
    return idx

def check_final(cfg):
    idx = build_final(cfg); got = jload(os.path.join(WORK, "final.json"), {})
    sheets = [k for k in idx if not k.startswith("_")]; problems, seen = [], set()
    for s in sheets:
        d = got.get(s)
        if d is None:
            problems.append("%s not re-watched" % s); continue
        if H(str(d.get("code", "")).strip().upper()) != idx[s]["code"]:
            problems.append("%s: wrong code" % s); continue
        words_ok(d, s, seen, problems)
        if d.get("problems") != []:
            problems.append("%s: \"problems\" must be [] . Fix what you listed (shots.json ok:false, or review.json), re-render, re-check: %s" % (s, d.get("problems")))
    write_result("review_final", not problems, problems[:25] or ["finished video re-watched: %d sheets at %g fps, no problems listed" % (len(sheets), idx["_fps"])],
                 "python scripts/auto.py" if not problems else
                 "AI ACTION: open every work/review/final_*.jpg. Look for: same picture twice, character cut off or missing, HUD/menu, muddy or unreadable frames, hook text covering the subject. "
                 "Write work/final.json {\"<sheet>\": {\"code\":\"..\",\"notes\":\"20+ words\",\"problems\":[]}} and rerun. Be honest: list real problems.")
    return not problems

def main():
    cfg = load_config(); what = sys.argv[1] if len(sys.argv) > 1 else "full"
    if what == "full":
        sys.exit(0 if check_full(cfg) else 3)
    if what == "shots":
        build_shots(cfg); r = check_shots(cfg); sys.exit(0 if r == 0 else 3)
    if what == "final":
        sys.exit(0 if check_final(cfg) else 3)
    print(__doc__); sys.exit(1)

if __name__ == "__main__":
    main()
