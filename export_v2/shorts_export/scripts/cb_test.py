import time, torch, torchaudio as ta
t=time.time()
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device="cpu")
print("load", round(time.time()-t,1), flush=True)
txt = "The vending machine gave him back more money than he put in. He laughed it off, and walked home."
t=time.time()
wav = m.generate(txt, exaggeration=0.4, cfg_weight=0.5, temperature=0.7)
d = wav.shape[-1]/m.sr
print("gen", round(time.time()-t,1), "audio", round(d,1), "RTF", round((time.time()-t)/d,1), flush=True)
ta.save("voicetest/cb_default.wav", wav, m.sr)
