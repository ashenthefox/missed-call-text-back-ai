#!/usr/bin/env python3
"""ingest.py - stream-analyse footage of ANY length (hours are fine; nothing is held in RAM except feature rows).
usage: python scripts/ingest.py [files...]      (default: every video in input/)
writes work/footage.json and work/features_<i>.npz (one row per 1/analysis_fps seconds)"""
import sys, os, time, subprocess, argparse
import numpy as np, cv2
from common import *

HUE_BINS = 12

def analyse_video(path, idx, cfg):
    info = probe(path)
    fps_a = max(30.0, float(cfg["analysis_fps"])); step = 1.0 / fps_a
    dur = info["duration"]
    use = dur   # floor: 100% of every file, always
    w = int(cfg["analysis_width"]); h = int(round(w * info["height"] / info["width"] / 2)) * 2
    log("ingest %d: %s  %.1f min  %dx%d  %.1f fps  (analysing %.1f min)" % (idx, os.path.basename(path), dur / 60, info["width"], info["height"], info["fps"], use / 60))
    vcmd = ["ffmpeg", "-v", "error", "-nostdin", "-t", "%.3f" % use, "-i", path, "-an", "-vf", "fps=%g,scale=%d:%d:flags=area" % (fps_a, w, h),
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    pv = subprocess.Popen(vcmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    fsize = w * h * 3
    rows = []; stds = []; guis = []; prev = None; t0 = time.time(); n = 0
    by0, by1, bx0, bx1 = int(0.88 * h), int(0.99 * h), int(0.28 * w), int(0.72 * w)
    while True:
        buf = pv.stdout.read(fsize)
        if len(buf) < fsize:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        g64 = cv2.resize(g, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)
        mot = 0.0 if prev is None else float(np.abs(g64 - prev).mean())
        prev = g64
        hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
        sat = float(hsv[..., 1].mean()) / 255; val = float(hsv[..., 2].mean()) / 255
        m = (hsv[..., 1] > 60) & (hsv[..., 2] > 60)
        hh = np.bincount((hsv[..., 0][m] // (180 // HUE_BINS)).clip(0, HUE_BINS - 1).astype(np.int64), minlength=HUE_BINS).astype(np.float32)
        hh = hh / max(1.0, m.size)
        sharp = float(cv2.Laplacian(g, cv2.CV_32F).var())
        bright = float((g > 240).mean())
        ed = cv2.Canny(g, 80, 160)
        hud = float(ed[by0:by1, bx0:bx1].mean() / (ed.mean() + 0.5))
        stds.append(float(g.std()))
        # Minecraft inventory / container GUI: big flat light-grey panel (~198,198,198) with near-equal channels
        _c = fr[h // 8:7 * h // 8, w // 6:5 * w // 6].astype(np.int16)
        guis.append(float(((np.abs(_c[..., 0] - _c[..., 1]) < 7) & (np.abs(_c[..., 1] - _c[..., 2]) < 7) & (_c[..., 1] > 185) & (_c[..., 1] < 212)).mean()))
        rows.append([mot, sat, val, sharp, bright, hud] + hh.tolist())
        n += 1
        if n % (fps_a * 300) == 0:
            el = time.time() - t0; done = n * step
            log("  ... %.0f/%.0f min analysed, %.0f s elapsed, ETA %.0f s" % (done / 60, use / 60, el, el / done * (use - done)))
    pv.stdout.close(); pv.wait()
    feat = np.array(rows, np.float32).reshape(len(rows), 6 + HUE_BINS)
    # audio
    na = len(feat); spw = int(16000 * step)
    rms = np.zeros(na, np.float32); low = np.zeros(na, np.float32); hi = np.zeros(na, np.float32)
    if info["has_audio"] and na:
        acmd = ["ffmpeg", "-v", "error", "-nostdin", "-t", "%.3f" % use, "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
        pa = subprocess.Popen(acmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
        i = 0; win = np.hanning(spw).astype(np.float32); fr_ = np.fft.rfftfreq(spw, 1 / 16000.0)
        lo_m = fr_ < 150; hi_m = fr_ > 2500
        blk = 500
        while i < na:
            raw = pa.stdout.read(4 * spw * blk)
            if not raw:
                break
            x = np.frombuffer(raw, np.float32)
            k = len(x) // spw
            if k == 0:
                break
            X = x[:k * spw].reshape(k, spw)
            k = min(k, na - i)
            X = X[:k]
            rms[i:i + k] = np.sqrt((X ** 2).mean(axis=1))
            S = np.abs(np.fft.rfft(X * win, axis=1))
            low[i:i + k] = S[:, lo_m].sum(axis=1); hi[i:i + k] = S[:, hi_m].sum(axis=1)
            i += k
        pa.stdout.close(); pa.wait()
    rdb = 20 * np.log10(rms + 1e-5)
    trans = np.maximum(0, np.diff(rdb, prepend=rdb[:1]))
    out = os.path.join(WORK, "features_%d.npz" % idx)
    np.savez_compressed(out, t=np.arange(na) * step, motion=feat[:, 0], sat=feat[:, 1], val=feat[:, 2], sharp=feat[:, 3], bright=feat[:, 4],
                        hud=feat[:, 5], std=np.array(stds, np.float32), gui=np.array(guis, np.float32), hue=feat[:, 6:], rms_db=rdb, low=low, hi=hi, trans=trans)
    log("ingest %d done: %d steps in %.0f s -> %s" % (idx, na, time.time() - t0, os.path.relpath(out, ROOT)))
    return dict(idx=idx, path=os.path.abspath(path), duration=dur, analysed=na * step, width=info["width"], height=info["height"], fps=info["fps"],
                has_audio=info["has_audio"], steps=na, step=step)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("files", nargs="*"); a = ap.parse_args()
    cfg = load_config()
    files = a.files or list_media(INPUT, VIDEO_EXT)
    if not files:
        write_result("ingest", False, ["no video files in input/"], "copy the Unstable footage into %s then run: python scripts/ingest.py" % INPUT)
        sys.exit(1)
    foot = [analyse_video(p, i, cfg) for i, p in enumerate(files)]
    jdump(foot, os.path.join(WORK, "footage.json"))
    tot = sum(f["analysed"] for f in foot) / 60
    write_result("ingest", True, ["%d file(s), %.1f min analysed" % (len(foot), tot), "wrote work/footage.json + work/features_*.npz"],
                 "python scripts/moments.py")

if __name__ == "__main__":
    main()
