"""qa_gate.py <video.mp4> [w h] - final gate before upload. Prints PASS/FAIL per check and writes <video>.gate.json + <video>.contact.png (12 frames).
Checks: 60 fps exactly, size, duration 26-48 s, integrated loudness -16 +/-1 LUFS, true peak <= -0.5 dBFS, no frozen start (hook moves in first 2 s),
and unique frames (no duplicated/stuck video). Look at the contact sheet yourself too: clipped text, tiny hero, wrong facts."""
import sys, json, subprocess, re, hashlib, os
v = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 540; H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=r_frame_rate,width,height,nb_read_frames:format=duration", "-of", "json", v]))
st = pr["streams"][0]; dur = float(pr["format"]["duration"])
r = subprocess.run(["ffmpeg", "-nostats", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); P = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
res = {"fps_is_60": st["r_frame_rate"] == "60/1", "size_ok": (st["width"], st["height"]) == (W, H), "duration_26_48": 26 <= dur <= 48, "loudness_ok": abs(I + 16) <= 1.0, "peak_ok": P <= -0.5}
tmp = v + ".frames"; os.makedirs(tmp, exist_ok=True); hs = []
for k, t in enumerate([0.2, 1.0, 1.9] + [dur * (i + 1) / 10 for i in range(9)]):
    f = f"{tmp}/{k:02d}.png"; subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=270:480", f], check=True); hs.append(hashlib.md5(open(f, "rb").read()).hexdigest())
res["hook_moves"] = hs[0] != hs[2]; res["frames_unique"] = len(set(hs)) == len(hs)
from PIL import Image
sheet = Image.new("RGB", (270 * 6, 480 * 2))
for k in range(12): sheet.paste(Image.open(f"{tmp}/{k:02d}.png"), ((k % 6) * 270, (k // 6) * 480))
sheet.save(v + ".contact.png"); res.update(duration=round(dur, 2), lufs=I, peak_dbfs=P, frames=int(st["nb_read_frames"]))
json.dump(res, open(v + ".gate.json", "w"), indent=1)
for k, ok in res.items():
    if isinstance(ok, bool): print(("PASS " if ok else "FAIL "), k)
print("duration", res["duration"], "lufs", I, "peak", P, "frames", res["frames"]); sys.exit(0 if all(x for x in res.values() if isinstance(x, bool)) else 1)
