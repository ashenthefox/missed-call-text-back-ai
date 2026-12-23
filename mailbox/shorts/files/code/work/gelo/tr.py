import json
from faster_whisper import WhisperModel
m=WhisperModel("base.en",device="cpu",compute_type="int8")
seg,_=m.transcribe(__import__("soundfile").read("gelo.wav",dtype="float32")[0],word_timestamps=True,vad_filter=True,beam_size=1)
out=[]
for s in seg:
    out.append({"s":round(s.start,2),"e":round(s.end,2),"t":s.text.strip(),"w":[(round(w.start,2),round(w.end,2),w.word) for w in s.words]})
json.dump(out,open("tr.json","w"))
print(len(out))
