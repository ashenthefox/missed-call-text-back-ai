"""Original illustrative four-bar linkage; rigid rotation, no spring-force model."""
from math import cos,sin,atan2,acos,hypot,pi
import optics_model as O
A=(.12,-.62);B=(.42,-.46);CRANK=.17;ROD=.22;HANDLE=.29;RADIUS=.013

def rot(p,t):return (p[0]*cos(t)-p[1]*sin(t),p[0]*sin(t)+p[1]*cos(t))
def act(t):
 a=rot(A,t);v=O.sub(B,a);d=hypot(*v);q=(d*d+CRANK*CRANK-ROD*ROD)/(2*d*CRANK);assert -1<q<1
 phi=atan2(v[1],v[0])-acos(q);c=O.add(a,O.mul(O.u(phi),CRANK));h=O.sub(a,O.mul(O.u(phi),HANDLE))
 return a,B,c,h,phi

def inside(p,t):
 x,y=rot(p,-t);return abs(y)<=O.HALF and 0<=x<=O.THICK-y*__import__('math').tan(O.BETA)
def segdist(p,a,b):
 v=O.sub(b,a);d=O.dot(v,v);q=max(0,min(1,O.dot(O.sub(p,a),v)/d));return O.norm(O.sub(p,O.add(a,O.mul(v,q))))
def clearance(p,t):
 poly=[rot(x,t) for x in O.local_prism_polygon()];return min(segdist(p,a,b) for a,b in zip(poly,poly[1:]+poly[:1]))
def verify():
 mn=100.;err=0;rows=[];angles=[]
 for k in range(401):
  t=O.DAY*(1-k/400);a,b,c,h,phi=act(t);angles.append(phi-t)
  err=max(err,abs(O.norm(O.sub(c,a))-CRANK),abs(O.norm(O.sub(c,b))-ROD),abs(O.norm(O.sub(h,a))-HANDLE))
  for p,q in [(a,c),(c,b),(a,h)]:
   for j in range(61):
    z=O.add(p,O.mul(O.sub(q,p),j/60));assert not inside(z,t);d=clearance(z,t)-RADIUS;mn=min(mn,d);assert d>.008
  if k%100==0:rows.append({'state':k,'mirror_tilt_deg':t*180/pi,'lever_relative_deg':(phi-t)*180/pi,'lever_pivot':a,'fixed_rod_pivot':b,'crank_pin':c,'handle_end':h})
 return {'status':'ANALYTIC_ORIGINAL_FOUR_BAR_LINKAGE_401_STATES','states':401,'max_link_length_error':err,'min_sampled_link_outer_clearance_from_prism':mn,'relative_lever_sweep_deg':(max(angles)-min(angles))*180/pi,'rows':rows,'limits':'Generic illustrative linkage, not exact patented actuator or force simulation.'}
if __name__=='__main__':
 import json;print(json.dumps(verify(),indent=2))
