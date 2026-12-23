# slim copy of the packed world: keep only chunks the build or the placed trial chamber touches (plus a margin); the game regrows the rest from the same seed
import os,zlib,struct,shutil,zipfile,sys
import numpy as np
from scipy.ndimage import binary_dilation as dil
SRC='out/MYTH Map Pack'; DST='out/slim/MYTH Map Pack'; shutil.rmtree('out/slim',ignore_errors=True); shutil.copytree(SRC,DST)
R=DST+'/1 - put in saves/Kingsfall SMP/'
Q=np.load('src/built.npz')['A']; T=np.load('src/terrain.npz')['A']; b=(Q!=T).any(0).reshape(32,16,32,16).any((1,3))
def read(p):
    d=open(p,'rb').read(); o={}
    if len(d)<8192: return o
    for i in range(1024):
        e=struct.unpack('>I',d[i*4:i*4+4])[0]
        if e: s=(e>>8)*4096; n,t=struct.unpack('>IB',d[s:s+5]); o[i]=(d[4096+i*4:4100+i*4],t,d[s+5:s+4+n])
    return o
def write(p,o):
    h=bytearray(8192); body=bytearray(); sec=2
    for i,(ts,t,c) in sorted(o.items()):
        raw=zlib.decompress(c) if t==2 else c; c=zlib.compress(raw,9); q=struct.pack('>IB',len(c)+1,2)+c; k=-(-len(q)//4096); q+=b'\0'*(k*4096-len(q))
        h[i*4:i*4+4]=struct.pack('>I',(sec<<8)|k); h[4096+i*4:4100+i*4]=ts; body+=q; sec+=k
    open(p,'wb').write(h+body)
ch=np.zeros((32,32),bool); every={}
for f in os.listdir(R+'region'):
    _,rx,rz,_=f.split('.'); rx,rz=int(rx),int(rz); o=read(R+'region/'+f); every[f]=o
    for i,(ts,t,c) in o.items():
        X,Z=rx*32+i%32+48,rz*32+i//32+12
        if 0<=X<32 and 0<=Z<32:
            raw=zlib.decompress(c)
            if any(k in raw for k in(b'minecraft:trial_spawner',b'minecraft:chiseled_tuff_bricks',b'minecraft:tuff_bricks',b'minecraft:waxed_cut_copper',b'minecraft:waxed_oxidized')): ch[Z,X]=1
keep=dil(b,np.ones((3,3)),2)|dil(ch,np.ones((3,3)),1)
print('built',b.sum(),'chamber',ch.sum(),'keep',keep.sum(),'of',sum(map(len,every.values())))
for r in range(32): print(''.join('B' if b[r,c] else 'C' if ch[r,c] else 'k' if keep[r,c] else '.' for c in range(32)))
for sub in('region','entities','poi'):
    for f in os.listdir(R+sub):
        _,rx,rz,_=f.split('.'); rx,rz=int(rx),int(rz); o=read(R+sub+'/'+f)
        def ok(i):
            X,Z=rx*32+i%32+48,rz*32+i//32+12
            return 0<=X<32 and 0<=Z<32 and keep[Z,X]
        o={i:v for i,v in o.items() if ok(i)}
        if o: write(R+sub+'/'+f,o)
        else: os.remove(R+sub+'/'+f)
P='/home/claude/out/slim.zip'
z=zipfile.ZipFile(P,'w',zipfile.ZIP_DEFLATED,compresslevel=9)
for r,d,f in os.walk(DST):
    for n in f: p=os.path.join(r,n); z.write(p,os.path.relpath(p,'out/slim'))
z.close(); print(os.path.getsize(P)/1e6,'MB')
