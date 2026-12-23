import soundfile as sf,numpy as np,json
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/m/kokoro-v1.0.onnx','/home/claude/tts/m/voices-v1.0.bin')
L=dict(
a1=("This is forty people. All of them want me dead.",1.08),
a2=("And I'm not even scared. Because I am Minecraft's tuffest player.",1.08),
a3=("Okay, that's a lie. Let me explain.",1.12),
b1=("One minute ago, I was just some guy. Full netherite. Eighty three totems. Zero skill.",1.12),
b2=("First opponent: Wembu. Well, a bot named Wembu. Please don't tell him.",1.12),
b3=("My plan was simple. Stand still. Look scary.",1.08),
b4=("The plan has failed.",1.0),
b5=("At this point, I've spent more time in the sky than on the ground.",1.14),
n1=("One!",1.1),n2=("Two!",1.1),n3=("Three!",1.1),n4=("Four!",1.1),n5=("Five!",1.1),n6=("Six!",1.1),
b7=("This is the face of someone who's winning.",1.06),
b8=("So, I did what every tuff player does. I ran away.",1.1),
c1=("But then I remembered something. I don't need skill.",1.08),
c2=("I need a guy.",1.0),
c4=("Honestly? I helped.",1.05),
d1=("Now, a normal person would stop here. I typed the command for forty more.",1.14),
d1b=("It took me a few tries.",1.1),
d2=("And they all showed up. Every single one.",1.12),
d3=("This is where you came in, by the way.",1.14),
d5=("Forty maces. One head. Mine.",1.05),
d5b=("This apple is the only thing I've used correctly all day.",1.14),
d6=("So I performed a tactical relocation.",1.1),
d6b=("They relocated too.",1.05),
d7=("Then I noticed something. They had totems. All of them. So, I took them.",1.14),
d7b=("One hundred and eighty totems. Gone. That's not cheating. That's admin abuse.",1.1),
e1=("And then, my guy went to work.",1.02),
e2=("Meanwhile, I was providing emotional support.",1.1),
e3=("I also went into creative mode. For safety.",1.1),
e4=("Iron Farm CEO. Gone.",1.12),e5=("Grimace Shake. Gone.",1.12),
e6=("Garfield? Why was Garfield here?",1.08),
e7=("One of them was even named Ashen. No relation.",1.12),
f1=("Forty kills. And not a single one was mine.",1.05),
f2=("So, how do you become Minecraft's tuffest player? Easy.",1.1),
f3=("You stand next to him.",1.0),
g1=("Wait. Why is he looking at me?",1.05))
D={}
for n,(t,s) in L.items():
    a,sr=k.create(t.replace('tuffest','tuffest'),voice='af_nova',speed=s,lang='en-us')
    i=np.where(np.abs(a)>.012)[0]; a=a[max(0,i[0]-int(.02*sr)):i[-1]+int(.06*sr)]
    sf.write(f'vo/{n}.wav',a,sr); D[n]=(round(len(a)/sr,3),t)
json.dump(D,open('vo/dur.json','w'),indent=0); print(sum(d for d,_ in D.values())); print({k:v[0] for k,v in D.items()}); print(k.tokenizer.phonemize("tuffest tuff Wembu Garfield Ashen",'en-us'))
