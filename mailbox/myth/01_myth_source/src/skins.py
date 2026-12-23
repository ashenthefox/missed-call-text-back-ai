import numpy as np, cv2
rng=np.random.default_rng(5)
HX=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
UV=dict(head=(0,0,8,8,8),hat=(32,0,8,8,8),body=(16,16,8,12,4),jacket=(16,32,8,12,4),rarm=(40,16,4,12,4),rslv=(40,32,4,12,4),larm=(32,48,4,12,4),lslv=(48,48,4,12,4),rleg=(0,16,4,12,4),rpant=(0,32,4,12,4),lleg=(16,48,4,12,4),lpant=(0,48,4,12,4))
class S:
    def __init__(s): s.a=np.zeros((64,64,4),float)
    def f(s,part,face):
        u,v,w,h,d=UV[part]
        return {'top':(u+d,v,w,d),'bottom':(u+d+w,v,w,d),'right':(u,v+d,d,h),'front':(u+d,v+d,w,h),'left':(u+d+w,v+d,d,h),'back':(u+d+w+d,v+d,w,h)}[face]
    def r(s,part,face,x,y,w,h,c,n=7):
        U,V,W,HH=s.f(part,face); x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,HH)
        if x1<=x0 or y1<=y0:return
        k=(y1-y0,x1-x0); s.a[V+y0:V+y1,U+x0:U+x1,:3]=HX(c)+rng.normal(0,n,k)[...,None]; s.a[V+y0:V+y1,U+x0:U+x1,3]=255
    def all(s,part,c,y=0,h=99,faces=('top','bottom','right','front','left','back'),n=7):
        for f in faces:
            if f in('top','bottom') and y>0 and not(f=='bottom' and h>90): continue
            s.r(part,f,0,y,99,h,c,n)
    def shade(s):
        for p in('body','rarm','larm','rleg','lleg','head'):
            for f in('right','front','left','back'):
                U,V,W,H=s.f(p,f); g=np.linspace(1.08,.8,H)[:,None,None]; s.a[V:V+H,U:U+W,:3]*=g*(1 if f=='front' else .92)
    def save(s,*n):
        s.shade(); im=s.a.clip(0,255).astype(np.uint8)
        for q in n: cv2.imwrite(q,im[...,[2,1,0,3]])
        return im
def face(s,skin,eye,hair=None,brow='2a1c12',mouth='7a4a3a'):
    s.all('head',skin,n=4)
    for x in(1,5): s.r('head','front',x,4,1,1,'f4f4f4',0); s.r('head','front',x+1 if x==1 else x+1,4,1,1,eye,0); s.r('head','front',x,3,2,1,brow,4)
    s.r('head','front',3,6,2,1,mouth,2)
    if hair:
        s.all('head',hair,0,2,('right','left','back')); s.r('head','top',0,0,8,8,hair); s.r('head','front',0,0,8,2,hair); s.r('head','front',0,2,1,2,hair); s.r('head','front',7,2,1,2,hair)
        s.r('head','back',0,0,8,6,hair); s.r('head','right',3,2,5,3,hair) ; s.r('head','left',0,2,5,3,hair)
def cloth(s,top,arm,leg,boot,hand,belt=None):
    s.all('body',top); s.all('rarm',arm); s.all('larm',arm); s.all('rleg',leg); s.all('lleg',leg)
    for a in('rarm','larm'): s.all(a,hand,10,2,n=3); s.r(a,'bottom',0,0,4,4,hand)
    for l in('rleg','lleg'): s.all(l,boot,9,3); s.r(l,'bottom',0,0,4,4,boot)
    if belt: s.all('body',belt,10,1); s.r('body','front',3,10,2,1,'e8b83a',3)
O='kit_out/vexbot_skins/'; T='kit_out/vexbot_teamskins/'; ims=[]
s=S(); face(s,'d9a883','7a1010','d8d4cc','c9c4bb'); cloth(s,'6e0f16','6e0f16','2b1015','1a1012','d9a883','e8b83a') # king
for y in(5,6,7): s.r('head','front',1 if y<7 else 2,y,6 if y<7 else 4,1,'e4e0d8',5)
s.r('head','front',3,6,2,1,'6a2a2a',0)
s.all('hat','f2c230',1,2); 
for f in('front','back','right','left'):
    for x in(0,3,4,7): s.r('hat',f,x,0,1,1,'f2c230',5)
    s.r('hat',f,3,2,2,1,'c0142a',0)
s.r('jacket','front',3,0,2,10,'e8b83a',6); s.all('jacket','efe9df',0,2,('front','back','right','left')); s.all('jacket','4d0a10',11,1)
for a in('rslv','lslv'): s.all(a,'efe9df',0,2,('front','back','right','left')); s.all(a,'e8b83a',8,1,('front','back','right','left'))
for a in('rpant','lpant'): s.all(a,'6e0f16',0,8,('front','back','right','left')); s.all(a,'e8b83a',7,1,('front','back','right','left'))
ims.append(('KingVarro',s.save(O+'varro.png')))
s=S(); s.all('head','b9b9bd',n=3); cloth(s,'141418','141418','0f0f12','08080a','232329') # nobody
for x in(1,5): s.r('head','front',x,4,2,1,'8f8f96',1)
s.all('hat','15151a',0,8,('top','right','left','back')); s.r('hat','front',0,0,8,2,'15151a'); s.r('hat','front',0,2,1,6,'15151a'); s.r('hat','front',7,2,1,6,'15151a')
s.all('jacket','1a1a20',0,12,('back','right','left')); s.r('jacket','front',0,0,3,12,'1a1a20'); s.r('jacket','front',5,0,3,12,'1a1a20'); s.r('body','front',3,2,2,1,'8a0f18',0)
for y in range(3,10): s.r('body','front',3+(y%2),y,1,1,'5c0b12',0)
for a in('rpant','lpant'): s.all(a,'16161b',0,7,('front','back','right','left'))
ims.append(('Nobody',s.save(O+'nobody.png')))
s=S(); face(s,'f0c39c','3a7a2a','c8622a','a04c20'); cloth(s,'f0b429','f0b429','3c5a80','6b4a2e','f0c39c') # pip
s.all('hat','2f8f83',0,2); s.r('hat','top',0,0,8,8,'2f8f83'); s.all('hat','f4efe2',2,1,('front','back','right','left')); s.r('hat','top',3,3,2,2,'f4efe2')
for x in(1,6): s.r('head','front',x,5,1,1,'e09a78',0)
s.r('jacket','front',2,7,4,3,'d99a18',4); s.r('jacket','front',3,1,1,3,'f4efe2',0); s.r('jacket','front',5,1,1,3,'f4efe2',0); s.r('jacket','back',1,1,6,9,'7a5230'); s.r('jacket','back',2,3,4,1,'e8b83a')
ims.append(('notpip',s.save(O+'pip.png')))
def guard(col,trim,sk,ey,hair,mail='8b9098'):
    s=S(); face(s,sk,ey,hair); cloth(s,col,mail,'3a3d44','23252a','5b5f68',trim)
    s.r('body','front',2,0,4,10,col); s.r('jacket','front',3,3,2,4,trim,3); s.r('jacket','front',2,2,1,1,trim,0); s.r('jacket','front',5,2,1,1,trim,0); s.r('jacket','front',3,2,2,1,trim,0)
    for a in('rslv','lslv'): s.all(a,'a9aeb6',0,3); s.all(a,trim,3,1,('front','back','right','left'))
    return s
s=guard('8c1420','e8b83a','d2a07c','2a2a2a','3b2a1c'); s.all('hat','9aa0a8',0,3); s.r('hat','top',0,0,8,8,'9aa0a8'); s.r('hat','front',3,2,2,4,'9aa0a8'); s.all('hat','8c1420',0,1,('front','back','right','left'))
for f in('back','right','left'): s.r('hat',f,0,0,8,7,'9aa0a8')
ims.append(('Crown Guard',s.save(T+'crown.png',O+'garrick.png')))
s=guard('20242e','c9cdd4','b98563','1f8fb0','14141c','5d626c'); s.r('head','back',0,0,8,8,'14141c'); s.r('hat','right',2,3,3,1,'c9cdd4',0); s.r('head','front',6,3,1,4,'8a5a44',0)
ims.append(('SableKnight',s.save(O+'sable.png')))
s=S(); face(s,'c98f68','3a2a1a','4a3020'); cloth(s,'3f6b3a','5b4630','4b3a28','2e2218','c98f68','2e2218')
s.all('hat','2f5230',0,2); s.r('hat','top',0,0,8,8,'2f5230'); s.r('hat','back',0,0,8,8,'2f5230'); s.r('hat','right',0,0,8,7,'2f5230'); s.r('hat','left',0,0,8,7,'2f5230'); s.r('hat','front',0,5,8,3,'7c2f24')
for y in range(12): s.r('jacket','front',min(7,y*8//12),y,1,1,'c9a55a',0)
ims.append(('Rebel',s.save(T+'rebel.png')))
s=S(); face(s,'e2b893','7030a0','222222'); cloth(s,'5a2d82','5a2d82','2a1c3a','1c1424','e2b893','e8b83a')
s.all('hat','3d1c5c',0,2); s.r('hat','top',0,0,8,8,'3d1c5c'); s.r('hat','front',5,3,3,2,'e8b83a',0); s.r('jacket','front',0,0,2,10,'e8b83a',5); s.r('jacket','front',6,0,2,10,'e8b83a',5)
ims.append(('Oddly',s.save(O+'oddly.png')))
# front/back preview
def view(im,back=False):
    c=np.zeros((34,18,4),np.uint8); q=S(); g=lambda p,f:(lambda t:im[t[1]:t[1]+t[3],t[0]:t[0]+t[2]])(q.f(p,f)); F='back' if back else 'front'
    def bl(x,y,p,o):
        for part in(p,o):
            t=g(part,F); a=t[...,3:]>0; r=c[y:y+t.shape[0],x:x+t.shape[1]]; r[:]=np.where(a,t,r)
    bl(5,1,'head','hat'); bl(5,9,'body','jacket'); bl(1 if not back else 13,9,'rarm','rslv'); bl(13 if not back else 1,9,'larm','lslv'); bl(5 if not back else 9,21,'rleg','rpant'); bl(9 if not back else 5,21,'lleg','lpant'); return c
row=[np.hstack([view(i),view(i,True)]) for _,i in ims]; o=np.hstack(row); o=cv2.resize(o,None,fx=7,fy=7,interpolation=cv2.INTER_NEAREST); bg=np.full(o.shape[:2]+(3,),(120,150,170),np.uint8); m=o[...,3:]>0; bg=np.where(m,o[...,:3],bg)[...,::-1].astype(np.uint8).copy()
for i,(n,_) in enumerate(ims): cv2.putText(bg,n,(i*36*7+20,232),0,.55,(255,255,255),1)
cv2.imwrite('src/skins.png',bg)
