"""Read and classify native client item entities only; no summons, damage or fake pickup."""
from collections import Counter
import math
def item_rows(state,center,radius=8):
    return [list(e[:6]) for e in state.get("e",[]) if len(e)>=6 and e[2]=="item" and isinstance(e[1],str) and e[1].startswith("item:") and math.dist(e[3:6],center)<=radius]
def inventory(me):
    c=Counter()
    for row in me.get("inv",[]):
        if len(row)>=3:c[row[1]]+=row[2]
    return c
def configure(C, bot_leave="on"):
    if bot_leave not in ("on","off"):raise ValueError("bot_leave must be on/off")
    out=C("gamerule keep_inventory false")
    if not out.strip().lower().endswith("false"):raise RuntimeError("keep_inventory set unverified: "+out)
    query=C("gamerule keep_inventory")
    if not query.strip().lower().endswith("false"):raise RuntimeError("keep_inventory query unverified: "+query)
    # Test on first, preserving prior leave policy. If no loot, independent repeat off.
    reply=C("vexbot settings botleaveondeath "+bot_leave)
    return dict(keep_inventory=False,botleaveondeath_requested=bot_leave,botleaveondeath_response=reply)
class LootProbe:
    def __init__(self,expected_material):
        self.expected={expected_material+"_"+part for part in ("sword","helmet","chestplate","leggings","boots")}
        self.before_ids=set(); self.before_inventory=None; self.frames=[]; self.death=False
    def update(self,frame,state,hero,center,terminal):
        items=item_rows(state,center); terminal=bool(terminal)
        if not self.death and not terminal:
            self.before_ids.update(e[0] for e in items)
            self.before_inventory=inventory(hero)
            return None
        self.death=True
        fresh=[e for e in items if e[0] not in self.before_ids and e[1][5:] in self.expected]
        gains=(inventory(hero)-(self.before_inventory or Counter()))
        pickup_sound=any("entity.item.pickup" in s for s in state.get("snd") or [])
        row=dict(frame=frame,items=fresh,expected_inventory_gain={k:int(v) for k,v in gains.items() if k in self.expected},pickup_sound=pickup_sound)
        self.frames.append(row); return row
    def result(self):
        spans={}
        for row in self.frames:
            for e in row["items"]:
                a=spans.setdefault(e[0],dict(item=e[1],first=row["frame"],last=row["frame"],observations=0,run_start=row["frame"],longest_contiguous_frames=0))
                if row["frame"]-a["last"]>2:a["run_start"]=row["frame"]
                a["last"]=row["frame"];a["observations"]+=1
                a["longest_contiguous_frames"]=max(a["longest_contiguous_frames"],row["frame"]-a["run_start"]+1)
        observed=[s["item"][5:] for s in spans.values()]
        # Claim pickup only if a matching native item was previously observed, positive inventory gain and pickup sound occurred (same frame or adjacent).
        pickups=[]
        for i,row in enumerate(self.frames):
            if row["pickup_sound"]:
                nearby=self.frames[max(0,i-1):i+2]
                for r in nearby:
                    pickups.extend(k for k in r["expected_inventory_gain"] if k in observed)
        return dict(native_items=list(spans.values()),span_ge_30frames=any(s["longest_contiguous_frames"]>=30 for s in spans.values()),confirmed_pickup=sorted(set(pickups)),manual_frame_visibility_required=True)
