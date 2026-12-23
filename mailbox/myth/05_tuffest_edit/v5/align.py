import sys,json,re,numpy as np,torch,torchaudio,librosa,warnings; warnings.filterwarnings('ignore')
import torchaudio.functional as F
sys.path.insert(0,'/home/claude/tuff/me/py'); from lines import L
b=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H; m=b.get_model().eval(); lab=b.get_labels(); ix={c:i for i,c in enumerate(lab)}; O={}
for k,(t,_,_) in L.items():
    x,_=librosa.load(f'/home/claude/tuff/me/k/final/{k}.wav',sr=16000); w=re.sub(r"[^A-Z' ]",'',t.upper()).split(); pad=1600; x=np.pad(x/abs(x).max()*.8,(pad,pad))
    with torch.inference_mode(): e=torch.log_softmax(m(torch.from_numpy(x)[None])[0],-1)
    tk=[]; own=[]
    for i,q in enumerate(w):
        if i: tk.append(ix['|']); own.append(-1)
        for c in q: tk.append(ix[c]); own.append(i)
    al,sc=F.forced_align(e,torch.tensor([tk]),blank=0); sp=F.merge_tokens(al[0],sc[0].exp()); r=(len(x)/16000)/e.shape[1]; W=[[q.lower(),None,None] for q in w]
    for s,o in zip(sp,own):
        if o>=0:
            if W[o][1] is None: W[o][1]=round(s.start*r-.1,3)
            W[o][2]=round(s.end*r-.1,3)
    O[k]=W; print(k,' '.join(f'{a}@{max(0,s):.2f}' for a,s,_ in W), 'conf',round(float(sc.exp().mean()),2))
json.dump(O,open('words.json','w'))
