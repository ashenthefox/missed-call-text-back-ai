import numpy as np,soundfile as sf,librosa,json,re
y,sr=sf.read('g16.wav',dtype='float32'); y=y.mean(1) if y.ndim>1 else y
t=json.load(open('/home/claude/work/gelo/tr.json'))
for s in t: s['s']-=14.3; s['e']-=14.3
hop=320
f0,vf,vp=librosa.pyin(y,fmin=80,fmax=420,sr=sr,frame_length=1024,hop_length=hop,fill_na=np.nan)
np.save('f0.npy',np.c_[f0,vp]); print('pyin done',len(f0))
