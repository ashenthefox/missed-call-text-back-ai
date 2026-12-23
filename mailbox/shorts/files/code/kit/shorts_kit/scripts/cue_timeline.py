"""Frame-exact cue envelopes; evaluate in global 30 FPS coordinates, never per shot."""
import math

def cue_frame(seconds,fps=30):
    if seconds is None:return None
    if not math.isfinite(seconds) or seconds<0:raise ValueError("Invalid cue")
    return math.floor(seconds*fps+.5)+1

def piecewise(x,keys):
    if x<=keys[0][0]:return keys[0][1]
    for (a,y),(b,z) in zip(keys,keys[1:]):
        if x<=b:return y+(z-y)*(x-a)/(b-a)
    return keys[-1][1]

def number_scale(frame,cue):
    return 0. if cue is None else piecewise(frame-cue,[(-1,0.),(0,0.),(3,1.08),(8,1.)])

def glow_strength(frame,cue):
    return 0. if cue is None else piecewise(frame-cue,[(-2,0.),(3,1.5),(18,0.)])

def label_keys(start,stop,cue):
    if start<1 or stop<start:raise ValueError("Invalid shot")
    return {**{1:0.,max(1,start-1):0.},**{f:number_scale(f,cue) for f in range(start,stop+1)},stop+1:0.}

def label_visible(frame,start,stop,cue):
    return start<=frame<=stop and number_scale(frame,cue)>1e-5
