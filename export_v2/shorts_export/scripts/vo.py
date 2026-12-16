"""Per-line open-source TTS (Piper) -> vo.wav + timings.json (exact caption timing).
usage: python vo.py <voice.onnx> <outdir> "line one" "line two" ...
"""
import sys, os, json, subprocess, wave

voice, out, lines = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out, exist_ok=True)
GAP = 0.25  # seconds between lines
t, timings, parts = 0.0, [], []
for i, line in enumerate(lines):
    wav = os.path.join(out, f"line{i}.wav")
    subprocess.run([sys.executable, "-m", "piper", "-m", voice, "-f", wav, "--", line], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(wav) as w:
        dur = w.getnframes() / w.getframerate()
    timings.append({"text": line, "start": round(t, 3), "end": round(t + dur, 3)})
    parts.append((wav, t))
    t += dur + GAP
# place each line at its start time and mix to one track
cmd = ["ffmpeg", "-y", "-loglevel", "error"]
for wav, _ in parts:
    cmd += ["-i", wav]
filt = "".join(f"[{i}]adelay={int(s*1000)}|{int(s*1000)}[a{i}];" for i, (_, s) in enumerate(parts))
filt += "".join(f"[a{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0[o]"
subprocess.run(cmd + ["-filter_complex", filt, "-map", "[o]", os.path.join(out, "vo.wav")], check=True)
json.dump(timings, open(os.path.join(out, "timings.json"), "w"), indent=1)
print(json.dumps(timings))
