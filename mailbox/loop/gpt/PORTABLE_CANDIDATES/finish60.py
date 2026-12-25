"""finish60.py <frames folder> <half frames folder> <voice folder> <mix.wav> <cuts, seconds with commas> <seconds> <out.mp4>
30 pictures a second -> 1080x1920, 60 a second, captions, soft light around bright things, sound. Put faces.json (from "<film>.py faces <frames folder> 270 480 1") next to the frames: then words over a face stop it. Every shot is smoothed alone, so nothing melts across a cut.
  python finish60.py frames half vo mix.wav 0,1.66,4.2,6.42,7.46,9.52,12.02,13.88,15.86 17.5 final.mp4
Then: judge.py final.mp4 (numbers), frame_check.py final.mp4 --at 0,1,2 (pictures), and your own eyes at half speed."""
import sys, os, subprocess, tempfile, shutil, math
if len(sys.argv) != 8: sys.exit(__doc__)
from half_frame_replace import replace
HERE = os.path.dirname(os.path.abspath(__file__)); src, HF, vo, mix, cuts, END, out = sys.argv[1:8]; END = float(END); C = [float(x) for x in cuts.split(",")]; N = round(END * 30)
if os.path.exists(out): sys.exit("STOP: output already exists; choose a new name")
if not C or abs(C[0])>1e-7 or any(b<=a for a,b in zip(C,C[1:])) or C[-1]>=END:
    sys.exit("STOP: invalid cut list")
tmp = tempfile.mkdtemp(prefix="fin_")
run = lambda *a, **k: subprocess.run(list(map(str, a)), check=True, **k)
first = [math.ceil(c * 30 - 1e-6) for c in C] + [N]; L = []; miss = [i + 1 for i in range(N) if not os.path.exists(f"{src}/f_{i + 1:04d}.png")]
if miss: sys.exit(f"{len(miss)} pictures are missing, the first is f_{miss[0]:04d}.png. Run the render again, it goes on where it stopped.")
for k in range(len(C)):
    n = first[k + 1] - first[k]
    if n<2: sys.exit("STOP: shot too short for interpolation")
    c = os.path.join(tmp, f"c{k}.mkv")
    run("ffmpeg", "-y", "-loglevel", "error", "-framerate", 30, "-start_number", first[k] + 1, "-i", os.path.join(src, "f_%04d.png"), "-frames:v", 2 * n, "-vf", f"trim=end_frame={n},minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop=8", "-c:v", "libx264", "-crf", 6, "-preset", "ultrafast", "-pix_fmt", "yuv444p", c)
    verified=os.path.join(tmp,f"verified{k}.mkv"); replace(c,src,HF,first[k],n,verified); L.append("file '" + verified.replace(os.sep, "/") + "'\n")
open(os.path.join(tmp, "l.txt"), "w").writelines(L); caps = os.path.join(tmp, "caps"); run(sys.executable, os.path.join(HERE, "captions.py"), vo, caps, 1080, 1920, END, env=dict(os.environ, CAPFPS="60", **({"CAP_FACES": os.path.join(src, "faces.json")} if os.path.exists(os.path.join(src, "faces.json")) else {})))
g = os.environ.get("GRADE", "eq=contrast=1.05:saturation=1.10")
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", 0, "-i", os.path.join(tmp, "l.txt"), "-framerate", 60, "-i", os.path.join(caps, "cap_%04d.png"), "-i", mix, "-filter_complex",
    f"[0:v]scale=1080:1920:flags=lanczos,{g},unsharp=5:5:0.45:5:5:0,split[a][b];[b]curves=all='0/0 0.78/0 1/1',scale=270:480,gblur=sigma=9,scale=1080:1920[h];[a]format=gbrp[a1];[h]format=gbrp[h1];[a1][h1]blend=all_mode=screen:all_opacity=0.35,format=yuv420p[v];[v][1:v]overlay=0:0:format=auto,format=yuv420p[o]",
    "-map", "[o]", "-map", "2:a", "-t", END, "-r", 60, "-c:v", "libx264", "-crf", 17, "-preset", "medium", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out)
shutil.rmtree(tmp); print("WROTE", out)
