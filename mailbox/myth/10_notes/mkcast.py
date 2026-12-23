import json,os,sys,numpy as np; from PIL import Image,ImageDraw
os.makedirs('/home/claude/skins/tx',exist_ok=True); E='/home/claude/skins/eq/'; K='/home/claude/myth/kit_out/'
def armor(asset,mat=None,pat=None,dye=None):
    o=f'/home/claude/skins/tx/{asset}_{mat}_{pat}_{dye}.png'; a=np.array(Image.open(E+f'hum/{asset}.png').convert('RGBA')).astype(float)
    if a.shape[0]!=32: a=a[:32]
    if dye is not None:
        a[...,:3]*=np.array([(dye>>16)&255,(dye>>8)&255,dye&255])/255; ov=np.array(Image.open(E+'hum/leather_overlay.png').convert('RGBA')).astype(float); m=ov[...,3:]>0; a=np.where(m,ov,a)
    if mat:
        base=np.array(Image.open(E+'pal/trim_palette.png').convert('RGB'))[0].astype(int); same=(mat==asset) and os.path.exists(E+f'pal/{mat}_darker.png'); pal=np.array(Image.open(E+f"pal/{mat}{'_darker' if same else ''}.png").convert('RGB'))[0]; t=np.array(Image.open(E+f'trim/{pat}.png').convert('RGBA')).astype(int)
        for y,x in np.argwhere(t[...,3]>0): k=np.abs(base-t[y,x,:3]).sum(1).argmin(); a[y,x]=[*pal[k],255]
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save(o); return o
def shield(n,base,f):
    im=Image.new('RGBA',(28,24),(90,66,40,255)); d=ImageDraw.Draw(im); d.rectangle([1,1,12,22],fill=base); f(d); d.rectangle([1,1,12,22],outline=(70,52,34)); p=f'/home/claude/skins/tx/sh_{n}.png'; im.save(p); return p
rh=lambda d,c:d.polygon([(6.5,6),(10,11.5),(6.5,17),(3,11.5)],fill=c)
KING=shield('king',(176,46,38),lambda d:(d.rectangle([2,2,11,21],outline=(254,216,61)),rh(d,(254,216,61)))); DUCK=shield('duck',(254,216,61),lambda d:(rh(d,(249,128,29)),d.rectangle([2,17,11,21],fill=(58,179,218)))); FOX=shield('fox',(29,29,33),lambda d:(d.rectangle([2,14,11,21],fill=(90,40,120)),rh(d,(128,199,31)))); SAB=shield('sab',(29,29,33),lambda d:(d.rectangle([2,2,11,21],outline=(249,128,29)),rh(d,(249,128,29))))
def item(n,tint=None):
    f=E+f'item/{n}.png'; im=Image.open(f).convert('RGBA'); im=im.crop((0,0,im.width,im.width)); a=np.array(im)
    if tint=='myth': l=a[...,:3].mean(2); l=(l-l[a[...,3]>0].min())/np.ptp(l[a[...,3]>0]); a[...,0]=(60+195*l); a[...,1]=(10+80*l**2); a[...,2]=(26+70*l**2)
    p=f'/home/claude/skins/tx/i_{n}_{tint}.png'; Image.fromarray(a).save(p); json.dump((a[...,3]>40).astype(int).tolist(),open(p+'.json','w')); return p
def slim(f): a=np.array(Image.open(f).convert('RGBA')); return bool(a[20:32,54:56,3].max()==0)
S=lambda n:K+f'vexbot_skins/{n}.png'
src=open('/home/claude/myth/src/director.py').read(); ns={}; exec("RB="+src.split("RB=",1)[1].split("\n",1)[0]+"\nHOLD="+src.split("\nHOLD=",1)[1].split("\n",1)[0]+"\nRE="+src.split("\nRE=",1)[1].split("\n",1)[0]+"\nTN="+src.split("\nTN=",1)[1].split("\n",1)[0],ns)
C=[]
def add(skin,x,y,z,**k): C.append(dict(skin=skin,slim=slim(skin),pos=(x,y,z),**k))
F=[('oddly',dict(item=item('writable_book'),s=.6)),('garrick',dict(armor=armor('netherite','gold','sentry'),show='cf',item=item('netherite_sword'),shield=KING)),('sable',dict(item=item('netherite_sword'),shield=SAB)),('ASH',dict(armor=armor('netherite','emerald','silence'),show='cf',item=item('netherite_sword'),shield=FOX)),('pip',dict(armor=armor('leather',None,None,16745472),show='f',item=item('iron_sword'),shield=DUCK)),('nobody',dict(item=item('mace'),s=1.15)),('varro',dict(item=item('mace'),s=1.15))]
for i,(n,k) in enumerate(F): add('/mnt/user-data/uploads/97924c8f-image.png' if n=='ASH' else S(n),(i-3)*26,-20 if n!='ASH' else -27,0,yaw=-(i-3)*3,ra=32 if k.get('item') else 10,**k)
for i,n in enumerate(ns['RE']):
    a=ns['RB'][n]; add(S('r_'+n.lower()),(i-5.5)*17.6,26,21,yaw=-(i-5.5)*1.6,armor=armor(a[0],a[1],a[2],a[3] if len(a)==5 else None),show='cf',item=item(a[-1]),ra=34)
for i,n in enumerate(ns['TN']): add(S('t_'+n.lower()),(i-5.5)*17.6+8.8*(0),52,42,yaw=-(i-5.5)*1.6,item=item({'cod':'cod'}.get(ns['HOLD'][n],ns['HOLD'][n]) if os.path.exists(E+f"item/{ns['HOLD'][n]}.png") else 'wheat'),s=.6,ra=30)
for i,x in enumerate((-104,104)): add(K+'vexbot_teamskins/crown.png',x*.985,-2-7*(i in(1,2)),0,yaw=0,item=item('netherite_spear'),s=1.15,up=4,shield=KING,ra=20)
im=Image.open('/dev/null') if 0 else None
json.dump(C,open('/home/claude/skins/cast.json','w')); print(len(C))
