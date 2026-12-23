import numpy as np,subprocess,json,soundfile as sf,librosa,re,sys
V=sys.argv[1]; tm=json.load(open(sys.argv[2]))
# audio
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',V,'-ac','1','-ar','16000','/tmp/o.wav']); y,sr=sf.read('/tmp/o.wav',dtype='float32')
rms=librosa.feature.rms(y=y,frame_length=640,hop_length=160)[0]; db=20*np.log10(rms+1e-6)
sp=np.zeros(len(db),bool)
for s in tm: sp[max(int((s['start']-0.08)*100),0):int((s['end']+0.08)*100)+1]=True
ev=[];cur=None
for i in np.where((~sp)&(db>-31))[0]:
    if cur and i-cur[1]<=8: cur[1]=i
    else:
        if cur: ev.append(cur)
        cur=[i,i]
if cur: ev.append(cur)
ev=[e for e in ev if e[1]-e[0]>=4]; dur=len(y)/sr
print('OURS dur %.1f s, non-speech share %.0f%%, speech median %.1f dB, nonspeech events %d (%.1f/min), median peak %.1f dB'%(dur,100*(~sp).mean(),np.percentile(db[sp],50),len(ev),len(ev)/(dur/60),np.median([db[a:b+1].max() for a,b in ev]) if ev else 0))
gaps=[(tm[i]['end'],tm[i+1]['start']) for i in range(len(tm)-1) if tm[i+1]['start']-tm[i]['end']>0.3]
print('gap level mean %.1f dB'%np.mean([db[int(a*100)+8:int(b*100)-3].mean() for a,b in gaps if int(b*100)-3>int(a*100)+8]))
# visual: luminance arc at 5 fps
cmd=['ffmpeg','-loglevel','error','-i',V,'-vf','fps=5,scale=108:192:flags=area','-f','rawvideo','-pix_fmt','rgb24','-']
p=subprocess.run(cmd,capture_output=True).stdout; a=np.frombuffer(p,np.uint8).reshape(-1,192,108,3)[:,12:140,:88]
L=a.mean((1,2,3)); np.save('/tmp/L_'+sys.argv[3]+'.npy',L); print('frames',len(L),'L decile',[int(x.mean()) for x in np.array_split(L,10)],'night(<85) %.0f%%'%(100*(L<85).mean()))
