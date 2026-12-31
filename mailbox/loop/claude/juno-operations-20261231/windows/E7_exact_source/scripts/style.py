"""style.py - PROTECTED FILE. The look of the reference shorts, copied from their frames:
 1. the CHARACTER is cut out and keeps its own colours, crisp, with a glowing outline
 2. the BACKGROUND becomes ONE solid saturated colour (purple / magenta / red ...), a different one shot to shot
 3. dense white pixel particles
 4. every shot WHIPS in with true motion blur, almost freezes, WHIPS out (velocity edit)"""
import bisect, math
import cv2
import numpy as np

HUES = {"magenta": (232, 20, 226), "purple": (122, 26, 250), "red": (244, 14, 24), "blue": (58, 60, 246), "orange": (255, 92, 20), "green": (28, 214, 44), "crimson": (226, 10, 84), "white": (226, 232, 250)}
# one colour THEME per edit, tied to the character (reference: FlameFrags edits are red with a purple accent, Wemmbu edits purple / magenta)
THEMES = {"red": [("red", 0.45), ("crimson", 0.27), ("orange", 0.03), ("purple", 0.25)], "purple": [("purple", 0.46), ("magenta", 0.32), ("blue", 0.14), ("red", 0.08)],
          "blue": [("blue", 0.50), ("purple", 0.32), ("magenta", 0.18)], "magenta": [("magenta", 0.46), ("purple", 0.34), ("crimson", 0.20)], "green": [("green", 0.55), ("blue", 0.25), ("purple", 0.20)], "orange": [("orange", 0.45), ("red", 0.33), ("crimson", 0.10), ("purple", 0.12)]}
CHAR_THEME = {"flamefrags": "red", "clownpierce": "red", "wemmbu": "purple", "spoke": "purple", "spokeishere": "purple"}
def theme_for(name, hue_deg, seed, forced=None):
    if forced in THEMES: return forced
    n = (name or "").lower().replace(" ", "")
    if n in CHAR_THEME: return CHAR_THEME[n]
    if hue_deg is not None: return min(THEMES, key=lambda h: min(abs(hue_deg - HUE_DEG[h]), 360 - abs(hue_deg - HUE_DEG[h])))
    return ["purple", "red", "magenta", "blue"][seed % 4]

HUE_DEG = {"magenta": 302, "purple": 266, "red": 357, "blue": 240, "orange": 18, "green": 125, "crimson": 339}

# ------------------------------------------------------------------ geometry shared by plan / render / review
def fit_zoom(bh, fill, iw, ih, aspect):
    """zoom so the character is `fill` of the frame height, never enlarging fewer than ~230 source px"""
    base = min(iw / aspect, ih)
    return max(1.0, min(fill * base / max(1.0, bh * ih), base / 230.0, 3.2))

def ramp(p, a):
    """share of the shot's TIME that has passed -> share of its FOOTAGE that was shown. a = 0: constant speed. a = 0.6: 2.5x fast at both ends, 0.6x slow in the middle"""
    if a <= 0 or p <= 0 or p >= 1: return p
    u = np.linspace(0, 1, 257); return float(np.interp(p, u - a * np.sin(2 * np.pi * u) / (2 * np.pi), u))

def src_at(s, lt):
    """source second shown at local time lt of a shot"""
    L = s["t1"] - s["t0"]; p = lt / max(L, 1e-3); return s["ss"] + L * s["speed"] * ramp(p, s.get("ramp", 0.0))

_KEYT = {}
def interp(keys, t, col):
    """linear keyframes; the time column is cached because plan.py asks millions of times"""
    k = id(keys); c = _KEYT.get(k)
    if c is None or c[0] is not keys:
        if len(_KEYT) > 4000: _KEYT.clear()
        c = _KEYT[k] = (keys, [r[0] for r in keys])
    i = bisect.bisect_right(c[1], t)
    if i == 0: return keys[0][col]
    if i == len(keys): return keys[-1][col]
    a, b = keys[i - 1], keys[i]
    return a[col] + (b[col] - a[col]) * (t - a[0]) / max(1e-6, b[0] - a[0])

def crop_rect(focus, aspect, iw, ih, t):
    """the same crop ffmpeg makes -> x, y, w, h in source fractions"""
    if isinstance(focus[0], (list, tuple)):
        z = max(1.0, focus[0][3]); fx_, fy_ = interp(focus, t, 1), interp(focus, t, 2)
    else:
        fx_, fy_, z = focus; z = max(1.0, z)
    cw = math.floor(min(iw, ih * aspect) / z / 2) * 2; ch = math.floor(cw / aspect / 2) * 2
    return max(0, min(iw - cw, iw * fx_ - cw / 2)) / iw, max(0, min(ih - ch, ih * fy_ - ch / 2)) / ih, cw / iw, ch / ih

def track(path, box, t0, t1, iw, ih, fps=24.0):
    """follow the character BETWEEN the hand-made keyframes with optical flow; the keyframes stay exact, the flow fills the motion in between"""
    import subprocess
    from common import exact_seek
    w = 480; h = int(round(w * ih / iw / 2)) * 2
    a = max(0.0, min(t0, box[0][0])); b = max(t1, box[-1][0])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % exact_seek(a, 30)[0], "-t", "%.3f" % (b - a + 0.1 + exact_seek(a, 30)[1]), "-i", path, "-an", "-vf", exact_seek(a, 30)[2] + "fps=%g,scale=%d:%d,format=gray" % (fps, w, h), "-f", "rawvideo", "-"], capture_output=True).stdout
    G = np.frombuffer(raw, np.uint8); n = len(G) // (w * h)
    if n < 3 or len(box) < 2:
        return box
    G = G[:n * w * h].reshape(n, h, w); out = []
    def flow(i0, i1, bx):   # cumulative centre shift and scale from frame i0 to i1
        st = 1 if i1 > i0 else -1; cur = list(bx); res = {i0: list(bx)}; pts = None
        for i in range(i0, i1, st):
            x0, y0, x1, y1 = cur; mx, my = 0.18 * (x1 - x0), 0.12 * (y1 - y0); m = np.zeros((h, w), np.uint8)
            m[max(0, int((y0 + my) * h)):max(1, int((y1 - my) * h)), max(0, int((x0 + mx) * w)):max(1, int((x1 - mx) * w))] = 255
            pts = cv2.goodFeaturesToTrack(G[i], 60, 0.01, 3, mask=m)
            if pts is None or len(pts) < 6: return None
            q, ok, _ = cv2.calcOpticalFlowPyrLK(G[i], G[i + st], pts, None, winSize=(21, 21), maxLevel=4)
            ok = ok.ravel() == 1
            if ok.sum() < 6: return None
            d = np.median((q - pts)[ok].reshape(-1, 2), axis=0)
            if abs(d[0]) > 0.16 * w or abs(d[1]) > 0.2 * h: return None
            cur = [cur[0] + d[0] / w, cur[1] + d[1] / h, cur[2] + d[0] / w, cur[3] + d[1] / h]; res[i + st] = list(cur)
        return res
    for A, B in zip(box, box[1:]):
        i0, i1 = [int(np.clip(round((k[0] - a) * fps), 0, n - 1)) for k in (A, B)]; out.append(list(A))
        if i1 - i0 < 2: continue
        F, K = flow(i0, i1, A[1:]), flow(i1, i0, B[1:])
        for i in range(i0 + 1, i1):
            u = (i - i0) / (i1 - i0); lin = [A[c] + (B[c] - A[c]) * u for c in (1, 2, 3, 4)]; est = []
            for R_, end, target, v in ((F, i1, B, u), (K, i0, A, 1 - u)):
                if R_ is None: continue
                e = [target[c + 1] - R_[end][c] for c in range(4)]
                if max(abs(x) for x in e) < 0.22: est.append(([R_[i][c] + e[c] * v for c in range(4)], 1 - v))
            bx = [sum(x[c] * wt for x, wt in est) / sum(wt for _, wt in est) for c in range(4)] if est else lin
            out.append([round(a + i / fps, 4)] + [round(float(x), 4) for x in bx])
    out.append(list(box[-1]))
    return out

# ------------------------------------------------------------------ character cut-out
class Matte:
    """GrabCut on a small frame, guided by the reviewed box, stabilised over time"""
    def __init__(self, votes=5):
        self.votes = votes; self.bg = np.zeros((1, 65)); self.fg = np.zeros((1, 65)); self.prev = None; self.q = 0.0
    def step(self, small, box):
        h, w = small.shape[:2]; x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0; cx = (x0 + x1) / 2
        m = np.full((h, w), cv2.GC_BGD, np.uint8)
        def R(a, b, c, d, v):
            m[max(0, int(b * h)):max(0, int(d * h)), max(0, int(a * w)):max(0, int(c * w))] = v
        R(x0 - 0.22 * bw, y0 - 0.05 * bh, x1 + 0.22 * bw, y1 + 0.05 * bh, cv2.GC_PR_BGD)
        R(x0, y0, x1, y1, cv2.GC_PR_FGD)
        for a, b, c, d in ((0, 0, 0.16, 0.20), (0.84, 0, 1, 0.20), (0, 0.72, 0.20, 1), (0.80, 0.72, 1, 1)):   # a player is narrow at the head and at the feet
            R(x0 + a * bw, y0 + b * bh, x0 + c * bw, y0 + d * bh, cv2.GC_PR_BGD)
        if self.prev is not None:
            m[(m == cv2.GC_PR_BGD) & (self.prev > 0.6)] = cv2.GC_PR_FGD
            m[(m == cv2.GC_PR_FGD) & (self.prev < 0.12)] = cv2.GC_PR_BGD
        R(cx - 0.10 * bw, y0 + 0.10 * bh, cx + 0.10 * bw, y0 + 0.56 * bh, cv2.GC_FGD)
        lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB)
        try:
            if self.prev is None:   # the first cut decides the whole shot and starts from random clusters: do it five times and let them vote
                runs = []
                for sd in range(1, self.votes + 1):
                    cv2.setRNGSeed(sd); q_, b_, f_ = m.copy(), np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(lab, q_, None, b_, f_, 4, cv2.GC_INIT_WITH_MASK); runs.append(((q_ & 1), b_, f_))
                vote = (np.sum([r[0] for r in runs], axis=0) * 2 > self.votes).astype(np.uint8); k = min(runs, key=lambda r: int((r[0] != vote).sum())); self.bg, self.fg = k[1], k[2]; m = np.where(vote > 0, 3, 2).astype(np.uint8)
            else: cv2.grabCut(lab, m, None, self.bg, self.fg, 1, cv2.GC_EVAL)
        except cv2.error:
            m[:] = 0
        f = ((m == 1) | (m == 3)).astype(np.uint8)
        f = cv2.morphologyEx(cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lb, st, _ = cv2.connectedComponentsWithStats(f)
        if n > 1:
            core = lb[max(0, int((y0 + 0.08 * bh) * h)):int((y0 + 0.72 * bh) * h), max(0, int((cx - 0.13 * bw) * w)):int((cx + 0.13 * bw) * w)]
            ids = set(np.unique(core)) - {0}; big = 0.05 * f.sum()
            f = np.isin(lb, [i for i in range(1, n) if i in ids and st[i, 4] > big]).astype(np.uint8)
        n, lb, st, _ = cv2.connectedComponentsWithStats(1 - f)
        for i in range(1, n):
            if st[i, 4] < 0.03 * f.sum():
                f[lb == i] = 1
        vx0, vy0, vx1, vy1 = [min(1.0, max(0.0, v)) for v in box]
        area = max(1.0, (vx1 - vx0) * w * (vy1 - vy0) * h); ins = f[int(vy0 * h):int(vy1 * h), int(vx0 * w):int(vx1 * w)].sum(); tot = max(1.0, float(f.sum()))
        cov = ins / area; leak = 1 - ins / tot
        q = float(np.clip((cov - 0.18) / 0.15, 0, 1) * np.clip((0.90 - cov) / 0.10, 0, 1) * np.clip((0.30 - leak) / 0.15, 0, 1))
        cur = f.astype(np.float32)
        if q < 0.35:   # bad cut-out: soft spotlight on the box instead of a wrong hard edge
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            d = np.sqrt(((xx / w - cx) / max(0.05, bw * 0.62)) ** 2 + ((yy / h - (y0 + y1) / 2) / max(0.05, bh * 0.58)) ** 2)
            cur = np.clip((1.35 - d) / 0.95, 0, 1) ** 1.3 * 0.62
        self.q = q if self.prev is None else 0.7 * self.q + 0.3 * q
        self.prev = cur if self.prev is None else 0.65 * cur + 0.35 * self.prev
        return self.prev
    def full(self, m, W, H, frame=None):
        if self.q < 0.35:
            return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        M = cv2.GaussianBlur(cv2.resize(m, (W // 2, H // 2), interpolation=cv2.INTER_CUBIC), (0, 0), W / 540.0)
        if frame is not None:   # the edge of the mask snaps to the real edge of the picture
            p = np.clip(M, 0, 1).astype(np.float32); r = max(3, W // 150); acc = 0; I3 = cv2.resize(frame, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; bx = lambda z: cv2.blur(z, (2 * r + 1, 2 * r + 1))
            mp = bx(p); var = 0
            for ch_ in range(3):
                I = I3[..., ch_]; mI = bx(I); v = bx(I * I) - mI * mI; a_ = (bx(I * p) - mI * mp) / (v + 6e-4); acc = acc + (bx(a_) * I + bx(mp - a_ * mI)) * (v + 1e-5); var = var + v + 1e-5
            M = 0.75 * np.clip(acc / var, 0, 1) + 0.25 * p
        return cv2.resize(np.clip((M - 0.36) / 0.28, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)

# ------------------------------------------------------------------ colour
def _lut(fn):
    return np.clip(fn(np.arange(256) / 255.0) * 255, 0, 255).astype(np.uint8)

class Look:
    """one per shot: keeps its levels stable over time"""
    def __init__(self, W, H):
        self.W, self.H = W, H; self.lv = None; self.vig = {}
    def _levels(self, small_gray, small_mask):
        b = small_gray[small_mask < 0.3]; b = b if b.size > 50 else small_gray.ravel()
        s = small_gray[small_mask > 0.6]; s = s if s.size > 50 else small_gray.ravel()
        v = np.array([np.percentile(b, 4), np.percentile(b, 94), np.percentile(s, 3), np.percentile(s, 97)], np.float32) / 255
        self.lv = v if self.lv is None else self.lv * 0.85 + v * 0.15
        return self.lv
    def _depth(self, duo, frame, C, b0, b1, amount):
        """reference backgrounds are not a flat fill: the upper part glows in the hue, the ground is dim and closer to its real colours, fire and lamps stay warm"""
        W, H = self.W, self.H; w, h = W // 2, H // 2
        real = cv2.LUT(frame, _lut(lambda v: np.clip((v - b0) / (b1 - b0), 0, 1) ** 1.25 * 0.74)); g = cv2.cvtColor(real, cv2.COLOR_BGR2GRAY)
        real = cv2.addWeighted(real, 0.62, cv2.merge([cv2.convertScaleAbs(g, alpha=float(0.55 + 0.45 * c)) for c in C]), 0.38, 0)
        hv = cv2.cvtColor(cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)
        fire = cv2.GaussianBlur(((hv[..., 0] < 27) & (hv[..., 0] > 6) & (hv[..., 1] > 130) & (hv[..., 2] > 215)).astype(np.float32), (0, 0), 2.0)
        if fire.mean() > 0.12: fire[:] = 0   # an orange floor is not fire
        y = np.linspace(0, 1, h, dtype=np.float32)[:, None]; k = amount - 0.42 * np.clip((y - 0.42) / 0.50, 0, 1) * np.ones((1, w), np.float32); k = np.clip(k * (1 - 0.85 * fire), 0, 1)
        k = cv2.resize(k, (W, H)); out = cv2.blendLinear(duo, real, k, 1 - k)
        xx = np.linspace(-1, 1, w // 4, dtype=np.float32)[None]; yy = np.linspace(0, 1, h // 4, dtype=np.float32)[:, None]
        sky = np.exp(-(yy / 0.34) ** 2) * (1 - 0.45 * xx ** 2) * 0.30; sky = cv2.resize(cv2.merge([(sky * c * 255) for c in C]).astype(np.uint8), (W, H))   # light falling in from the top
        return cv2.add(out, sky)

    def apply(self, frame, small, m, M, mode, hue, centre, rush=0.0, glow=1.0):
        W, H = self.W, self.H; gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY); sg = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        b0, b1, s0, s1 = self._levels(sg, m); b1 = max(b1, b0 + 0.10); s1 = max(s1, s0 + 0.22)
        C = np.array(HUES.get(hue, HUES["purple"])[::-1], np.float32) / 255
        if mode in ("solid", "mono"): C = 0.86 * C + 0.14 * float(C @ np.array([0.114, 0.587, 0.299], np.float32)) + 0.02   # measured: the reference colours are strong but not neon
        # ---- background: brightness of the scene -> black .. solid hue .. white-hot, with a halo behind the character
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); d = np.sqrt(((xx * 8 / W - centre[0]) / 0.78) ** 2 + ((yy * 8 / H - centre[1]) / 0.78) ** 2)
        rad = cv2.resize((np.clip(1 - d, 0, 1) * (min(0.62, 0.34 * glow) if mode != "cine" else 0.16) * 221).astype(np.uint8), (W, H))
        base = cv2.LUT(gray, np.clip((0.23 + 0.62 * np.clip((np.arange(256) / 255.0 - b0) / (b1 - b0), 0, 1.25)) * 221, 0, 255).astype(np.uint8))
        idx = cv2.add(base, rad); x = np.arange(256) / 221.0; lut = np.zeros((256, 1, 3), np.uint8)
        for c in range(3):
            lut[:, 0, c] = np.clip(np.interp(x, [0, 0.28, 0.72, 0.95, 1.15], [0, 0.26 * C[c] + 0.004, 0.92 * C[c], min(1, 1.04 * C[c] + 0.05), min(1, C[c] * 0.75 + 0.42)]) * 255, 0, 255)
        bg = cv2.LUT(cv2.merge([idx, idx, idx]), lut)
        # ---- character: levels, saturation, a little of the hue in the shadows
        lev = _lut(lambda v: np.clip((v - s0 * 0.8) / (s1 - s0 * 0.8) * 0.88, 0, 1))
        sub = cv2.LUT(frame, lev); lum = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY); l3 = cv2.merge([lum, lum, lum])
        sub = cv2.addWeighted(sub, 1.38, l3, -0.38, 0)
        if mode == "solid" and float(m.max()) < 0.5:   # wide shot without a cut-out: hard blacks, solid colour in the lights, a rest of the real colours, so the crowd stays readable
            k_ = cv2.LUT(gray, np.clip((0.02 + 0.98 * np.clip((np.arange(256) / 255.0 - b0) / (b1 - b0), 0, 1.15) ** 1.35) * 221, 0, 255).astype(np.uint8))
            bg = self._depth(cv2.LUT(cv2.merge([k_, k_, k_]), lut), frame, C, b0, b1, 0.72)
        elif mode == "solid":
            bg = self._depth(bg, frame, C, b0, b1, 0.86)
        elif mode == "haze":   # pale fog: the scene is only a soft shadow, bright and cool, the character stands dark in front of it
            q = cv2.resize(gray, (W // 6, H // 6), interpolation=cv2.INTER_AREA); keep = 1 - cv2.resize(M, (W // 6, H // 6)); keep = np.clip(keep, 0.02, 1); g = cv2.GaussianBlur(q.astype(np.float32) * keep, (0, 0), W / 200.0) / cv2.GaussianBlur(keep, (0, 0), W / 200.0) / 255
            g = np.clip((g - b0) / max(0.12, b1 - b0), 0, 1); y = np.linspace(0, 1, H // 6, dtype=np.float32)[:, None]; v = 0.60 + 0.17 * g + 0.15 * (1 - y) + 0.14 * np.clip(1 - cv2.resize(d.astype(np.float32), (W // 6, H // 6)), 0, 1)
            warm = C[2] > 0.8 and C[0] < 0.45; tint = 0.26 * C + 0.74 * (np.array([0.80, 0.76, 0.84], np.float32) if warm else np.array([0.96, 0.80, 0.72], np.float32))
            bg = cv2.resize(np.clip(v[..., None] * tint * 255 * 1.06, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
            det = cv2.LUT(gray, _lut(lambda z: np.clip((z - b0) / (b1 - b0), 0, 1) ** 1.2)); bg = cv2.addWeighted(bg, 0.86, cv2.merge([det] * 3), 0.10, 0); sub = cv2.convertScaleAbs(sub, alpha=0.86)
        elif mode == "mono":
            g = cv2.LUT(gray, _lut(lambda v: np.clip((v - b0) / (b1 - b0), 0, 1) ** 1.25 * 0.82)); bg = cv2.merge([g, g, g])
        elif mode == "natural":
            bg = cv2.convertScaleAbs(sub, alpha=0.62)
        else:   # cine: the build. Real colours, contrast, darker, only a breath of the hue
            c = cv2.LUT(frame, _lut(lambda v: np.clip((v - b0 * 0.7) / (b1 - b0 * 0.7), 0, 1) ** 1.12 * 0.80))
            bg = cv2.addWeighted(c, 0.80, bg, 0.20, 0); sub = cv2.addWeighted(sub, 0.92, bg, 0.08, 0)
        if rush > 0 and float(m.max()) >= 0.5: bg = rush_blur(bg, M, centre, rush)
        return cv2.blendLinear(bg, sub, 1.0 - M, M)

def rush_blur(bg, M, c, amount):
    """the background shoots outwards in streaks while the character stays sharp; the character himself leaves no ghost in it"""
    H, W = bg.shape[:2]; w, h = W // 2, H // 2; q = cv2.resize(bg, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); k = np.clip(1.0 - cv2.dilate(cv2.resize(M, (w, h)), np.ones((9, 9), np.uint8)), 0.004, 1); q *= k[..., None]; n = 16; A = np.zeros_like(q); B = np.zeros_like(k)
    for i in range(n):
        s = 1 + amount * i / (n - 1); T = np.float32([[s, 0, (1 - s) * c[0] * w], [0, s, (1 - s) * c[1] * h]]); A += cv2.warpAffine(q, T, (w, h), borderMode=cv2.BORDER_REPLICATE); B += cv2.warpAffine(k, T, (w, h), borderMode=cv2.BORDER_REPLICATE)
    return cv2.resize(np.clip(A / B[..., None] * 1.05, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)

def rim(frame, M, hue, side=1, gain=1.0):
    """glowing outline around the character, thicker on one side"""
    H, W = frame.shape[:2]; px = max(2, int(W * 0.0042)); C = np.clip(np.array(HUES.get(hue, HUES["magenta"])[::-1], np.float32) * 0.78 + 78, 0, 255)
    m8 = (cv2.resize(M, (W // 2, H // 2)) * 255).astype(np.uint8); p2 = max(1, px // 2)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * p2 + 1, 2 * p2 + 1)); d = cv2.dilate(m8, k)
    d = cv2.warpAffine(d, np.float32([[1, 0, side * p2 * 1.3], [0, 1, 0]]), (W // 2, H // 2)); o = cv2.subtract(d, m8)
    gl = cv2.GaussianBlur(cv2.resize(o, (W // 8, H // 8)), (0, 0), 3.0); gl = cv2.resize(gl, (W // 2, H // 2))
    A = np.clip(o.astype(np.float32) / 255 * 0.95 + gl.astype(np.float32) / 255 * 0.95, 0, 1) * gain; A = cv2.resize(A, (W, H)) * (1 - M * 0.92)
    layer = np.empty_like(frame); layer[:] = C
    return cv2.blendLinear(frame, layer, 1.0 - A, A)

# ------------------------------------------------------------------ particles
def _glyphs(u):
    P = [["010", "111", "010"], ["001", "010", "100"], ["1"], ["00100", "00100", "11011", "00100", "00100"]]
    return [np.kron(np.array([[int(c) for c in r] for r in p], np.uint8), np.ones((u, u), np.uint8)) for p in P]

class Particles:
    def __init__(self, W, H, seed, n=150):
        r = np.random.default_rng(seed); self.W, self.H = W, H; k = W / 1080.0
        self.p = r.random((n, 2)); self.kind = r.choice([0, 1, 2, 3], n, p=[0.40, 0.22, 0.26, 0.12]); self.ph = r.random(n); self.dep = r.random(n) ** 1.6
        self.g = {u: _glyphs(u) for u in {max(1, int(round(v * k))) for v in (3, 4, 5, 6)}}; self.us = sorted(self.g)
        big = np.array([[1, 0, 1], [0, 1, 0], [1, 0, 1]], np.uint8) if seed % 2 else np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)
        self.dark = r.random((26, 4)); self.sw = (r.random() * 0.3, float(r.choice([-1, 1])) * (0.9 + r.random()), 0.12 + 0.7 * r.random())
        self.big = np.kron(big, np.ones((max(2, int(26 * k)),) * 2, np.uint8)); self.bp = [(r.random(), r.random()) for _ in range(3)]
    def layer(self, lt):
        W, H = self.W, self.H; L = np.zeros((H, W), np.uint8)
        def put(g, x, y, v):
            h, w = g.shape; x0, y0 = int(x), int(y); xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
            if xb > xa and yb > ya:
                s = g[ya - y0:yb - y0, xa - x0:xb - x0] * np.uint8(v); np.maximum(L[ya:yb, xa:xb], s, out=L[ya:yb, xa:xb])
        for i in range(len(self.p)):
            e = 1 + (0.05 + 0.30 * self.dep[i]) * lt; x = (0.5 + (self.p[i, 0] * 1.3 - 0.65) * e) * W; y = (0.5 + (self.p[i, 1] * 1.3 - 0.65) * e + 0.05 * lt) * H
            put(self.g[self.us[int(self.dep[i] * (len(self.us) - 0.01))]][self.kind[i]], x, y, 120 + 135 * abs(math.sin(lt * 5 + self.ph[i] * 9)))
        sx = (self.sw[0] + self.sw[1] * lt) % 1.6 - 0.3; put(self.big, sx * W, self.sw[2] * H, 190)   # one big glyph crosses the frame
        for bx, by in self.bp:
            e = 1 + 0.5 * lt; put(self.big, (0.5 + (bx * 1.4 - 0.7) * e) * W, (0.5 + (by * 1.4 - 0.7) * e) * H, 150)
        return L

def debris(frame, parts, lt, box, W, H):
    """small dark pixel squares breaking off the character's edge"""
    u = max(3, int(W * 0.0085)); x0, y0, x1, y1 = box
    for a, b, c, d in parts.dark:
        side = -1 if a < 0.5 else 1; life = (lt * (0.8 + c) + d) % 1.0; ex = x0 if side < 0 else x1
        x = (ex + side * (0.01 + 0.13 * life * (0.4 + c))) * W; y = (y0 + (y1 - y0) * (0.15 + 0.75 * b) - 0.10 * life) * H; z = int(u * (1.5 - life) * (0.6 + 0.8 * d))
        if z > 1 and 0 < x < W - z and 0 < y < H - z: frame[int(y):int(y) + z, int(x):int(x) + z] = (frame[int(y):int(y) + z, int(x):int(x) + z] * 0.18).astype(np.uint8)
    return frame

def add_particles(frame, L, M):
    a = (L.astype(np.float32) / 255) * (1 - 0.72 * M); white = np.full_like(frame, 255)
    return cv2.blendLinear(frame, white, 1.0 - a, a)

# ------------------------------------------------------------------ camera: velocity curve + true motion blur
def cam_state(s, nxt, lt, L):
    """scale, rotation, dx, dy (fractions of the frame) at local time lt.
    Reference (278 cuts): shots ARRIVE sideways (84% within 15 degrees of horizontal) and settle in ~8 frames; they LEAVE in ~7 frames on another axis,
    a third of them steeply up / down on a curved swing while shrinking. Direction changes at the cut (median 35 degrees)."""
    tr = s["trans"]; A = tr.get("amp", 1.0); te = min(0.30, 0.48 * L); sc, ro, dx, dy = 1.0, 0.0, 0.0, 0.0; sg = tr.get("sg", 1)
    if tr["type"] != "none" and 0 <= lt < te:
        u = lt / te; e = (1 - u) ** 3.0; ty = tr["type"]; an = math.radians(tr.get("ang", 0))
        if ty == "pan":
            dx -= math.cos(an) * 0.80 * A * e; dy -= math.sin(an) * 0.80 * A * e; sc *= 1 + 0.26 * e; ro += sg * 4 * e
        elif ty == "zoom":
            sc *= 1 + 1.05 * A * e; dx -= math.cos(an) * 0.18 * e; ro += sg * 3 * e
        elif ty == "zoomin":
            sc *= 1 - 0.42 * A * e; dx -= math.cos(an) * 0.22 * e
        elif ty == "spin":
            ro += sg * 46 * A * e; sc *= 1 + 0.50 * e; dx -= math.cos(an) * 0.20 * e
        elif ty == "drop":
            sc *= 1 + 1.6 * e; ro += sg * 4 * e
        else:   # hard cut / flash: only a small settle
            sc *= 1 + 0.08 * e
    if nxt is not None:
        tr = nxt["trans"]; xt = tr.get("xt", "none"); tx = min(0.20, 0.42 * L); u = (lt - (L - tx)) / tx
        if u > 0 and xt != "none":
            u = min(1.0, u); e = u ** 2.3; A = tr.get("amp", 1.0); sg = tr.get("xsg", 1); an = math.radians(tr.get("xang", 0) + sg * 38 * (1 - u))   # the path bends: a swing, not a slide
            if xt == "pan":
                dx += math.cos(an) * 0.78 * A * e; dy += math.sin(an) * 0.78 * A * e; sc *= 1 - 0.20 * e; ro += sg * 13 * e
            elif xt == "zoom":
                sc *= 1 - 0.40 * A * e; dx += math.cos(an) * 0.20 * e; ro += sg * 5 * e
            elif xt == "zoomin":
                sc *= 1 + 1.10 * A * e; dy += math.sin(an) * 0.15 * e
            elif xt == "spin":
                ro += sg * 40 * A * e; sc *= 1 + 0.30 * e
            elif xt == "drop":
                sc *= 1 + 0.55 * e
    return sc, ro, dx, dy

def _M(st, w, h, c):
    s, r, dx, dy = st; M = cv2.getRotationMatrix2D((c[0] * w, c[1] * h), r, s); M[0, 2] += dx * w; M[1, 2] += dy * h
    return M

_LENS = {}
def lens(frame, k):
    """glass bulge while the camera is fast (name tags bend in the reference)"""
    q = int(round(min(1.0, abs(k)) * 14)); h, w = frame.shape[:2]
    if q == 0: return frame
    if (q, h, w) not in _LENS:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx / w * 2 - 1, yy / h * 2 - 1; r2 = np.clip((x * x + y * y) / 2, 0, 1); f = 1 - 0.34 * q / 14 * (1 - r2)
        _LENS[(q, h, w)] = cv2.convertMaps(((x * f + 1) / 2 * w).astype(np.float32), ((y * f + 1) / 2 * h).astype(np.float32), cv2.CV_16SC2)
    return cv2.remap(frame, *_LENS[(q, h, w)], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def crisp(frame, amount=0.45):
    """resampling softens block edges: a small-radius sharpen plus a wide, weak one (local contrast)"""
    f = cv2.addWeighted(frame, 1 + amount, cv2.GaussianBlur(frame, (0, 0), 1.15 * frame.shape[1] / 1080.0), -amount, 0); h, w = f.shape[:2]
    wide = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 4.0), (w, h)); return cv2.addWeighted(f, 1.16, wide, -0.16, 0)

def camera(frame, state_at, t, shutter=0.024, c=(0.5, 0.5), bulge=0.0):
    """average the frame along its real path while the shutter is open"""
    h, w = frame.shape[:2]; a, b = state_at(t - shutter / 2), state_at(t + shutter / 2); pts = np.float32([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]])
    disp = float(np.abs((_M(a, w, h, c) - _M(b, w, h, c)) @ pts.T).max())
    if disp < 1.6:
        out = crisp(cv2.warpAffine(frame, _M(state_at(t), w, h, c), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT))
        return lens(out, bulge) if bulge > 0.03 else out
    div = 1 if disp < 14 else 2 if disp < 60 else 3; sm = frame if div == 1 else cv2.resize(frame, (w // div, h // div), interpolation=cv2.INTER_AREA)
    hh, ww = sm.shape[:2]; n = int(np.clip(disp / div / 1.6, 3, 56)); acc = np.zeros((hh, ww, 3), np.float32)
    for i in range(n):
        cv2.accumulate(cv2.warpAffine(sm, _M(state_at(t + shutter * ((i + 0.5) / n - 0.5)), ww, hh, c), (ww, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), acc)
    out = cv2.convertScaleAbs(acc, alpha=1.0 / n)
    out = out if div == 1 else cv2.resize(out, (w, h), interpolation=cv2.INTER_LINEAR)
    return lens(out, max(bulge, min(1.0, disp / w * 2.3)))

_DOT = {}
def halftone(frame, amt, n):
    """dot screen + static in the last moment before the drop"""
    if amt <= 0.02:
        return frame
    h, w = frame.shape[:2]; p = max(6, int(w * 0.0095))
    if (h, w) not in _DOT:
        yy, xx = np.mgrid[0:h, 0:w]; _DOT[(h, w)] = (0.5 + 0.5 * np.cos(2 * np.pi * xx / p) * np.cos(2 * np.pi * yy / p)).astype(np.float32)
    ns = np.random.default_rng(n).integers(0, 255, (h // 4, w // 4), np.uint8); ns = cv2.resize(ns, (w, h), interpolation=cv2.INTER_NEAREST)
    f = cv2.addWeighted(frame, 1 - 0.35 * amt, cv2.merge([ns, ns, ns]), 0.35 * amt, 0); k = 1 - amt * 0.95 * (1 - np.clip((_DOT[(h, w)] - 0.42) / 0.2, 0, 1))
    return cv2.blendLinear(f, np.zeros_like(f), k, 1 - k)

def burst(frame, a):
    """white flash as an exposure burst: colours blow out instead of turning grey"""
    if a <= 0.01:
        return frame
    return cv2.convertScaleAbs(frame, alpha=1 + 1.7 * a, beta=130 * a ** 1.4)
