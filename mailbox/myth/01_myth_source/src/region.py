import zlib,struct,numpy as np,os,io
# minimal NBT
def rd(b):
    o=[0]
    def u(f,n):
        v=struct.unpack_from('>'+f,b,o[0]); o[0]+=n; return v[0]
    def s():
        n=u('H',2); v=b[o[0]:o[0]+n].decode('utf8','replace'); o[0]+=n; return v
    def p(t):
        if t==1:return u('b',1)
        if t==2:return u('h',2)
        if t==3:return u('i',4)
        if t==4:return u('q',8)
        if t==5:return u('f',4)
        if t==6:return u('d',8)
        if t==7:
            n=u('i',4); v=b[o[0]:o[0]+n]; o[0]+=n; return v
        if t==8:return s()
        if t==9:
            k=u('b',1); n=u('i',4); return [p(k) for _ in range(n)]
        if t==10:
            d={}
            while 1:
                k=u('b',1)
                if k==0:return d
                n=s(); d[n]=p(k)
        if t==11:
            n=u('i',4); v=np.frombuffer(b,'>i4',n,o[0]); o[0]+=4*n; return v
        if t==12:
            n=u('i',4); v=np.frombuffer(b,'>i8',n,o[0]); o[0]+=8*n; return v
    t=u('b',1); s(); return p(t)
def chunks(d,x0,z0,x1,z1):
    for rx in range(x0>>9,(x1>>9)+1):
        for rz in range(z0>>9,(z1>>9)+1):
            f=f'{d}/r.{rx}.{rz}.mca'
            if not os.path.exists(f): continue
            b=open(f,'rb').read()
            if len(b)<8192: continue
            for i in range(1024):
                off=struct.unpack_from('>I',b,4*i)[0]
                if not off: continue
                cx=rx*32+i%32; cz=rz*32+i//32
                if cx*16+15<x0 or cx*16>x1 or cz*16+15<z0 or cz*16>z1: continue
                p=(off>>8)*4096; n=struct.unpack_from('>I',b,p)[0]
                yield cx,cz,rd(zlib.decompress(b[p+5:p+4+n]))
def key(e):
    p=e.get('Properties'); n=e['Name'].replace('minecraft:','')
    return n+('['+','.join(f'{k}={v}' for k,v in sorted(p.items()))+']' if p else '')
def load(d,x0,z0,x1,z1,y0=0,y1=200):
    """returns array [y,z,x] of global palette ids, palette list"""
    A=np.zeros((y1-y0,z1-z0+1,x1-x0+1),np.uint16); pal={'air':0}; bio={}
    for cx,cz,c in chunks(d,x0,z0,x1,z1):
        for s in c['sections']:
            Y=s['Y']*16
            if 'block_states' not in s or Y+16<=y0 or Y>=y1: continue
            bs=s['block_states']; P=np.array([pal.setdefault(key(e),len(pal)) for e in bs['palette']],np.uint16)
            if 'data' in bs:
                nb=max(4,(len(P)-1).bit_length()); per=64//nb
                D=bs['data'].astype(np.uint64); m=np.uint64((1<<nb)-1)
                v=np.stack([(D>>np.uint64(nb*k))&m for k in range(per)],1).ravel()[:4096]
                v=P[v.astype(int)].reshape(16,16,16)
            else: v=np.full((16,16,16),P[0],np.uint16)
            bx=cx*16; bz=cz*16
            ya,yb=max(Y,y0),min(Y+16,y1); za,zb=max(bz,z0),min(bz+16,z1+1); xa,xb=max(bx,x0),min(bx+16,x1+1)
            A[ya-y0:yb-y0,za-z0:zb-z0,xa-x0:xb-x0]=v[ya-Y:yb-Y,za-bz:zb-bz,xa-bx:xb-bx]
    return A,[k for k,_ in sorted(pal.items(),key=lambda t:t[1])]
