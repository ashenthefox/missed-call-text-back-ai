"""Original schematic staple-leg motion. No product dimensions or force claims.

The centerline has fixed analytic length L throughout the animated clinch.
Two stages: arc develops below the paper, then remaining leg feeds into the
horizontal terminal segment. This is a geometry demonstrator, not a stress or
material model. Positive z points upward; paper bottom z=0.
"""
from dataclasses import dataclass
from math import sin,cos,pi,hypot
from typing import Literal
Mode=Literal["inward","outward"]
A=.90
L=1.00
R=.15
W=.045
PAPER_T=.22
CROWN_FINAL=.27
FLOOR=-R
ANVIL_Y=.50
GROOVE_HALF_WIDTH=.080

def smooth(x):return x*x*(3-2*x)
@dataclass(frozen=True)
class Leg:
    side:int
    mode:Mode
    theta:float
    stem:float
    tail:float
    crown_z:float
    x_shift:float
    end_x:float
    end_z:float
    points:tuple[tuple[float,float],...]
    @property
    def analytic_length(self):return self.stem+R*self.theta+self.tail
    @property
    def polyline_length(self):return sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(self.points,self.points[1:]))

def state(side:int,mode:Mode,u:float,arc_steps:int=40)->Leg:
    if side not in (-1,1) or mode not in ("inward","outward") or not 0<=u<=1 or arc_steps<2:raise ValueError("invalid schematic state")
    sign=side if mode=="outward" else -side
    if u<=.5:
        theta=pi/2*smooth(u*2);tail=0
    else:
        theta=pi/2;tail=(L-CROWN_FINAL-R*pi/2)*smooth((u-.5)*2)
    stem=L-R*theta-tail
    # During the curl, endpoint lies at groove floor and start never exceeds paper bottom.
    z0=FLOOR+R*sin(theta)
    crown_z=z0+stem
    x0=side*A
    pts=[(x0,crown_z),(x0,z0)]
    if theta>0:
        pts.extend((x0+sign*R*(1-cos(theta*j/arc_steps)),z0-R*sin(theta*j/arc_steps)) for j in range(1,arc_steps+1))
    end_x=x0+sign*(R*(1-cos(theta))+tail)
    if tail>0:pts.append((end_x,FLOOR))
    return Leg(side,mode,theta,stem,tail,crown_z,end_x-x0,end_x,FLOOR,tuple(pts))

def active_pair_world_y(rotation_deg:int)->float:
    # Selection center is offset half a unit from stationary strike line y=0.
    # Pair A at local y=-.50 maps onto strike at 0°, pair B at +.50 at 180°.
    if rotation_deg not in (0,180):raise ValueError("only locked states")
    local=-ANVIL_Y if rotation_deg==0 else ANVIL_Y
    return ANVIL_Y+local*cos(rotation_deg*pi/180)

def verify()->dict:
    rows=[state(s,m,i/200) for s in (-1,1) for m in ("inward","outward") for i in range(201)]
    gates={}
    gates["fixed_analytic_leg_length_all_804_states"]=all(abs(x.analytic_length-L)<1e-9 for x in rows)
    gates["discretized_length_error_lt_0_0001"]=all(abs(x.polyline_length-L)<.0001 for x in rows)
    gates["crown_never_below_paper_top_plus_wire_clearance"]=all(x.crown_z>=PAPER_T+W-1e-9 for x in rows)
    gates["tip_ends_at_groove_floor_all_states"]=all(abs(x.points[-1][1]-FLOOR)<1e-9 for x in rows)
    gates["arc_starts_at_or_below_paper_bottom"]=all(x.points[1][1]<=1e-9 for x in rows)
    gates["inward_ends_point_in"]=all(state(s,"inward",1).x_shift*s<0 for s in (-1,1))
    gates["outward_ends_point_out"]=all(state(s,"outward",1).x_shift*s>0 for s in (-1,1))
    gates["inward_tips_do_not_intersect"]=state(1,"inward",1).end_x-state(-1,"inward",1).end_x>2*W
    gates["mirror_symmetry"]=all(abs(state(1,m,i/200).end_x+state(-1,m,i/200).end_x)<1e-9 for m in ("inward","outward") for i in range(201))
    gates["final_crown_height_equal_in_both_modes"]=all(abs(state(s,m,1).crown_z-CROWN_FINAL)<1e-9 for s in (-1,1) for m in ("inward","outward"))
    gates["selected_pairs_align_same_stationary_strike_line"]=all(abs(active_pair_world_y(r))<1e-9 for r in (0,180))
    gates["groove_lateral_clearance_positive"]=GROOVE_HALF_WIDTH>W
    # Intended centerline end values and invariants, not actual native mesh collision output.
    result={"kind":"ANALYTIC_PREPRODUCTION_ONLY_NOT_NATIVE_RENDER","states":len(rows),"gates":gates,
            "max_polyline_length_error":max(abs(x.polyline_length-L) for x in rows),"final_inward_tip_x":[state(s,"inward",1).end_x for s in (-1,1)],"final_outward_tip_x":[state(s,"outward",1).end_x for s in (-1,1)],"paper_thickness":PAPER_T,"wire_radius":W,"leg_length":L,"crown_final_z":CROWN_FINAL,"anvil_center_y":ANVIL_Y,"active_pair_world_y":[active_pair_world_y(r) for r in (0,180)],"source_units":"arbitrary illustrative units"}
    assert all(gates.values()),gates
    return result
if __name__=="__main__":
    import json
    print(json.dumps(verify(),indent=2))
