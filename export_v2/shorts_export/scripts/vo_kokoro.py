"""Kokoro-82M (Apache-2.0) narration at explicit start times + broadcast-style chain.
usage: python vo_kokoro.py <voice> <speed> <outdir> "start|text" ["start|text" ...]
Writes outdir/vo.wav (loudness-normalised) and outdir/timings.json (start/end per line).
"""
import sys, os, json, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

voice, speed, out, items = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4:]
os.makedirs(out, exist_ok=True)
k = Kokoro("assets/kokoro/kokoro-v1.0.onnx", "assets/kokoro/voices-v1.0.bin")
SR, timings, tracks, end_all = 24000, [], [], 0.0
for i, it in enumerate(items):
    start, text = it.split("|", 1)
    start = float(start)
    wav, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
    assert sr == SR
    dur = len(wav) / sr
    if timings and start < timings[-1]["end"]:
        print(f"WARN line {i} overlaps previous by {timings[-1]['end'] - start:.2f}s")
    timings.append({"text": text, "start": round(start, 3), "end": round(start + dur, 3)})
    tracks.append((start, wav)); end_all = max(end_all, start + dur)
buf = np.zeros(int((end_all + 0.3) * SR), dtype=np.float32)
for start, wav in tracks:
    a = int(start * SR); buf[a:a + len(wav)] += wav.astype(np.float32)
raw = os.path.join(out, "vo_raw.wav"); sf.write(raw, buf, SR)
chain = ("highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=60:makeup=5,"
         "equalizer=f=3000:width_type=q:w=1:g=2.5,loudnorm=I=-16:TP=-1.5:LRA=7")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", chain, "-ar", "48000", os.path.join(out, "vo.wav")], check=True)
json.dump(timings, open(os.path.join(out, "timings.json"), "w"), indent=1)
print(json.dumps(timings))
