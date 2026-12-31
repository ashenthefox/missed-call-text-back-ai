"""fx.py - effect and text library (OpenCV uint8 + Pillow text). PROTECTED FILE."""
import math
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import font_path

# ------------------------------------------------------------------ easing
def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x

def ease_out(x):
    x = clamp01(x); return 1 - (1 - x) ** 3

def ease_in(x):
    x = clamp01(x); return x ** 3

def ease_io(x):
    x = clamp01(x); return 3 * x * x - 2 * x ** 3

# ------------------------------------------------------------------ geometry fx
def warp(frame, s=1.0, rot=0.0, shift=(0.0, 0.0), c=(0.5, 0.5), border=cv2.BORDER_REFLECT):
    h, w = frame.shape[:2]
    if s == 1.0 and rot == 0.0 and shift == (0.0, 0.0):
        return frame
    M = cv2.getRotationMatrix2D((c[0] * w, c[1] * h), rot, s)
    M[0, 2] += shift[0]; M[1, 2] += shift[1]
    return cv2.warpAffine(frame, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=border)

def _small(frame, f):
    h, w = frame.shape[:2]
    return cv2.resize(frame, (max(8, int(w * f)), max(8, int(h * f))), interpolation=cv2.INTER_AREA)

def _up(img, h, w):
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_LINEAR)

def radial_blur(frame, amount, n=7, c=(0.5, 0.5)):
    """zoom blur. amount = extra scale at the far sample (0.15 = strong)."""
    if amount <= 0.003:
        return frame
    h, w = frame.shape[:2]
    sm = _small(frame, 0.5)
    acc = sm.astype(np.float32)
    for i in range(1, n):
        acc += warp(sm, 1 + amount * i / (n - 1), c=c)
    return _up((acc / n).astype(np.uint8), h, w)

def dir_blur(frame, length_frac, angle_deg=0.0, n=9):
    """motion blur. length_frac is a fraction of the frame width."""
    h, w = frame.shape[:2]
    L = length_frac * w * 0.5
    if L < 1.5:
        return frame
    sm = _small(frame, 0.5)
    sh, sw = sm.shape[:2]
    a = math.radians(angle_deg); dx, dy = math.cos(a), math.sin(a)
    acc = np.zeros(sm.shape, np.float32)
    for i in range(n):
        k = (i / (n - 1) - 0.5) * L
        M = np.float32([[1, 0, dx * k], [0, 1, dy * k]])
        acc += cv2.warpAffine(sm, M, (sw, sh), borderMode=cv2.BORDER_REFLECT)
    return _up((acc / n).astype(np.uint8), h, w)

def flash(frame, color_bgr, alpha):
    if alpha <= 0.01:
        return frame
    layer = np.empty_like(frame); layer[:] = color_bgr
    return cv2.addWeighted(frame, 1 - alpha, layer, alpha, 0)

def chroma(frame, px):
    px = int(round(px))
    if px < 1:
        return frame
    b, g, r = cv2.split(frame)
    b = np.roll(b, px, axis=1); r = np.roll(r, -px, axis=1)
    return cv2.merge([b, g, r])

def glitch(frame, amt, rng):
    """horizontal slice displacement + RGB split + a few colour blocks. amt 0..1"""
    if amt <= 0.02:
        return frame
    h, w = frame.shape[:2]
    out = chroma(frame, amt * 0.012 * w)
    for _ in range(int(2 + amt * 9)):
        y = rng.randrange(0, h - 4); hh = rng.randrange(4, max(6, int(h * 0.08 * (0.4 + amt))))
        dx = int(rng.uniform(-1, 1) * amt * 0.10 * w)
        out[y:y + hh] = np.roll(out[y:y + hh], dx, axis=1)
    for _ in range(int(amt * 6)):
        bw = rng.randrange(int(w * 0.02), int(w * 0.10)); bh = rng.randrange(int(h * 0.01), int(h * 0.05))
        x = rng.randrange(0, w - bw); y = rng.randrange(0, h - bh)
        out[y:y + bh, x:x + bw] = [rng.randrange(0, 255) for _ in range(3)]
    return out

def shake_offset(amp_px, rng):
    return (rng.uniform(-1, 1) * amp_px, rng.uniform(-1, 1) * amp_px)

# ------------------------------------------------------------------ grading
def _lut(gain, gamma, lift):
    x = np.arange(256) / 255.0
    return (np.clip((x ** gamma) * gain + lift / 255.0, 0, 1) * 255).astype(np.uint8)

# (gain, gamma, lift) per channel, saturation, vignette strength.
GRADES = {
    "neutral": dict(b=(1.0, 1.0, 0), g=(1.0, 1.0, 0), r=(1.0, 1.0, 0), sat=1.08, vig=0.38),
    "red":     dict(b=(0.72, 1.15, 0), g=(0.80, 1.12, 0), r=(1.18, 0.88, 8), sat=1.30, vig=0.55),
    "purple":  dict(b=(1.14, 0.90, 16), g=(0.78, 1.18, 0), r=(1.03, 1.0, 12), sat=1.32, vig=0.50),
    "magenta": dict(b=(1.10, 0.95, 10), g=(0.62, 1.25, 0), r=(1.18, 0.92, 8), sat=1.45, vig=0.42),
    "cyan":    dict(b=(1.12, 0.95, 8), g=(1.05, 1.0, 4), r=(0.78, 1.20, 0), sat=1.35, vig=0.42),
    "blue":    dict(b=(1.18, 0.92, 10), g=(0.95, 1.05, 0), r=(0.78, 1.15, 0), sat=1.25, vig=0.48),
    "gold":    dict(b=(0.70, 1.2, 0), g=(0.98, 1.0, 0), r=(1.15, 0.9, 6), sat=1.25, vig=0.45),
}
_LUTS = {k: tuple(_lut(*v[c]) for c in ("b", "g", "r")) for k, v in GRADES.items()}
_VIG = {}

def vignette_mask(h, w, strength):
    key = (h, w, round(strength, 2))
    if key not in _VIG:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
        m = 1 - strength * np.clip((d - 0.35) / 0.65, 0, 1) ** 1.6
        _VIG[key] = np.dstack([m] * 3).astype(np.float32)
    return _VIG[key]

GRADE_STRENGTH = 0.22   # measured: the reference keeps the game's own colours (R/B about 1.0, saturation 111 -> 139 of 255); the palette is only a light tint

def grade(frame, name, vig=True):
    g = GRADES[name]; lb, lg, lr = _LUTS[name]; s = GRADE_STRENGTH
    b, gg, r = cv2.split(frame)
    out = cv2.merge([cv2.LUT(b, lb), cv2.LUT(gg, lg), cv2.LUT(r, lr)])
    out = cv2.addWeighted(out, s, frame, 1.0 - s, 0)
    sat = 1.0 + (g["sat"] - 1.0) * s
    if abs(sat - 1.0) > 0.01:
        hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV)
        hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=sat)
        out = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    if vig and g["vig"] > 0:
        h, w = out.shape[:2]
        out = (out.astype(np.float32) * vignette_mask(h, w, g["vig"] * 0.6)).astype(np.uint8)
    return out

# ---- per-shot stylised LOOKS seen in the reference shorts: whole frame re-coloured (purple / red / magenta / mono / pink wash), a different one shot to shot
LOOKS = {  # (shadow, mid, highlight) RGB, amount
    "purple":  (((10, 0, 34), (112, 28, 214), (240, 205, 255)), 0.74),
    "red":     (((24, 0, 4), (206, 16, 30), (255, 200, 186)), 0.74),
    "magenta": (((30, 0, 40), (224, 28, 166), (255, 214, 246)), 0.68),
    "ice":     (((6, 8, 36), (84, 96, 214), (228, 238, 255)), 0.62),
    "mono":    (((0, 0, 0), (112, 110, 118), (255, 255, 255)), 0.96),
    "wash":    (((70, 20, 58), (222, 128, 186), (255, 250, 255)), 0.60),
    "dark":    (((3, 1, 12), (76, 52, 112), (226, 214, 236)), 0.42),
    "vivid":   (((0, 0, 0), (128, 128, 128), (255, 255, 255)), 0.0),
}
def _grad(stops):
    x = np.arange(256) / 255.0
    lut = np.zeros((256, 1, 3), np.uint8)
    for c in range(3):
        lut[:, 0, 2 - c] = np.interp(x, [0, 0.45, 1], [s[c] for s in stops]).astype(np.uint8)
    return lut
_GRAD = {k: _grad(v[0]) for k, v in LOOKS.items()}
_SCURVE = (np.clip((lambda x: x * x * (3 - 2 * x))(np.arange(256) / 255.0) * 0.55 + np.arange(256) / 255.0 * 0.45, 0, 1) * 255).astype(np.uint8)

def look(frame, name, vig=0.6):
    name = name if name in LOOKS else "purple"
    f = cv2.LUT(frame, _SCURVE)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=1.35 if name != "dark" else 0.9); f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    k = LOOKS[name][1]
    if k > 0:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        g = cv2.convertScaleAbs(g, alpha=1.22, beta=4)
        col = cv2.LUT(cv2.merge([g, g, g]), _GRAD[name])
        f = cv2.addWeighted(col, k, f, 1 - k, 0)
    if vig > 0:
        h, w = f.shape[:2]
        f = (f.astype(np.float32) * vignette_mask(h, w, vig)).astype(np.uint8)
    return f

def sparkles(frame, t, seed, n=26):
    """drifting white pixel sparkles / plus shapes, as on the hero shots of the reference"""
    h, w = frame.shape[:2]; r = np.random.default_rng(seed)
    P = r.random((n, 4))
    for i, (x, y, s, ph) in enumerate(P):
        cx = int((x + 0.03 * math.sin(t * 2 + ph * 6)) * w); cy = int(((y - t * (0.04 + 0.08 * s)) % 1.0) * h)
        a = max(2, int((0.004 + 0.008 * s * s) * w)); b = int(150 + 105 * abs(math.sin(t * 6 + ph * 9)))
        cv2.rectangle(frame, (cx - a // 2, cy - a // 2), (cx + a // 2, cy + a // 2), (b, b, b), -1)
        if i % 5 == 0:
            cv2.rectangle(frame, (cx - 2 * a, cy - a // 4), (cx + 2 * a, cy + a // 4), (b, b, b), -1)
            cv2.rectangle(frame, (cx - a // 4, cy - 2 * a), (cx + a // 4, cy + 2 * a), (b, b, b), -1)
    return frame

def sat_boost(frame, a):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV); hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=a)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def bloom(frame, strength=0.35, thresh=190):
    h, w = frame.shape[:2]
    sm = _small(frame, 0.25)
    gray = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    mask = (gray > thresh).astype(np.uint8)
    glow = cv2.bitwise_and(sm, sm, mask=mask)
    glow = cv2.GaussianBlur(glow, (0, 0), max(3, w * 0.012))
    return cv2.addWeighted(frame, 1.0, _up(glow, h, w), strength, 0)

# ------------------------------------------------------------------ text
_FONTS = {}
def get_font(role, px):
    key = (role, int(px))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(font_path(role), int(px))
    return _FONTS[key]

def text_width(text, f, spacing=0):
    return sum(f.getlength(ch) for ch in text) + spacing * max(0, len(text) - 1)

def _draw_line(draw, xy, text, f, fill, spacing, anchor="ls"):
    x, y = xy
    if spacing == 0:
        draw.text((x, y), text, font=f, fill=fill, anchor=anchor); return
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill, anchor=anchor)
        x += f.getlength(ch) + spacing

def layer_pad(role, px, stroke_px=0, glow_px=0, shear=0.0):
    f = get_font(role, px); asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.02)
    return int(max(glow_px * 3, stroke_px * 2, 6) + (shear * lh if shear else 0))

def text_layer(lines, role, px, fill, stroke_rgb=(0, 0, 0), stroke_px=0, glow_rgb=None, glow_px=0, glow_gain=1.0,
               shear=0.0, spacing=0, shadow=None):
    """-> RGBA uint8 (tight crop + padding). lines: list[str]."""
    f = get_font(role, px)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.02)
    widths = [text_width(t, f, spacing) for t in lines]
    pad = int(max(glow_px * 3, stroke_px * 2, 6) + (shear * lh if shear else 0))
    W = int(max(widths) + pad * 2 + 4); H = int(lh * len(lines) + pad * 2)
    mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
    for i, t in enumerate(lines):
        x = pad + (max(widths) - widths[i]) / 2
        _draw_line(d, (x, pad + asc + i * lh), t, f, 255, spacing)
    m = np.array(mask)
    if shear:
        M = np.float32([[1, -shear, shear * H * 0.5], [0, 1, 0]])
        m = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
    layers = np.zeros((H, W, 4), np.float32)
    def put(rgb, a):
        a = np.clip(a, 0, 1)[..., None]
        col = np.array(rgb, np.float32)[None, None, :]
        layers[..., :3] = layers[..., :3] * (1 - a) + col * a
        layers[..., 3:4] = layers[..., 3:4] + a * (1 - layers[..., 3:4])
    if shadow:
        off, rgb, op = shadow
        M = np.float32([[1, 0, off], [0, 1, off]])
        sh = cv2.warpAffine(m, M, (W, H)).astype(np.float32) / 255
        sh = cv2.GaussianBlur(sh, (0, 0), max(1.0, off * 0.6)) * op
        put(rgb, sh)
    if glow_rgb is not None and glow_px > 0:
        g = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), glow_px)
        put(glow_rgb, np.clip(g * 2.2 * glow_gain, 0, 1))
    if stroke_px > 0:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (stroke_px * 2 + 1, stroke_px * 2 + 1))
        put(stroke_rgb, cv2.dilate(m, k).astype(np.float32) / 255)
    put(fill, m.astype(np.float32) / 255)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.clip(layers[..., :3], 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(layers[..., 3] * 255, 0, 255).astype(np.uint8)
    return out

def overlay(frame, rgba, cx, cy, scale=1.0, opacity=1.0):
    """alpha-composite an RGBA(R,G,B,A) layer onto a BGR frame centred at (cx,cy)."""
    if opacity <= 0.01:
        return
    if abs(scale - 1.0) > 0.005:
        rgba = cv2.resize(rgba, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]; H, W = frame.shape[:2]
    x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2))
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    sub = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = (sub[..., 3:4].astype(np.float32) / 255.0) * opacity
    src = sub[..., [2, 1, 0]].astype(np.float32)
    roi = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = (roi * (1 - a) + src * a).astype(np.uint8)

# ------------------------------------------------------------------ hook bar
def split_hook(text):
    words = text.split()
    if len(text) <= 22 or len(words) < 3:
        return [text]
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        sc = abs(len(a) - len(b))
        if best is None or sc < best[0]:
            best = (sc, [a, b])
    return best[1]

def hook_bar(W, hbar, text, role="hook"):
    """white bar, heavy black caps. Measured on the reference: the text is scaled to FILL ~93% of the width on one line, so the bar height follows the
    text size (short hook = big, tall bar ~0.15 W; long hook = smaller, ~0.075 W bar). Only a hook that would need a font below ~0.06 W wraps to two lines.
    role picks the font (the reference changes the heavy font from short to short; POV hooks use a pixel font). returns BGR image (height depends on text)."""
    t = text.upper() if role != "pixel" else text; lo, hi = int(0.070 * W), int(0.125 * W)
    f = get_font(role, hi); w_hi = text_width(t, f)
    px = int(min(hi, max(8, hi * (0.93 * W) / max(1, w_hi))))   # px that makes the line fill 93% of the width, capped at 0.125 W
    lines = [t]
    if px < lo and len(t.split()) > 1:
        words = t.split(); best = None
        for i in range(1, len(words)):
            a_, b_ = " ".join(words[:i]), " ".join(words[i:]); sc = abs(len(a_) - len(b_))
            if best is None or sc < best[0]:
                best = (sc, [a_, b_])
        lines = best[1]; px = int(0.085 * W)
        while px > 10:
            f = get_font(role, px)
            if max(text_width(x, f) for x in lines) <= W * 0.93:
                break
            px -= 2
    else:
        px = max(px, 10); f = get_font(role, px)
    if len(lines) == 1:
        H = int(min(0.165 * W, max(0.074 * W, px * 1.28)))
    else:
        H = int(px * 0.30 + len(lines) * px * 1.06)
    img = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    if len(lines) == 1:
        d.text((W / 2, H * 0.53), lines[0], font=f, fill=(8, 8, 8), anchor="mm")
    else:
        for k, ln in enumerate(lines):
            d.text((W / 2, H * 0.15 + px * 1.06 * (k + 0.5)), ln, font=f, fill=(8, 8, 8), anchor="mm")
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

def draw_hook(frame, bar, y_off):
    """paste bar with its top at -y_off (slides up while exiting)."""
    h = bar.shape[0]; H = frame.shape[0]
    y0 = int(round(-y_off)); ya = max(0, y0); yb = min(H, y0 + h)
    if yb > ya:
        frame[ya:yb] = bar[ya - y0:yb - y0]
