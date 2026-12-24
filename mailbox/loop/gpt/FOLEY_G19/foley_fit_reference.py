from pathlib import Path
import json,math,subprocess
import numpy as np
from scipy.signal import find_peaks,stft
D=Path('P1_NEXT/FOLEY_REFERENCE');M=json.loads((D/'measurements.json').read_text())
old={'plastic':([1,1.58,2.31,3.47,4.9,6.3],46,310,.55,5200),'metal':([1,1.47,2.09,2.56,3.39,4.08,5.3],11,520,.30,9000),'glass':([1,2.65,5.04,7.9],9,2100,.18,12000),'ceramic':([1,1.87,2.93,4.36,6.1],15,640,.35,8000),'wood':([1,1.73,2.61,3.8],52,170,.50,2600)}
sr=48000
result=[]
for row in M:
 name=row['material'];p=D/(name+'.mp3');x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar',str(sr),'-f','f32le','-']),np.float32)
 start=int((row['impact_peak_s']+.005)*sr);w=x[start:start+int(.1*sr)];nff=8192
 amp=np.abs(np.fft.rfft(w*np.hanning(len(w)),nfft:=nff));f=np.fft.rfftfreq(nff,1/sr)
 peaks,_=find_peaks(amp,distance=6,prominence=amp.max()*.025)
 sel=[]
 for i in sorted((int(i) for i in peaks if 80<=f[i]<=10000), key=lambda i:amp[i],reverse=True):
  if all(abs(f[i]-f[j])>max(80,.025*max(f[i],f[j])) for j in sel):sel.append(i)
  if len(sel)>=5:break
 sel.sort();ref=min(float(f[i]) for i in sel)
 vals=[{'hz':round(float(f[i]),1),'ratio_to_lowest':round(float(f[i])/ref,3),'relative_db':round(20*math.log10(float(amp[i]/max(amp[sel]))),1)} for i in sel]
 ratios,dk,f0,cn,br=old[name];d20=math.log(10)/dk
 result.append({'material':name,'object':row['object'],'old_size1_f0_hz':f0,'old_mode_ratios':ratios,'old_dk_s_inverse':dk,'old_t20_s_analytical_single_mode_size1':round(d20,4),'observed_t20_s':row['t20_s'],'observed_effective_dk':row['effective_decay_s_inverse'],'observed_peaks':vals,'suggestion':'Keep generic MAT; this is a measured object-specific candidate, not a size-normalized material fit. Need independent recordings of same-sized objects and blind sound listening before replacing coefficients.'})
(D/'candidate_parameters.json').write_text(json.dumps(result,indent=2))
for q in result: print(json.dumps(q))
