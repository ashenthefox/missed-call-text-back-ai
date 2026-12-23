from act import *
def begin(g):
    g.cmd('tp AshenTheFox -482 68 78 0 0'); g.step(4); g.cmd('execute as AshenTheFox run trigger director set 1'); g.until(lambda: g.sc('st')==1 and g.sc('ph')==0,120)
def c1(g):
    # over the town, then down to the gate
    g.put(rd=14); g.step(60); g.rec('01a'); g.fly([[-440,118,150],[-470,104,120],[-481,92,92]],170,look=[[-482,92,0],[-482,100,-40],[-482,104,-60]]); g.cut()
    g.put(rd=9); g.rec('01b'); g.fly([[-486.4,81.2,-48.6],[-484.0,80.4,-47.6]],100,look=[-481.5,80.1,-47.5]); g.cut()
    g.rec('01c'); g.step(1); g.go(-482,68,101.6,sprint=False,stop=.8,tilt=2)
    g.put(keys=''); fr=lambda: g.sc('t')
    g.listen(lambda: g.voices[-1][2]=='I live in the street.',400,default='Garrick',cine=1)
    g.mark('reverse'); g.shot('me',int(max(30,g.talkend-g.t+6)),d0=3.0,d1=2.6,h=1.75,prefer=[-28,28,-45,45,-60,60])
    K=0
    g.listen(lambda: g.t>g.talkend+30 and fr()>240,600,default='Garrick')
    g.mark('chat'); g.watch('Garrick',1.5)
    g.until(lambda: g.ent('Nobody') and g.ent('Nobody')[4]>90,300)
    # he looks up, so you look up
    g.lookat(-481.5,79,105.6,om=5); g.until(lambda: g.ent('Nobody') is None or g.ent('Nobody')[4]<76,60); g.watch('Garrick',.6,om=16)
    g.until(lambda: g.ent('Garrick') is None or g.ent('Garrick')[6]<=0,60); g.mark('kill')
    g.put(shake=1.6); g.step(6); g.put(shake=.35); g.watch('Nobody',1.4,om=9); g.until(lambda: g.ent('Nobody') is None,120); g.mark('gone')
    g.lookat(-481.5,68.6,106,om=5); g.step(20)
    g.go(-482,68,104.2,sprint=False,stop=.6,look=lambda:(-481.5,68.4,106)); g.lookat(-481.5,68.2,106,om=6)
    for i in range(7): g.step(3,keys='sneak'); g.step(3,keys='')
    g.listen(lambda: g.sc('st')==2,1600,default='SableKnight',me=.75,cine=1); g.cut()
if __name__=='__main__':
    g=Ashen(); film=len(sys.argv)<2
    if not film: g.rec=lambda n: print('   (rehearse',n,')'); g.cut=lambda: None; g.fast()
    begin(g); print('st',g.sc('st'),'t',g.sc('t')); c1(g); print(g.p,g.sc('st'))
