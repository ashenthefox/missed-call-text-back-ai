"""usage: gate60.py <final.mp4> <meta.json> [demo_start_s demo_seconds]  -> prints PASS/FAIL lines, writes <final.mp4>.gate.json, exit 1 on any FAIL.
Checks: 60 fps, 540x960 or 1080x1920, duration 17-27 s (GATE_DUR_MIN/MAX override), loudness -16 +/-1.5 LUFS, true peak <= -1 dBFS, hook moves, frames unique (consecutive-duplicate ratio),
no camera shake in meta, demo shot visibly moves for >= 2.0 s."""
import os, sys, os, json, re, subprocess
import numpy as np
mp4, meta = sys.argv[1], json.load(open(sys.argv[2]))
demo = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else None
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-show_entries", "format=duration", "-of", "json", mp4], capture_output=True, text=True).stdout)
st = pr["streams"][0]; dur = float(pr["format"]["duration"]); W, H = st["width"], st["height"]; fr = st["r_frame_rate"]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(np.float32); n = len(a)
d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2)); dup = float((d < 0.02).mean())
fps_v = (lambda q: float(q[0]) / float(q[1]))(fr.split("/")) if "/" in fr else float(fr)
run = best = 0                                                   # longest run of consecutive near-identical frames = a frozen picture
for x in (d < 0.02):
    run = run + 1 if x else 0; best = max(best, run)
frozen_s = best / max(fps_v, 1)
r = subprocess.run(["ffmpeg", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); Pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r); lufs = float(I[-1]) if I else -99; peak = float(Pk[-1]) if Pk else 0
hook_move = float(np.abs(a[min(6, n - 1)] - a[0]).mean() + np.abs(a[min(30, n - 1)] - a[0]).mean())
res = {"fps_is_60": fr == "60/1", "size_ok": (W, H) in ((540, 960), (1080, 1920)), "duration_ok": float(os.environ.get("GATE_DUR_MIN", os.environ.get("GATE_MIN_DUR", 17))) <= dur <= float(os.environ.get("GATE_DUR_MAX", 27.0)), "loudness_ok": abs(lufs + 16) <= 1.5, "peak_ok": peak <= -1.0,
       "hook_moves": hook_move > 1.0, "frames_unique": dup < 0.06, "no_frozen_picture": frozen_s <= 0.5, "no_shake": not meta.get("shake")}
# 2026-12-23: loop and text placement, invisible to the old gate.
lit = [float(a[max(0, n - 1 - k)].mean()) for k in (0, 25)]; res["ends_lit"] = lit[0] >= 0.6 * lit[1] or lit[1] < 6      # keeps STRATEGY_V2 item 5 (loop to frame 0). Not a proven killer: 27 of 49 films fade and the best-watched ones do too
c_ = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf", "fps=6,scale=270:480:flags=area,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
c_ = np.frombuffer(c_, np.uint8).reshape(-1, 480, 270, 3).astype(np.int16); R_, G_, B_ = c_[..., 0], c_[..., 1], c_[..., 2]
dk = c_.max(3) < 42; nb = dk.copy()
for sh in (1, 2): nb[:, sh:] |= dk[:, :-sh]; nb[:, :-sh] |= dk[:, sh:]; nb[:, :, sh:] |= dk[:, :, :-sh]; nb[:, :, :-sh] |= dk[:, :, sh:]
yel = (R_ > 225) & (G_ > 185) & (G_ < 245) & (B_ < 95) & nb; row = (yel.sum(2) > 5).mean(0); rows = np.where(row > 0.15)[0]; low = [int(r * 4) for r in rows if r > 240]
res["caption_rows_1920"] = [min(low), max(low) + 4] if low else None
res["caption_clear_of_title"] = (max(low) + 4 <= 1470) if low else True                                                      # YouTube draws channel name + title below about y 1460
if demo:
    s0, s1 = int(demo[0] * 60), min(int((demo[0] + demo[1]) * 60), n - 1)
    res["demo_moves_2s"] = demo[1] >= 2.0 and float(d[s0:s1].mean()) > 0.4
n_sh = len(meta.get("order", [])); avg_sh = dur / max(n_sh, 1)
cad = n_sh >= 11 and avg_sh <= 2.9                              # PLAYBOOK v9: 11+ shots, average shot <= 2.9 s
if os.environ.get("GATE_V9") == "1": res["cadence_v9"] = cad    # enforced only when GATE_V9=1 (new shorts); older shorts just report it
else: res["cadence_info"] = f"{n_sh} shots, avg {avg_sh:.2f}s, v9 {'ok' if cad else 'below target'}"
res.update(duration=round(dur, 2), lufs=lufs, peak_dbfs=peak, frames=n, dup_ratio=round(dup, 3), frozen_run_s=round(frozen_s, 2), hook_move=round(hook_move, 2))
for k, v in res.items():
    print(("PASS " if v is True else "FAIL " if v is False else "INFO ") + f"{k}: {v}")
json.dump(res, open(mp4 + ".gate.json", "w"), indent=1); sys.exit(0 if all(v for v in res.values() if isinstance(v, bool)) else 1)
