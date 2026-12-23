import numpy as np,subprocess
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','final.wav','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
s,_=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2).transcribe(a,beam_size=1)
for x in s: print(f'{x.start:6.1f} {x.text}')
