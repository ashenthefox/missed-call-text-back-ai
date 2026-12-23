import sys, wave, numpy as np
from faster_whisper import WhisperModel
w=wave.open(sys.argv[1]); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
s,_=WhisperModel("base.en",compute_type="int8",device="cpu").transcribe(a); print(" ".join(x.text.strip() for x in s))
