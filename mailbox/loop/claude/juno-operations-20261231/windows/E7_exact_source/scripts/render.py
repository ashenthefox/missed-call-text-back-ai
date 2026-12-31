#!/usr/bin/env python3
"""render.py - render work/plan.json to out/<name>.mp4 (60 fps, the owner's song audio ONLY, loudness-normalised).
usage: python scripts/render.py --preview      -> 6 stills (work/preview_*.png + preview_sheet.jpg) ; LOOK at them first
       python scripts/render.py [--name x]     -> full render"""
import argparse, bisect, math, os, random, subprocess, sys, time
import numpy as np, cv2
import fx, style, wordmark
from common import *

# ---------------- layout (fractions measured/observed from the reference set; see reference_fingerprint.json)
WM_Y = 0.875; CAP_Y = 0.60; LABEL_Y = 0.23
CAP_STYLES = {
    "red":    dict(fill=(255, 72, 72), stroke=(70, 0, 12), glow=(255, 30, 40)),
    "purple": dict(fill=(228, 196, 255), stroke=(52, 0, 104), glow=(176, 72, 255)),
    "white":  dict(fill=(255, 255, 255), stroke=(24, 20, 36), glow=(255, 255, 255)),
}

class Reader:
    def __init__(self, path, ss, L, speed, W, H, fps, interp=False, focus=None, ramp=0.0, true_L=None):
        self.n = int(round(L * fps)) + 1
        # duplicated frames are removed, the crop follows the character, missing frames are re-created as true in-between frames at native size, then enlarged and sharpened
        sk, ex, px = exact_seek(ss)
        vf = px + ("mpdecimate=max=3:hi=768:lo=320:frac=0.33," if interp else "") + self._focus(focus, W, H, ss) + ("setpts=PTS/%g," % speed if ramp <= 0 else   # speed ramp: fast in, slow in the middle, fast out
             r"setpts='st(0\,T/%.5f)*0+if(lt(ld(0)\,1)\,%.5f*(ld(0)-%.4f*sin(2*PI*ld(0))/(2*PI))\,%.5f+(T-%.5f)/%g)/TB'," % (true_L * speed, true_L, ramp, true_L, true_L * speed, speed))
        vf += ("minterpolate=fps=%g:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" % fps) if interp else "fps=%g" % fps
        vf += ",scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d,cas=0.55" % (W, H, W, H)
        cmd = ["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % sk, "-t", "%.3f" % (L * speed + 0.12 + ex), "-i", path, "-an", "-vf", vf,
               "-frames:v", str(self.n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=10 ** 8)
        self.fs = W * H * 3; self.W, self.H = W, H; self.last = None; self.i = 0
    @staticmethod
    def _focus(focus, W, H, ss=0.0):
        """focus = [centre x, centre y, zoom] in source fractions: crop on the CHARACTER (also cuts the HUD / held item away) before scaling"""
        if not focus:
            return ""
        a = W / float(H)
        if isinstance(focus[0], (list, tuple)):   # TRACKED focus: [[source_second, x, y, zoom], ...] the crop follows the character
            z = max(1.0, float(focus[0][3]))
            def expr(col):
                e = "%.4f" % focus[-1][col]
                for p, q in reversed(list(zip(focus, focus[1:]))):
                    e = "if(lt(t+%.3f\\,%.3f)\\,%.4f+(%.4f)*clip((t+%.3f-%.3f)/%.3f\\,0\\,1)\\,%s)" % (ss, q[0], p[col], q[col] - p[col], ss, p[0], max(0.01, q[0] - p[0]), e)
                return e
            x, y = expr(1), expr(2)
        else:
            x, y, z = focus; z = max(1.0, float(z)); x, y = "%g" % x, "%g" % y
        cw = "floor(min(iw\\,ih*%g)/%g/2)*2" % (a, z)
        return "crop=w=%s:h=floor(ow/%g/2)*2:x=max(0\\,min(iw-ow\\,iw*(%s)-ow/2)):y=max(0\\,min(ih-oh\\,ih*(%s)-oh/2))," % (cw, a, x, y)
    def read(self):
        buf = self.p.stdout.read(self.fs)
        if len(buf) == self.fs:
            self.last = np.frombuffer(buf, np.uint8).reshape(self.H, self.W, 3).copy()
        elif self.last is None:
            self.last = np.zeros((self.H, self.W, 3), np.uint8)
        self.i += 1
        return self.last.copy()
    def close(self):
        try:
            self.p.stdout.close(); self.p.kill(); self.p.wait()
        except Exception:
            pass

class Renderer:
    def __init__(self, plan, cfg, fast=False):
        self.plan, self.cfg = plan, cfg
        sc = float(cfg["render_scale"]); base = int(cfg["size"] * sc) // 2 * 2
        self.W = base; self.H = base if cfg["aspect"] == "square" else int(base * 16 / 9) // 2 * 2
        self.fps = int(plan["fps"]); self.T = plan["T"]; self.N = int(round(self.T * self.fps))
        self.shots = plan["shots"]; self.starts = [s["t0"] for s in self.shots]
        self.hbar = int(round(cfg["hook_height_frac_of_width"] * self.W))
        _ht = plan["hook"]["text"] if plan.get("hook") else ""
        _roles = ["hook", "hook", "hook", "condensed"]   # the reference alternates its heavy bar font from short to short
        _role = "pixel" if _ht.upper().startswith("POV") else _roles[int(cfg.get("seed", 7) + sum(map(ord, _ht))) % len(_roles)]
        self.bar = fx.hook_bar(self.W, self.hbar, _ht, _role) if plan.get("hook") else None
        self.seqbars = [(a, b, fx.hook_bar(self.W, self.hbar, s, _role)) for a, b, s in plan["hook"]["seq"]] if plan.get("hook") and plan["hook"].get("seq") else []
        if self.bar is not None:
            self.hbar = self.bar.shape[0]
        self.cache = {}; self.reader = None; self.reader_i = -1; self.first = None; self.fast = fast; self.iso = {}
        self.cap_px = int(0.072 * self.W); self.beats = list(plan.get("beats") or []); self.grain = None
    # ---------------- shots / transitions
    def shot_index(self, t):
        return max(0, min(len(self.shots) - 1, bisect.bisect_right(self.starts, t + 1e-6) - 1))
    def open_reader(self, i, skip=0):
        if self.reader is not None:
            self.reader.close()
        s = self.shots[i]; L = s["t1"] - s["t0"]
        interp = self.cfg.get("interp", "auto") != "off"   # always: repeated source frames / slow-mo / low-fps footage all become true in-between frames
        self.reader = Reader(s["path"], s["ss"], L + 0.1, s["speed"], self.W, self.H, self.fps, interp and not self.fast, s.get("focus"), s.get("ramp", 0.0), L); self.reader_i = i
        self.matte = style.Matte(); self.look = style.Look(self.W, self.H); self.parts = style.Particles(self.W, self.H, i * 31 + 7, int(260 * s.get("particles", 0))) if s.get("particles") else None
        for _ in range(skip):
            self.reader.read()
    # ---------------- overlays
    def caption_layers(self, ci):
        key = ("cap", ci)
        if key in self.cache:
            return self.cache[key]
        c = self.plan["captions"][ci]; st = CAP_STYLES.get(c["style"], CAP_STYLES["red"])
        px = int(self.cap_px * c["size"]); words = c["text"].split()
        f = fx.get_font("caption", px); sp = int(px * 0.04); space = px * 0.30
        ww = [fx.text_width(w, f, sp) for w in words]; maxw = 0.86 * self.W
        lines, cur, curw = [], [], 0.0
        for i, w in enumerate(ww):
            add = w + (space if cur else 0)
            if cur and curw + add > maxw:
                lines.append(cur); cur, curw = [], 0.0; add = w
            cur.append(i); curw += add
        lines.append(cur)
        lh = px * 1.12; y0 = -(len(lines) - 1) * lh / 2; out = []
        for li, ln in enumerate(lines):
            tw = sum(ww[i] for i in ln) + space * (len(ln) - 1); x = -tw / 2
            for i in ln:
                lay = fx.text_layer([words[i]], "caption", px, st["fill"], st["stroke"], max(2, px // 22), st["glow"], max(6, px // 6), 1.0, shear=0.18, spacing=sp)
                out.append((i, lay, x + ww[i] / 2, y0 + li * lh))
                x += ww[i] + space
        self.cache[key] = out
        return out
    def draw_captions(self, frame, t, rng):
        for ci, c in enumerate(self.plan["captions"]):
            if not (c["t0"] <= t < c["t1"]):
                continue
            fade = fx.clamp01((c["t1"] - t) / 0.14); cy = CAP_Y * self.H if not c["accent"] else 0.50 * self.H
            for i, lay, dx, dy in self.caption_layers(ci):
                if i >= len(c["word_t"]) or t < c["word_t"][i]:
                    continue
                a = t - c["word_t"][i]; pop = 1 + 0.35 * (1 - fx.ease_out(a / 0.10))
                jit = (rng.uniform(-1, 1) * 3, rng.uniform(-1, 1) * 3) if c["accent"] else (0, 0)
                fx.overlay(frame, lay, self.W / 2 + dx + jit[0], cy + dy + jit[1], scale=pop, opacity=fx.clamp01(a / 0.05) * fade)
    def draw_labels(self, frame, t):
        for lb in self.plan.get("labels", []):
            if lb["t0"] <= t < lb["t1"]:
                k = ("lb", lb["text"])
                if k not in self.cache:
                    self.cache[k] = fx.text_layer([lb["text"]], "pixel", max(10, int(0.028 * self.W)), (255, 255, 255), (0, 0, 0), 2, None, 0, 1.0, shadow=(3, (0, 0, 0), 0.8))
                fx.overlay(frame, self.cache[k], self.W / 2, LABEL_Y * self.H, opacity=fx.clamp01((t - lb["t0"]) / 0.08) * fx.clamp01((lb["t1"] - t) / 0.1))
    def wm_px(self, text):
        px = int(0.044 * self.W)
        f = fx.get_font("caption", px)
        while fx.text_width(text, f, 2) > 0.36 * self.W and px > 12:
            px -= 2; f = fx.get_font("caption", px)
        return px
    def draw_watermark(self, frame, t):
        wm = self.plan["watermark"]; text = wm["text"]
        if not text or wm.get("style", "end") != "full" or t < wm["type_t0"]:   # default: the name only at the end
            return
        prog = fx.clamp01((t - wm["type_t0"]) / (wm["type_t1"] - wm["type_t0"])); n = max(1, int(math.ceil(len(text) * prog)))
        red = (t >= wm["red_from"]) or (prog >= 1 and int((t - wm["type_t1"]) / 1.3) % 3 == 2 and ((t - wm["type_t1"]) % 1.3) < 0.28)
        px = self.wm_px(text); f = fx.get_font("caption", px); sp = 2
        key = ("wm", n, red, px)
        if key not in self.cache:
            col = (255, 52, 60) if red else (255, 255, 255)
            self.cache[key] = fx.text_layer([text[:n]], "caption", px, col, (0, 0, 0), 2, (0, 0, 0), 4, 0.8, shear=0.16, spacing=sp, shadow=(3, (0, 0, 0), 0.9))
        lay = self.cache[key]; full = fx.text_width(text, f, sp); pad = fx.layer_pad("caption", px, 2, 4, 0.16)
        left = self.W / 2 - full / 2; cy = WM_Y * self.H
        fx.overlay(frame, lay, left - pad + lay.shape[1] / 2, cy)
        if int((t - wm["type_t0"]) * 2.2) % 2 == 0:
            cw = fx.text_width(text[:n], f, sp); x = int(left + cw + 0.014 * self.W)
            cv2.rectangle(frame, (x, int(cy - 0.034 * self.H)), (x + max(3, int(0.006 * self.W)), int(cy + 0.034 * self.H)), (255, 255, 255), -1)
    def draw_endcard(self, frame, t):
        text = self.plan["watermark"]["text"]; e = self.plan["end"]
        if not text or t < e["t0"] - wordmark.PRE - 0.02: return frame
        if "word" not in self.cache: self.cache["word"] = wordmark.Wordmark(text, self.W, self.H, style.HUES.get(style.THEMES.get(self.plan.get("theme"), [["red"]])[0][0], (255, 34, 48)))
        bj = bisect.bisect_right(self.beats, t) - 1; beat = math.exp(-(t - self.beats[bj]) / 0.10) if bj >= 0 and self.beats else 0.0
        return self.cache["word"].draw(frame, t, e["t0"], self.T, beat)
    def draw_sting(self, frame, t):
        st = self.plan.get("sting")
        if not st or not self.plan["watermark"]["text"] or not (st["t0"] <= t < st["t1"]):
            return frame
        a = fx.clamp01((t - st["t0"]) / 0.08) * fx.clamp01((st["t1"] - t) / 0.1); text = self.plan["watermark"]["text"]
        px = int(0.13 * self.W); f = fx.get_font("caption", px)
        while fx.text_width(text, f, 4) > 0.84 * self.W and px > 20:
            px -= 4; f = fx.get_font("caption", px)
        key = ("sting", px)
        if key not in self.cache:
            st_ = CAP_STYLES["red" if self.plan["palette"] == "red" else "purple"]
            self.cache[key] = fx.text_layer([text], "caption", px, (255, 255, 255), st_["glow"], max(3, px // 18), st_["glow"], max(10, px // 4), 1.3, shear=0.16, spacing=4)
        frame = (frame.astype(np.float32) * (1 - 0.5 * a)).astype(np.uint8)
        fx.overlay(frame, self.cache[key], self.W / 2, 0.5 * self.H, scale=0.92 + 0.12 * fx.ease_out((t - st["t0"]) / (st["t1"] - st["t0"])), opacity=a)
        return frame
    # ---------------- one frame
    def compose(self, n, frame_in=None):
        t = n / self.fps; rng = random.Random(self.cfg["seed"] * 100003 + n)
        i = self.shot_index(t); s = self.shots[i]
        if frame_in is None:
            if self.reader_i != i:
                self.open_reader(i)
            frame = self.reader.read()
        else:
            frame = frame_in
        lt = t - s["t0"]; L = s["t1"] - s["t0"]; D = self.plan["D"]; post = t >= D; W, H = self.W, self.H
        j = bisect.bisect_right(self.beats, t) - 1; k = math.exp(-(t - self.beats[j]) / 0.13) if j >= 0 and self.beats else 0.0
        # ---- character cut-out in the coordinates of this crop
        sw = 216; sh = int(round(216 * H / W)); small = cv2.resize(frame, (sw, sh), interpolation=cv2.INTER_AREA); m = np.zeros((sh, sw), np.float32); M = np.zeros((H, W), np.float32); cen = (0.5, 0.5); txt = None
        if s.get("box"):
            st_ = style.src_at(s, lt); cx, cy, cw, ch = style.crop_rect(s["focus"], W / H, s["src_w"], s["src_h"], st_)
            bx = [style.interp(s["box"], st_, c) for c in (1, 2, 3, 4)]; bx = [(bx[0] - cx) / cw, (bx[1] - cy) / ch, (bx[2] - cx) / cw, (bx[3] - cy) / ch]
            m = self.matte.step(small, bx); M = self.matte.full(m, W, H, None if self.fast else frame); cen = ((bx[0] + bx[2]) / 2, bx[1] + 0.4 * (bx[3] - bx[1])); self.iso[i] = self.matte.q
            ya, yb = max(0, int((bx[1] - 0.30 * (bx[3] - bx[1])) * H)), max(0, int((bx[1] + 0.02) * H)); xa, xb = max(0, int((bx[0] - 0.6 * (bx[2] - bx[0])) * W)), int((bx[2] + 0.6 * (bx[2] - bx[0])) * W)
            if yb > ya + 4 and s["mode"] != "cine":   # name tag stays white
                txt = (ya, yb, xa, min(W, xb), cv2.inRange(frame[ya:yb, xa:xb], (196, 196, 196), (255, 255, 255)))
        frame = self.look.apply(frame, small, m, M, s["mode"], s["hue"], cen, s.get("rush", 0.0) * (0.75 + 0.5 * k), s.get("glow", 1.0))
        if float(self.cfg.get("look_strength", 1.0)) < 0.999:
            q_ = max(0.5, float(self.cfg["look_strength"])); g_ = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY); frame = cv2.addWeighted(frame, q_, cv2.merge([g_, g_, g_]), 1 - q_, 0)
        if txt is not None:
            roi = frame[txt[0]:txt[1], txt[2]:txt[3]]; roi[txt[4] > 0] = (250, 246, 250)
        if self.parts is not None:
            frame = style.add_particles(frame, self.parts.layer(lt * (0.75 if post else 0.4)), M)
        if s.get("debris") and s.get("box") and self.parts is not None and self.matte.q >= 0.35:
            frame = style.debris(frame, self.parts, lt, bx, W, H)
        if s.get("box") and s["mode"] != "cine" and self.matte.q >= 0.35:
            frame = style.rim(frame, M, s.get("rim") or s["hue"], s.get("side", 1), 1.0 + 0.4 * k)
        if s["bloom"]:
            frame = fx.bloom(frame, s["bloom"] * (1 + 0.6 * k * (1 if post else 0.2)), 205)
        nx = self.shots[i + 1] if i + 1 < len(self.shots) else (self.shots[0] if self.plan["loop"] else None)
        amp = s["shake"] * max(0.0, 1 - lt / 0.30) / 1080.0; dm = 0.007 if post else 0.0015
        def state(tt):
            ll = tt - s["t0"]; sc, ro, dx, dy = style.cam_state(s, nx, ll, L); p = fx.clamp01(ll / max(L, 1e-3))
            z_ = s["zoom"]; zz = z_[0] + (z_[1] - z_[0]) * p if len(z_) == 2 else (z_[0] * (1 - p) ** 2 + 2 * (2 * z_[1] - (z_[0] + z_[2]) / 2) * p * (1 - p) + z_[2] * p * p); sc *= 0.03 + zz; bj = bisect.bisect_right(self.beats, tt) - 1
            if bj >= 0 and self.beats:
                sc *= 1 + (0.05 if post else 0.0) * math.exp(-(tt - self.beats[bj]) / 0.13)
            dx += dm * math.sin(2 * math.pi * 0.41 * tt + i * 1.7) + amp * math.sin(tt * 91 + i); dy += dm * math.cos(2 * math.pi * 0.33 * tt + i * 2.3) + amp * math.cos(tt * 77 + i)
            q_ = p * p * (3 - 2 * p); return sc, ro + s["rot"][0] + (s["rot"][1] - s["rot"][0]) * q_ + (0.6 if post else 0.15) * math.sin(2 * math.pi * 0.23 * tt + i), dx, dy
        bu = 0.0
        if post: bu = max(0.55 * math.exp(-(t - D) / 0.12), 0.10 * k if s["phase"] == "B" else 0.0)
        frame = style.camera(frame, state, t, bulge=bu)
        frame = (frame if s["mode"] == "none" else cv2.multiply(frame, fx.vignette_mask(H, W, 0.30 if post else 0.55), dtype=cv2.CV_8U))
        if post and k > 0.25:
            frame = fx.chroma(frame, max(1, int(W * 0.0045 * k)))
        # ---- exposure: dark open -> ramps up -> dips just before the drop -> bright pulses on every beat after it
        if t < D:
            g = 0.94 + 0.10 * fx.clamp01(t / max(1.0, D - 0.6)) ** 1.4 + 0.02 * k; u = fx.clamp01((t - (D - 0.42)) / 0.40)
            g *= 1 - 0.45 * u ** 2
        else:
            g = 1.02 + 0.06 * k
        frame = cv2.convertScaleAbs(frame, alpha=g, beta=0)
        if self.grain is None:
            self.grain = np.random.default_rng(5).integers(0, 255, (6, self.H, self.W), dtype=np.uint8)
        gr = cv2.merge([self.grain[n % 6]] * 3)
        frame = cv2.addWeighted(frame, 0.975, gr, 0.025, -3)
        if t < D and D - t < 0.42:
            frame = style.halftone(frame, fx.clamp01((t - (D - 0.42)) / 0.30), n)
        for fl in self.plan["flashes"]:
            d = t - fl["t"]
            if 0 <= d < fl["dur"] and fl["strength"] > 0:
                frame = style.burst(frame, fl["strength"] * (1 - d / fl["dur"]) ** 1.5)
        frame = self.draw_sting(frame, t)
        hk = self.plan.get("hook")
        if hk and self.bar is not None and hk["t0"] <= t < hk["t1"] + 0.3:
            off = self.hbar * fx.ease_in((t - hk["t1"]) / 0.22) if t > hk["t1"] else 0.0
            if off < self.hbar:
                _bar = self.bar
                for _a, _b, _bb in self.seqbars:
                    if _a <= t < _b + 0.001: _bar = _bb
                fx.draw_hook(frame, _bar, off)
        self.draw_captions(frame, t, rng); self.draw_labels(frame, t)
        if s["kind"] != "end":
            self.draw_watermark(frame, t)
        frame = self.draw_endcard(frame, t)
        if n == 0:
            self.first = frame.copy()
        elif self.plan["loop"] and self.first is not None and t > self.T - 0.07:
            a = fx.clamp01((t - (self.T - 0.07)) / (0.07 - 1.0 / self.fps))
            frame = cv2.addWeighted(frame, 1 - a, self.first, a, 0)
        return frame
    def still(self, t):
        n = int(round(t * self.fps)); i = self.shot_index(n / self.fps)
        self.open_reader(i, skip=max(0, n - int(round(self.shots[i]["t0"] * self.fps))))
        f = self.compose(n)
        self.reader.close(); self.reader = None; self.reader_i = -1
        return f

# ---------------- audio
def build_audio(plan, cfg, out_wav):
    sr = 44100; T = plan["T"]; ws = plan["song"]["ws"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % ws, "-t", "%.3f" % T, "-i", plan["song"]["file"], "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
    n = int(T * sr)
    if len(a) < n:
        a = np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    a = a[:n]
    pk = float(np.abs(a).max()) + 1e-6; a *= (0.8 / pk)
    a[:int(0.03 * sr)] *= np.linspace(0, 1, int(0.03 * sr))[:, None]
    if plan["loop"]:
        f = int(0.012 * sr); a[-f:] *= np.linspace(1, 0.0, f)[:, None]   # measured: 5 of 10 reference shorts end at full music level (hard cut / loop); 12 ms only to avoid a click
    else:
        f = int(0.35 * sr); a[-f:] *= np.linspace(1, 0, f)[:, None]
    a = np.tanh(a * 1.1) / np.tanh(1.1)
    import wave
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--preview", action="store_true"); ap.add_argument("--name", default="edit"); ap.add_argument("--scale", type=float)
    a = ap.parse_args(); cfg = load_config({"render_scale": a.scale} if a.scale else None)
    plan = jload(os.path.join(WORK, "plan.json"))
    if not plan:
        write_result("render", False, ["work/plan.json missing"], "python scripts/plan.py --auto"); sys.exit(1)
    R = Renderer(plan, cfg)
    if a.preview:
        D = plan["D"]; ts = [0.6, min(3.0, D * 0.4), max(0.5, D - 0.5), D + 0.05, D + 1.0, plan["T"] - 0.3]
        ims = []
        for k, t in enumerate(ts):
            R.first = None
            f = R.still(min(t, plan["T"] - 0.02)); p = os.path.join(WORK, "preview_%d.png" % k); cv2.imwrite(p, f); ims.append(cv2.resize(f, (540, int(540 * R.H / R.W))))
        h = ims[0].shape[0]; sheet = np.vstack([np.hstack(ims[:3]), np.hstack(ims[3:])]); cv2.imwrite(os.path.join(WORK, "preview_sheet.jpg"), sheet)
        write_result("preview", True, ["6 stills at t=%s s -> work/preview_sheet.jpg (+ preview_0..5.png)" % ", ".join("%.1f" % t for t in ts),
                                       "OPEN preview_sheet.jpg and check: hook bar readable, captions not covering faces, watermark visible, no black frame, grade not muddy"],
                     "python scripts/render.py --name edit")
        return
    t0 = time.time(); vid = os.path.join(WORK, "video_only.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (R.W, R.H), "-r", str(R.fps), "-i", "-",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", str(cfg["crf"]), "-pix_fmt", "yuv420p", "-movflags", "+faststart", vid], stdin=subprocess.PIPE)
    for n in range(R.N):
        enc.stdin.write(R.compose(n).tobytes())
        if n % 120 == 0:
            el = time.time() - t0; log("render %d/%d  %.0f s elapsed  ETA %.0f s" % (n, R.N, el, el / max(1, n) * (R.N - n)))
    enc.stdin.close(); enc.wait()
    if R.reader:
        R.reader.close()
    wav = os.path.join(WORK, "audio_mix.wav"); build_audio(plan, cfg, wav)
    outp = os.path.join(OUT, a.name + ".mp4")
    # two-pass loudness: measure, then apply linearly (single pass can miss the target on short clips)
    tgt = float(cfg["target_lufs"]); m = subprocess.run(["ffmpeg", "-nostdin", "-i", wav, "-af", "loudnorm=I=%g:TP=-1.5:LRA=9:print_format=json" % tgt, "-f", "null", "-"], capture_output=True, text=True).stderr
    import json as _j, re as _re
    try:
        meas = _j.loads(_re.findall(r"\{[^{}]*\}", m)[-1])
        ln = "loudnorm=I=%g:TP=-1.5:LRA=9:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true" % (tgt, meas["input_i"], meas["input_tp"], meas["input_lra"], meas["input_thresh"], meas["target_offset"])
    except Exception:
        ln = "loudnorm=I=%g:TP=-1.5:LRA=9" % tgt
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln,
         "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", outp])
    write_result("render", True, ["rendered %s in %.0f s (%dx%d @ %d fps, %.1f s)" % (os.path.relpath(outp, ROOT), time.time() - t0, R.W, R.H, R.fps, R.T)],
                 "python scripts/qa.py out/%s.mp4" % a.name)

if __name__ == "__main__":
    main()
