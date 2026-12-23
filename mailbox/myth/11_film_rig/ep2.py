from ep1 import *
AV=[(-482,46,6)]     # do not climb the stage
def c2(g):
    g.rec('02a'); g.go(-482,68,24,via=[(-473,68,74),(-471,68,50)],hop=True); g.cut()
    g.fast(); g.go(-482,86,-1); g.fast(False)
    g.rec('02b'); g.go(-482,89,-9,sprint=False,stop=.8); g.listen(lambda: g.voices and g.voices[-1][2]=='No promises.' and g.t>g.talkend+4,260,default='WulfWasHere',me=1)
    g.go(-482,89,-30,sprint=False); g.go(-487,78,-46,sprint=True,stop=.6)
    g.cut(); g.rec('02c'); g.lookat(-481.5,80.1,-47.5,om=5); g.until(lambda: g.sc('ph')==1,60); g.step(8); g.go(-484.4,78,-47.2,sprint=False,stop=.4,look=lambda:(-481.5,80.1,-47.5))
    g.lookat(-481.5,80.1,-47.5,om=5); g.until(lambda: g.voices[-1][2]=='Hi.',200); g.step(14)
    for i in range(2): g.step(4,keys='sneak'); g.step(5,keys='')
    g.fly([[-484.9,80.9,-46.8],[-483.7,80.3,-47.4]],66,look=[-481.5,80.1,-47.5])
    g.lookat(-481.5,80.1,-47.5,om=5); g.listen(lambda: g.voices[-1][1]=='KingVarro',200)
    g.step(16); g.watch('KingVarro',1.5,om=13); g.step(16); g.go(-488.2,78,-47.6,sprint=False,stop=.4,look=lambda:(lambda e:[e[3],e[4]+1.5,e[5]] if e else None)(g.ent('KingVarro')))
    g.listen(lambda: g.sc('st')==3,900,default='KingVarro',me=.7,cine=.6); g.cut()
def c3(g):
    g.fast(); g.go(-482,89,-20); g.fast(False)
    g.rec('03a'); g.go(-482,87,-3,look=lambda:(-482,88,60) if g.p[2]>-16 else None); g.lookat(-478,72,70,om=4); g.step(25); g.go(-482,68,22,via=[(-482,78,8)],hop=True); g.cut()
    g.fast(); g.go(-471,68,56); g.fast(False)
    g.rec('03b'); g.go(-482,68,60,sprint=False,stop=.8); g.watch('KingVarro',1.4)
    g.until(lambda: g.sc('ph')==1,80); g.listen(lambda: g.voices[-1][2].startswith('Three days') and g.t>g.talkend+4,1400,default='KingVarro',me=.9,cine=.75); g.cut()
    g.rec('03c'); g.listen(lambda: g.ent('Oddly') and g.d(g.ent('Oddly'))<5 or g.voices[-1][1]=='Oddly',400,default='Oddly'); g.listen(lambda: g.sc('st')==4,1600,default='Oddly',me=.7,cine=.35); g.cut()
if __name__=='__main__':
    g=Ashen(int(os.environ.get('SEED','1'))); a=sys.argv[1:]
    if 'r' in a: a.remove('r'); g.rec=lambda n: print('   (rehearse',n,')'); g.cut=lambda: None; f=g.fast; g.fast=lambda on=True: None; f()
    for c in a:
        t=time.time(); print('== chapter',c,'st',g.sc('st'),flush=True)
        if c=='1': begin(g)
        elif g.sc('st')!=int(c): g.cmd(f'execute as AshenTheFox run trigger director set {100+int(c)}'); g.until(lambda: g.sc('st')==int(c),80); g.step(60)
        globals()['c'+c](g); print('== done',c,'st',g.sc('st'),'hp',g.me['hp'],round(time.time()-t),'s',flush=True)
