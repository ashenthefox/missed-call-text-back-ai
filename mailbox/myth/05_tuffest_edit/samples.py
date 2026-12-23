import soundfile as sf, os
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/m/kokoro-v1.0.onnx','/home/claude/tts/m/voices-v1.0.bin'); print([v for v in k.get_voices() if v[:2] in('af','am','bf','bm')])
T="So, I became Minecraft's tuffest player. How? Skill. Discipline. And mostly, bots that cannot fight back. This server allows one mace. I was looking right at it. So... what just killed him?"
os.makedirs('/home/claude/tuff/v',exist_ok=True)
for v,s,l in(('af_heart',1.08,'en-us'),('af_bella',1.1,'en-us'),('af_nova',1.08,'en-us'),('af_sky',1.05,'en-us'),('af_kore',1.08,'en-us'),('bf_emma',1.1,'en-gb'),('am_puck',1.1,'en-us')):
    a,sr=k.create(T,voice=v,speed=s,lang=l); sf.write(f'/home/claude/tuff/v/{v}.wav',a,sr); print(v,len(a)/sr)
