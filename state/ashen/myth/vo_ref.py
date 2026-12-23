# invented voices for the cast: a clean synthetic sample per character, used as the voice sample for the acting model
import soundfile as sf,numpy as np,librosa
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/m/kokoro-v1.0.onnx','/home/claude/tts/m/voices-v1.0.bin')
C=dict(Garrick=('bm_lewis',.95,-1.5,'en-gb'),KingVarro=('bm_george',.9,-2,'en-gb'),SableKnight=('bf_emma',1.0,-.5,'en-gb'),notpip=('am_puck',1.12,2.6,'en-us'),Oddly=('af_jessica',1.15,1,'en-us'),Nobody=('am_onyx',.86,-2.5,'en-us'),WulfWasHere=('bm_daniel',1.0,0,'en-gb'),oatmealboyy=('am_liam',1.05,1.5,'en-us'),bertthebaker=('am_santa',1.0,0,'en-us'),bricklayerr=('am_michael',.97,-1,'en-us'),
 Aldwynn=('am_fenrir',1.05,0,'en-us'),Thaddeuss=('bm_fable',1.05,.5,'en-gb'),LeofricIsHere=('am_eric',1.05,0,'en-us'),Sir_Nugget=('am_echo',1.05,1,'en-us'),tallulahh=('af_sky',1,0,'en-us'),LilMinnoww=('af_nova',1.05,1.5,'en-us'),GrubTheGrub=('am_adam',.98,-1,'en-us'),Harrowgatee=('bm_lewis',1.05,1,'en-gb'),cobblestonn=('bf_lily',1.05,0,'en-gb'),ZevOnCaffeine=('am_puck',1.25,0,'en-us'),Juniperrrr=('bf_isabella',1,0,'en-gb'),Fenwickk=('am_michael',1,1,'en-us'),MossyJoee=('am_onyx',.95,0,'en-us'),Quillonn=('af_river',1,0,'en-us'))
T="Listen to me. I told you this would happen, and nobody believed me! Now look at it. We have one chance left, so stay close, keep quiet, and do exactly what I say. Honestly? I kind of like it out here."
for n,(v,s,p,l) in C.items():
    a,sr=k.create(T,voice=v,speed=s,lang=l); a=librosa.effects.pitch_shift(a.astype(np.float32),sr=sr,n_steps=p) if p else a
    sf.write(f'ref/{n}.wav',a/abs(a).max()*.8,sr); print(n,round(len(a)/sr,1),flush=True)
