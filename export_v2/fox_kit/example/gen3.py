"""Ashen v3: head, ears and feet edited from the CC0 'Fox Mascot Character' (mint.gg, CC0 1.0); black coat, body/limbs/tail sculpted to match"""
import sys; sys.argv=["conv"]; exec(open("/home/claude/fox_kit/conv.py").read().split('if __name__=="__main__"')[0]); OUT="/home/claude/fox_kit/gen3"; os.makedirs(OUT,exist_ok=True); SC=.93; PIV=np.array([-.113,-.17,1.035])
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
v,F,c,_,_=load("fox-mascot-character"); v=v-[0,0,v[:,2].min()]; mx,mn=c.max(1),c.min(1); sat=(mx-mn)/np.maximum(mx,1e-3); teal=(c[:,1]>c[:,0]*1.18)&(c[:,2]>c[:,0]*1.18)&(sat>.22)
def sub(keepface): f=F[keepface]; u,i=np.unique(f,return_inverse=True); return u,i.reshape(-1,3)
def comps(f,n): e=np.r_[f[:,[0,1]],f[:,[1,2]]]; return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)[1]
def subdiv(v,f,*attrs):
    e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel()+len(v); n=len(f); a,b,d=i[:n],i[n:2*n],i[2*n:]; nf=np.r_[np.c_[f[:,0],a,d],np.c_[a,f[:,1],b],np.c_[d,b,f[:,2]],np.c_[a,b,d]]; return (np.r_[v,v[u].mean(1)],nf)+tuple(np.r_[q,q[u].mean(1)] for q in attrs)
def lap(v,f,k=4,l=.5):
    e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; W=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr(); W.data[:]=1; d=np.asarray(W.sum(1)).ravel()[:,None]
    for i in range(k): v=v+(l if i%2==0 else -l*1.04)*((W@v)/np.maximum(d,1)-v)
    return v
hm=(v[F][:,:,2].min(1)>.985)&~teal[F].any(1); u,f=sub(hm); cc=comps(f,len(u)); big=np.bincount(cc).argmax(); u2,f=np.unique(f[cc[f[:,0]]==big],return_inverse=True); f=f.reshape(-1,3); idx=u[u2]; hv=(v[idx]-PIV)*SC; hc=c[idx]
hv,f,hc=subdiv(hv,f,hc); hv=lap(hv,f); K0,K1=np.array([.0095,.010,.017]),np.array([.034,.037,.062]); WH=np.array([.92,.90,.87])
lum=hc@[.3,.59,.11]; hs=(hc.max(1)-hc.min(1))/np.maximum(hc.max(1),1e-3); white=ss(lum,.62,.78)*ss(.45-hs,0,.16); white*=np.where((hv[:,2]>.20)&(hv[:,2]<.62)&(np.abs(hv[:,0])>.20)&(hv[:,1]>-.26),0,1)          # drop the bald highlight on the temples
ax=np.abs(hv[:,0]); pale=ss(hc[:,0],.75,.9)*ss(hc[:,2],.55,.75); base=mix(np.tile(K0,(len(hv),1)),K1,ss(hv[:,2],.15,.55)*.7); col=mix(base,WH,white); earf=ss(hv[:,2],.52,.58); inner=earf*np.clip(white+pale,0,1); col=mix(col,np.array([.52,.20,.22]),np.clip(inner,0,1)*.92)
T=cKDTree(hv); cf=lambda p: col[T.query(p)[1]]
# ears: cut along a slanted plane either side
def cut(sx): x=sx*hv[:,0]; return (hv[:,2]-.655)*.80+(x-.13)*.60>0
save_=dict(); earm=np.zeros(len(hv),bool)
for sx,nm in ((-1,"earL"),(1,"earR")):
    m=cut(sx)&(sx*hv[:,0]>.07)&(hv[:,2]>.44); earm|=m; fm=f[m[f].all(1)]; uu,ff=np.unique(fm,return_inverse=True); ff=ff.reshape(-1,3); q=hv[uu]; b=q[q[:,2]<np.quantile(q[:,2],.12)].mean(0); print(nm,len(uu),"base",b.round(3),"tip",q[q[:,2].argmax()].round(3)); np.save(f"{OUT}/{nm}_base.npy",b); save(nm,q-b,ff,col[uu]); cc_=col[uu]; T2=cKDTree(q-b); inn=np.clip(white+pale,0,1)[uu]
    fur(nm,q-b,ff,8000,lambda p: np.where(inn[T2.query(p)[1]]>.4,.013,.024),lambda p:np.tile([0.,.2,1.],(len(p),1)),lambda p: cc_[T2.query(p)[1]],None,rad=.0016,lift=.35)
hf=f[~earm[f].all(1)]; zz=(np.abs(hv[:,0])>.17)&(hv[:,2]>.44)&~earm; col[zz]=[.022,.024,.040]; save("head",hv,hf,col)
# eye and nose sockets from the surface
def surf(x,z): m=(np.abs(hv[:,0]-x)<.03)&(np.abs(hv[:,2]-z)<.03); return hv[m][:,1].min()
for z in (.24,.28,.32,.36): print("surf y at x=.145", z, round(surf(.145,z),3), round(surf(-.145,z),3))
nd=hv[(np.abs(hv[:,0])<.05)&(hv[:,2]>.15)]; print("nose tip",nd[nd[:,1].argmin()].round(3)); mu=hv[(np.abs(hv[:,0])<.03)&(hv[:,2]>.05)&(hv[:,2]<.16)]; print("mouth front",mu[mu[:,1].argmin()].round(3))
EY=.300; EX=.147; E0=np.array([EX,surf(EX,EY)+.040,EY]); NT=nd[nd[:,1].argmin()]; json_=dict(eye=E0.tolist(),nose=NT.tolist()); import json; json.dump(json_,open(f"{OUT}/sock.json","w"))
def keep(p): q=p.copy(); q[:,0]=np.abs(q[:,0]); return (np.linalg.norm((q-E0)/[.112,.14,.122],axis=1)>1)&(np.linalg.norm((p-NT)/[.075,.075,.052],axis=1)>1)
def flen(p): return .017+.030*ss(p[:,1],-.34,-.05)+.050*ss(np.abs(p[:,0]),.27,.44)*ss(.34-p[:,2],0,.12)+.03*ss(.05-p[:,2],0,.08)
fur("head",hv,hf,60000,flen,lambda p:np.stack([np.sign(p[:,0])*(.15+1.9*np.abs(p[:,0])),np.full(len(p),.85),-.45-0*p[:,0]],1),cf,keep,rad=.0019,wild=.32)
# feet: from the model, mirrored
pf=(v[F][:,:,2].max(1)<.20)&(v[F][:,:,0].max(1)<-.10)&~teal[F].any(1)&(v[F][:,:,1].max(1)<.05); u,f2=sub(pf); fv=v[u]; print("foot",len(u),fv.min(0).round(3),fv.max(0).round(3)); ctr=np.array([(fv[:,0].min()+fv[:,0].max())/2,fv[fv[:,2]>.15][:,1].mean(),.075]); fv=(fv-ctr)*1.12; fv,f2=subdiv(fv,f2); fv=lap(fv,f2); fc=np.tile(K0*1.3,(len(fv),1)); save("foot",fv,f2,fc); fur("foot",fv,f2,6500,lambda p:.012+.018*ss(p[:,2],.02,.08),lambda p:np.tile([0.,-.6,-.5],(len(p),1)),lambda p:np.tile(K1*.7,(len(p),1)),None,rad=.0017,lift=.35)
# paw: three fingers and a thumb (pivot = wrist, fingers toward -z)
def f_paw(P):
    d=ell(P,(0,-.005,-.050),(.056,.046,.060))
    for x,a in ((-.034,-.20),(0,0),(.034,.20)): d=smin(d,cap(P,(x,-.008,-.085),(x*1.35,-.020,-.132),.0215,.0190),.016)
    return smin(d,cap(P,(.040,-.012,-.040),(.075,-.040,-.075),.020,.0175),.016)
a,b,_=mesh(f_paw,(-.12,-.12,-.19),(.13,.09,.05),.0065); save("paw",a,b,np.tile(K0*1.3,(len(a),1))); fur("paw",a,b,5200,lambda p:.010+.016*ss(p[:,2],-.09,-.01),lambda p:np.tile([0.,0.,-1.],(len(p),1)),lambda p:np.tile(K1*.7,(len(p),1)),None,rad=.0016,lift=.35)
# limb segments, unit pose along +z
for nm,L,r0,r1,n,fl in (("uarm",.20,.058,.050,6500,.030),("farm",.20,.050,.047,6500,.032),("thigh",.17,.088,.068,6500,.032),("shin",.17,.068,.056,6000,.026)):
    a,b,_=mesh(lambda P:cap(P,(0,0,0),(0,0,L),r0,r1),(-.12,-.12,-.12),(.12,.12,L+.12),.010); save(nm,a,b,np.tile(K0*1.2,(len(a),1))); fur(nm,a,b,n,lambda p:np.full(len(p),fl),lambda p:np.tile([0.,0.,1.],(len(p),1)),lambda p:mix(np.tile(K0*1.6,(len(p),1)),K1,.5+.5*np.clip(nz(p,30),-1,1)),None,rad=.0019,lift=.45,wild=.35)
# body
def f_body(P): X=np.abs(P[:,0:1]); Q=np.concatenate([X,P[:,1:]],1); d=ell(P,(0,.01,.44),(.225,.195,.225)); d=smin(d,ell(P,(0,0,.66),(.170,.150,.20)),.10); return smin(d,ell(Q,(.115,0,.31),(.105,.125,.11)),.06)
a,b,_=mesh(f_body,(-.30,-.28,.12),(.30,.30,.95),.011)
cb=lambda p: mix(mix(np.tile(K0*1.3,(len(p),1)),K1,.5*ss(p[:,2],.3,.8)),WH,ss(-p[:,1]-.060-.62*np.abs(p[:,0])+.018*nz(p,42),0,.03)*ss(p[:,2],.27,.36)); save("body",a,b,cb(a)); fur("body",a,b,36000,lambda p:.034+.045*ss(-p[:,1],.05,.14)*ss(p[:,2],.50,.68),lambda p:np.stack([.4*p[:,0],0*p[:,0],np.full(len(p),-1.)],1),cb,None,rad=.0020,wild=.34)
for i,(la,ra,rb,n,wl) in enumerate([(.24,.060,.150,10000,.060),(.24,.150,.165,17000,.085),(.32,.160,.020,17000,.100)]):
    a,b,_=mesh(lambda P:cap(P,(0,0,0),(0,la,0),ra,rb),(-.22,-.22,-.22),(.22,la+.2,.22),.012); ct=lambda p,i=i: np.tile(K1*.75,(len(p),1)) if i<2 else mix(np.tile(K1*.75,(len(p),1)),WH,ss(p[:,1]+.028*nz(p,34),.035,.065)); save(f"tail{i}",a,b,ct(a)); fur(f"tail{i}",a,b,n,lambda p,wl=wl:np.full(len(p),wl),lambda p:np.tile([0.,1.,-.05],(len(p),1)),ct,None,rad=.0022,lift=.5,wild=.38)
