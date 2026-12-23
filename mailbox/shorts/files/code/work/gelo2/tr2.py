import json,soundfile as sf
from faster_whisper import WhisperModel
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2)
y,sr=sf.read('/home/claude/work/gelo2/g16.wav',dtype='float32'); print(sr,len(y)/sr,flush=True)
seg,_=m.transcribe(y,word_timestamps=True,vad_filter=True,beam_size=5,condition_on_previous_text=False,vad_parameters=dict(min_silence_duration_ms=150))
out=[]
for s in seg:
    out.append({"s":round(s.start,2),"e":round(s.end,2),"t":s.text.strip(),"p":round(s.avg_logprob,2),"w":[(round(w.start,2),round(w.end,2),w.word,round(w.probability,2)) for w in s.words]})
json.dump(out,open('/home/claude/work/gelo2/tr2.json','w')); print('done',len(out))
