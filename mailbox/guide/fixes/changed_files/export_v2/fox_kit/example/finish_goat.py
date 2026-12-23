"""assemble: frames (540x960; f_ = 30 fps, h_ = real half frames) -> 1080x1920 60 fps with captions, HUD, sfx"""
import sys, os, json, subprocess, math, random, re, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/export_v2/shorts_export/scripts"); import captions60 as C; C.MAXW = .74   # keep captions off the button column
FR, OUT = sys.argv[1], sys.argv[2]; PREV = len(sys.argv) > 3; W, H = 1080, 1920; VO = "/home/claude/export_v2/shorts_export/SLUG_vo"; P = json.load(open("/home/claude/fox_kit/plan_goat.json")); ORD, SH, N = P["order"], P["shots"], P["N"]; D = N / 30; n60 = 2 * N; tmp = "/home/claude/fox_kit/tmp60g"; os.makedirs(tmp, exist_ok=True)
run = lambda *a: subprocess.run([str(x) for x in a], check=True); WD = json.load(open(VO + "/words.json")); cv2.setNumThreads(2)
start = {n: (SH[n][0] - 1) * 2 for n in ORD}; t_of = {n: start[n] / 60 for n in ORD}
# ---- 1) 60 fps source: real half frames where rendered, motion interpolation elsewhere
if not PREV:
    for n in ORD:
        a, b = SH[n]; cnt = b - a + 1; clip = f"{tmp}/{n}.mkv"
        if os.path.exists(f"{FR}/h_{a:04d}.jpg"):
            L = f"{tmp}/{n}.txt"; open(L, "w").write("".join(f"file '{FR}/{k}_{f:04d}.jpg'\nduration 0.0166667\n" for f in range(a, b + 1) for k in "fh")); run("ffmpeg", "-y", "-loglevel", "error", "-r", 60, "-f", "concat", "-safe", 0, "-i", L, "-frames:v", 2 * cnt, "-r", 60, "-c:v", "libx264", "-crf", 6, "-preset", "ultrafast", "-pix_fmt", "yuv444p", clip)
        else: run("ffmpeg", "-y", "-loglevel", "error", "-framerate", 30, "-start_number", a, "-i", f"{FR}/f_%04d.jpg", "-frames:v", cnt, "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop=4", "-frames:v", 2 * cnt, "-c:v", "libx264", "-crf", 6, "-preset", "ultrafast", "-pix_fmt", "yuv444p", clip)
def reader():
    if PREV:
        fs = sorted(int(os.path.basename(x)[2:6]) for x in glob.glob(FR + "/f_*.jpg"))
        for i in range(n60):
            f = i // 2 + 1; g = max([q for q in fs if q <= f] or [fs[0]]); yield cv2.imread(f"{FR}/f_{g:04d}.jpg")
        return
    for n in ORD:
        c = cv2.VideoCapture(f"{tmp}/{n}.mkv"); last = None; want = 2 * (SH[n][1] - SH[n][0] + 1)
        for _ in range(want):
            ok, im = c.read(); last = im if ok else last; yield last
# ---- 2) text
FT = C.FONTS[0]
def font(sz): f = ImageFont.truetype(FT, sz); f.set_variation_by_name("ExtraBold"); return f
def sticker(txt, sz, fill, stroke=None, rot=0, grad=None):
    f = font(sz); sw = stroke or int(sz * .14); w = int(f.getlength(txt)) + 2 * sw + 30; h = int(sz * 1.35) + 2 * sw; im = Image.new("RGBA", (w, h), (0,) * 4); d = ImageDraw.Draw(im); d.text((w / 2 + 3, h / 2 + sz * .06), txt, font=f, anchor="mm", fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170)); d.text((w / 2, h / 2), txt, font=f, anchor="mm", fill=fill, stroke_width=sw, stroke_fill=(12, 10, 20, 255)); return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im
spr = Image.open("/home/claude/fox_kit/sneaker.png").convert("RGBA"); spr = spr.crop(spr.getbbox())
def shoe(w): return spr.resize((w, int(spr.height * w / spr.width)), Image.LANCZOS)
cache = {}
def chip(n):
    if n not in cache:
        t = sticker(str(n), 118, (255, 255, 255, 255)); s = shoe(150); w = t.width + s.width + 6; im = Image.new("RGBA", (w, max(t.height, s.height + 20)), (0,) * 4); g = Image.new("RGBA", s.size, (12, 10, 20, 255)); g.putalpha(s.getchannel("A"))
        for dx, dy in ((-6, 0), (6, 0), (0, -6), (0, 6), (5, 5), (-5, -5), (5, -5), (-5, 5)): im.alpha_composite(g, (8 + dx if dx > -8 else 0, (im.height - s.height) // 2 + dy))
        im.alpha_composite(s, (8, (im.height - s.height) // 2)); im.alpha_composite(t, (s.width + 6, (im.height - t.height) // 2)); cache[n] = im
    return cache[n]
def bubble():
    im = Image.new("RGBA", (470, 420), (0,) * 4); d = ImageDraw.Draw(im)
    for c, k in (((12, 10, 20, 255), 9), ((255, 255, 255, 255), 0)):
        for x, y, r in ((150, 150, 100), (240, 120, 105), (325, 160, 95), (235, 190, 115), (140, 200, 80), (330, 205, 80), (150, 330, 26), (112, 385, 15)): d.ellipse((x - r - k, y - r - k, x + r + k, y + r + k), fill=c)
    s = shoe(230); im.alpha_composite(s, (120, 105)); return im
HOOK = [sticker("BURNED 30 TIMES?!", 88, (255, 226, 40, 255), rot=3)]; TALL = sticker("43 FEET TALL", 104, (255, 255, 255, 255)); PLAN = sticker("THE PLAN", 104, (120, 220, 255, 255), rot=-3); LIVE = sticker("LIVE", 100, (255, 255, 255, 255)); WHY = sticker("1976", 104, (255, 255, 255, 255)); Y05 = sticker("2005", 104, (255, 255, 255, 255)); Y10 = sticker("2010", 104, (255, 255, 255, 255)); Y23 = sticker("2023", 104, (255, 255, 255, 255)); Y66 = sticker("1966", 104, (255, 255, 255, 255))
def flamepic(w):
    im = Image.new("RGBA", (w * 4, w * 5), (0,) * 4); d = ImageDraw.Draw(im); 
    def drop(cx, by, r, h, c): d.ellipse((cx - r, by - 2 * r, cx + r, by), fill=c); d.polygon([(cx - r * .97, by - r * 1.25), (cx + r * .15, by - h), (cx + r * .97, by - r * 1.25)], fill=c)
    W_ = w * 4; B_ = w * 5; drop(W_ / 2, B_ - 10, W_ * .47, B_ * .97, (12, 10, 20, 255)); drop(W_ / 2, B_ - 40, W_ * .39, B_ * .84, (255, 92, 20, 255)); drop(W_ / 2, B_ - 52, W_ * .22, B_ * .48, (255, 214, 60, 255)); return im.resize((w, int(w * 1.25)), Image.LANCZOS)
FLM = flamepic(104)
def pop(q, d=.16): return 0 if q < 0 else (1.0 if q > d * 1.7 else 1 + .28 * math.sin(min(1, q / d) * math.pi) - (1 - min(1, q / (d * .5))) * 1.0)
def paste(im, st, cx, cy, sc=1., rot=0):
    if sc <= .02: return
    s = st if abs(sc - 1) < .004 else st.resize((max(1, int(st.width * sc)), max(1, int(st.height * sc))), Image.BILINEAR); s = s.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else s; im.alpha_composite(s, (max(0, int(cx - s.width / 2)), max(0, int(cy - s.height / 2))))
T30 = [14.30 + 1.72 * (i / 29) ** .80 for i in range(30)]; cch = {}
def chip2(n):
    if n not in cch: t = sticker(str(n), 170, (255, 226, 40, 255)); im = Image.new("RGBA", (t.width + 116, max(t.height, 140)), (0,) * 4); im.alpha_composite(FLM, (4, (im.height - FLM.height) // 2 - 6)); im.alpha_composite(t, (106, (im.height - t.height) // 2)); cch[n] = im
    return cch[n]
HUDY = 330   # 2026-12-23: was 215. Clears the app bar and survives the 3:4 crop of the Instagram grid (cuts y < 240)
def tag(im, st, a, b, t, y=HUDY):
    if a <= t < b: paste(im, st, 540, y, pop(t - a, .16))
def hud(im, t):
    if t < t_of["S1b"]: paste(im, HOOK[0], 540, HUDY + 6 * math.sin(t * 9), 1.0)
    tag(im, TALL, 1.62, 2.56, t); tag(im, Y66, 3.16, 4.36, t); tag(im, WHY, 4.93, 6.0, t); tag(im, Y05, 6.70, 9.74, t); tag(im, PLAN, 9.95, 12.58, t); tag(im, Y23, 12.76, 14.10, t)
    if T30[0] <= t < t_of["S8"]: k = max(i for i, x in enumerate(T30) if x <= t); q = t - T30[k]; paste(im, chip2(k + 1), 540, HUDY, 1 + (.20 if k < 29 else .45) * math.exp(-q / .05))
    if t_of["S8b"] + .30 <= t < t_of["S9"]:
        q = t - t_of["S8b"] - .30; paste(im, LIVE, 585, HUDY, pop(q, .16))
        if int(t * 3) % 2 == 0: d = ImageDraw.Draw(im); d.ellipse((392, HUDY - 29, 456, HUDY + 35), fill=(12, 10, 20, 255)); d.ellipse((401, HUDY - 20, 447, HUDY + 26), fill=(255, 40, 40, 255))
    if t >= 21.16: paste(im, HOOK[0], 540, HUDY + 6 * math.sin((t - D) * 9), pop(t - 21.16, .16))
sw, _ = C.word_times(VO); CH = C.chunks(sw, 360); C.YELLOW = (255, 222, 30, 255); cc = {}
def caption(im, t):
    for k, ch in enumerate(CH):
        s, e = ch[0]["s"] - .03, min(ch[-1]["e"] + .30, CH[k + 1][0]["s"] - .03 if k + 1 < len(CH) else 99)
        if s <= t < e:
            act = max([i for i, x in enumerate(ch) if x["s"] - .02 <= t] or [0])
            if (k, act) not in cc:
                a = C.draw_chunk(W, H, ch, act, .92); bb = a.getbbox(); cc[(k, act)] = a.crop(bb)
            st = cc[(k, act)]; q = t - s; paste(im, st, 540, CAPY(t), 1 + .16 * math.exp(-q / .035)); return
YS = dict(S1=1560, S1b=1560, S2=1590, S3=1560, S4=1560, S4b=1545, S5=1560, S5b=1600, S6=1590, S7=1480, S8=1580, S8b=1540, S9=1590)
def CAPY(t):
    n = [k for k in ORD if t_of[k] <= t + 1e-6][-1]; return min(YS.get(n, 1340), 1340)   # 2026-12-23: never lower, the channel name and title sit below about y 1460
# ---- 3) sound (all synthesised here; no music)
SR = 48000; A = np.zeros(int((D + .5) * SR)); rnd = np.random.default_rng(3)
def add(x, t, g): i = max(0, int(t * SR)); m = min(len(x), len(A) - i); A[i:i + m] += x[:m] * g
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def bp(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(F, len(x))
def noise(d): return rnd.normal(size=int(d * SR))
def whoosh(d=.32, lo=500, hi=5200): n = int(d * SR); x = bp(noise(d), lo, hi); w = np.sin(np.linspace(0, np.pi, n)) ** 2; x = x * w; return x / np.abs(x).max()
def thud(f=95, d=.16): n = int(d * 3 * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * (f * t + f * .5 * .03 * (1 - np.exp(-t / .03)))) * env(n, .002, d / 3) + .25 * bp(noise(d * 3), 300, 2600) * env(n, .001, .018); return x / np.abs(x).max()
def popf(f=520, d=.09): n = int(d * 3 * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t / .02))) / SR) * env(n, .002, d / 3); return x / np.abs(x).max()
def squeak(f=1500, d=.13): n = int(d * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(np.pi * t / d))) / SR) * np.sin(np.pi * t / d) ** .6; return x + .3 * np.sign(x) * np.abs(x) ** 2
def click(): n = int(.05 * SR); x = bp(noise(.05), 1500, 9000) * env(n, .0005, .004); return x / np.abs(x).max()
def creak(d=.34): n = int(d * SR); t = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * np.cumsum(70 + 60 * t / d + 14 * np.sin(2 * np.pi * 7 * t)) / SR)); x = bp(x, 500, 2600) * np.sin(np.pi * t / d); return x / np.abs(x).max()
def gasp(): n = int(.42 * SR); t = np.arange(n) / SR; x = bp(noise(.42), 700, 4200) * np.minimum(1, t / .28) ** 2 * np.exp(-np.maximum(0, t - .30) / .03); return x / np.abs(x).max()
def crackle(d, g=1.): n = int(d * SR); x = bp(noise(d), 90, 700) * .30; k = rnd.integers(0, n - 400, int(d * 46)); y = np.zeros(n); [y.__setitem__(slice(a, a + 260), y[a:a + 260] + rnd.normal(size=260) * np.exp(-np.arange(260) / 40) * rnd.uniform(.2, 1)) for a in k]; x = x / np.abs(x).max() * .55 + bp(y, 900, 9000); e = np.minimum(1, np.arange(n) / (SR * .05)) * np.minimum(1, np.arange(n)[::-1] / (SR * .15)); return x / np.abs(x).max() * e * g
def fwoosh(d=.6): n = int(d * SR); t = np.arange(n) / SR; x = bp(noise(d), 60, 1600) * np.minimum(1, t / .05) * np.exp(-np.maximum(0, t - .08) / .20); return x / np.abs(x).max()
def engine(d=.5): n = int(d * SR); t = np.arange(n) / SR; f = 70 + 110 * t / d; x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .4 * noise(d)[:n]; x = bp(x, 80, 1500) * (t / d) ** 1.5; return x / np.abs(x).max()
def crash(): n = int(.7 * SR); x = bp(noise(.7), 200, 7000) * env(n, .001, .10) + 1.2 * np.sin(2 * np.pi * 70 * np.arange(n) / SR) * env(n, .001, .09); return x / np.abs(x).max()
def rotor(d): n = int(d * SR); t = np.arange(n) / SR; x = bp(noise(d), 70, 900) * (.25 + .75 * (np.sin(2 * np.pi * 13.5 * t) > .3)); return x / np.abs(x).max() * np.minimum(1, t / .2) * np.minimum(1, (d - t) / .15)
def caw(f=880, d=.20): n = int(d * SR); t = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 - .25 * t / d) + 60 * np.sin(2 * np.pi * 55 * t)) / SR)); x = bp(x + .5 * noise(d)[:n], 700, 3600) * np.sin(np.pi * t / d) ** .5; return x / np.abs(x).max()
def beep(): n = int(.10 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 1760 * t) * np.minimum(1, t / .004) * np.minimum(1, (.10 - t) / .01)
A += bp(noise(D + .5)[:len(A)], 160, 900) * .010 * (1 + .5 * np.sin(2 * np.pi * .21 * np.arange(len(A)) / SR))          # winter wind
G = .16
for n in ("S1b", "S3", "S4", "S4b", "S5", "S5b", "S6", "S7", "S8b", "S9"): add(whoosh(), t_of[n] - .14, G * .7)
add(thud(52, .55), 1.62, G * 2.2); add(fwoosh(), 3.08, G * 2.6); add(crackle(1.15), 3.12, G * 1.3); add(thud(70, .2), 3.92, G * 1.2)
add(popf(420, .10), 4.40, G * 1.1); add(engine(.45), 4.48, G * 1.0); add(crash(), 4.93, G * 2.8); add(thud(62, .25), 5.62, G * 1.0)
add(whoosh(.55, 900, 8000), 6.10, G * 1.0); add(thud(170, .10), 6.70, G * 1.8); add(fwoosh(.5), 6.80, G * 2.0); add(crackle(.62), 6.85, G * 1.1); add(crackle(2.3, .35), 7.45, G * 1.0); add(popf(560, .12), 8.40, G * 1.4)
for k in range(5): add(thud(150, .05), 8.72 + .39 * k * .5, G * .35)
add(whoosh(.7, 300, 2600), 9.70, G * .5); add(click(), 10.42, G * 1.6); add(creak(.30), 10.70, G * .7); add(rotor(2.75), 9.85, G * .55); add(rotor(1.05), 11.60, G * .7)
for k, x in enumerate((12.72, 12.86, 13.05, 13.30, 13.52, 13.78, 13.98)): add(caw((880, 760, 960, 820, 900, 700, 860)[k]), x, G * (.8 if k < 2 else .38))
for k in range(22): add(thud(300 + 40 * (k % 4), .025), 12.85 + .06 * k, G * .22)
for i, x in enumerate(T30): add(popf(380 + 22 * i, .05), x, G * (.62 if i < 29 else 1.3)); (add(fwoosh(.28), x, G * .55) if i % 3 == 0 else None)
add(thud(50, .6), T30[-1], G * 2.4); add(crackle(1.7, .6), 14.75, G * .9); add(popf(420, .10), 16.62, G * .9)
for x in (17.18, 17.32): add(thud(90, .14), x, G * 1.6)
for x in (17.96, 18.22): add(thud(140, .12), x, G * 1.7); add(whoosh(.16, 900, 7000), x - .05, G * .5)
add(bp(engine(.34)[::-1], 300, 2400), 18.68, G * .5); add(click(), 19.02, G * 1.8)
for x in (19.10, 19.43, 19.76): add(beep(), x, G * .30)
add(popf(900, .05), 21.05, G * .5)
v = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", VO + "/vo.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout; v = np.frombuffer(v, np.float32); m = min(len(v), len(A)); duck = np.ones(len(A)); e = np.convolve(np.abs(v[:m]), np.ones(2400) / 2400, "same"); duck[:m] = 1 - .45 * np.clip(e / .05, 0, 1); A = A * duck; A[:m] += v[:m]; A = np.tanh(A * 1.05) / 1.05; A = A[:int(D * SR)]; A[-900:] *= np.linspace(1, .0, 900)
import wave; w = wave.open(f"{tmp}/a.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(A, -1, 1) * 32700).astype(np.int16).tobytes()); w.close()
r = subprocess.run(["ffmpeg", "-nostats", "-i", f"{tmp}/a.wav", "-af", "loudnorm=I=-15:TP=-1.6:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex("{"):]); print("raw loudness", j["input_i"], "tp", j["input_tp"])
run("ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/a.wav", "-af", f"loudnorm=I=-15:TP=-1.6:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},aresample=48000", f"{tmp}/a2.wav")
# ---- 4) picture
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-framerate", "60", "-i", "-", "-i", f"{tmp}/a2.wav", "-vf", "eq=contrast=1.07:saturation=1.30:gamma=1.02,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{D:.4f}", OUT], stdin=subprocess.PIPE)
WHIP = {"S3": 1, "S4": -1, "S4b": -1, "S5": 1, "S6": 1, "S8b": -1}; cuts = [(start[n], n) for n in ORD]; SMASH = {1.62: .07, 3.12: .09, 4.93: .12, 6.70: .07, 13.16: .05, 16.02: .09, 19.02: .05}
lut = None
for i, im in enumerate(reader()):
    t = i / 60; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; bl = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.45, bl, -.45, 0)
    sm = cv2.resize(im, (180, 320), interpolation=cv2.INTER_AREA); hot = cv2.GaussianBlur(np.clip((sm.astype(np.float32) - 205) * 1.5, 0, 255).astype(np.uint8), (0, 0), 5); im = cv2.addWeighted(im, 1, cv2.resize(hot, (W, H), interpolation=cv2.INTER_LINEAR), .55, 0)
    z = 1 + sum(a * math.exp(-(t - q) / .10) for q, a in SMASH.items() if t >= q)
    if z > 1.003: im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    for st, n in cuts:
        if n in WHIP and st > 0 and -4 <= i - st < 5:
            k = (4 + (i - st) + 1) / 5 if i < st else (5 - (i - st)) / 5; s = WHIP[n]; dx = (-1 if i < st else 1) * s * W * .40 * k ** 2; im = cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT); im = cv2.blur(im, (max(3, int(150 * k)), 1))
    pi_ = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA"); hud(pi_, t); caption(pi_, t); enc.stdin.write(cv2.cvtColor(np.asarray(pi_)[:, :, :3], cv2.COLOR_RGB2BGR).tobytes())
enc.stdin.close(); enc.wait(); print("WROTE", OUT, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=width,height,nb_frames,r_frame_rate", "-of", "csv=p=0", OUT], capture_output=True, text=True).stdout)
