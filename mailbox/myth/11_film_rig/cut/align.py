# when is each word said: spoken lines of the characters + narration
import json,re,os,sys,numpy as np,soundfile as sf,librosa
from faster_whisper import WhisperModel
w=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('TH','1')))
O=json.load(open('words.json')) if os.path.exists('words.json') else {}
nz=lambda s:re.sub(r"[^a-z0-9]",'',s.lower())
def go(i,txt,f):
    y,sr=sf.read(f); y=y if y.ndim==1 else y.mean(1); d=len(y)/sr; y=librosa.resample(y.astype(np.float32),orig_sr=sr,target_sr=16000)
    seg,_=w.transcribe(y,word_timestamps=True,beam_size=3,initial_prompt=txt); H=[(nz(q.word),q.start,q.end) for s in seg for q in (s.words or []) if nz(q.word)]
    ws=txt.split(); T=[None]*len(ws)
    # line up what was heard with the text
    import difflib
    sm=difflib.SequenceMatcher(None,[nz(x) for x in ws],[h[0] for h in H],autojunk=False)
    for a,b,n in sm.get_matching_blocks():
        for k in range(n): T[a+k]=[H[b+k][1],H[b+k][2]]
    # energy bounds
    e=np.abs(y); th=e.max()*.06; on=np.where(e>th)[0]; s0,s1=on[0]/16000,min(d,on[-1]/16000+.05)
    n=[len(nz(x))+2 for x in ws]; k=0
    while k<len(ws):
        if T[k] is None:
            j=k
            while j<len(ws) and T[j] is None: j+=1
            a=T[k-1][1] if k else s0; b=T[j][0] if j<len(ws) else s1; b=max(b,a+.05*(j-k)); tot=sum(n[k:j]); c=a
            for q in range(k,j): T[q]=[c,c+(b-a)*n[q]/tot]; c=T[q][1]
            k=j
        else: k+=1
    T[0][0]=min(T[0][0],max(s0-.02,0)) if T[0][0]>s0+.25 else T[0][0]
    O[i]=[[round(a,3),round(b,3)] for a,b in T]
if sys.argv[1]=='d':
    L=json.load(open('/home/claude/myth/vo/lines.json'))
    for i,(who,t) in L.items():
        if i in O: continue
        f=f'/home/claude/myth/vo/ogg/{i}.ogg'
        if os.path.exists(f): go(i,t,f)
else:
    from narr import N
    for i,t in N.items(): go(i,t,f'../vo/final/{i}.wav')
json.dump(O,open('words.json','w')); print(len(O))
