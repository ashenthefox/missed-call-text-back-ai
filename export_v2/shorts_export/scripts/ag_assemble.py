"""usage: ag_assemble.py <frames_dir> <audio.wav> <final.mp4> "<caption line1>|<caption line2>"   (system python; ffmpeg + PIL)
Per-shot minterpolate 30->60 (no ghosting across cuts), 1080x1920, grade, one caption phrase 0.0-2.3 s, loudnorm -14 LUFS / TP -1.5."""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
frames, audio, final, cap = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
CUTS = [1, 37, 73, 109, 145, 187, 223, 280, 313]            # shot start frames (30 fps), last = N+1
tmp = tempfile.mkdtemp(prefix="agasm_"); run = lambda *a: subprocess.run(list(a), check=True)
clips = []
for i in range(len(CUTS) - 1):
    a, b = CUTS[i], CUTS[i + 1] - 1; c = os.path.join(tmp, f"c{i}.mkv"); n = b - a + 1
    run("ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(a), "-i", os.path.join(frames, "f_%04d.png"), "-frames:v", str(n),
        "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop=4", "-frames:v", str(2 * n), "-c:v", "libx264", "-crf", "8", "-preset", "ultrafast", "-pix_fmt", "yuv420p", c)
    clips.append(c)
open(os.path.join(tmp, "l.txt"), "w").write("".join(f"file '{c}'\n" for c in clips))
joined = os.path.join(tmp, "j.mkv"); run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-c", "copy", joined)
# caption png (Montserrat ExtraBold, white + black outline), lower third
f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", 118)
try: f.set_variation_by_name("ExtraBold")
except Exception: pass
im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lines = cap.split("|"); y = 1180
for ln in lines:
    w = d.textlength(ln, font=f); d.text(((1080 - w) / 2, y), ln, font=f, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255)); y += 150
cp = os.path.join(tmp, "cap.png"); im.save(cp)
D = 10.4
run("ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", cp, "-i", audio, "-filter_complex",
    f"[0:v]scale=1080:1920:flags=lanczos,eq=saturation=1.4:contrast=1.06:gamma=0.97,unsharp=5:5:0.45[v];[v][1:v]overlay=0:0:enable='between(t,0.05,2.3)',format=yuv420p[o];"
    f"[2:a]loudnorm=I=-14:TP=-2:LRA=7,alimiter=limit=0.82:level=0,aresample=48000,apad=whole_dur={D},atrim=0:{D}[a]",
    "-map", "[o]", "-map", "[a]", "-t", str(D), "-r", "60", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final)
print("ok", final)
