import soundfile as sf,numpy as np,json
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/m/kokoro-v1.0.onnx','/home/claude/tts/m/voices-v1.0.bin')

a,sr=k.create('Six.',voice='af_nova',speed=.95,lang='en-us'); i=np.where(np.abs(a)>.012)[0]; a=a[max(0,i[0]-400):i[-1]+1400]; sf.write('vo/n6.wav',a,sr); print(len(a)/sr)
