"""usage: gate60.py <final.mp4> <meta.json> [demo_start_s demo_seconds]  -> prints PASS/FAIL lines, writes <final.mp4>.gate.json, exit 1 on any FAIL.
Checks: 60 fps, 540x960 or 1080x1920, duration 26-48 s, loudness -16 +/-1.5 LUFS, true peak <= -1 dBFS, hook moves, frames unique (consecutive-duplicate ratio),
no camera shake in meta, demo shot visibly moves for >= 2.0 s."""
import sys, os, json, re, subprocess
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
# rule 35/36: the first word must be audible inside the first 0.15 s (GATE_V10=0 disables)
import subprocess as _sp, re as _re
_o = _sp.run(["ffmpeg", "-hide_banner", "-nostats", "-t", "0.15", "-i", mp4, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
_m = _re.search(r"mean_volume: (-?[0-9.]+|-inf) dB", _o)
v0_ok = True if __import__("os").environ.get("GATE_V10", "1") != "1" else bool(_m and _m.group(1) != "-inf" and float(_m.group(1)) > -50)
res = {"fps_is_60": fr == "60/1", "size_ok": (W, H) in ((540, 960), (1080, 1920)), "duration_26_48": float(__import__("os").environ.get("GATE_MIN_S","26")) <= dur <= float(__import__("os").environ.get("GATE_MAX_S","48")), "loudness_ok": abs(lufs + 16) <= 1.5, "peak_ok": peak <= -1.0, "voice_at_frame0": v0_ok,
       "hook_moves": hook_move > 1.0, "frames_unique": dup < 0.06, "no_frozen_picture": frozen_s <= 0.5, "no_shake": not meta.get("shake")}
if demo:
    s0, s1 = int(demo[0] * 60), min(int((demo[0] + demo[1]) * 60), n - 1)
    res["demo_moves_2s"] = demo[1] >= 2.0 and float(d[s0:s1].mean()) > 0.4
n_sh = len(meta.get("order", [])); avg_sh = dur / max(n_sh, 1)
cad = n_sh >= int(__import__('os').environ.get('GATE_MIN_SHOTS','11')) and avg_sh <= float(__import__('os').environ.get('GATE_MAX_AVG_SHOT','2.9'))                              # PLAYBOOK v9: 11+ shots, average shot <= 2.9 s
if os.environ.get("GATE_V9") == "1": res["cadence_v9"] = cad    # enforced only when GATE_V9=1 (new shorts); older shorts just report it
else: res["cadence_info"] = f"{n_sh} shots, avg {avg_sh:.2f}s, v9 {'ok' if cad else 'below target'}"
res.update(duration=round(dur, 2), lufs=lufs, peak_dbfs=peak, frames=n, dup_ratio=round(dup, 3), frozen_run_s=round(frozen_s, 2), hook_move=round(hook_move, 2))
for k, v in res.items():
    print(("PASS " if v is True else "FAIL " if v is False else "INFO ") + f"{k}: {v}")
json.dump(res, open(mp4 + ".gate.json", "w"), indent=1); sys.exit(0 if all(v for v in res.values() if isinstance(v, bool)) else 1)
