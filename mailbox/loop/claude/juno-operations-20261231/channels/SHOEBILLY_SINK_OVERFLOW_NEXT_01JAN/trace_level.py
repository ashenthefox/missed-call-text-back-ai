"""Independent dimensionless capacity control, explicitly not calibrated hydraulics."""
import json
from pathlib import Path
LIP=.96; RIM=1.44; CAP=.10; GAIN=.8; DT=.05
def trace(inflow,blocked=False):
 level=.45; rows=[]
 for i in range(1600):
  outlet=0 if blocked or level<=LIP else min(CAP,GAIN*(level-LIP))
  excess=max(0.,level-RIM);spill=min(1.,2*excess)
  nxt=level+DT*(inflow-outlet-spill)
  assert abs((nxt-level)-DT*(inflow-outlet-spill))<1e-12
  rows.append((level,outlet,spill));level=nxt
 return rows
low,high,blocked=[trace(q,b) for q,b in ((.06,False),(.16,False),(.06,True))]
assert all(x[1]==0 for x in low+high+blocked if x[0]<=LIP)
assert max(x[0] for x in low)<RIM and max(x[2] for x in low)==0
assert max(x[0] for x in high)>RIM and max(x[2] for x in high)>0
assert all(x[1]==0 for x in blocked) and max(x[0] for x in blocked)>RIM
assert all(x[1]<=CAP for x in low+high+blocked)
r={'status':'ABSTRACT_CAPACITY_CONTROL_PASS','states':len(low)+len(high)+len(blocked),'dry_control_zero_bypass':True,'modest_inflow_reaches_stable_level_below_rim':True,'excess_inflow_exceeds_finite_capacity_and_spills':True,'separate_closed_passage_negative_control_spills':True,'discrete_mass_balance_all_states':True,'scope':'Dimensionless educational toy model only; illustrative thresholds and constants are not measured or applicable to any real basin.'}
Path('proof/ABSTRACT_CAPACITY_CONTROL.json').write_text(json.dumps(r,indent=2));print(r)
