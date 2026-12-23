"""assemble: frames (540x960; f_ = 30 fps, h_ = real half frames) -> 1080x1920 60 fps with captions, HUD, sfx"""
import sys, os, json, subprocess, math, random, re, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/export_v2/shorts_export/scripts"); import captions60 as C; C.MAXW = .74   # keep captions off the button column
FR, OUT = sys.argv[1], sys.argv[2]; PREV = len(sys.argv) > 3; W, H = 1080, 1920; VO = "/home/claude/export_v2/shorts_export/SLUG_vo"; P = json.load(open("/home/claude/fox_kit/plan.json")); ORD, SH, N = P["order"], P["shots"], P["N"]; D = N / 30; n60 = 2 * N; tmp = "/home/claude/fox_kit/tmp60"; os.makedirs(tmp, exist_ok=True)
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
BUB = bubble(); HOOK = [sticker("100 SHOES?!", 150, (255, 226, 40, 255), rot=3)]; Q = sticker("?", 300, (255, 70, 60, 255)); BIG = sticker("100+", 210, (255, 226, 40, 255), rot=-4); BERL = sticker("BERLIN 2020", 92, (255, 255, 255, 255))
def pop(q, d=.16): return 0 if q < 0 else (1.0 if q > d * 1.7 else 1 + .28 * math.sin(min(1, q / d) * math.pi) - (1 - min(1, q / (d * .5))) * 1.0)
def paste(im, st, cx, cy, sc=1., rot=0):
    if sc <= .02: return
    s = st if abs(sc - 1) < .004 else st.resize((max(1, int(st.width * sc)), max(1, int(st.height * sc))), Image.BILINEAR); s = s.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else s; im.alpha_composite(s, (max(0, int(cx - s.width / 2)), max(0, int(cy - s.height / 2))))
CNT = [(2.80, 1), (3.47, 2), (4.10, 3), (4.55, 14), (5.46, 21), (5.70, 29), (6.00, 38), (6.20, 46), (6.36, 55), (6.60, 63), (6.95, 72), (7.10, 80), (7.25, 88), (7.40, 96), (7.52, "100+")]
HUDY = 330   # 2026-12-23: was 215. Clears the app bar and survives the 3:4 crop of the Instagram grid (cuts y < 240)
def hud(im, t):
    if t < t_of["S1b"]: paste(im, HOOK[0], 540, HUDY + 6 * math.sin(t * 9), 1.0)
    elif t < t_of["S2a"]: paste(im, BIG, 540, HUDY, pop(t - 1.42, .18) if t > 1.42 else 0)
    if t_of["S2a"] <= t < t_of["S4a"]:
        c = [x for x in CNT if x[0] <= t]
        if c: q = t - c[-1][0]; paste(im, chip(c[-1][1]), 540, HUDY, 1 + .24 * math.exp(-q / .05) + (.25 if c[-1][1] == "100+" else 0))
    if t_of["S4b"] + .30 <= t < t_of["S4c"]: q = t - t_of["S4b"] - .30; paste(im, Q, 800, 640, pop(q, .16) * .8, 8 * math.sin(q * 14))
    if 15.75 <= t < 16.0 and False: pass
    if t_of["S6"] + .75 <= t < t_of["S6b"]: paste(im, BIG, 540, HUDY, pop(t - t_of["S6"] - .75, .18))
    if t_of["S7"] + .22 <= t < t_of["S7b"] - .04: q = t - t_of["S7"] - .22; paste(im, BUB, 560, 420, pop(q, .18), 2.5 * math.sin(q * 8))
    if t_of["S8"] + .12 <= t < 20.42: paste(im, BERL, 540, HUDY, pop(t - t_of["S8"] - .12, .16))
    if t >= 20.42: paste(im, HOOK[0], 540, HUDY + 6 * math.sin((t - D) * 9), pop(t - 20.42, .16))
sw, _ = C.word_times(VO); CH = C.chunks(sw, 360); C.YELLOW = (255, 222, 30, 255); cc = {}
def caption(im, t):
    for k, ch in enumerate(CH):
        s, e = ch[0]["s"] - .03, min(ch[-1]["e"] + .30, CH[k + 1][0]["s"] - .03 if k + 1 < len(CH) else 99)
        if s <= t < e:
            act = max([i for i, x in enumerate(ch) if x["s"] - .02 <= t] or [0])
            if (k, act) not in cc:
                a = C.draw_chunk(W, H, ch, act, .92); bb = a.getbbox(); cc[(k, act)] = a.crop(bb)
            st = cc[(k, act)]; q = t - s; paste(im, st, 540, CAPY(t), 1 + .16 * math.exp(-q / .035)); return
YS = dict(S1=1545, S8=1595, S2a=1500, S2b=1500, S2c=1500, S2d=1440, S3=1235, S3b=1400, S4b=1330, S5b=1500, S6=1500, S7b=1500)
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
cr = np.zeros(len(A)); t = np.arange(len(A)) / SR; cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.55 * t) > .2) + .7 * np.sin(2 * np.pi * 3720 * t) * (np.sin(2 * np.pi * 23 * t) > .1) * (np.sin(2 * np.pi * 1.1 * t + 1) > .35); A += bp(cr, 2500, 6500) * .0075 + bp(noise(D + .5)[:len(A)], 60, 420) * .010
G = .16
for n in ("S1b", "S2a", "S2b", "S2c", "S2d", "S3", "S4a", "S4c", "S5", "S6", "S7"): add(whoosh(), t_of[n] - .14, G * .75)
add(thud(58, .5), 1.42, G * 2.2); add(squeak(1250, .10), .12, G * .35); add(squeak(1500, .10), .50, G * .3)
for x in (2.80, 3.47, 4.10): add(popf(640), x, G * 1.1); add(whoosh(.18, 900, 8000), x - .06, G * .6)
add(thud(150, .10), 4.12, G * 1.2)
for k in range(5): add(thud(130 + 20 * (k % 2), .07), 4.52 + .15 * k, G * .7)
for i, x in enumerate((5.46, 6.0, 6.36)): add(thud(105 - 8 * i, .20), x, G * 2.0); add(squeak((900, 1150, 1400)[i], .08), x + .05, G * .35)
for i, (x, v) in enumerate(CNT[3:]): add(popf(420 + 38 * i, .06), x, G * .8); add(thud(120 + 25 * (i % 3), .09), x + .03, G * .7)
add(thud(52, .6), 7.52, G * 2.6); add(creak(), 8.12, G * .8); add(thud(80, .14), 8.42, G * 1.3); add(popf(300, .14), t_of["S4b"] + .30, G * 1.1); add(squeak(700, .09), 9.85, G * .4)
for x in (10.45, 10.78, 11.1): add(thud(70, .10), x, G * 1.0)
for x in (11.45, 11.62): add(thud(170, .05), x, G * .5)
add(click(), 11.72, G * 3.2); add(gasp(), 11.74, G * .9); add(squeak(1900, .07), 12.80, G * .35); add(squeak(2100, .07), 13.20, G * .35); add(popf(700, .05), 13.72, G * .7)
add(whoosh(.7, 200, 2400), 14.75, G * .9); add(thud(48, .7), t_of["S6"] + .75, G * 2.8); add(popf(240, .16), 15.86, G * 1.3); add(gasp(), 15.80, G * .7)
for k in range(11): add(thud(110 + 40 * (k % 3), .07), 16.90 + .19 * k, G * (.8 if k < 5 else .45)); add(whoosh(.16, 700, 5000), 16.92 + .19 * k, G * .28)
for x in (17.98, 18.13, 18.28): add(popf(300, .04), x, G * .45)
add(popf(1050, .06), 18.76, G * .9); add(whoosh(.3, 800, 7000), 19.14, G * .8); add(squeak(1250, .10), 19.62, G * .3); add(popf(900, .05), 20.34, G * .5)
v = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", VO + "/vo.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout; v = np.frombuffer(v, np.float32); m = min(len(v), len(A)); duck = np.ones(len(A)); e = np.convolve(np.abs(v[:m]), np.ones(2400) / 2400, "same"); duck[:m] = 1 - .45 * np.clip(e / .05, 0, 1); A = A * duck; A[:m] += v[:m]; A = np.tanh(A * 1.05) / 1.05; A = A[:int(D * SR)]; A[-900:] *= np.linspace(1, .0, 900)
import wave; w = wave.open(f"{tmp}/a.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(A, -1, 1) * 32700).astype(np.int16).tobytes()); w.close()
r = subprocess.run(["ffmpeg", "-nostats", "-i", f"{tmp}/a.wav", "-af", "loudnorm=I=-15:TP=-1.6:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex("{"):]); print("raw loudness", j["input_i"], "tp", j["input_tp"])
run("ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/a.wav", "-af", f"loudnorm=I=-15:TP=-1.6:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},aresample=48000", f"{tmp}/a2.wav")
# ---- 4) picture
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-framerate", "60", "-i", "-", "-i", f"{tmp}/a2.wav", "-vf", "eq=contrast=1.07:saturation=1.30:gamma=1.02,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{D:.4f}", OUT], stdin=subprocess.PIPE)
WHIP = {"S2a": 1, "S2b": -1, "S2c": 1, "S2d": 1, "S4c": 1, "S6b": -1, "S7": 1}; cuts = [(start[n], n) for n in ORD]; SMASH = {1.42: .10, 7.52: .09, 11.72: .08, 15.88: .06}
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
