"""Assemble rendered frames + VO + SFX + captions into a vertical MP4.
usage: python assemble.py <frames_dir> <render_fps> <out_dir_with_vo> <final.mp4> [target_fps]
"""
import sys, json, subprocess, os

frames, rfps, vodir, final = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
tfps = int(sys.argv[5]) if len(sys.argv) > 5 else 24
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
timings = json.load(open(os.path.join(vodir, "timings.json")))
n = len([f for f in os.listdir(frames) if f.endswith(".png")])
dur = n / rfps

def run(*a):
    subprocess.run(list(a), check=True)

# --- synthesized SFX (no downloads, no licensing): whoosh at start, boom at end
sfx = os.path.join(vodir, "sfx.wav")
run("ffmpeg", "-y", "-loglevel", "error",
    "-f", "lavfi", "-i", "anoisesrc=d=0.8:c=pink:a=0.6,highpass=f=400,lowpass=f=5000,afade=t=in:d=0.4,afade=t=out:st=0.4:d=0.4,adelay=50|50",
    "-f", "lavfi", "-i", f"sine=f=55:d=0.9,afade=t=out:st=0.05:d=0.85,volume=3,adelay={int((dur-0.5)*1000)}|{int((dur-0.5)*1000)}",
    "-filter_complex", "amix=inputs=2:normalize=0", sfx)

# --- captions: short word chunks (<=14 chars), timed by character share of each VO line
def chunks(t, maxc=14):
    cur, out = [], []
    for w in t["text"].upper().replace("'", "").replace(":", "").replace("%", "").split():
        if cur and len(" ".join(cur + [w])) > maxc:
            out.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur:
        out.append(cur)
    total = sum(len(" ".join(c)) for c in out)
    x, res = t["start"], []
    for c in out:
        s = " ".join(c); d = (t["end"] - t["start"]) * len(s) / total
        res.append((s, x, x + d)); x += d
    return res

caps = ",".join(
    f"drawtext=fontfile={FONT}:text='{s}':fontsize=w*0.085:fontcolor=white:borderw=5:bordercolor=black:"
    f"x=(w-text_w)/2:y=h*0.68:enable='between(t,{a:.3f},{b:.3f})'"
    for t in timings for s, a, b in chunks(t))
vf = f"minterpolate=fps={tfps}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,{caps},format=yuv420p"

run("ffmpeg", "-y", "-loglevel", "error",
    "-framerate", str(rfps), "-pattern_type", "glob", "-i", os.path.join(frames, "f_*.png"),
    "-i", os.path.join(vodir, "vo.wav"), "-i", sfx,
    "-filter_complex", f"[0:v]{vf}[v];[1:a]volume=1.0[a1];[2:a]volume=0.5[a2];[a1][a2]amix=inputs=2:normalize=0,atrim=0:{dur}[a]",
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k",
    "-shortest", final)
print("WROTE", final, f"{dur:.1f}s @ {tfps}fps")
