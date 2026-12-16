"""align_words.py <vo_dir>  ->  raw_words.json (per-line Whisper, clamped to each line's window) then words.json (script-matched).
Per-line decoding (idea from the ChatGPT repo): each narrated line is transcribed on its own audio slice with the script line as
initial_prompt, so a word can never drift into the neighbouring line. Decodes with ffmpeg (avoids the PyAV crash).
Run inside venv_tts:  python3 scripts/align_words.py vo9"""
import os, sys, json, subprocess
os.environ.setdefault("TQDM_DISABLE", "1")
import numpy as np, soundfile as sf
d = sys.argv[1]; tmp = os.path.join(d, "vo16k.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(d, "vo.wav"), "-ac", "1", "-ar", "16000", tmp], check=True)
audio, _ = sf.read(tmp, dtype="float32"); lines = json.load(open(os.path.join(d, "timings.json")))
from faster_whisper import WhisperModel
wm = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
raw = []
for L in lines:
    st = max(0, round((L["start"] - 0.05) * 16000)); en = min(len(audio), round((L["end"] + 0.05) * 16000))
    segs, _ = wm.transcribe(audio[st:en], word_timestamps=True, language="en", beam_size=5, condition_on_previous_text=False, initial_prompt=L["text"])
    for sg in segs:
        for w in sg.words or []:
            if not w.word.strip(): continue
            b = max(L["start"], st / 16000 + w.start); e = min(L["end"], max(b, st / 16000 + w.end))
            raw.append({"word": w.word.strip(), "start": round(b, 4), "end": round(e, 4), "probability": float(w.probability), "line": L["id"]})
json.dump(raw, open(os.path.join(d, "raw_words.json"), "w"), indent=1); print(len(raw), "raw words")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align_reconcile; align_reconcile.run(d)
