# very short lines come out wrong on their own, so they are spoken inside a longer sentence and cut out by word times
import re
src=open('/home/claude/myth/src/vo_make.py').read().split('while True:')[0]; exec(src)
L=json.load(open('lines.json')); J=json.load(open('log.json'))
CT={('KingVarro','I typed it.'):('I typed it. I sat down and typed it.',3),('KingVarro','Take him.'):('Take him. Take him right now.',2),('Oddly','I scrolled up.'):('I scrolled up. I read all of it.',3),('notpip','Ashen.'):('Ashen. Please listen to me.',1),('notpip','No.'):('No. That one is mine.',1),('notpip','Wait.'):('Wait. Wait, I just remembered something.',1),('Oddly','Wait.'):('Wait. Hold on, look at this.',1),('A','...Garrick?'):('Garrick? Are you okay?',1),('Nobody','Run.'):('Run. You should run now.',1),('Nobody','Cute.'):('Cute. Try that again.',1),('KingVarro','Careful.'):('Careful. Think about what you say next.',1),('A','Hi.'):('Hi. How are you?',1),('A','Yes!'):('Yes! That is exactly it!',1),('SableKnight','Nobody?'):('Nobody? What do you mean?',1),('Garrick','Who?'):('Who? Who is that?',1),('Oddly',"Don't."):("Don't. I mean it.",1)}
cur=None
for i,(n,t) in L.items():
    if i in J and (J[i]['take']==9 or (J[i]['err']<=.3 and not((n,t) in CT and J[i]['dur']>1.3)) or t.startswith(('West gate','Everyone out','Ashen! Ashen','Your name tag'))) and not (t.startswith('Garrick saw me') and J[i]['take']!=9): continue
    who=n.rstrip('!')
    if who!=cur: m.prepare_conditionals(f'ref/{who}.wav',exaggeration=EX.get(who,.6)); cur=who
    long,nw=CT.get((n,t),(t.replace('notpip','not pip'),0)); best=None
    for k in range(5):
        torch.manual_seed(900+k*77+zlib.crc32(i.encode())%999); y=m.generate(long,exaggeration=EX.get(who,.6)+(.2 if '!' in t else 0),cfg_weight=.5,temperature=.7).squeeze().numpy()
        a16=librosa.resample(y,orig_sr=m.sr,target_sr=16000).astype(np.float32); ws=[q for s in w.transcribe(a16,beam_size=3,word_timestamps=True)[0] for q in s.words]; h=' '.join(q.word.strip() for q in ws); c=err(nz(long),nz(h))
        if best is None or c<best[0]:
            z=y
            if nw and len(ws)>nw:
                a,b=ws[nw-1].end,ws[nw].start; lo,hi=int(max(0,a-.12)*m.sr),int((b+.05)*m.sr); f=240; seg=y[lo:hi]; e=[np.sqrt((seg[q:q+f]**2).mean()) for q in range(0,max(f,len(seg)-f),f)]; cut=lo+int(np.argmin(e))*f; z=y[:cut]; z[-600:]*=np.linspace(1,0,600)
            best=(c,z.copy(),h)
        if c<=.1: break
    c,z,h=best; f=240; v=np.sqrt((z[:len(z)//f*f].reshape(-1,f)**2).mean(1)); on=np.where(v>v.max()*.04)[0]; z=z[max(0,on[0]*f-480):on[-1]*f+1500]
    sf.write(f'raw/{i}.wav',z,m.sr); J=json.load(open('log.json')); J[i]=dict(n=n,t=t,heard=h,err=round(min(c,.3),2),dur=round(len(z)/m.sr,2),take=9); json.dump(J,open('log.json','w'),indent=0); print('FIX',n,t,'|',h,'|',round(c,2),round(len(z)/m.sr,2),flush=True)
print('FIX DONE')
