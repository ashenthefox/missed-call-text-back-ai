#!/usr/bin/env python3
"""wordmark.py - PROTECTED FILE. The ending watermark: the owner's name in blade-cut letters that slam in one by one, hit exactly on the last cut,
glow in the theme colour, catch a light sweep, glitch, and burst away into the loop. Text = config "watermark" (or auto.py --watermark NAME)."""
import math
import cv2
import numpy as np
from PIL import Image, ImageDraw
import fx

PRE = 0.46      # letters start flying this long before the last cut
STEP = 0.042    # delay between letters
FLY = 0.17      # flight time of one letter

def clean(text):
    """capitals (like the reference), and only what the font can draw: letters, digits, simple signs; at most 18 characters"""
    f = fx.get_font("condensed", 40); bad = bytes(f.getmask("\uffff")); return "".join(c for c in str(text).strip().upper() if c == " " or (c.isprintable() and f.getlength(c) > 0 and bytes(f.getmask(c)) != bad))[:18].strip()

class Wordmark:
    def __init__(self, text, W, H, rgb, seed=7, cy=0.60):
        self.W, self.H, self.cy = W, H, cy; self.rgb = np.array(rgb, np.float32); self.rng = np.random.default_rng(seed)
        text = clean(text); self.letters = []; px = int(0.30 * W); f = fx.get_font("condensed", px)
        gap = lambda p: 0.035 * p
        while px > 24 and sum(f.getlength(c) for c in text) + gap(px) * (len(text) - 1) > 0.80 * W: px -= 4; f = fx.get_font("condensed", px)
        self.px = px; total = sum(f.getlength(c) for c in text) + gap(px) * (len(text) - 1); x = W / 2 - total / 2; k = 0
        for c in text:
            w = f.getlength(c)
            if c != " ": self.letters.append((self._letter(c, f, px, k), x + w / 2)); k += 1
            x += w + gap(px)
        n = len(self.letters); self.step = min(STEP, 0.27 / max(1, n - 1)); self.width = total
        r = self.rng; m = 150; self.p = [r.uniform(-0.5, 0.5, m) * total, r.uniform(-0.35, 0.35, m) * px, r.uniform(-1, 1, m), r.uniform(-1, 1, m), r.uniform(0.25, 0.75, m), r.integers(2, 9, m) * W / 1080.0]

    def _letter(self, ch, f, px, k):
        """one letter -> dict(core, light, glow) as float 0-1 maps on a padded tile"""
        S = 2; pad = int(0.42 * px); w = int(f.getlength(ch)) + 2 * pad; h = int(1.25 * px) + 2 * pad; F = fx.get_font("condensed", px * S)
        im = Image.new("L", (w * S, h * S), 0); ImageDraw.Draw(im).text((w * S / 2, h * S / 2), ch, font=F, fill=255, anchor="mm"); m = np.asarray(im, np.float32) / 255
        ys = np.flatnonzero(m.max(axis=1) > 0.5); y0, y1 = ys[0], ys[-1]; mid = (y0 + y1) / 2; half = max(1.0, (y1 - y0) / 2)
        # blade cut: the ends of every stem are stretched into slanted points
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(np.float32); per = 0.235 * px * S; saw = ((xx / per + 0.37 * k) % 1.0); d = 1 if k % 2 == 0 else -1
        top, bot = (saw if d > 0 else 1 - saw), (1 - saw if d > 0 else saw); s = np.where(yy < mid, 1 + 0.26 * top, 1 + 0.30 * bot); src = mid + (yy - mid) / s
        lean = -0.13 * (yy - mid); m = cv2.remap(m, (xx - lean).astype(np.float32), src.astype(np.float32), cv2.INTER_LINEAR)
        cut = np.abs((yy - mid) + 0.42 * (xx - m.shape[1] / 2) - (0.16 - 0.10 * (k % 3)) * px * S) < 0.011 * px * S; m[cut & (ch.isalnum())] = 0   # one thin slash through each letter
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA); b = (m > 0.5).astype(np.uint8); dist = cv2.GaussianBlur(np.minimum(cv2.distanceTransform(b, cv2.DIST_L2, 5) / (0.055 * px), 1.0), (0, 0), 0.010 * px + 0.3)
        gx, gy = cv2.Sobel(dist, cv2.CV_32F, 1, 0), cv2.Sobel(dist, cv2.CV_32F, 0, 1); nrm = np.abs(gx).max() + np.abs(gy).max() + 1e-6; bev = np.clip((gx * 0.6 + gy) / nrm * 2.2, -1, 1)
        g = np.clip((np.arange(h, dtype=np.float32)[:, None] - (h / 2 - 0.62 * px)) / (1.24 * px), 0, 1)
        base = np.clip(1.30 - 1.05 * g, 0, 1.3)[..., None] * self.rgb + np.clip(0.62 - 1.5 * g, 0, 1)[..., None] * (255 - self.rgb) * 0.85   # bright top, pure theme colour, dark foot
        col = np.clip(base + (np.clip(bev, 0, 1) * 150)[..., None] - (np.clip(-bev, 0, 1) * 120)[..., None], 0, 255)
        edge = np.clip(cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=max(1, int(0.014 * px))) - m, 0, 1)
        q = cv2.resize(m, (w // 4, h // 4), interpolation=cv2.INTER_AREA); glow = cv2.resize(0.75 * cv2.GaussianBlur(q, (0, 0), 0.016 * px) + 1.0 * cv2.GaussianBlur(q, (0, 0), 0.045 * px), (w, h))
        return dict(m=m, col=col, edge=edge, glow=np.clip(glow, 0, 1))

    def _stamp(self, L, key, cx, cy, sc, a, white=0.0, line=1.0):
        """draws one letter into the canvas (premultiplied colour + alpha) and the glow map"""
        h, w = L["m"].shape; M = np.float32([[sc, 0, cx - sc * w / 2], [0, sc, cy - sc * h / 2 - self.y0]]); sz = (self.W, self.bh)
        x0, x1 = int(max(0, cx - sc * w / 2 - 2)), int(min(self.W, cx + sc * w / 2 + 2)); y0, y1 = int(max(0, cy - sc * h / 2 - self.y0 - 2)), int(min(self.bh, cy + sc * h / 2 - self.y0 + 2))
        if a <= 0.004 or x1 - x0 < 2 or y1 - y0 < 2: return
        M[0, 2] -= x0; M[1, 2] -= y0; sz = (x1 - x0, y1 - y0); W_ = lambda z: cv2.warpAffine(z, M, sz, flags=cv2.INTER_LINEAR)
        m, e = W_(L["m"]) * a, W_(L["edge"]) * a * line; c = W_(L["col"])
        if white > 0: c = c + (255 - c) * white
        A = self.A[y0:y1, x0:x1]; C = self.C[y0:y1, x0:x1]; k = np.clip(m + e, 0, 1); C *= (1 - k)[..., None]; C += c[..., ::-1] * m[..., None]; A *= 1 - k; A += k
        G = self.G[y0:y1, x0:x1]; np.maximum(G, W_(L["glow"]) * a, out=G)

    def draw(self, frame, t, hit, end, beat=0.0):
        """t, hit = the last cut, end = end of the video (seconds)"""
        lt = t - (hit - PRE)
        if lt < 0: return frame
        W, H = self.W, self.H; n = len(self.letters); post = t - hit; out = fx.clamp01((t - (end - 0.15)) / 0.13); cy = self.cy * H
        dark = min(1.0, max(0.0, lt / 0.2)); shake = 0.012 * math.exp(-post / 0.07) if post >= 0 else 0.0
        if post >= 0: frame = fx.warp(frame, 1 + 2.2 * shake, 28 * shake * math.sin(post * 95), (shake * math.sin(post * 120), shake * math.cos(post * 105)))
        # dark band behind the name, so it reads on every background
        yy = (np.arange(H, dtype=np.float32) - cy) / H; band = 1 - (0.16 + 0.56 * np.exp(-(yy / 0.155) ** 2)) * dark * (1 - 0.6 * out); frame = cv2.multiply(frame, cv2.merge([np.repeat(band[:, None], W, axis=1)] * 3), dtype=cv2.CV_8U)
        self.bh = min(H, int(3.4 * self.px)) if post >= 0 else H; self.y0 = int(np.clip(cy - self.bh / 2, 0, H - self.bh)); self.C = np.zeros((self.bh, W, 3), np.float32); self.A = np.zeros((self.bh, W), np.float32); self.G = np.zeros((self.bh, W), np.float32)
        grow = 1 + 0.05 * max(0.0, post) + 0.022 * beat + 0.07 * math.exp(-max(0, post) / 0.06) * (post >= 0) + 0.9 * out ** 2
        white = 0.95 * math.exp(-post / 0.075) if post >= 0 else 0.0
        for i, (L, x) in enumerate(self.letters):
            u = (lt - i * self.step) / FLY
            if u <= 0: continue
            sx = W / 2 + (x - W / 2) * grow
            if u >= 1: self._stamp(L, i, sx, cy, grow, 1 - out ** 2, max(white, 0.8 * math.exp(-(u - 1) * FLY / 0.05))); continue
            for q in range(9, -1, -1):   # true motion blur: ten positions inside one frame, the newest one strongest
                v = fx.clamp01(u - q * 0.022); r = (1 - v) ** 2.6; soft = min(1.0, 4 * r)
                self._stamp(L, i, sx + (x - W / 2) * 1.1 * r, cy + (-1 if i % 2 else 1) * 0.42 * H * r, 1 + 1.9 * r, fx.clamp01(v * 3) * ((1 - soft) * (q == 0) + soft * (0.13 + 0.16 * (q == 0))), 0.35, 1 - soft)
        if 0 < post and not out:   # light sweep
            s = (post - 0.16) / 0.34
            if 0 < s < 1:
                X = np.arange(W, dtype=np.float32)[None] - (np.arange(self.bh, dtype=np.float32)[:, None] - self.bh / 2) * -0.45; b_ = np.exp(-((X - (W / 2 + (s - 0.5) * 1.35 * self.width)) / (0.045 * W)) ** 2)
                self.C += (255 - self.C) * (b_ * self.A * (self.C.max(axis=2) > 25) * 0.85)[..., None]
        C, A, G = self.C, self.A, self.G
        for g0 in (0.30, 0.52):   # glitch: strips of the name jump sideways for three frames
            if 0 <= post - g0 < 0.05 and not out:
                r = np.random.default_rng(int(g0 * 100) + int((post - g0) * 60)); C, A = C.copy(), A.copy()
                for _ in range(7):
                    y = int(r.uniform(0.28, 0.72) * self.bh); hh = int(r.uniform(0.02, 0.07) * self.bh); dx = int(r.uniform(-0.06, 0.06) * W); C[y:y + hh] = np.roll(C[y:y + hh], dx, axis=1); A[y:y + hh] = np.roll(A[y:y + hh], dx, axis=1)
        ch = int(round((0.016 * math.exp(-post / 0.08) if post >= 0 else 0.006) * W + 0.0016 * W + 0.02 * W * out))   # colour split
        reg = frame[self.y0:self.y0 + self.bh].astype(np.float32); pulse = 0.80 + 0.35 * beat + (0.9 * math.exp(-post / 0.12) if post >= 0 else 0)
        reg += (np.clip(G * pulse, 0, 1.6)[..., None] * self.rgb[::-1]) * 0.80
        reg = reg * (1 - A[..., None]) + C
        if ch:
            m_ = (C.max(axis=2) > 8).astype(np.float32); add = C * 0.55; reg[..., 2] += np.roll(add[..., 2], ch, axis=1) * (1 - np.minimum(1, A)); reg[..., 0] += np.roll(add[..., 0], -ch, axis=1) * (1 - np.minimum(1, A)); reg[..., 1] += np.roll(add[..., 1], -ch, axis=1) * (1 - np.minimum(1, A)) * 0.4
        frame[self.y0:self.y0 + self.bh] = np.clip(reg, 0, 255).astype(np.uint8)
        if post >= 0:   # pixel shards burst out of the letters on the hit
            px_, py_, vx, vy, life, sz = self.p; e = 1 - np.exp(-post * 5.5)
            for i in range(len(px_)):
                if post > life[i] or out > 0.6: continue
                x = W / 2 + px_[i] + vx[i] * 0.42 * W * e; y = cy + py_[i] + (vy[i] * 0.30 * e + 0.10 * post ** 2) * H; s = max(1, int(sz[i] * (1 - 0.6 * post / life[i]))); c = (255, 255, 255) if i % 3 else tuple(int(v) for v in np.minimum(255, self.rgb[::-1] * 1.15 + 25))
                if i % 5 == 0: cv2.rectangle(frame, (int(x - 2.2 * s), int(y - s * 0.6)), (int(x + 2.2 * s), int(y + s * 0.6)), c, -1); cv2.rectangle(frame, (int(x - s * 0.6), int(y - 2.2 * s)), (int(x + s * 0.6), int(y + 2.2 * s)), c, -1)
                else: cv2.rectangle(frame, (int(x), int(y)), (int(x + s), int(y + s)), c, -1)
        if out > 0: frame = fx.radial_blur(frame, 0.16 * out)
        return frame
