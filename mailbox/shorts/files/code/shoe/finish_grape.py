"""assemble: frames (540x960; f_ = 30 fps, h_ = real half frames) -> 1080x1920 60 fps with captions, HUD, sfx"""
import sys, os, json, subprocess, math, random, re, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/export_v2/shorts_export/scripts"); import captions60 as C
FR, OUT = sys.argv[1], sys.argv[2]; PREV = len(sys.argv) > 3; W, H = 1080, 1920; VO = "/home/claude/export_v2/shorts_export/grape_vo"; P = json.load(open("/home/claude/shoe/plan_grape.json")); ORD, SH, N = P["order"], P["shots"], P["N"]; D = N / 30; n60 = 2 * N; tmp = "/home/claude/shoe/tmp60r"; os.makedirs(tmp, exist_ok=True)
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
spr = Image.open("/home/claude/shoe/sneaker.png").convert("RGBA"); spr = spr.crop(spr.getbbox())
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
HOOK = [sticker("12 GRAPES?!", 128, (255, 226, 40, 255), rot=3)]; WHITE = (255, 255, 255, 255)
SPAIN = sticker("SPAIN", 118, WHITE); PHIL = sticker("PHILIPPINES", 104, WHITE); COLO = sticker("COLOMBIA", 112, WHITE); DENM = sticker("DENMARK", 112, WHITE); TOO = sticker("TOO MANY", 118, (170, 240, 70, 255), rot=-3); ALL_ = sticker("DO IT ALL", 118, (255, 226, 40, 255), rot=-3)
def grapepic(w):
    im = Image.new("RGBA", (w * 4, w * 5), (0,) * 4); d = ImageDraw.Draw(im); W_, H_ = w * 4, w * 5; d.ellipse((W_ * .04, H_ * .14, W_ * .96, H_ * .99), fill=(12, 10, 20, 255)); d.rounded_rectangle((W_ * .42, H_ * .02, W_ * .60, H_ * .26), 20, fill=(12, 10, 20, 255)); d.rounded_rectangle((W_ * .46, H_ * .06, W_ * .56, H_ * .26), 12, fill=(150, 95, 45, 255)); d.ellipse((W_ * .11, H_ * .20, W_ * .89, H_ * .935), fill=(128, 200, 50, 255)); d.ellipse((W_ * .22, H_ * .27, W_ * .52, H_ * .52), fill=(205, 245, 130, 255)); return im.resize((w, int(w * 1.25)), Image.LANCZOS)
FLM = grapepic(104)
def pop(q, d=.16): return 0 if q < 0 else (1.0 if q > d * 1.7 else 1 + .28 * math.sin(min(1, q / d) * math.pi) - (1 - min(1, q / (d * .5))) * 1.0)
def paste(im, st, cx, cy, sc=1., rot=0):
    if sc <= .02: return
    s = st if abs(sc - 1) < .004 else st.resize((max(1, int(st.width * sc)), max(1, int(st.height * sc))), Image.BILINEAR); s = s.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else s; im.alpha_composite(s, (max(0, int(cx - s.width / 2)), max(0, int(cy - s.height / 2))))
BL = [3.80 + .137 * i for i in range(12)]; FR12 = [13.26 + .118 * i + .13 for i in range(12)]; cch = {}
def chip2(n):
    if n not in cch: t = sticker(str(n), 170, (255, 226, 40, 255)); im = Image.new("RGBA", (t.width + 116, max(t.height, 140)), (0,) * 4); im.alpha_composite(FLM, (4, (im.height - FLM.height) // 2 - 6)); im.alpha_composite(t, (106, (im.height - t.height) // 2)); cch[n] = im
    return cch[n]
def tag(im, st, a, b, t, y=215):
    if a <= t < b: paste(im, st, 540, y, pop(t - a, .16))
def cnt(im, L, a, b, t, y=240):
    if L[0] <= t < b: k = max(i for i, x in enumerate(L) if x <= t); q = t - L[k]; paste(im, chip2(k + 1), 540, y, 1 + (.20 if k < 11 else .45) * math.exp(-q / .05))
def hud(im, t):
    if t < t_of["S1b"]: paste(im, HOOK[0], 540, 205 + 6 * math.sin(t * 9), 1.0)
    cnt(im, BL, BL[0], t_of["S3"], t); tag(im, SPAIN, 5.72, 7.55, t); tag(im, TOO, 9.10, 10.45, t); tag(im, PHIL, 13.24, 15.08, t, 175); cnt(im, FR12, FR12[0], t_of["S7"], t, 345); tag(im, COLO, 15.28, 17.18, t); tag(im, DENM, 17.42, 19.08, t); tag(im, ALL_, 19.62, 20.30, t)
    if t >= 21.50: paste(im, HOOK[0], 540, 205 + 6 * math.sin((t - D) * 9), pop(t - 21.50, .16))
sw, _ = C.word_times(VO); CH = C.chunks(sw, 360); C.YELLOW = (255, 222, 30, 255); cc = {}
def caption(im, t):
    for k, ch in enumerate(CH):
        s, e = ch[0]["s"] - .03, min(ch[-1]["e"] + .30, CH[k + 1][0]["s"] - .03 if k + 1 < len(CH) else 99)
        if s <= t < e:
            act = max([i for i, x in enumerate(ch) if x["s"] - .02 <= t] or [0])
            if (k, act) not in cc:
                a = C.draw_chunk(W, H, ch, act, .92); bb = a.getbbox(); cc[(k, act)] = a.crop(bb)
            st = cc[(k, act)]; q = t - s; paste(im, st, 540, CAPY(t), 1 + .16 * math.exp(-q / .035)); return
YS = dict(S1=1545, S1b=1590, S2=1590, S2b=1600, S3=1600, S4=1590, S4b=1600, S5=1590, S6=1610, S7=1600, S8=1610, S9=1625, S10=1545)
def CAPY(t):
    n = [k for k in ORD if t_of[k] <= t + 1e-6][-1]; return min(YS.get(n, 1400), 1400)  # SAFE AREA: YouTube covers everything below y 1498 with the channel name and title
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
def bell(f=392., d=1.5, g=1.):
    n = int(d * SR); t = np.arange(n) / SR; x = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t / (d * k)) for r, a, k, p in ((.5, .55, .55, 0), (1., 1., .40, 1), (1.19, .55, .30, 2), (1.5, .35, .26, 3), (2., .60, .20, 4), (2.74, .30, .12, 5), (4.07, .18, .07, 6))); x = x * np.minimum(1, t / .002) + .25 * bp(rnd.normal(size=n), 1500, 7000) * np.exp(-t / .012); return x / np.abs(x).max() * g
def firew(g=1.): n = int(1.0 * SR); t = np.arange(n) / SR; x = bp(rnd.normal(size=n), 60, 900) * np.exp(-t / .16) + .35 * bp(rnd.normal(size=n) * (rnd.random(n) < .02), 1500, 9000) * 6 * np.exp(-np.maximum(0, t - .18) / .25) * (t > .15); return x / np.abs(x).max() * g
def rumble(d): n = int(d * SR); t = np.arange(n) / SR; x = bp(rnd.normal(size=n), 60, 700) * (.6 + .4 * np.sin(2 * np.pi * 9 * t)); return x / np.abs(x).max() * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .2)
def horn(d=.55): n = int(d * SR); t = np.arange(n) / SR; f = 330 + 120 * np.minimum(1, t / .10); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); x = bp(x, 300, 3200) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .06); return x / np.abs(x).max()
def cheer(d=1.1): n = int(d * SR); t = np.arange(n) / SR; x = bp(rnd.normal(size=n), 500, 2600) * (.7 + .3 * np.sin(2 * np.pi * 5.5 * t)) * np.minimum(1, t / .12) * np.exp(-np.maximum(0, t - .35) / .35); return x / np.abs(x).max()
A += bp(noise(D + .5)[:len(A)], 120, 700) * .006
G = .16
for n in ("S1b", "S3", "S4", "S4b", "S5", "S6", "S7", "S8", "S9", "S10"): add(whoosh(), t_of[n] - .14, G * .7)
add(squeak(1300, .09), .36, G * .3); add(squeak(1500, .09), .64, G * .3)
for k, x in enumerate((1.20, 1.62, 2.05)): add(firew(), x, G * .55)
for i in range(12): add(popf(430 + 34 * i, .05), 2.60 + .062 * i, G * .75); add(thud(150, .05), 2.62 + .062 * i, G * .45)
for i, x in enumerate(BL): add(bell(330. if i % 2 else 392., 1.1), x, G * (1.05 if i < 11 else 1.9)); add(popf(700 + 25 * i, .035), x - .01, G * .6)
for x in (5.62, 5.98, 6.42, 6.84): add(firew(), x, G * .95)
add(bell(262., 2.0), 5.60, G * 1.3); add(cheer(1.5), 6.00, G * .55)
for k in range(6): add(thud(120, .06), 5.78 + .393 * k * .75, G * .4)
add(rumble(1.35), 7.66, G * 1.0); [add(thud(190 + 40 * (k % 5), .03), 7.74 + .034 * k, G * .30) for k in range(36)]
add(rumble(1.45), 9.05, G * 1.1); [add(thud(170 + 40 * (k % 5), .03), 9.06 + .036 * k, G * .30) for k in range(36)]; add(popf(280, .14), 9.52, G * 1.8); add(squeak(1700, .08), 9.92, G * .35)
add(whoosh(.26, 700, 6000), 11.42, G * .8); add(thud(130, .08), 11.70, G * 1.0); add(gasp(), 11.76, G * .7)
for i in range(16): add(popf(620 + 60 * (i % 6), .05), 12.16 + .06 * i, G * .45)
for i, x in enumerate(FR12): add(thud(105 + 9 * i, .09), x, G * 1.2); add(popf(400 + 36 * i, .05), x, G * .8)
add(cheer(.8), 14.72, G * .4); add(rumble(2.0), 15.15, G * .45)
for k in range(14): add(thud(105, .06), 15.20 + .1496 * k, G * .75)
for x in (15.3, 15.9, 16.5): add(firew(), x, G * .6)
add(squeak(420, .16), 17.80, G * .5); add(whoosh(.4, 500, 5000), 18.02, G * 1.0); add(horn(), 18.06, G * .55); add(firew(), 18.05, G * .7)
for i in range(4): add(thud(110, .10), 18.48 + .035 * i, G * 1.0)
add(thud(52, .4), 18.48, G * 2.4); add(cheer(), 18.52, G * .7)
for k in range(5): add(thud(110, .06), 19.16 + .095 * k, G * .7)
for x in (19.58, 19.71, 19.82, 19.94, 20.04): add(thud(120, .10), x, G * 1.1)
for i in range(8): add(popf(480 + 40 * i, .04), 19.52 + .05 * i, G * .5)
add(popf(900, .05), 21.34, G * .5); add(bell(392., 1.0), 21.50, G * .5)
v = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", VO + "/vo.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout; v = np.frombuffer(v, np.float32); m = min(len(v), len(A)); duck = np.ones(len(A)); e = np.convolve(np.abs(v[:m]), np.ones(2400) / 2400, "same"); duck[:m] = 1 - .45 * np.clip(e / .05, 0, 1); A = A * duck; A[:m] += v[:m]; A = np.tanh(A * 1.05) / 1.05; A = A[:int(D * SR)]; A[-900:] *= np.linspace(1, .0, 900)
import wave; w = wave.open(f"{tmp}/a.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(A, -1, 1) * 32700).astype(np.int16).tobytes()); w.close()
r = subprocess.run(["ffmpeg", "-nostats", "-i", f"{tmp}/a.wav", "-af", "loudnorm=I=-15:TP=-1.6:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex("{"):]); print("raw loudness", j["input_i"], "tp", j["input_tp"])
run("ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/a.wav", "-af", f"loudnorm=I=-15:TP=-1.6:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},aresample=48000", f"{tmp}/a2.wav")
# ---- 4) picture
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-framerate", "60", "-i", "-", "-i", f"{tmp}/a2.wav", "-vf", "eq=contrast=1.07:saturation=1.30:gamma=1.02,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{D:.4f}", OUT], stdin=subprocess.PIPE)
WHIP = {"S3": 1, "S4": 1, "S5": -1, "S6": 1, "S7": 1, "S8": 1, "S9": -1}; cuts = [(start[n], n) for n in ORD]; SMASH = {3.80: .05, 5.307: .10, 9.52: .07, 11.76: .05, 14.69: .06, 18.48: .10, 20.04: .05}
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
