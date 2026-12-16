"""usage: cb_vo.py <outdir> [exaggeration] [cfg_weight] [temperature] [seed]
Chatterbox narration, v2 (fixes found in the audit of the v1 script and the ChatGPT "Ashen" copy of it).

Reads <outdir>/lines.json [{id,text,gap, optional: say, exaggeration, cfg, temperature}] and writes
  vo_raw.wav        un-mastered timeline (24 kHz)
  vo.wav            mastered 48 kHz, two-pass loudnorm to -16 LUFS / -1.5 dBTP (v1 was single-pass, drifted +-0.4 LU)
  timings.json      per line start/end/attempts/wer/rate
  words.json        word timings matched to the SCRIPT words (per-line Whisper + reconcile, via align_words.py; CB_WORDS=0 to skip)
  voice_report.json what happened to every take, so a bad voice is never a mystery

What v2 adds over v1
  1. Whisper decode through ffmpeg/numpy. v1 let faster-whisper decode with PyAV, and av==19 + faster-whisper==1.2.1 (the pinned pair)
     crashes with "open() got an unexpected keyword argument 'metadata_errors'" AFTER 8 minutes of synthesis.
  2. Every take is checked: transcript vs script (word error rate, numbers normalised), speech rate, hallucinated tail.
     A bad take is re-generated with a new seed (CB_TRIES, default 3); the best take wins. v1 shipped whatever came out.
  3. Even pacing: each line is time-stretched (pitch preserved) toward the median speech rate, clamped to 0.93x-1.12x.
     v1 lines ranged from 2.4 to 3.7 words/s, which the ear hears as the narrator speeding up and slowing down.
  4. Energy-based trimming relative to each take's own peak (v1 used a fixed absolute threshold that clipped soft endings),
     raised-cosine fades, per-take peak normalisation before the mix (no clipping into the compressor).
  5. Optional: say (respelling for TTS only, captions keep text), pronunciations.json {word: respelling},
     CB_REF=<wav> reference voice, per-line exaggeration/cfg/temperature overrides, CB_PRESET=calm|hype.
Env: CB_TRIES=3 CB_VERIFY=1 CB_WPS=<target words/s or 0 to disable> CB_WORDS=1 CB_REF= CB_PRESET=calm CB_GAP_SCALE=1.0 CB_MAX_WER=0.20
Test hook: CB_FAKE_DIR=<dir with <id>.<attempt>.wav> replaces the model (used by the tests, never needed in production)."""
import os, sys, json, re, subprocess, difflib
os.environ.setdefault("TQDM_DISABLE", "1")
import numpy as np, soundfile as sf

PRESETS = {"calm": (0.35, 0.5, 0.7), "hype": (0.60, 0.35, 0.8)}   # exaggeration, cfg_weight, temperature
out = sys.argv[1]; preset = PRESETS.get(os.environ.get("CB_PRESET", "calm"), PRESETS["calm"])
ex = float(sys.argv[2]) if len(sys.argv) > 2 else preset[0]; cfg = float(sys.argv[3]) if len(sys.argv) > 3 else preset[1]
tp = float(sys.argv[4]) if len(sys.argv) > 4 else preset[2]; seed = int(sys.argv[5]) if len(sys.argv) > 5 else 7
TRIES = max(1, int(os.environ.get("CB_TRIES", 3))); VERIFY = os.environ.get("CB_VERIFY", "1") == "1"; MAXWER = float(os.environ.get("CB_MAX_WER", 0.20))
WPS = float(os.environ.get("CB_WPS", -1)); GAP_SCALE = float(os.environ.get("CB_GAP_SCALE", 1.0)); REF = os.environ.get("CB_REF") or None
lines = json.load(open(os.path.join(out, "lines.json")))
pron_p = os.path.join(out, "pronunciations.json"); PRON = json.load(open(pron_p)) if os.path.isfile(pron_p) else {}
FAKE = os.environ.get("CB_FAKE_DIR")
SR = 24000
if not FAKE:
    import torch
    from chatterbox.tts import ChatterboxTTS
    model = ChatterboxTTS.from_pretrained(device=os.environ.get("CB_DEVICE","cpu"))  # CB_DEVICE=cuda|mps if available; SR = model.sr

# ---------------------------------------------------------------- helpers
def ffmpeg_f32(arr, sr, filt):
    """run a float32 mono array through an ffmpeg filter and return float32 (pitch-preserving atempo etc.)."""
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", filt, "-f", "f32le", "-ar", str(sr), "-ac", "1", "-"],
                       input=arr.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()
def to16k(arr, sr):
    from scipy.signal import resample_poly
    from math import gcd
    g = gcd(16000, sr); return resample_poly(arr, 16000 // g, sr // g).astype(np.float32)
_wm = None
def whisper():
    global _wm
    if _wm is None:
        from faster_whisper import WhisperModel
        _wm = WhisperModel("base.en", device="cpu", compute_type="int8")
    return _wm
def transcribe(arr16, words=True):
    segs, _ = whisper().transcribe(arr16, word_timestamps=words, language="en", beam_size=5, condition_on_previous_text=False)   # numpy in: PyAV is never involved
    return [w for sg in segs for w in sg.words]
NUMW = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion percent oh".split())
def norm_tokens(text):
    t = text.lower().replace("-", " ").replace("%", " percent ")
    toks = re.sub(r"[^a-z0-9 ]", " ", t).split(); res = []
    for w in toks:
        n = "NUM" if (w in NUMW or any(c.isdigit() for c in w)) else w
        if n == "NUM" and res and res[-1] == "NUM": continue
        res.append(n)
    return res
def wer(ref, hyp):
    a, b = norm_tokens(ref), norm_tokens(hyp)
    if not a: return 0.0
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1])); prev, d[j] = d[j], cur
    return d[len(b)] / len(a)
def trim_energy(w, floor_db=-45.0, lead_s=0.03, tail_s=0.10, hop=0.005):
    """trim to the first/last 5 ms frame within floor_db of this take's own peak; keep a little lead/tail for breath and consonant releases."""
    h = max(1, int(hop * SR)); n = len(w) // h
    if n == 0: return w
    e = np.sqrt(np.mean(w[:n * h].reshape(n, h) ** 2, axis=1) + 1e-12); peak = e.max()
    idx = np.where(e > peak * 10 ** (floor_db / 20))[0]
    if len(idx) == 0: return w
    a = max(int(idx[0] * h - lead_s * SR), 0); b = min(int((idx[-1] + 1) * h + tail_s * SR), len(w)); return w[a:b]
def fade(w, fi_s=0.012, fo_s=0.045):
    fi, fo = int(fi_s * SR), int(fo_s * SR)
    if len(w) > fi + fo:
        w[:fi] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fi)); w[-fo:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo))
    return w
def tts_text(L):
    t = L.get("say") or L["text"]
    for k, v in PRON.items(): t = re.sub(rf"\b{re.escape(k)}\b", v, t)
    return t
def synth(L, attempt):
    if FAKE:
        p = os.path.join(FAKE, f"{L['id']}.{attempt}.wav")
        if not os.path.isfile(p): p = os.path.join(FAKE, f"{L['id']}.0.wav")
        a, s = sf.read(p, dtype="float32"); assert s == SR, "fake take must be 24 kHz"; return a if a.ndim == 1 else a[:, 0]
    import torch
    torch.manual_seed(seed + attempt * 101)
    kw = dict(exaggeration=L.get("exaggeration", ex), cfg_weight=L.get("cfg", cfg), temperature=L.get("temperature", tp))
    if REF: kw["audio_prompt_path"] = REF
    return model.generate(tts_text(L), **kw).squeeze().numpy().astype(np.float32)

# ---------------------------------------------------------------- take every line (with checks)
takes, report = [], []
for L in lines:
    nwords = len(L["text"].split()); best = None; log = []
    for att in range(TRIES):
        w = synth(L, att); w = w / max(float(np.abs(w).max()), 1e-6) * 0.7                      # per-take peak normalise (-3 dBFS)
        w = trim_energy(w); d = len(w) / SR; rate = nwords / d; wr = 0.0; tail_cut = False; why = []
        if VERIFY:
            ws = transcribe(to16k(w, SR)); hyp = " ".join(x.word for x in ws); wr = wer(L["text"], hyp)
            if ws and d - ws[-1].end > 0.45: w = w[: int((ws[-1].end + 0.25) * SR)]; d = len(w) / SR; rate = nwords / d; tail_cut = True   # hallucinated tail
            if wr > MAXWER: why.append(f"wer {wr:.2f}")
        if not 1.6 <= rate <= 5.0: why.append(f"rate {rate:.2f} w/s")
        log.append({"attempt": att, "wer": round(wr, 3), "dur": round(d, 2), "rate": round(rate, 2), "tail_cut": tail_cut, "rejected": why})
        score = wr + (0.5 if why else 0.0)
        if best is None or score < best[0]: best = (score, w, wr)
        if not why: best = (score, w, wr); break
    takes.append(best[1]); report.append({"id": L["id"], "text": L["text"], "attempts": log, "chosen_wer": round(best[2], 3)})

# ---------------------------------------------------------------- even pacing: stretch each line toward the median rate
rates = [len(L["text"].split()) / (len(w) / SR) for L, w in zip(lines, takes)]
target = WPS if WPS > 0 else float(np.median(rates))
for i, (L, w) in enumerate(zip(lines, takes)):
    if WPS == 0: break
    f = float(np.clip(target / rates[i], 0.93, float(os.environ.get("CB_MAXSTRETCH", 1.12))))
    if abs(f - 1) > 0.02: takes[i] = fade(ffmpeg_f32(w, SR, f"atempo={f:.4f}")); report[i]["tempo"] = round(f, 3)

# ---------------------------------------------------------------- timeline
t, tracks, timings = float(os.environ.get("CB_LEAD", 0.05)), [], []   # rule 35: first word at ~0.05 s (was 0.4)
for L, w, r in zip(lines, takes, report):
    w = fade(w.copy()); d = len(w) / SR
    timings.append({"id": L["id"], "text": L["text"], "start": round(t, 3), "end": round(t + d, 3), "attempts": len(r["attempts"]), "wer": r["chosen_wer"], "rate": round(len(L["text"].split()) / d, 2)})
    tracks.append((t, w)); print("LINE", L["id"], round(d, 2), "attempts", len(r["attempts"]), "wer", r["chosen_wer"], flush=True); t += d + L["gap"] * GAP_SCALE
buf = np.zeros(int((t + 0.8) * SR), dtype=np.float32)
for s, w in tracks: a = int(s * SR); buf[a:a + len(w)] += w
sf.write(os.path.join(out, "vo_raw.wav"), buf, SR)

# ---------------------------------------------------------------- master: EQ + compression, then TWO-PASS loudnorm (linear) to -16 LUFS / -1.5 dBTP
chain = "highpass=f=80,equalizer=f=250:width_type=q:w=1:g=-1.5,acompressor=threshold=-21dB:ratio=3:attack=4:release=70:makeup=4,equalizer=f=3200:width_type=q:w=1:g=2.5,lowpass=f=11000"
pre = os.path.join(out, "vo_pre.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(out, "vo_raw.wav"), "-af", chain, "-ar", "48000", pre], check=True)
p1 = subprocess.run(["ffmpeg", "-nostats", "-i", pre, "-af", "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
m = json.loads(p1[p1.rindex("{"): p1.rindex("}") + 1])
ln = (f"loudnorm=I=-16:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pre, "-af", ln, "-ar", "48000", os.path.join(out, "vo.wav")], check=True); os.remove(pre)
json.dump(timings, open(os.path.join(out, "timings.json"), "w"), indent=1)

# ---------------------------------------------------------------- word timings: per-line Whisper (script line as prompt) reconciled to the SCRIPT tokens
nwords = 0
if os.environ.get("CB_WORDS", "1") == "1":
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.join(here, "align_words.py"), out], capture_output=True, text=True)
    if r.returncode == 0 and os.path.isfile(os.path.join(out, "words.json")):
        nwords = len(json.load(open(os.path.join(out, "words.json")))); print(r.stdout.strip().splitlines()[-1], flush=True)
    else:                                                    # fallback: whole-file transcription (ffmpeg decode), '90' '%' merged
        print("align_words.py failed, using the plain transcript:", (r.stderr or "")[-300:], flush=True)
        raw16 = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(out, "vo.wav"), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
        words = []
        for w in transcribe(np.frombuffer(raw16, dtype=np.float32).copy()):
            tok = {"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
            if tok["w"] in ("%", "%.", "%,") and words: words[-1]["w"] += tok["w"]; words[-1]["e"] = tok["e"]
            else: words.append(tok)
        json.dump(words, open(os.path.join(out, "words.json"), "w"), indent=1); nwords = len(words)
json.dump({"settings": {"exaggeration": ex, "cfg": cfg, "temperature": tp, "seed": seed, "preset": os.environ.get("CB_PRESET", "calm"), "target_wps": round(target, 2),
           "verify": VERIFY, "tries": TRIES, "ref": REF}, "lines": report, "loudnorm_in": {"I": m["input_i"], "TP": m["input_tp"], "LRA": m["input_lra"]}},
          open(os.path.join(out, "voice_report.json"), "w"), indent=1)
print("WORDS", nwords, "END", round(t, 2), flush=True)
