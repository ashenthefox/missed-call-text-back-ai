import sys, time, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("assets/kokoro/kokoro-v1.0.onnx", "assets/kokoro/voices-v1.0.bin")
print("VOICES", sorted(k.get_voices())[:60])
text = "He had four seconds. And the entire street was against him."
for v in ("am_adam", "af_heart", "bm_george"):
    t = time.time(); s, sr = k.create(text, voice=v, speed=1.1, lang="en-us")
    sf.write(f"out/kokoro_{v}.wav", s, sr); print(v, "dur", round(len(s)/sr,2), "s synth", round(time.time()-t,2), "s")
