"""usage: assemble3.py <frames_dir> <vo_dir> <final.mp4> <cut_frames csv> <total_frames> <w> <h>
Frames are rendered every 2nd frame (odd numbers) = 12 fps, doubled to 24. Run with system python3 (captions need PIL)."""
import sys, os, json, subprocess, tempfile, re, random
frames, vodir, final, cuts, N, W, H = sys.argv[1], sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
HERE = os.path.dirname(os.path.abspath(__file__)); STEP, TFPS = 2, 24
T = {t["id"]: t for t in json.load(open(os.path.join(vodir, "timings.json")))}; tmp = tempfile.mkdtemp(prefix="asm3_")
def run(*a, **k): return subprocess.run(list(a), check=True, **k)
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())
clips, bounds, t = [], [], 0.0
ranges = [(cuts[i], (cuts[i + 1] - 1) if i + 1 < len(cuts) else N) for i in range(len(cuts))]
for k, (a, b) in enumerate(ranges):
    fl = [os.path.join(frames, f"f_{f:04d}.png") for f in range(a, b + 1, STEP) if os.path.exists(os.path.join(frames, f"f_{f:04d}.png"))]
    assert fl, f"no frames for shot {k}"
    for i, src in enumerate(fl): os.symlink(os.path.abspath(src), os.path.join(tmp, f"s{k}_{i:04d}.png"))
    clip = os.path.join(tmp, f"clip{k}.mp4")
    run("ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", os.path.join(tmp, f"s{k}_%04d.png"), "-vf", f"fps={TFPS},format=yuv420p", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", clip)
    clips.append(clip); t += dur(clip); bounds.append(t)
cut_times, D = bounds[:-1], bounds[-1]
open(os.path.join(tmp, "list.txt"), "w").write("".join(f"file '{c}'\n" for c in clips)); joined = os.path.join(tmp, "joined.mp4")
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy", joined)
# ---- captions (yellow current word) as a transparent PNG sequence
capdir = os.path.join(tmp, "caps"); run("python3", os.path.join(HERE, "captions.py"), vodir, capdir, str(W), str(H), f"{D:.3f}")
# ---- sound design: (label, lavfi source, delay_s, gain)
S = []; ms = lambda x: int(max(x, 0) * 1000)
for ct in cut_times: S.append(("whoosh", f"anoisesrc=d=0.7:c=pink:a=0.7,highpass=f=500,lowpass=f=6000,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.4", ct - 0.25, 0.45))
t_calm = T["calm"]["start"] - 0.05
S.append(("rumble", f"anoisesrc=d={t_calm:.2f}:c=brown:a=0.9,lowpass=f=150,afade=t=in:d={t_calm:.2f},afade=t=out:st={t_calm - 0.04:.2f}:d=0.04", 0.0, 0.55))   # rising chase rumble, hard cut = 'Nothing happened'
random.seed(5)
for i, tt in enumerate([15.45, 15.62, 15.9, 16.1, 16.4, 16.55, 16.95, 17.3, 17.55]):                                     # barrels bumping to a stop
    S.append(("thud", f"sine=f={random.choice([70, 80, 92, 105])}:d=0.22,afade=t=out:st=0.02:d=0.2", tt, 1.6))
td = T["twist"]["start"] - 0.1; dd = D - td
S.append(("drone", f"sine=f=58:d={dd:.2f},tremolo=f=5:d=0.4,afade=t=in:d={dd - 0.8:.2f},afade=t=out:st={dd - 0.15:.2f}:d=0.15", td, 0.22))
S.append(("hum", f"sine=f=233:d={dd:.2f},afade=t=in:d={dd - 1.0:.2f},afade=t=out:st={dd - 0.15:.2f}:d=0.15", td, 0.035))
bd = T["twist"]["end"] + 0.1; S.append(("boom", "sine=f=48:d=1.1,afade=t=out:st=0.04:d=1.0", bd, 2.8))
S.append(("hit", "anoisesrc=d=0.4:c=pink:a=0.8,lowpass=f=900,afade=t=out:st=0.02:d=0.35", bd, 0.5))
si, parts = [], []
for i, (lab, src, dl, g) in enumerate(S):
    si += ["-f", "lavfi", "-i", src]; d = ms(dl); parts.append(f"[{i + 1}]adelay={d}|{d},volume={g}[a{i}]")
fc = ";".join(parts) + ";[0]anull[vo];[vo]" + "".join(f"[a{i}]" for i in range(len(S))) + f"amix=inputs={len(S) + 1}:normalize=0,alimiter=limit=0.85:level=0,atrim=0:{D:.3f}[a]"
sfx = os.path.join(tmp, "audio.wav"); run("ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(vodir, "vo.wav"), *si, "-filter_complex", fc, "-map", "[a]", sfx)
# ---- grade + captions + fade
grade = "eq=contrast=1.08:saturation=1.18:gamma=0.98,colorbalance=rs=0.02:bs=-0.02:rh=0.04:bh=-0.03,unsharp=5:5:0.6,vignette=PI/5.5,noise=alls=3:allf=t+u"
fcv = f"[0:v]{grade}[g];[g][1:v]overlay=0:0:format=auto,fade=t=out:st={D - 0.18:.3f}:d=0.18,format=yuv420p[v]"
run("ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-framerate", str(TFPS), "-i", os.path.join(capdir, "cap_%04d.png"), "-i", sfx, "-filter_complex", fcv,
    "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k", "-shortest", final)
r = subprocess.run(["ffmpeg", "-nostats", "-i", final, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); Pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
print(f"WROTE {final} {D:.2f}s cuts@{[round(c, 2) for c in cut_times]} loudness={I[-1] if I else '?'} LUFS true-peak={Pk[-1] if Pk else '?'} dBFS")
