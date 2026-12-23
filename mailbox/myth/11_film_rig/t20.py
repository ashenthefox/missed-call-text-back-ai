from ep5 import *
g=Ashen(); g.fast(); g.cmd('tp AshenTheFox -482 68 84 0 0'); g.cmd('time set 13300'); g.step(10); R=[]
def pic(n,f): g.fast(False); g.step(2); g.put(rec='/home/claude/film/raw/'+n); f(); g.put(rec=''); g.step(1); g.fast()
pic('p1',lambda: g.shot('me',4,d0=2.9,d1=2.8,h=1.7)); 
tr=track(g,side=70,d=5); pic('p2',lambda: g.go(-482,68,92,tick=tr,limit=14)); g.camoff()
