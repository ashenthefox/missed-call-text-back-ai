import numpy as np,soundfile as sf,sys
b=open('/tmp/game.wav','rb').read(); i=b.find(b'data'); x=np.frombuffer(b[i+8:i+8+((len(b)-i-8)//8)*8],np.float32).reshape(-1,2)
s=float(sys.argv[1]); y=x[-int(s*44100):]; print('len',len(y)/44100,'peak',abs(y).max(),'clip share',(abs(y)>.99).mean()); sf.write(sys.argv[2],y,44100)
import librosa; m=librosa.resample(y.mean(1),orig_sr=44100,target_sr=16000); sf.write(sys.argv[2].replace('.wav','_16.wav'),m,16000)
