#!/usr/bin/env python3
"""qa.py - machine gate on the finished MP4. You do not judge by feel: read the PASS/FAIL lines.
usage: python scripts/qa.py out/edit.mp4"""
import cv2
import json, re, subprocess, sys, os
import numpy as np
from common import *
import ideas, floors

def frames(path, fps, w, ss=None, t=None):
    cmd = ["ffmpeg", "-v", "error", "-nostdin"] + (["-ss", "%.3f" % ss] if ss is not None else []) + (["-t", "%.3f" % t] if t else []) + ["-i", path, "-an", "-vf", "fps=%g,scale=%d:-2" % (fps, w), "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    r = subprocess.run(cmd, capture_output=True); h = None
    info = probe(path); h = int(round(w * info["height"] / info["width"] / 2)) * 2
    a = np.frombuffer(r.stdout, np.uint8); n = len(a) // (w * h)
    return a[:n * w * h].reshape(n, h, w), h

def stutter_fraction(dd):
    """a stutter frame = almost identical to the previous frame while the frames around it are clearly moving (repeated-frame slow-mo / low-fps footage).
    Static scenes (everything changes little) are NOT counted."""
    k = 6; cnt = 0; tot = 0
    for i in range(k, len(dd) - k):
        loc = (dd[i - k:i + k + 1].sum() - dd[i]) / (2 * k)
        tot += 1
        if loc > 0.35 and dd[i] < 0.3 * loc:
            cnt += 1
    return cnt / max(1, tot)

def runs(mask, min_len):
    out, s = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and s is None: s = i
        if not m and s is not None:
            if i - s >= min_len: out.append((s, i))
            s = None
    return out

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "edit.mp4")
    cfg = load_config(); plan = jload(os.path.join(WORK, "plan.json")); ref = jload(os.path.join(CONFIG_DIR, "reference_fingerprint.json"))["gate_thresholds"]
    res = []; 
    def chk(name, ok, detail):
        res.append((name, bool(ok), detail))
    info = probe(path); T = plan["T"]; D = plan["D"]
    chk("duration", abs(info["duration"] - T) < 0.25 and ref["duration_s"][0] <= info["duration"] <= ref["duration_s"][1], "%.2f s (plan %.2f)" % (info["duration"], T))
    chk("fps", abs(info["fps"] - cfg["fps"]) < 0.6, "%.2f" % info["fps"])
    chk("codec", info.get("vcodec") == "h264" and info.get("pix_fmt") == "yuv420p", "%s %s" % (info.get("vcodec"), info.get("pix_fmt")))
    chk("audio stream", info["has_audio"], str(info["has_audio"]))
    G, h = frames(path, 30, 160)
    lum = G.reshape(len(G), -1).mean(axis=1); d = np.abs(G[1:].astype(np.float32) - G[:-1]).mean(axis=(1, 2))
    chk("no black frames", not runs(lum < 10, 5), "min luminance %.0f; black runs %s" % (lum.min(), runs(lum < 10, 5)[:3]))
    fz = runs(d < 0.12, 18)
    chk("no freeze > 0.6 s", not fz, "frozen runs %s" % [(round(a / 30, 1), round(b / 30, 1)) for a, b in fz[:3]])
    # hook bar
    if plan.get("hook"):
        hb = int(round(0.074 * 160)); k1 = int(min(plan["hook"]["t1"] - 0.3, 1.5) * 30); k2 = int(min(T - 0.5, plan["hook"]["t1"] + 0.6) * 30)
        # the bar is white with black text: judge it by its white side margins (text never touches them)
        m = 6; top1 = np.concatenate([(G[k1, :hb - 3, :m] > 200).ravel(), (G[k1, :hb - 3, -m:] > 200).ravel()]).mean()
        top2 = np.concatenate([(G[k2, :hb - 3, :m] > 200).ravel(), (G[k2, :hb - 3, -m:] > 200).ravel()]).mean()
        chk("hook bar visible", top1 > 0.9, "white margin fraction %.2f at t=%.1f" % (top1, k1 / 30))
        chk("hook bar exits", top2 < 0.6, "white margin fraction %.2f at t=%.1f" % (top2, k2 / 30))
    # watermark
    if plan["watermark"]["text"]:
        import fx, style, wordmark
        te = plan["end"]["t0"] + 0.60 * (T - plan["end"]["t0"]); fe = min(len(G) - 1, int(te * 30)); wmk = wordmark.Wordmark(plan["watermark"]["text"], 640, int(640 * h / 160), (255, 255, 255)); blank = np.zeros((int(640 * h / 160), 640, 3), np.uint8)
        for i_, (L_, x_) in enumerate(wmk.letters): y_ = int(0.60 * blank.shape[0] - L_["m"].shape[0] / 2); x0_ = int(x_ - L_["m"].shape[1] / 2); a_, b_ = max(0, x0_), min(640, x0_ + L_["m"].shape[1]); blank[y_:y_ + L_["m"].shape[0], a_:b_] = np.maximum(blank[y_:y_ + L_["m"].shape[0], a_:b_], (L_["m"][:, a_ - x0_:b_ - x0_, None] * 255).astype(np.uint8))
        full = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % te, "-i", path, "-frames:v", "1", "-vf", "scale=640:%d,format=gray" % blank.shape[0], "-f", "rawvideo", "-"], capture_output=True).stdout; img = np.frombuffer(full, np.uint8).reshape(blank.shape[0], 640)
        ed = lambda z: cv2.GaussianBlur(cv2.Canny(z, 60, 160).astype(np.float32), (0, 0), 2.0); r0, r1 = int(0.45 * blank.shape[0]), int(0.75 * blank.shape[0]); ta = ed(blank[..., 0])[r0:r1]; best = -1
        for sc in (1.0, 1.025, 1.05): q_ = cv2.warpAffine(img, cv2.getRotationMatrix2D((320, 0.60 * blank.shape[0]), 0, 1 / sc), (640, blank.shape[0])); best = max(best, float(np.corrcoef(ta.ravel(), ed(q_)[r0:r1].ravel())[0, 1]))
        chk("ending watermark visible", best > 0.35, "'%s' found at %.2f s, outline match %.2f (at least 0.35)" % (plan["watermark"]["text"], te, best))
    if plan["watermark"]["text"] and plan["watermark"].get("style") == "full":
        kw = min(len(G) - 1, int((plan["watermark"]["type_t1"] + 0.4) * 30)); y0, y1 = int(0.83 * h), int(0.92 * h); band = G[kw, y0:y1, int(0.28 * 160):int(0.72 * 160)]
        chk("watermark visible", (band > 225).mean() > 0.004, "bright fraction %.4f at t=%.1f" % ((band > 225).mean(), kw / 30))
    if not plan["watermark"]["text"]:
        chk("no watermark / name anywhere", True, "no name was given: python scripts/auto.py --watermark NAME")
    # drop flash (60 fps window around D)
    Gd, _ = frames(path, 60, 160, ss=max(0, D - 0.25), t=0.7); ld = Gd.reshape(len(Gd), -1).mean(axis=1)
    chk("flash on the drop", ld.max() > 150 and ld.max() > ld[:3].mean() + 40, "peak luminance %.0f vs %.0f before" % (ld.max(), ld[:3].mean()))
    # true frame rate: no repeated-frame stutter (slow-mo / low-fps sources must be interpolated)
    Gf, _ = frames(path, cfg["fps"], 96); dd = np.abs(Gf[1:].astype(np.float32) - Gf[:-1]).mean(axis=(1, 2)); dupf = stutter_fraction(dd)
    _b = plan.get("beats") or []
    if len(_b) > 2:
        _h = sorted(set(_b + [(x + y) / 2 for x, y in zip(_b, _b[1:])]))
        _on = np.mean([min(abs(g - s_["t0"]) for g in _h) < 0.03 for s_ in plan["shots"][1:]])
        chk("cuts lock to the beat (not robotic)", 0.45 <= _on, "%.0f%% of cuts on a beat/half-beat (reference ~41-60%%, the rest ride the action)" % (100 * _on))
    # colour must stay close to the reference (sat 111-139, brightness ~78, red/blue ~1.0): catches tinted / muddy / over-saturated renders
    _raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vf", "fps=2,scale=64:64:flags=area,format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout
    _A = np.frombuffer(_raw, np.uint8).reshape(-1, 64, 64, 3)
    if len(_A):
        _sat = float(np.mean([cv2.cvtColor(a, cv2.COLOR_BGR2HSV)[..., 1].mean() for a in _A])); _lum = float(_A.mean()); _rb = float(_A[..., 2].mean() / max(1.0, _A[..., 0].mean()))
        chk("natural colour (not tinted)", ref["min_red_blue_ratio"] <= _rb <= ref["max_red_blue_ratio"] and _sat <= ref["max_mean_saturation"], "saturation %.0f (reference 111-139, limit %d), red/blue %.2f (reference ~1.0)" % (_sat, ref["max_mean_saturation"], _rb))
        chk("not too dark", _lum >= ref["min_mean_brightness"], "mean brightness %.0f (reference ~78, minimum %d)" % (_lum, ref["min_mean_brightness"]))
    chk("true frame rate (no stutter)", dupf <= ref["max_stutter_fraction"], "%.1f%% stutter frames at %d fps (reference shorts: median 4.9%%, limit %.0f%%)" % (100 * dupf, cfg["fps"], 100 * ref["max_stutter_fraction"]))
    # pacing
    ts = np.arange(len(d)) / 30.0
    thr = max(8.0, np.median(d) * 3.0); ev = d > thr
    cuts_a = ev[(ts < D - 0.5)].sum() / max(0.5, D - 0.5); cuts_b = ev[(ts > D + 0.3) & (ts < plan["end"]["t0"])].sum() / max(0.5, plan["end"]["t0"] - D - 0.3)
    ratio = (cuts_b + 0.05) / (cuts_a + 0.05)
    chk("rapid-fire after drop", ratio >= ref["min_cuts_per_s_after_drop_over_before"], "events/s before %.2f after %.2f (x%.1f)" % (cuts_a, cuts_b, ratio))
    th = len(d) // 3; mr = d[-th:].mean() / (d[:th].mean() + 1e-6)
    chk("motion ramps up", mr >= ref["min_motion_ratio"], "last third / first third = %.2f (reference median 2.2)" % mr)
    # loop
    chk("loop closes", np.abs(G[-1].astype(np.float32) - G[0]).mean() < 45 or not plan["loop"], "first/last frame diff %.1f" % np.abs(G[-1].astype(np.float32) - G[0]).mean())
    # audio
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", path, "-af", "ebur128=peak=true,silencedetect=n=-45dB:d=0.5", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr; I = re.findall(r"I:\s+(-?\d+\.\d+) LUFS", txt); P = re.findall(r"Peak:\s+(-?\d+\.\d+) dBFS", txt); sil = re.findall(r"silence_start", txt)
    lufs = float(I[-1]) if I else -99; tp = float(P[-1]) if P else 0
    chk("loudness", ref["lufs"][0] <= lufs <= ref["lufs"][1], "%.1f LUFS (target %.0f)" % (lufs, cfg["target_lufs"]))
    chk("true peak", tp <= -0.4, "%.1f dBFS" % tp)
    chk("no dead air", not sil, "%d silent stretches" % len(sil))
    chk("captions present (only required when lyrics or invented_captions)", len(plan["captions"]) > 0 or not (cfg.get("invented_captions") or "lyrics" in str(plan.get("caption_source"))), "%d phrases (%s)" % (len(plan["captions"]), plan["caption_source"]))
    for ok_, nm, dt in ideas.text_check(plan):
        chk(nm, ok_, dt)
    # floors on the finished file
    _sh = plan["shots"]; _mid = []
    for _s in _sh:
        _r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-ss", "%.3f" % ((_s["t0"] + _s["t1"]) / 2), "-i", path, "-frames:v", "1", "-vf", "scale=32:32,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        _v = np.frombuffer(_r, np.uint8).astype(np.float32)
        _mid.append((_v - _v.mean()) / (_v.std() + 1e-6) if len(_v) == 1024 else None)
    _tw = [round(_sh[i + 1]["t0"], 2) for i in range(len(_sh) - 1) if _mid[i] is not None and _mid[i + 1] is not None and float((_mid[i] * _mid[i + 1]).mean()) > 0.92]
    for _k, _v in (("twin_shots", len(_tw)), ("render_size", info["width"]), ("render_fps", round(info["fps"]))):
        _ok, _ln = floors.judge(_k, _v); chk("floor: " + _k, _ok, _ln + ("  at %s" % _tw if _k == "twin_shots" and _tw else ""))
    ok = all(c[1] for c in res); jdump([dict(check=c[0], ok=c[1], detail=c[2]) for c in res], os.path.join(WORK, "qa.json"))
    lines = ["%s  %s  %s" % ("PASS" if c[1] else "FAIL", c[0], c[2]) for c in res]
    fails = [c for c in res if not c[1]]
    nxt = ("DELIVER: send out/%s and out/UPLOAD.txt. Say only what the lines above show." % os.path.basename(path)) if ok else \
          ("AI ACTION: fix %s. Too much colour: set \"look_strength\": 0.85 in config/user.json. For twin_shots or bad pictures: in work/shots.json set that shot to ok:false with a new box or drop:true (shot ids are in work/plan.json order) - or change review.json - then python scripts/auto.py. Never edit scripts/ or lower a threshold." % fails[0][0])
    write_result("qa", ok, lines, nxt); sys.exit(0 if ok else 2)

if __name__ == "__main__":
    main()
