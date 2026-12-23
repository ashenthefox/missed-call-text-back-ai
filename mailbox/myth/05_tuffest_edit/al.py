import json,subprocess,numpy as np,difflib,re
from faster_whisper import WhisperModel
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2); D=json.load(open('vo/dur.json')); O={}
nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
for n,(d,t) in D.items():
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'vo/{n}.wav','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(a,word_timestamps=True,beam_size=1); w=[(x.word.strip(),x.start,x.end) for q in s for x in q.words]
    S=t.split(); st=[None]*len(S); en=[None]*len(S)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[nz(x) for x in S],[nz(x[0]) for x in w]).get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): st[i1+k]=w[j1+k][1]; en[i1+k]=w[j1+k][2]
        elif tag=='replace':
            a0=w[j1][1]; b0=w[j2-1][2]; L=[len(x)+1 for x in S[i1:i2]]; c=0
            for k in range(i2-i1): st[i1+k]=a0+(b0-a0)*c/sum(L); c+=L[k]; en[i1+k]=a0+(b0-a0)*c/sum(L)
    for k in range(len(S)):
        if st[k] is None: st[k]=en[k-1] if k else 0.0; en[k]=st[k]+.2
    O[n]=[(S[k],round(float(st[k]),2),round(float(min(en[k],d)),2)) for k in range(len(S))]; h=' '.join(x[0] for x in w)
    if nz(h)!=nz(t): print(n,'| SCRIPT',t,'| HEARD',h)
json.dump(O,open('vo/words.json','w'))
