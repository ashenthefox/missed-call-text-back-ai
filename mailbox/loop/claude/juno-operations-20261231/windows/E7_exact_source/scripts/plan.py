#!/usr/bin/env python3
"""plan.py - build the edit decision list (EDL): slow build -> DROP -> rapid fire -> end card, cuts on the song's beat grid.
usage: python scripts/plan.py --auto          (engine chooses moments itself)
       python scripts/plan.py                 (uses work/picks.json written by the AI after LOOKING at the contact sheets)
writes work/plan.json and out/UPLOAD.txt"""
import argparse, bisect, random, sys, os
import numpy as np
from common import *
import math
import ideas, floors, style, wordmark

ALT = {"red": ["magenta", "purple"], "purple": ["magenta", "blue"], "magenta": ["purple", "red"], "blue": ["cyan", "purple"],
       "cyan": ["blue", "purple"], "gold": ["red", "magenta"]}
ACCENT = {"red": (60, 60, 255), "purple": (255, 60, 190), "magenta": (255, 80, 255), "blue": (255, 200, 40), "cyan": (255, 255, 0), "gold": (60, 180, 255)}  # BGR
CAP_STYLE = {"red": "red", "purple": "purple", "magenta": "purple", "blue": "purple", "cyan": "white", "gold": "white"}

BCYCLE = ["purple", "vivid", "red", "purple", "mono", "magenta", "vivid", "red", "ice", "wash"]

def _cs(palette, i):
    """reference captions are white (about 85% of words) with an accent-colour line every few captions"""
    return CAP_STYLE[palette] if i % 4 == 3 else "white"

def weighted(rng, items):
    tot = sum(w for _, w in items); r = rng.uniform(0, tot); acc = 0
    for it, w in items:
        acc += w
        if r <= acc:
            return it
    return items[-1][0]

def snap_to(grid, t, tol):
    if not grid:
        return t
    i = bisect.bisect_left(grid, t); c = [grid[j] for j in (i - 1, i) if 0 <= j < len(grid)]
    b = min(c, key=lambda g: abs(g - t))
    return b if abs(b - t) <= tol else t

def phrases_from_words(words, palette):
    out, cur = [], []
    for w in words:
        if cur and (w["t0"] - cur[-1]["t1"] > 0.35 or len(cur) >= 4):
            out.append(cur); cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    caps = []
    for ph in out:
        caps.append(dict(text=" ".join(w["text"] for w in ph), t0=ph[0]["t0"], t1=ph[-1]["t1"] + 0.55, word_t=[w["t0"] for w in ph], style=_cs(palette, len(caps)), size=1.0, accent=False))
    return caps

_FEAT = {}
_BAD = {}
_OKS = {}
_FOOT = {}

def bad_share(src, a, b):
    """share of menu / blank / near-black frames in a stretch of source, from a running sum (called ~100 000 times)"""
    if src not in _BAD:
        f = features(src); bad = (f["val"] < 0.13) | (f["std"] < 26) | (f["gui"] > 0.12)
        _BAD[src] = (f["t"].tolist(), np.r_[0, np.cumsum(bad)].tolist())
    t, c = _BAD[src]; i, j = bisect.bisect_left(t, a), bisect.bisect_right(t, b)
    return (c[j] - c[i]) / (j - i) if j > i else 0.0

def features(src):
    if src not in _FEAT:
        z_ = np.load(os.path.join(WORK, "features_%d.npz" % src)); _FEAT[src] = {k: z_[k] for k in ("t", "val", "std", "gui")}
    return _FEAT[src]

def jk_seen(sh):
    """the same take twice within 4 shots reads as a repeat"""
    ids = [s["moment"] for s in sh]
    return [i for i in range(len(ids)) if ids[i] in ids[max(0, i - 4):i]]

def score(plan, moments):
    """floor lines + ranking for one candidate plan"""
    sh = plan["shots"]; T, D = plan["T"], plan["D"]
    M = {m["id"]: m for m in moments["hero"] + moments["action"]}
    ids = [s["moment"] for s in sh]
    iv = {}; over = 0.0
    for s in sh:
        a, b = s["ss"], s["ss"] + (s["t1"] - s["t0"]) * s["speed"]
        over += sum(max(0.0, min(b, d) - max(a, c)) for c, d in iv.get(s["src"], []))
        iv.setdefault(s["src"], []).append((a, b))
    jk = 0
    for s in sh:
        jk += bad_share(s["src"], s["ss"], s["ss"] + (s["t1"] - s["t0"]) * s["speed"]) > 0.05
    ch = [s for s in sh if s["phase"] == "B"]; bu = [s for s in sh if s["phase"] == "A"]
    pairs = [("shots_per_s", len(sh) / T), ("chorus_cuts_per_s", len(ch) / max(0.1, plan["end"]["t0"] - D)), ("distinct_moments", len(set(ids))),
             ("max_uses", max(ids.count(i) for i in ids)), ("overlap_seconds", over), ("adjacent_same", sum(a == b for a, b in zip(ids, ids[1:]))),
             ("longest_build", max([s["t1"] - s["t0"] for s in bu] or [0])), ("longest_chorus", max([s["t1"] - s["t0"] for s in ch] or [0])),
             ("junk_shots", jk), ("unframed_shots", sum(i not in M or not (M[i].get("box") or M[i].get("scene")) for i in ids)),
             ("outside_range", sum(i not in M or s_["ss"] < M[i]["t0"] - 0.03 or s_["ss"] + (s_["t1"] - s_["t0"]) * s_["speed"] > M[i]["t1"] + 0.05 for i, s_ in zip(ids, sh))),
             ("character_pct", 100.0 * np.mean([bool(s["box"]) for s in ch])), ("isolated_pct", 100.0 * np.mean([bool(s["box"]) and M[s["moment"]].get("iso", 0) >= 0.5 for s in ch])),
             ("hues", len({s["hue"] for s in ch if s["mode"] == "solid"}))]
    ok, lines, bad = floors.check(pairs)
    beats = plan["beats"]; grid_ = sorted(set(beats + [(a + b) / 2 for a, b in zip(beats, beats[1:])]))
    on = float(np.mean([min(abs(g - s["t0"]) for g in grid_) < 0.03 for s in sh[1:]])) if grid_ else 0.0
    rank = (-1000 * len(bad) + 10 * min(len(set(ids)), 0.92 * len(ids)) + 5 * sum(M[i]["score"] - 3 for i in ids if i in M) - 25 * sum(M[i]["score"] <= 2 for i in ids if i in M) + 12 * (M[ids[0]]["score"] if ids[0] in M else 0) + 25 * bool(sh[-1]["box"]) - 60 * len(jk_seen(sh)) - 60 * sum(b["phase"] == "A" and c["phase"] == "B" and M.get(b["moment"], {}).get("who", "").lower() != plan["main"] for b, c in zip(sh, sh[1:])) - 40 * max(0, sum(s["hue"] == "orange" for s in ch) - 1) - 70 * sum(max(0, n - 2) for w, n in __import__("collections").Counter(M[s["moment"]].get("who", "").lower() for s in ch if s["moment"] in M and s["moment"] not in ()).items() if w not in ("", "group", plan["main"])) - 60 * sum(a["src"] == b["src"] for a, b in zip(sh, sh[1:])) - 70 * sum(a["src"] == b["src"] and abs(a["ss"] - b["ss"]) < 3.0 and M.get(a["moment"], {}).get("role") == M.get(b["moment"], {}).get("role") for a, b in zip(sh, sh[1:])) + 45 * len(ch) / max(0.1, plan["end"]["t0"] - D) - 60 * max(0.0, max(s["t1"] - s["t0"] for s in ch) - 0.72) - 120 * over + 2 * np.mean([M[i]["score"] for i in ids if i in M]) * len(set(ids)) / 5 - 40 * abs(on - 0.6) + 40 * float(np.mean([M[s["moment"]].get("iso", 0) for s in ch if s["moment"] in M])))
    return ok, lines, float(rank)

_PRIOR = used_before()
_BADSPANS = {}   # footage where auto.py's self-check found a broken cut-out: never chosen again as long as the box is the same
_boxes = {H(str(m.get("box"))) for k_ in ("hero", "action") for m in (jload(os.path.join(WORK, "moments.json"), {}) or {}).get(k_, [])}
for b_ in jload(os.path.join(WORK, "bad_spans.json"), []) or []:
    if b_["box"] in _boxes: _BADSPANS.setdefault(b_["src"], []).append((b_["a"], b_["b"]))

def build(cfg, moments, song, picks, auto):
    rng = random.Random(cfg["seed"])
    win = song["window"]; T = float(win["T"]); D = float(win["drop_rel"]); bpm = float(song["bpm"]); spb = 60.0 / bpm
    beats = win["beats_rel"]; half = sorted(set(beats + [(a + b) / 2 for a, b in zip(beats, beats[1:])]))
    D = snap_to(beats, D, 0.3)
    palette = picks.get("palette") or (cfg["palette"] if cfg["palette"] != "auto" else moments["palette"])
    if palette not in ALT:
        palette = "purple"
    excl = set(picks.get("exclude", []))
    def pool(name, key):
        ids = picks.get(key)
        byid = {m["id"]: m for m in moments[name]}
        if ids:
            lst = [byid[i] for i in ids if i in byid and i not in excl and not byid[i].get("blocked")]
        else:
            lst = [m for m in moments[name] if m["id"] not in excl and not m.get("blocked") and m["score"] > -5] or [m for m in moments[name] if m["id"] not in excl and not m.get("blocked")] or [m for m in moments[name] if m["id"] not in excl]
            if name == "hero":
                lst = [m for m in lst if not m["hud"]] or lst
            else:
                lst = [m for m in lst if not m["hud"]] + [m for m in lst if m["hud"]]
        return lst
    hero, action = pool("hero", "hero"), pool("action", "action")
    if len(hero) < 3 or len(action) < 4:
        raise SystemExit("need >= 3 hero and >= 4 action moments (have %d/%d): ingest more footage or relax picks" % (len(hero), len(action)))
    # ---- story roles: INTRO = massive army / wide establishing, THIRD = third-person hero shots, FIGHT = kills and explosions after the drop
    _all = {m["id"]: m for m in hero + action}
    def _ids(key, auto):
        got = [_all[i] for i in picks.get(key, []) if i in _all]
        return got or auto
    _clean = [m for m in _all.values() if not m.get("hud")] or list(_all.values())
    intro = _ids("intro", sorted(_clean, key=lambda m: -(m.get("army", 0) + 0.2 * m["score"]))[:8])
    third = _ids("third", sorted([m for m in _clean if m["id"] not in {i["id"] for i in intro}], key=lambda m: -(m.get("third", 0) + 0.1 * m["score"]))[:8])
    fight = _ids("fight", sorted(action, key=lambda m: -(m["score"] + 60 * m.get("boom", 0) + 0.8 * (m.get("third", 0) > 0.8)))[:len(action)])
    action = fight + [m for m in action if m not in fight]
    if len(intro) < 2: intro = hero
    if len(third) < 2: third = hero
    foot = _FOOT.setdefault("f", jload(os.path.join(WORK, "footage.json")) if "f" not in _FOOT else None)
    if any(f["duration"] <= 0 for f in foot):
        raise SystemExit("footage.json has a 0 s duration: re-run python scripts/ingest.py")
    foot_by = {f["idx"]: f for f in foot}; dur_of = {f["idx"]: f["duration"] for f in foot}; path_of = {f["idx"]: f["path"] for f in foot}
    used = {}; prior = _PRIOR
    _feat = {}
    def dark_frac(src, s, need):
        """fraction of near-black analysis frames inside [s, s+need] of a source (End dimension voids, loading screens, fades)"""
        if src not in _feat:
            fp = os.path.join(WORK, "features_%d.npz" % src)
            _feat[src] = (np.load(fp)["t"], np.load(fp)["val"]) if os.path.exists(fp) else None
        f = _feat[src]
        if f is None:
            return 0.0
        sel = (f[0] >= s) & (f[0] <= s + need)
        return float((f[1][sel] < 0.22).mean()) if sel.any() else 0.0
    busy = {src: [tuple(x) for x in v] for src, v in _BADSPANS.items()}   # source -> intervals already on screen: the same footage is never shown twice while anything else is left
    def free_starts(m, need):
        key = (m["id"], m["t0"], m["t1"], math.ceil(need * 50)); st = _OKS.get(key)
        if st is None:   # clean starts do not depend on the variant: computed once
            nd = key[3] / 50.0; end = min(m["t1"], dur_of[m["src"]] - 0.05); st = _OKS[key] = []
            for i in range(int(max(0.0, end - nd - m["t0"]) / 0.1) + 1):
                x = m["t0"] + 0.1 * i
                if x + nd <= end + 0.02 and bad_share(m["src"], x, x + nd) <= 0.05: st.append(x)
        bz = busy.get(m["src"])
        return [x for x in st if not any(min(x + need, b) - max(x, a) > 0.05 for a, b in bz)] if bz else st
    last = [None]; whoc = {}
    def take(lst, mode, L, speed, cursor, drop=False, strict=False, solo=False):
        order = [lst[(cursor[0] + h) % len(lst)] for h in range(len(lst))]
        if drop: order.sort(key=lambda m: m["id"] != star)
        elif mode == "hero" and len(order) > 3: order = [m for m in order if m["id"] != star]
        others = [m for m in ([] if drop or strict else action + third + intro if mode == "action" else third if solo else third + intro) if m not in order]
        pick = None
        for sp in [speed] + [x for x in (0.7, 0.55, 0.45, 0.38) if x < speed]:   # slower before repeating anything
            for pool_ in (order, others):
                for m in sorted(pool_, key=lambda m: used.get(m["id"], 0) + 1.5 * prior.get(m["id"], 0) + 1.1 * (mode == "action" and not m.get("box") and m["score"] < 4) + 4 * (mode == "action" and not m.get("box") and used.get(m["id"], 0) > 0) + 6 * (m.get("who", "").lower() not in ("", "group", main) and whoc.get(m.get("who"), 0) >= 2)):   # nobody but the main character more than twice
                    st = free_starts(m, L * sp) if m["id"] != last[0] else []
                    if st:
                        pick = (m, st[0] if mode == "action" and rng.random() < 0.6 else rng.choice(st), sp); break
                if pick: break
            if pick: break
        if pick is None:   # thin material: repeat, but NEVER leave the reviewed range (outside it the character is not there)
            span = lambda m: min(m["t1"], dur_of[m["src"]] - 0.05) - m["t0"]
            m = max(order + others, key=lambda m: (m["id"] != last[0], span(m) >= 0.45 * L, -used.get(m["id"], 0), min(1.0, span(m) / (L * speed)), rng.random()))
            sp = max(0.25, min(speed, (span(m) - 0.01) / L)); pick = (m, m["t0"], sp)
        whoc[pick[0].get("who")] = whoc.get(pick[0].get("who"), 0) + (mode == "action"); m, s, speed = pick; cursor[0] += 1; last[0] = m["id"]; used[m["id"]] = used.get(m["id"], 0) + 1
        busy.setdefault(m["src"], []).append((s, s + L * speed))
        return m, round(s, 3), speed
    shots = []; ac = [0]; ic = [0]; tc = [0]; bn = [0]
    # the MAIN character: config "characters"[0], else the most kept name. The drop, the last shot and most portraits are his
    names_ = [m.get("who", "").lower() for m in third if m.get("who")]; ch0 = [c.lower() for c in cfg.get("characters", [])][:1]
    main = ch0[0] if ch0 and any(ch0[0] in n for n in names_) else (max(set(names_), key=names_.count) if names_ else "")
    is_main = lambda m: bool(main) and main in m.get("who", "").lower()
    best_first = lambda ls: sorted(ls, key=lambda m: -(m["score"] - 2.5 * prior.get(m["id"], 0) + 1.5 * m.get("iso", 0) + rng.random() * 1.2))
    strong = lambda ls, n=4: [m for m in ls if m["score"] >= 3] if sum(m["score"] >= 3 for m in ls) >= n else ls   # filler (rating 1-2) only when nothing else exists
    intro, third, action = best_first(strong(intro, 2)), best_first(strong(third)), best_first(strong(action))
    mains = [m for m in third if is_main(m)]; portraits = mains if len(mains) >= 3 else third; rest = [m for m in third if not is_main(m)] or third; xc = [0]
    keep_army = intro[min(1, len(intro) - 1)]["id"] if intro else None   # one strong army shot is saved for the breathing shot in the chorus
    star = max(mains or third, key=lambda m: (m["score"] - 1.5 * prior.get(m["id"], 0) + 2 * m.get("iso", 0), m["id"]))["id"]   # the best portrait is kept for the drop
    end_len = min(cfg["end_card_seconds"], 1.0); B_end = T - end_len
    # the drop is reserved FIRST: the best portrait of the main character, before anything else can use up that footage
    _dm = _all[star]; _need = 0.42; _fs = free_starts(_dm, _need); drop_at = (_fs[len(_fs) // 3] if _fs else _dm["t0"]); busy.setdefault(_dm["src"], []).append((drop_at, drop_at + _need))
    faces = [m for m in rest + action if m.get("box") and m["score"] >= 4 and m.get("iso", 0) >= 0.75 and m.get("who", "").lower() not in ("", "group", "warden", main)]
    # weak fights (no visible player, small effect) are swapped for clear faces: the reference chorus is mostly character portraits
    hits = [m for m in action if m["score"] >= 4 or m.get("box")]
    if len(hits) < 12 and len(faces) >= 3:
        mix = []
        for q in range(max(len(hits), len(faces))): mix += hits[q:q + 1] + faces[q:q + 1]
        action = list({m["id"]: m for m in mix}.values()) + [m for m in action if m not in mix and m["score"] >= 3]
    # ---- phase A: build (hero shots, lengths in beats)
    t = 0.0
    while D - t > 0.5:
        _n = rng.choice([2, 2, 3, 3, 4]) if shots else 2   # calm held shots before the chorus; the very first one is short: the first second decides if people stay
        while _n * spb < 0.55: _n += 1   # whole beats only, so every build cut stays on the grid
        while _n * spb > 2.4 and _n > 1: _n -= 1
        L = _n * spb   # measured pre-drop cut rate median ~1/s
        if D - (t + L) < 0.9:
            L = D - t
        speed = rng.choice([0.7, 0.85, 1.0]) if t < 0.45 * D else rng.choice([0.45, 0.55, 0.65])   # portraits: slow, almost frozen, and they save footage for the chorus
        opening = t < 0.45 * D and picks.get("arc", "army_hero_fight") != "hero_fight"
        m, ss, speed = take(([x for x in intro if x["id"] != keep_army] if len(intro) > 4 else intro) if opening else ([m for m in (mains or portraits) if m["id"] != star] or portraits) if D - (t + L) < 0.3 else portraits if len(shots) % 3 else rest, "hero", L, speed, ic if opening else tc, solo=not opening, strict=not opening and D - (t + L) < 0.3)
        shots.append(dict(kind="hero", phase="A", t0=round(t, 3), t1=round(t + L, 3), moment=m["id"], src=m["src"], path=path_of[m["src"]], ss=ss, speed=speed,
                          zoom=[1.0, round(rng.uniform(1.07, 1.14), 3)], rot=[round(rng.uniform(-0.8, 0.8), 2), round(rng.uniform(-0.8, 0.8), 2)], shake=0.0, bloom=0.25))
        t += L
    # ---- phase B: rapid fire on the half-beat grid
    _g = [g for g in half if D + 1.0 < g <= T - 0.45]
    if _g: B_end = min(_g, key=lambda g: abs(g - (T - end_len)))   # end card also starts on the beat grid
    _l = last[0]; endpick = take([m for m in portraits if m["id"] == star] or portraits, "action", T - B_end, 0.5, tc, strict=True); used[star] = 0; last[0] = _l   # the edit ends on a portrait
    cuts = [g for g in half if D + 0.2 < g < B_end - 0.2]
    t = D; ci = 0; first = True
    rhythm = []   # reference: runs of very fast cuts, then one longer shot (often the army) to breathe
    while len(rhythm) < 80: rhythm += [("run", 1)] * rng.randint(4, 6) + [("mid", 2)] + [("run", 1)] * rng.randint(3, 5) + [("army", 3)]
    ri = 0
    while B_end - t > 0.3:
        beatkind, step = ("mid", 2) if first else rhythm[ri]; ri += not first
        nxt = None
        j = bisect.bisect_right(cuts, t + (0.21 if beatkind == "run" and rng.random() < 0.16 else 0.36))
        if j + step - 1 < len(cuts):
            nxt = cuts[j + step - 1]
        if nxt is None or B_end - nxt < 0.3:
            nxt = B_end
        elif rng.random() < 0.45:   # human feel: the reference hits the beat only ~41% of the time, the rest ride the action a little off the grid
            _j = nxt + rng.choice([-1, 1]) * rng.uniform(0.07, 0.14)
            if _j - t > 0.23 and B_end - _j > 0.35:
                nxt = _j
        L = nxt - t
        speed = 0.5 if first else rng.choice([0.55, 0.65, 0.8])   # near-frozen hold between two whips
        b = bn[0]; bn[0] += 1   # the reference chorus is mostly character portraits, cut against hits and one army shot
        if first: m, ss, speed = _dm, round(drop_at, 3), round(max(0.25, min(0.5, (min(_dm["t1"], dur_of[_dm["src"]] - 0.05) - drop_at - 0.01) / L, _need / L)), 3); last[0] = star; used[star] = used.get(star, 0) + 1
        elif b == 1 and faces: m, ss, speed = take(faces, "action", L, speed, xc)   # the shot right after the drop is a clear face too, never a blurry hit
        elif b % 3 == 2: m, ss, speed = take(portraits, "action", L, rng.choice([0.4, 0.5]), tc, strict=True)
        elif beatkind == "army": m, ss, speed = take(sorted(intro, key=lambda x: x["id"] != keep_army) if not whoc.get("_army") else intro, "action", L, speed, ic)
        elif b % 7 == 4: m, ss, speed = take(rest, "action", L, speed, xc)
        else: m, ss, speed = take(action, "action", L, speed, ac)
        shots.append(dict(kind="action", phase="B", t0=round(t, 3), t1=round(nxt, 3), moment=m["id"], src=m["src"], path=path_of[m["src"]], ss=ss, speed=speed,
                          zoom=(lambda r_: [1.0, 1.10, 1.02] if r_ < 0.27 else [1.10, 1.0, 1.08] if r_ < 0.47 else [1.0, 1.05, 1.11] if r_ < 0.67 else [1.11, 1.05, 1.0])(rng.random()), rot=(lambda a: [a, round(-a * rng.uniform(0.2, 0.7), 2)])(round(rng.choice([-1, 1]) * rng.uniform(0.3, 1.8), 2)), shake=(12.0 if first else 5.0), bloom=0.4))
        first = False; t = nxt
    # ---- end card (its portrait was reserved before the chorus was filled)
    m, ss, speed = endpick
    shots.append(dict(kind="end", phase="C", t0=round(B_end, 3), t1=round(T, 3), moment=m["id"], src=m["src"], path=path_of[m["src"]], ss=ss, speed=speed,
                      zoom=[1.0, 1.10], rot=[-1.5, 1.0], shake=0.0, bloom=0.4))
    # ---- transitions at each shot start (measured on 311 reference cuts: 26% hard, 11% flash, 37% blur, 27% blur + flash)
    side = rng.choice([-1, 1])
    for i, s in enumerate(shots):
        if i == 0: ty = "cut"   # frame 1 is sharp and readable, never a blur
        elif abs(s["t0"] - D) < 1e-3: ty = "drop"
        elif s["t1"] - s["t0"] < 0.26: ty = "cut"
        else: ty = weighted(rng, [("cut", 0.25), ("flash", 0.04), ("pan", 0.47), ("zoom", 0.11), ("zoomin", 0.08), ("spin", 0.05)] if s["phase"] != "A" else [("cut", 0.42), ("flash", 0.06), ("pan", 0.24), ("zoom", 0.28)])
        side = -side if rng.random() < 0.7 else side   # arrivals alternate left / right
        flat = rng.uniform(-13, 13) if rng.random() < 0.84 else rng.choice([62, -62, 90, -90, 115, -115]); an = (flat if side > 0 else 180 - flat) % 360
        # leaving is planned separately: other axis, a third steep, own type
        steep = rng.random() < 0.42; xa = (rng.choice([-1, 1]) * rng.uniform(62, 108)) if steep else (rng.uniform(-22, 22) + rng.choice([0, 180])); prev = shots[i - 1] if i else shots[-1]
        xt = "none" if ty in ("none",) or prev["t1"] - prev["t0"] < 0.26 or (ty in ("cut", "flash") and rng.random() < 0.72) else "drop" if ty == "drop" else weighted(rng, [("pan", 0.62), ("zoom", 0.14), ("zoomin", 0.15), ("spin", 0.09)]) if s["phase"] != "A" else weighted(rng, [("none", 0.45), ("pan", 0.35), ("zoom", 0.20)])
        s["trans"] = dict(type=ty, ang=round(an, 1), sg=rng.choice([-1, 1]), xt=xt, xang=round(xa % 360, 1), xsg=rng.choice([-1, 1]), amp=round(rng.uniform(0.85, 1.15), 2) if s["phase"] != "A" else 0.45, wf=ty in ("pan", "zoom", "zoomin", "spin") and i > 0 and rng.random() < 0.10)
        s["ramp"] = 0.0 if s["kind"] == "end" else round(rng.uniform(0.50, 0.70), 2) if s["phase"] != "A" else round(rng.uniform(0.0, 0.25), 2)
        s["debris"] = s["phase"] != "A" and rng.random() < 0.40
    # ---- the look: build = real colours, dark, cinematic. Chorus = character cut out on ONE solid colour, a new colour every shot
    sm = _all.get(star, {}); theme = style.theme_for(main, sm.get("shue"), int(cfg["seed"]), cfg.get("theme")); lh = None; HW = style.THEMES[theme]; fr_used = {}
    for i, s in enumerate(shots):
        m = _all.get(s["moment"], {}); sh = m.get("shue")
        ok = [(h, w) for h, w in HW if h != lh and not (sh is not None and min(abs(sh - style.HUE_DEG[h]), 360 - abs(sh - style.HUE_DEG[h])) < 34)] or HW
        if not m.get("box"): ok = [(a__, b__) for a__, b__ in ok if a__ not in ("orange", "gold", "yellow")] or ok   # wide shots turn to mud in orange
        h = HW[0][0] if s["trans"]["type"] == "drop" or s["kind"] == "end" else weighted(rng, ok); lh = h;   # drop and ending in the pure theme colour
        f = foot_by[s["src"]]
        s["hue"] = h; s["mode"] = "cine" if s["phase"] == "A" else "solid"; s["side"] = rng.choice([-1, 1]); s["particles"] = 0
        if s["phase"] != "A":
            r_ = rng.random(); pure = s["kind"] == "end" or s["trans"]["type"] == "drop"; clean_ = bool(m.get("box")) and m.get("iso", 0) >= 0.85; prv = shots[i - 1].get("mode"); since = next((q for q in range(1, 5) if i - q >= 0 and shots[i - q].get("mode") == "haze"), 9)
            s["mode"] = "solid" if pure or not clean_ else "haze" if since > 2 and r_ < 0.36 else "mono" if 0.36 <= r_ < 0.43 and m.get("shue") is None and prv != "mono" else "natural" if 0.43 <= r_ < 0.46 and is_main(m) else "solid"   # reference: about 1 in 5 chorus shots is pale fog, which makes the dark ones hit harder
            s["rush"] = round(rng.uniform(0.30, 0.60), 2) if clean_ and not pure and not shots[i - 1].get("rush") and rng.random() < 0.34 else 0.0; s["glow"] = round(rng.uniform(1.5, 1.9), 2) if s["mode"] == "solid" and rng.random() < 0.38 else 1.0
            if s["mode"] == "haze": h = s["hue"] = "magenta" if theme == "magenta" and rng.random() < 0.5 else "purple"
            s["particles"] = round(rng.uniform(0.6, 1.0), 2) if rng.random() < 0.55 or s["kind"] == "end" else 0
            s["rim"] = h if s["mode"] == "solid" else "white" if s["mode"] == "haze" else HW[0][0]
        s["src_w"], s["src_h"] = f["width"], f["height"]; asp = 1.0 if cfg["aspect"] == "square" else 9 / 16.0
        a_, b_ = s["ss"], s["ss"] + (s["t1"] - s["t0"]) * s["speed"]; keys = m.get("box") or m.get("scene") or [[0, 0.0, 0.0, 1.0, 1.0]]
        s["box"] = m.get("box"); mid = [k for k in keys if a_ - 0.3 <= k[0] <= b_ + 0.3] or keys
        bh = max([style.interp(keys, t_, 4) - style.interp(keys, t_, 2) for t_ in (a_, (a_ + b_) / 2, b_)] + [0.03])
        if s["box"]:
            fr = "medium" if s["phase"] == "A" or s["trans"]["type"] == "drop" else "close" if s["kind"] == "end" else weighted(rng, [o for o in [("close", 0.46), ("medium", 0.40), ("wide", 0.14)] if o[0] != fr_used.get(s["moment"])]); fr_used[s["moment"]] = fr   # a returning moment always comes back in another framing
            z = style.fit_zoom(bh, (dict(close=1.14, medium=0.78, wide=0.56) if s["phase"] != "A" else dict(close=0.98, medium=0.68, wide=0.46))[fr], f["width"], f["height"], asp)
            kk = [[t_] + [float(np.mean([style.interp(keys, t_ + o, c) for o in (-0.12, -0.06, 0, 0.06, 0.12)])) for c in (1, 2, 3, 4)] for t_ in np.round(np.arange(a_, b_ + 0.13, 0.12), 3).tolist()]   # smooth camera, not glued to every step
            s["focus"] = [[k[0], round((k[1] + k[3]) / 2, 4), round((k[2] + 0.35 * (k[4] - k[2])) if fr == "close" else ((k[2] + k[4]) / 2 - (0.12 if s["t0"] < min(cfg["hook_seconds"], D) else 0.075) / z), 4), round(z, 3)] for k in kk]   # room for the hook bar
        else:
            z = style.fit_zoom(bh, 1.0, f["width"], f["height"], asp); s["focus"] = [[k[0], round((k[1] + k[3]) / 2, 4), round((k[2] + k[4]) / 2, 4), round(z, 3)] for k in keys]
    # ---- hook, watermark
    hook_t1 = round(max(3.0, min(cfg["hook_seconds"], D - 0.6)), 2)
    hook = dict(text=(picks.get("hook_text") or cfg["hook_text"]).upper(), t0=float(cfg["hook_delay"]), t1=hook_t1)
    if picks.get("hook_seq"):   # observed: the hook text CHANGES while the short plays (HOW IT ALL STARTED -> ENDED, 10K VS 10K -> 1 VS 10K); stays up until just after the drop
        _st = [s.upper() for s in picks["hook_seq"]]; _a = float(cfg["hook_delay"]); _b = round(min(B_end - 0.4, D + 4.0), 2); _w = (_b - _a) / len(_st)
        _sq = [[round(_a + i * _w, 3), round(_a + (i + 1) * _w, 3), s] for i, s in enumerate(_st)]
        if len(_st) == 2:   # STARTED -> ENDED flips exactly on the drop
            _sq = [[_a, round(D, 3), _st[0]], [round(D, 3), _b, _st[1]]]
        hook = dict(text=_st[0], t0=_a, t1=_b, seq=_sq)
    wm = dict(text=wordmark.clean(cfg["watermark"]), style=cfg.get("watermark_style", "end"), type_t0=1.0, type_t1=1.9, red_from=D, end_t0=B_end)
    # ---- captions
    caps = []; cap_src = "none"
    if picks.get("captions"):
        for c in picks["captions"]:
            words = c["text"].split(); t0 = float(c["t0"]); step = 0.13
            caps.append(dict(text=c["text"].upper(), t0=t0, t1=float(c["t1"]), word_t=[t0 + i * step for i in range(len(words))], style=c.get("style") or _cs(palette, len(caps)),
                             size=float(c.get("size", 1.0)), accent=bool(c.get("accent", False))))
        cap_src = "picks.captions"
    elif picks.get("caption_lines"):
        lines = picks["caption_lines"]; n = len(lines); a0, a1 = 0.5, max(2.0, D - 0.4); span = (a1 - a0) / n
        for i, ln in enumerate(lines):
            t0 = a0 + i * span; words = ln.split(); L = min(span + 0.25, 2.4)
            caps.append(dict(text=ln.upper(), t0=round(t0, 3), t1=round(t0 + L, 3), word_t=[round(t0 + k * 0.13, 3) for k in range(len(words))], style=_cs(palette, len(caps)), size=1.0, accent=False))
        cap_src = "picks.caption_lines"
    elif cfg.get("lyric_captions") and song.get("lyrics") and len(song["lyrics"]) >= 4:   # off by default: auto-transcribed lyrics are often wrong (foreign / sung words)
        caps = phrases_from_words(song["lyrics"], palette); cap_src = "whisper lyrics"
    if picks.get("drop_word"):
        caps.append(dict(text=picks["drop_word"].upper(), t0=round(D + 0.02, 3), t1=round(D + 1.0, 3), word_t=[round(D + 0.02, 3)], style="white", size=1.7, accent=True))
    caps = [c for c in caps if c["t0"] < B_end - 0.3]
    for c in caps:
        c["t1"] = round(min(c["t1"], B_end - 0.05), 3)
    # ---- flashes + sfx
    flashes = [dict(t=D, color=[255, 255, 255], strength=1.0, dur=0.16)]
    for s in shots[1:]:
        if s["trans"]["type"] == "flash" or s["trans"].get("wf"):
            flashes.append(dict(t=s["t0"], color=[255, 255, 255], strength=0.75 if s["trans"]["type"] == "flash" else 0.45, dur=0.10))
    fps_of = {f["idx"]: f["fps"] for f in foot}
    for sh in shots:
        sh["src_fps"] = float(fps_of.get(sh["src"], 30.0))
    plan = dict(main=main, theme=theme, T=T, fps=cfg["fps"], D=D, bpm=bpm, beats=[round(b, 3) for b in beats if b <= T], palette=palette, song=dict(file=song["file"], ws=win["ws"], name=song["name"]), hook=hook, watermark=wm, shots=shots,
                captions=caps, caption_source=cap_src, labels=picks.get("labels", []), flashes=flashes, sting=(dict(t0=round(max(0.5, D - 0.5), 3), t1=round(D - 0.04, 3)) if wm["text"] and wm["style"] == "full" else None), sfx=[], end=dict(t0=B_end, t1=T), loop=cfg["loop_end"],
                notes=dict(hero_moments=sorted({s["moment"] for s in shots if s["kind"] == "hero"}), action_moments=sorted({s["moment"] for s in shots if s["kind"] == "action"})))
    return plan

def upload_text(cfg, plan, picks):
    cs = ideas.generate(cfg, plan["palette"], 3); first = picks.get("_concept") or cs[0]
    titles = [first["title"]] + [c["title"] for c in cs if c["title"] != first["title"]][:2]
    return ("TITLE (use #1)\n" + "\n".join("%d. %s" % (i + 1, t) for i, t in enumerate(titles)) + "\n\nDESCRIPTION\n" + first["description"] +
            "\n\nTAGS\n" + ", ".join(first["hashtags"]) + "\n\nPINNED COMMENT (post it yourself, then pin it)\n" + first.get("comment", "who should the next edit be about?") + "\n\nFILE TO UPLOAD: edit_1440.mp4 (same video, enlarged: YouTube usually compresses 1440p uploads less; edit.mp4 is the 1080p original)\n\nHOOK ON VIDEO: " + plan["hook"]["text"] + "\n" + schedule_text(cfg))

def schedule_text(cfg):
    """upload plan written by the engine. DEFAULTS, not measured from the reference: override in config/user.json (post_per_day, post_times, post_days, timezone)."""
    n = int(cfg.get("post_per_day", 1)); times = cfg.get("post_times") or ["17:00", "20:00", "12:30"]
    days = cfg.get("post_days") or ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    return ("\nUPLOAD PLAN (defaults; change in config/user.json)\nFREQUENCY: %d Short per day, never more than %d\nDAYS: %s\nTIME: %s (%s)\n"
            "FORMAT: upload as a Short (square like the reference, or set \"aspect\": \"vertical\"), title and description from above, tags in the description, public, not made for kids\n"
            "SCHEDULE IT: set the publish time in the uploader instead of posting live, so the video is processed before it goes out\n"
            "AFTER 48 HOURS: YouTube Studio > this Short > Analytics: note \"viewed (vs swiped away)\" %% and \"average percentage viewed\" %%, then tell the AI: it runs  auto.py --result \"HOOK TEXT\" 71 88  and hooks that work are chosen more often\n"
            % (n, max(n, 2), ", ".join(days), ", ".join(times[:n]), cfg.get("timezone", "owner local time")))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--auto", action="store_true"); a = ap.parse_args()
    cfg = load_config(); moments = jload(os.path.join(WORK, "moments.json")); song = jload(os.path.join(WORK, "song_choice.json"))
    picks = jload(os.path.join(WORK, "picks.json"), {})
    if not moments or not song:
        write_result("plan", False, ["need work/moments.json and work/song_choice.json"], "python scripts/ingest.py && python scripts/moments.py && python scripts/songs.py"); sys.exit(1)
    pal0 = picks.get("palette") or (cfg["palette"] if cfg["palette"] != "auto" else moments["palette"])
    picks = ideas.fill(cfg, pal0, picks, song)   # HARD LOCK: engine writes ALL text
    by_role = lambda r: [m["id"] for m in moments["hero"] + moments["action"] if m.get("role") == r]
    if by_role("fight"):   # the reviewed ranges are the only footage used
        picks.update(intro=by_role("intro"), third=by_role("third"), fight=by_role("fight")); picks.pop("hero", None); picks.pop("action", None)
    n_var = max(1000, int(cfg.get("variants", 0))); best = None
    for v in range(n_var):
        cand = build(dict(cfg, seed=cfg["seed"] * 10007 + v), moments, song, picks, a.auto)
        ok_, lines_, rank = score(cand, moments)
        if best is None or rank > best[0]:
            best = (rank, ok_, lines_, cand)
    _, floors_ok, floor_lines, plan = best
    tc = ideas.generate(cfg, plan["palette"], 100)
    open(os.path.join(OUT, "TITLE_CANDIDATES.txt"), "w").write("\n".join("%3d. %s  |  hook: %s" % (i + 1, c["title"], c["hook_text"]) for i, c in enumerate(tc)) + "\n")
    extra = floors.check([("variants", n_var), ("title_candidates", len(tc))])
    plan["floor_lines"] = floor_lines + extra[1]
    if not floors_ok:
        write_result("plan", False, plan["floor_lines"], "AI ACTION: the best of %d plans is still below a floor. Keep MORE ranges in work/review.json (or get more footage), then python scripts/auto.py" % n_var)
        sys.exit(3)
    jdump(plan, os.path.join(WORK, "plan.json"))
    open(os.path.join(OUT, "UPLOAD.txt"), "w").write(upload_text(cfg, plan, picks))
    nA = sum(1 for s in plan["shots"] if s["phase"] == "A"); nB = sum(1 for s in plan["shots"] if s["phase"] == "B")
    lines = plan["floor_lines"] + ["length %.1f s, drop at %.2f s (%.0f%%), bpm %.0f, palette %s" % (plan["T"], plan["D"], 100 * plan["D"] / plan["T"], plan["bpm"], plan["palette"]),
             "build shots %d (avg %.2f s) | rapid-fire shots %d (avg %.2f s)" % (nA, plan["D"] / max(1, nA), nB, (plan["end"]["t0"] - plan["D"]) / max(1, nB)),
             "hook: %s (0-%.1f s) | watermark %s | captions: %d from %s" % (plan["hook"]["text"], plan["hook"]["t1"], plan["watermark"]["text"], len(plan["captions"]), plan["caption_source"]),
             "song: %s from %.2f s" % (plan["song"]["name"], plan["song"]["ws"])]
    if not plan["captions"]:
        lines.append("NOTE: no captions (the reference has none in most shorts). Add caption_lines to work/picks.json only if you want them")
    if cfg["blocked_names"]:
        lines.append("blocked_names set: %s - make sure no chosen sheet cell shows them" % cfg["blocked_names"])
    write_result("plan", True, lines, "python scripts/render.py --preview     # 6 stills first; then: python scripts/render.py")

if __name__ == "__main__":
    main()
