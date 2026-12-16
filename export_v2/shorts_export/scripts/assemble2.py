"""Multi-shot assemble: per-shot interpolation (no morphing across cuts), grade, captions, SFX, mix, loudness QA.
usage: python assemble2.py <frames_dir> <render_fps> <vo_dir> <final.mp4> <cut_frames e.g. 1,49,97,145> <total_frames>
"""
import sys, os, json, subprocess, tempfile, re

frames, rfps, vodir, final = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
cuts = [int(x) for x in sys.argv[5].split(",")]; N = int(sys.argv[6])
STEP, TFPS = 24 // rfps, 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
timings = json.load(open(os.path.join(vodir, "timings.json")))
tmp = tempfile.mkdtemp(prefix="asm_")

def run(*a, **k): return subprocess.run(list(a), check=True, **k)
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

# 1. per-shot clips (interpolate inside a shot only)
clips, bounds, t = [], [], 0.0
ranges = [(cuts[i], (cuts[i + 1] - 1) if i + 1 < len(cuts) else N) for i in range(len(cuts))]
for k, (a, b) in enumerate(ranges):
    files = [os.path.join(frames, f"f_{f:04d}.png") for f in range(a, b + 1, STEP) if os.path.exists(os.path.join(frames, f"f_{f:04d}.png"))]
    assert files, f"no frames for shot {k} ({a}-{b})"
    for i, src in enumerate(files):
        os.symlink(os.path.abspath(src), os.path.join(tmp, f"s{k}_{i:04d}.png"))
    clip = os.path.join(tmp, f"clip{k}.mp4")
    run("ffmpeg", "-y", "-loglevel", "error", "-framerate", str(rfps), "-i", os.path.join(tmp, f"s{k}_%04d.png"),
        "-vf", ("minterpolate=fps=%d:mi_mode=mci:mc_mode=aobmc:vsbmc=1" % TFPS if os.environ.get("INTERP") else f"fps={TFPS}") + ",format=yuv420p",
        "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", clip)
    clips.append(clip); t += dur(clip); bounds.append(t)
cut_times = bounds[:-1]; D = bounds[-1]
open(os.path.join(tmp, "list.txt"), "w").write("".join(f"file '{c}'\n" for c in clips))
joined = os.path.join(tmp, "joined.mp4")
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy", joined)

# 2. SFX: whoosh on every cut, rumble bed rising across the clip, boom 0.5 s before the end
sfx_inputs, parts = [], []
for i, ct in enumerate(cut_times):
    d = int(max(ct - 0.25, 0) * 1000)
    sfx_inputs += ["-f", "lavfi", "-i", f"anoisesrc=d=0.7:c=pink:a=0.7,highpass=f=500,lowpass=f=6000,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.4,adelay={d}|{d}"]
    parts.append(f"[{i + 1}]volume=0.6[w{i}]")
n = len(cut_times)
sfx_inputs += ["-f", "lavfi", "-i", f"anoisesrc=d={D}:c=brown:a=0.9,lowpass=f=140,afade=t=in:d={D}"]
bd = int((D - 0.5) * 1000)
sfx_inputs += ["-f", "lavfi", "-i", f"sine=f=52:d=0.9,afade=t=out:st=0.05:d=0.85,volume=4,adelay={bd}|{bd}"]
fc = f"[0]anull[vo];" + ";".join(parts) + (";" if parts else "") + f"[{n + 1}]volume=0.35[rm];[{n + 2}]volume=0.9[bm];" + \
     "[vo]" + "".join(f"[w{i}]" for i in range(n)) + "[rm][bm]" + f"amix=inputs={n + 3}:normalize=0,alimiter=limit=0.85:level=0,atrim=0:{D:.3f}[a]"
sfxmix = os.path.join(tmp, "audio.wav")
run("ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(vodir, "vo.wav"), *sfx_inputs, "-filter_complex", fc, "-map", "[a]", sfxmix)

# 3. captions: short chunks (<=14 chars) timed by character share
def chunks(tm, maxc=14):
    cur, out = [], []
    for w in tm["text"].upper().replace("'", "").replace(":", "").replace("%", "").replace(",", "").split():
        if cur and len(" ".join(cur + [w])) > maxc: out.append(cur); cur = [w]
        else: cur.append(w)
    if cur: out.append(cur)
    tot = sum(len(" ".join(c)) for c in out); x, res = tm["start"], []
    for c in out:
        s = " ".join(c); dd = (tm["end"] - tm["start"]) * len(s) / tot; res.append((s, x, x + dd)); x += dd
    return res
caps = ",".join(f"drawtext=fontfile={FONT}:text='{s}':fontsize=w*0.085:fontcolor=white:borderw=5:bordercolor=black:x=(w-text_w)/2:y=h*0.70:enable='between(t,{a:.3f},{b:.3f})'"
                for tm in timings for s, a, b in chunks(tm))

# 4. grade + vignette + grain, captions on top, fade to black
grade = ("eq=contrast=1.10:saturation=1.20:gamma=0.97,colorbalance=rs=0.03:bs=-0.03:rh=0.04:bh=-0.03,"
         "unsharp=5:5:0.5,vignette=PI/5,noise=alls=4:allf=t+u")
vf = f"{grade},{caps},fade=t=out:st={D - 0.18:.3f}:d=0.18,format=yuv420p"
run("ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", sfxmix, "-vf", vf, "-map", "0:v", "-map", "1:a",
    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k", "-shortest", final)

# 5. audio QA: integrated loudness + true peak
r = subprocess.run(["ffmpeg", "-nostats", "-i", final, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
print(f"WROTE {final} {D:.2f}s cuts@{[round(c, 2) for c in cut_times]}  loudness={I[-1] if I else '?'} LUFS  true-peak={P[-1] if P else '?'} dBFS")
