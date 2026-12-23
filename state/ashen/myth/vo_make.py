# act out every line in vo/lines.json. Up to 3 takes, keeps the first one that a speech recogniser hears correctly
import sys,os,json,re,time,zlib,numpy as np,soundfile as sf,torch,librosa,warnings; warnings.filterwarnings('ignore')
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
torch.set_grad_enabled(False); torch.set_num_threads(2); os.chdir('/home/claude/myth/vo')
import chatterbox
EX=dict(A=.55,Garrick=.5,KingVarro=.4,SableKnight=.5,notpip=.85,Oddly=.75,Nobody=.3); m=ChatterboxTTS.from_pretrained('cpu'); m.DEC_COND_LEN=int(4.5*24000); _o=m.s3gen.inference
def _i(*a,**k):
    k['n_cfm_timesteps']=6; t=time.time(); y=_o(*a,**k); print('   s3gen',round(time.time()-t,1),flush=True); return y
m.s3gen.inference=_i
w=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2)
NW={'10':'ten','5':'five','4':'four','40':'forty','6':'six','3':'three','11':'eleven','pitt':'pit','elitra':'elytra'}
nz=lambda s:[NW.get(q,q) for q in re.sub(r"[^a-z0-9 ]",'',s.lower().replace('-',' ')).split()]
def err(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        p,d[0]=d[0],i
        for j,y in enumerate(b,1): p,d[j]=d[j],min(d[j]+1,d[j-1]+1,p+(x!=y))
    return d[-1]/max(1,len(a))
SAY={'notpip':'not pip','Garrick':'Garrick'}
order=['A','notpip','SableKnight','KingVarro','Oddly','Nobody','Garrick']
while True:
    L=json.load(open('lines.json')); J=json.load(open('log.json')) if os.path.exists('log.json') else {}
    todo=[(i,n,t) for i,(n,t) in L.items() if i not in J]
    if not todo: break
    todo.sort(key=lambda q:(order.index(q[1].rstrip('!')) if q[1].rstrip('!') in order else 9,q[1])); who=todo[0][1].rstrip('!')
    ex=EX.get(who,.6); m.prepare_conditionals(f'ref/{who}.wav',exaggeration=ex)
    for i,n,t in [q for q in todo if q[1].rstrip('!')==who]:
        T=time.time(); best=None; txt=t.replace('notpip','not pip').strip('.') if t.startswith('...') else t.replace('notpip','not pip')
        loud=t.isupper() or '!' in t; e=min(1.1,ex+(.25 if loud else 0))
        for k in range(4):
            torch.manual_seed(zlib.crc32(i.encode())%9999+k*31)
            y=m.generate(txt,exaggeration=e,cfg_weight=.35 if loud else (.45 if k%2==0 else .55),temperature=.75).squeeze().numpy()
            f=int(.01*m.sr); v=np.sqrt((y[:len(y)//f*f].reshape(-1,f)**2).mean(1)); on=np.where(v>v.max()*.04)[0]
            if len(on)<5: continue
            y=y[max(0,on[0]*f-480):min(len(y),on[-1]*f+1800)]; d=len(y)/m.sr; nw=len(t.split())
            h=' '.join(q.text for q in w.transcribe(librosa.resample(y,orig_sr=m.sr,target_sr=16000).astype(np.float32),beam_size=3)[0]); c=err(nz(t),nz(h))+max(0,d-(1.1+nw*.55))*.5+max(0,(.25+nw*.13)-d)*2
            if best is None or c<best[0]: best=(c,y,h,d,k)
            if c<=.12 or (nw<=2 and k>=1 and c<=1.01): break
        c,y,h,d,k=best; sf.write(f'raw/{i}.wav',y,m.sr); J=json.load(open('log.json')) if os.path.exists('log.json') else {}; J[i]=dict(n=n,t=t,heard=h.strip(),err=round(c,2),dur=round(d,2),take=k); json.dump(J,open('log.json','w'),indent=0)
        print(i,round(c,2),round(d,1),'s |',t,'|',h.strip(),'|',round(time.time()-T),'s',flush=True)
print('ALL DONE')
