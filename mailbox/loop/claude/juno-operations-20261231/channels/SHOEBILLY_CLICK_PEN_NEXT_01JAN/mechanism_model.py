"""Independent illustrative two-lug push-turn-latch; units arbitrary, no product claim.
Positive z points toward button. Spring bias toward +z; button press is -z.
"""
from dataclasses import dataclass
from math import pi, sin, cos, hypot
SLOT_HALF=.20;LUG_HALF=.095;LUG_RI=.66;LUG_RO=1.03;LUG_H=.18
STATOR_RI=.78;STATOR_RO=1.18;STATOR_BOTTOM=1.35;STATOR_TOP=2.55;SLOT_CAP_Z=2.19
RETRACTED=2.10;EXTENDED=1.26;CLEAR=1.10;BUTTON_UP=3.0;BUTTON_DOWN=.88;FOLLOWER_TOP=.25;FOLLOWER_R=.54
START_ANGLE=-pi/2; STEP=pi/4; CAM_START=-pi/36;CAM_END=19*pi/36
SPRING_FIXED=-3.05; COLLAR_OFFSET=-2.85; TIP_OFFSET=-6.06; TIP_OPENING=-4.12
CAM_RI=.40;CAM_RO=.68;CAM_TOP=.62

def cam_bottom(a):return -.03+.22*(a/STEP)
def ease(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
@dataclass(frozen=True)
class State:
 z:float;angle:float;button:float;phase:str
 @property
 def world_angle(self):return self.angle+START_ANGLE
 @property
 def spring_top(self):return self.z+COLLAR_OFFSET
 @property
 def tip_z(self):return self.z+TIP_OFFSET
 @property
 def contact_gap(self):return self.button+cam_bottom(self.angle)-(self.z+FOLLOWER_TOP)

def rest(i):
 return State(RETRACTED if i%2==0 else EXTENDED, i*STEP,BUTTON_UP,'rest')

def click(i,t):
 """One equal 2.12-unit button stroke; contact-driven index only below stator."""
 assert i in (0,1);t=max(0,min(1,t));a=i*STEP;b=(i+1)*STEP;z0=RETRACTED if i==0 else EXTENDED
 contact0=z0+FOLLOWER_TOP-cam_bottom(a);pc=CLEAR+FOLLOWER_TOP-cam_bottom(a)
 zpressed=BUTTON_DOWN+cam_bottom(b)-FOLLOWER_TOP;zend=EXTENDED if i==0 else RETRACTED;pret=zend+FOLLOWER_TOP-cam_bottom(b)
 if t<.17:return State(z0,a,lerp(BUTTON_UP,contact0,ease(t/.17)),'approach')
 if t<.38:
  u=ease((t-.17)/.21);return State(lerp(z0,CLEAR,u),a,lerp(contact0,pc,u),'axial clearance')
 if t<.58:
  u=ease((t-.38)/.20);ang=lerp(a,b,u);p=lerp(pc,BUTTON_DOWN,u);return State(p+cam_bottom(ang)-FOLLOWER_TOP,ang,p,'tooth-driven rotation')
 if t<.65:return State(zpressed,b,BUTTON_DOWN,'pressed');
 if t<.90:
  u=ease((t-.65)/.25);z=lerp(zpressed,zend,u);return State(z,b,lerp(BUTTON_DOWN,pret,u),'spring return')
 return State(zend,b,lerp(pret,BUTTON_UP,ease((t-.90)/.10)),'button release')

def slot_delta(a):return abs((a+pi/4)%(pi/2)-pi/4)
def clearance(st):
 slot_gap=SLOT_HALF-slot_delta(st.angle)-LUG_HALF
 overlap_z=min(st.z+LUG_H/2,STATOR_TOP)-max(st.z-LUG_H/2,STATOR_BOTTOM)
 cap_gap=SLOT_CAP_Z-(st.z+LUG_H/2)
 # Full radial envelopes overlap in fixed stator; angular or axial separation mandatory.
 return {'slot_angular_clearance_rad':slot_gap,'stator_bottom_gap':STATOR_BOTTOM-(st.z+LUG_H/2),'slot_cap_gap':cap_gap,'collision':overlap_z>1e-8 and slot_gap < -1e-8 or cap_gap < -1e-8 and slot_gap>=0,'contact_gap':st.contact_gap,'spring_length':st.spring_top-SPRING_FIXED,'tip_z':st.tip_z}

def test():
 samples=[]
 for i in (0,1):
  for k in range(1001):
   st=click(i,k/1000);c=clearance(st);assert not c['collision'],(i,k,st,c);assert c['contact_gap']>=-1e-8,(i,k,st);assert c['spring_length']>.70
   if st.phase=='tooth-driven rotation':assert c['stator_bottom_gap']>.10 and abs(c['contact_gap'])<1e-8
   if st.phase=='spring return':assert abs(c['contact_gap'])<1e-8
   samples.append((i,k,st,c))
 assert click(0,0)==State(RETRACTED,0,BUTTON_UP,'approach');assert abs(click(0,1).z-EXTENDED)<1e-10 and abs(click(1,0).z-EXTENDED)<1e-10 and abs(click(1,1).z-RETRACTED)<1e-10
 assert abs(clearance(click(0,1))['stator_bottom_gap'])<1e-9
 assert abs(clearance(click(1,1))['slot_cap_gap'])<1e-9
 assert click(0,0).tip_z>TIP_OPENING and click(0,1).tip_z<TIP_OPENING and click(1,1).tip_z>TIP_OPENING
 assert abs(click(0,.6).button-click(1,.6).button)<1e-12 and click(0,.6).button==BUTTON_DOWN
 assert slot_delta(0)+LUG_HALF<SLOT_HALF and slot_delta(STEP)-LUG_HALF>SLOT_HALF
 return {'status':'ANALYTIC_MODEL_ONLY_NOT_NATIVE_PROOF','sample_count':len(samples),'two_cycles':True,'minimum_cam_gap':min(x[3]['contact_gap'] for x in samples),'minimum_rotation_stator_clearance':min(x[3]['stator_bottom_gap'] for x in samples if x[2].phase=='tooth-driven rotation'),'minimum_spring_length':min(x[3]['spring_length'] for x in samples),'equal_button_travel':BUTTON_UP-BUTTON_DOWN,'states':{str(i):{'z':rest(i).z,'angle':rest(i).angle,'tip_z':rest(i).tip_z} for i in range(3)},'assumptions':['illustrative two-lug and four-slot stator geometry, same button stroke, not an exact commercial design','cam ramp mathematical contact point and axial spring bias; no friction, force, or fatigue simulation']}
if __name__=='__main__':
 import json
 print(json.dumps(test(),indent=2))
