"""Independent two-plane optical ray model of an illustrative manual mirror.
Optical coordinates (depth,height), incoming along positive depth. No product-specific dimensions.
"""
from math import cos,sin,pi,sqrt,atan2,tan,acos
from dataclasses import dataclass
N=1.52;BETA=3*pi/180;THICK=.10;HALF=.55;EYE_X=-3.;DAY=-4.562737759835989*pi/180;NIGHT=0.
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def mul(a,s):return (a[0]*s,a[1]*s)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def u(t):return (cos(t),sin(t))
def norm(v):return sqrt(dot(v,v))
def ray_plane(p,v,o,n):
 q=dot(sub(o,p),n)/dot(v,n);assert q>=-1e-10;return add(p,mul(v,max(0,q)))
def reflect(d,n):return sub(d,mul(n,2*dot(d,n)))
def refract(d,n,n1,n2):
 c=dot(d,n);assert c>=0;tanv=mul(sub(d,mul(n,c)),n1/n2);q=1-dot(tanv,tanv);assert q>=0
 return add(tanv,mul(n,sqrt(q)))
def fresnel(d,normal,n1,n2):
 ci=dot(d,normal);st2=(n1/n2)**2*(1-ci*ci);ct=sqrt(1-st2)
 rs=((n1*ci-n2*ct)/(n1*ci+n2*ct))**2;rp=((n1*ct-n2*ci)/(n1*ct+n2*ci))**2;return (rs+rp)/2
@dataclass(frozen=True)
class Trace:
 theta:float;source:tuple;front:tuple;back:tuple;exit:tuple;incident:tuple;weak:tuple;inside:tuple;inside_back:tuple;strong:tuple;weak_eye:tuple;strong_eye:tuple;front_R:float;exit_R:float;aperture_max:float

def trace(t,incident_y=0.,eye_x=EYE_X):
 nf=u(t);nb=u(t+BETA);tf=u(t+pi/2);tb=u(t+BETA+pi/2);fo=(0.,0.);bo=mul(nf,THICK);src=(eye_x,incident_y);inc=(1.,0.);f=ray_plane(src,inc,fo,nf);weak=reflect(inc,nf);inside=refract(inc,nf,1,N);b=ray_plane(f,inside,bo,nb);ib=reflect(inside,nb);ex=ray_plane(b,ib,fo,nf);strong=refract(ib,mul(nf,-1),N,1)
 we=ray_plane(f,weak,(eye_x,0),(1,0));se=ray_plane(ex,strong,(eye_x,0),(1,0));aper=max(abs(dot(f,tf)),abs(dot(sub(b,bo),tb)),abs(dot(ex,tf)))
 return Trace(t,src,f,b,ex,inc,weak,inside,ib,strong,we,se,fresnel(inc,nf,1,N),fresnel(ib,mul(nf,-1),N,1),aper)

def local_prism_polygon():
 return [(0,-HALF),(0,HALF),(THICK-HALF*tan(BETA),HALF),(THICK+HALF*tan(BETA),-HALF)]
def angle(v):return atan2(-v[1],-v[0])*180/pi

def verify():
 rows=[];min_gap=1e9;maxerr=0;minth=min(p[0] for p in local_prism_polygon()[2:]);assert minth>0
 for k in range(401):
  t=trace(DAY*(1-k/400));assert t.aperture_max<HALF and t.weak[0]<0 and t.strong[0]<0
  gap=abs(t.weak_eye[1]-t.strong_eye[1]);min_gap=min(min_gap,gap);assert gap>.4
  err=max(abs(norm(getattr(t,q))-1) for q in ['incident','weak','inside','inside_back','strong']);maxerr=max(maxerr,err);assert err<1e-10
  if k%100==0:rows.append({'state':k,'theta_deg':t.theta*180/pi,'weak_eye_y':t.weak_eye[1],'rear_eye_y':t.strong_eye[1],'front_fresnel':t.front_R,'exit_fresnel':t.exit_R,'weak_angle_deg':angle(t.weak),'strong_angle_deg':angle(t.strong),'aperture_max':t.aperture_max})
 day=trace(DAY);night=trace(NIGHT);assert abs(day.strong_eye[1])<1e-10 and abs(night.weak_eye[1])<1e-10;assert .042<day.front_R<.043 and .042<night.front_R<.043
 # A separate finite aperture test for off-axis parallel rays: not an exact real driver's geometry.
 offs=[]
 for t in [DAY,NIGHT]:
  for y in [-.2,-.1,0,.1,.2]:
   z=trace(t,y);assert z.aperture_max<HALF;offs.append({'theta_deg':t*180/pi,'incident_y':y,'aperture':z.aperture_max,'weak_eye_y':z.weak_eye[1],'rear_eye_y':z.strong_eye[1]})
 return {'status':'INDEPENDENT_PYTHON_401_STATE_ANALYTIC_OPTICS_PLUS_10_APERTURE_CONTROLS','states':401,'min_eye_plane_gap':min_gap,'max_unit_vector_error':maxerr,'min_local_wedge_thickness':minth,'selected':rows,'off_axis_aperture_controls':offs,'limitations':'First-order rays; illustrative index/wedge, not exact automotive viewing geometry or universal brightness.'}
if __name__=='__main__':
 import json;print(json.dumps(verify(),indent=2))
