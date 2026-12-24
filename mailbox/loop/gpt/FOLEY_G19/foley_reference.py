"""Measure actual CC0 public listening previews; no synthesis or music.
Materials are specific objects, not universal constants."""
from pathlib import Path
import hashlib,json,re,subprocess,urllib.request
import numpy as np
from scipy.signal import find_peaks
D=Path('P1_NEXT/FOLEY_REFERENCE');D.mkdir(exist_ok=True)
sources={
'plastic':('https://freesound.org/people/stevielematt/sounds/707823/','small plastic container'),
'metal':('https://freesound.org/people/BenjaminNelan/sounds/410363/','metal surface'),
'glass':('https://freesound.org/people/zembacraftworks/sounds/427389/','single tap on glass'),
'ceramic':('https://freesound.org/people/johnnydekk/sounds/615308/','ceramic cup'),
'wood':('https://freesound.org/people/Raclure/sounds/405550/','two stiff wooden pieces')
}
sr=48000
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
report=[]
for name,(url,obj) in sources.items():
 try:
  page=get(url); s=page.decode('utf8','replace');(D/(name+'_page.html')).write_bytes(page)
  urls=sorted(set(re.findall(r'https://cdn\.freesound\.org/previews/[^"\s<>]+-hq\.mp3',s)))
  assert len(urls)==1,(name,urls)
  assert 'publicdomain/zero/1.0' in s or 'Creative Commons 0' in s,'license text absent'
  preview=urls[0]; b=get(preview); p=D/(name+'.mp3');p.write_bytes(b)
  raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-vn','-ac','1','-ar',str(sr),'-f','f32le','-'])
  x=np.frombuffer(raw,dtype=np.float32);assert len(x)>0
  # 5 ms RMS, peak and first -20/-40dB crossing sustained three bins;
  # select the strongest impact, ending at next transient or full file.
  N=round(.005*sr);a=x[:len(x)//N*N].reshape(-1,N);rms=np.sqrt(np.mean(a*a,axis=1));pk=int(rms.argmax());db=20*np.log10(np.maximum(rms,1e-10)/rms[pk])
  def decay_at(thresh):
   for i in range(pk+1,len(db)-2):
    if np.max(db[i:i+3])<=thresh:return round((i-pk)*.005,3)
   return None
  # frequency analysis excluding transient first 5 ms from peak, window up to 100 ms.
  start=(pk+1)*N;end=min(len(x),start+round(.1*sr));w=x[start:end]
  if len(w)<64: raise ValueError('too short for spectral fit')
  nfft=8192;sp=np.abs(np.fft.rfft(w*np.hanning(len(w)),n=nfft));freq=np.fft.rfftfreq(nfft,1/sr); peaks,_=find_peaks(sp,distance=6,prominence=sp.max()*.035)
  peaks=[int(i) for i in peaks if 80<=freq[i]<=10000]
  ranked=sorted(peaks,key=lambda i:sp[i],reverse=True)[:6]
  modes=sorted(round(float(freq[i]),1) for i in ranked)
  d20=decay_at(-20);d40=decay_at(-40)
  pwr=sp**2;centroid=float(np.sum(freq*pwr)/max(np.sum(pwr),1e-20))
  # effective amplitude decay coefficient based on -20 dB crossing; not a precise modal loss fit
  k_eff=None if d20 is None or d20<=0 else round(np.log(10)/d20,2)
  row={'material':name,'object':obj,'source':url,'preview':preview,'cc0_claim_verified':True,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'duration_s':round(len(x)/sr,4),'impact_peak_s':round(pk*.005,3),'t20_s':d20,'t40_s':d40,'effective_decay_s_inverse':k_eff,'dominant_frequency_hz':round(float(freq[ranked[0]]),1) if ranked else None,'modes_hz':modes,'spectral_power_centroid_hz':round(centroid,1),'window_s':round(len(w)/sr,4)}
  report.append(row);print(json.dumps(row),flush=True)
 except Exception as e:print(json.dumps({'material':name,'error':str(e)}),flush=True)
(D/'measurements.json').write_text(json.dumps(report,indent=2));print('measured',len(report),'of',len(sources),flush=True)
