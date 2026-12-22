import sys; argv=sys.argv[:]; sys.argv=["x","/home/claude/fox_kit/gen2"]; exec(open("/home/claude/fox_kit/gen_fox.py").read().split("# ------------------------------------------------ HEAD")[0]); import colorsys
from scipy.spatial import cKDTree
def load(s):
    d=np.load(f"/home/claude/fox_kit/dl/{s}.npz"); v,f,uv,tex=d["v"],d["f"],d["uv"],d["tex"]; h,w=tex.shape[:2]; q=np.round(v,5); u,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel(); F=inv[f]; ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F=F[ok]; uv=uv[ok]
    px=np.clip((uv[...,0]%1*w).astype(int),0,w-1); py=np.clip((uv[...,1]%1*h).astype(int),0,h-1); cs=tex[py,px].astype(float)/255; c=np.zeros((len(u),3)); n=np.zeros(len(u))
    for k in range(3): np.add.at(c,F[:,k],cs[:,k]); np.add.at(n,F[:,k],1)
    return u,F,c/np.maximum(n,1)[:,None],tex,uv
def black(c):
    """orange/grey coat -> black, white markings stay, pink inner ear -> dusty rose"""
    mx,mn=c.max(1),c.min(1); sat=(mx-mn)/np.maximum(mx,1e-3); lum=c@[.3,.59,.11]; white=ss(lum,.62,.80)*ss(.42-sat,0,.18); pink=ss(c[:,0]-c[:,1],.10,.2)*ss(c[:,2]-c[:,1],-.06,.04)*ss(lum,.45,.6)*(1-white); K=np.array([.012,.013,.022]); K2=np.array([.050,.054,.085]); out=mix(np.tile(K,(len(c),1)),K2,ss(lum,.15,.65)); out=mix(out,np.array([.62,.26,.27]),pink); return mix(out,np.array([.90,.88,.86]),white),white,pink
if __name__=="__main__":
    for s in ("anthro-fox-character","anthro-wolf-character","fox-mascot-character","cartoon-fox"):
        v,F,c,_,_=load(s); v=v-[0,0,v[:,2].min()]; col,wh,pk=black(c); save(s,v,F,col); T=cKDTree(v); cf=lambda p: col[T.query(p)[1]]
        lumv=c@[.3,.59,.11]; sat=(c.max(1)-c.min(1))
        fur(s,v,F,52000,lambda p:.014+.018*ss(np.abs(p[:,0]),.2,.45),lambda p:np.stack([.6*p[:,0],np.full(len(p),.5),np.full(len(p),-.7)],1),cf,None,rad=.0021)
