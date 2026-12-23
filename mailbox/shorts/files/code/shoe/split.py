import sys; sys.argv=["conv"]; exec(open("/home/claude/shoe/conv.py").read().split('if __name__=="__main__"')[0])
v,F,c,tex,uv=load("fox-mascot-character"); v=v-[0,0,v[:,2].min()]
mx,mn=c.max(1),c.min(1); sat=(mx-mn)/np.maximum(mx,1e-3); teal=(c[:,1]>c[:,0]*1.25)&(c[:,2]>c[:,0]*1.25)&(sat>.3)
def rng(m,n): p=v[m]; print(n,m.sum(),p.min(0).round(3),p.max(0).round(3))
rng(teal,"teal"); rng(~teal&(v[:,2]>1.0),"nonteal>1.0"); rng(~teal&(v[:,2]<.6),"nonteal<.6")
for z in np.arange(.05,1.9,.1):
    m=np.abs(v[:,2]-z)<.03; a=v[m&teal]; b=v[m&~teal]; print(round(z,2),"teal",len(a),(a[:,0].min().round(2),a[:,0].max().round(2),a[:,1].min().round(2),a[:,1].max().round(2)) if len(a) else "", "other",len(b),(b[:,0].min().round(2),b[:,0].max().round(2),b[:,1].min().round(2),b[:,1].max().round(2)) if len(b) else "")
dk=(c.max(1)<.22)&(v[:,2]>1.1); 
from scipy.cluster.vq import kmeans2
p=v[dk]; print("dark blobs", len(p)); 
for nm,m in (("L eye",p[:,0]<-.12),("R eye",p[:,0]>.12),("nose",abs(p[:,0])<=.12)): print(nm,m.sum(),p[m].mean(0).round(3) if m.any() else "",p[m].min(0).round(3) if m.any() else "",p[m].max(0).round(3) if m.any() else "")
