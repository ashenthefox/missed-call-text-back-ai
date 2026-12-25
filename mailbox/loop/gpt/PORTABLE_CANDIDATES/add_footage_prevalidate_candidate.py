"""add_footage.py: a new clip joins an edit that is already being repaired. Nothing is planned anew, no approved shot is touched.
    python add_footage.py <engine folder> <clip.mp4> <marks.json>
marks.json: a list of moments in this clip, seconds of the clip, box = left top right bottom of the character as shares of the picture:
    [{"t0": 6.4, "t1": 7.9, "rating": 5, "who": "Wemmbu", "what": "empty armor stands alone, trident on the back", "box": [[6.4, .40, .20, .60, .92], [7.9, .40, .18, .62, .95]]}]
"box": "black" finds the character by itself when the background is pure black. "role": "third" (default), "fight" or "intro" (army, needs no single character).
It copies the clip into input/, measures it once, marks the moments, measures the cut-outs, and prints the names. Then:   python keep_good.py <engine folder> --pin place:name:second
Run it again with the same clip and other marks: only these moments are replaced. Before it writes, moments.json and footage.json are copied to *_before_<clip>.json"""
import json, os, shutil, sys
if len(sys.argv) < 4: sys.exit(__doc__)
E, clip, marks = (os.path.abspath(x) for x in sys.argv[1:4]); sys.path.insert(0, os.path.join(E, "scripts")); os.chdir(E); sys.argv = sys.argv[:1]
import numpy as np, cv2
from common import *
import ingest, review
W = lambda n: os.path.join(WORK, n); cfg = load_config(); foot, old = jload(W("footage.json")), jload(W("moments.json")); K = json.load(open(marks, encoding="utf-8"))
if not foot or not old: sys.exit("no edit in " + E + ", nothing was changed")
name = os.path.basename(clip); stem = os.path.splitext(name)[0]; dst = os.path.join(E, "input", name)
if not os.path.isfile(clip) or os.path.islink(clip) or os.path.islink(dst): sys.exit("STOP: source/destination must be ordinary files")
if os.path.exists(dst) and sha256(dst) != sha256(clip): sys.exit("STOP: destination has a different hash; choose a fresh name")
if not isinstance(K, list) or not K: sys.exit("STOP: marks must be a nonempty array")
info=probe(clip)
for k in K:
    try:
        t0,t1=float(k["t0"]),float(k["t1"]); what=k["what"]; b=k.get("box")
    except (KeyError,TypeError,ValueError): sys.exit("STOP: invalid mark schema")
    if not what or not (0<=t0<t1<=info["duration"]+.05) or t1-t0<.35: sys.exit("STOP: invalid mark range; no source staged")
    if b not in ("black",None):
        if not isinstance(b,list) or not b:sys.exit("STOP: invalid box")
        for row in b:
            if not isinstance(row,list) or len(row)!=5 or not all(isinstance(v,(float,int)) and np.isfinite(v) for v in row):sys.exit("STOP: invalid box coordinates")
            t,x,y,X,Y=row
            if not (0<=x<X<=1 and 0<=y<Y<=1):sys.exit("STOP: invalid normalized box")
    elif b is None and k.get("role")!="intro":sys.exit("STOP: box required")
have = next((f for f in foot if os.path.basename(f["path"].replace(chr(92), "/")) == name), None)
new_idx=have["idx"] if have else max(f["idx"] for f in foot)+1
def black_box(t0, t1):
    """pure black background: the box is the biggest bright shape, widened by a little, small things like potion rings left out"""
    c = cv2.VideoCapture(clip); fps = c.get(cv2.CAP_PROP_FPS); R = []
    for t in np.arange(t0, t1 + 1e-6, 1 / 12):
        c.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps))); ok, im = c.read()
        if not ok: break
        m = (im.max(axis=2) > 24).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n, _, st, _ = cv2.connectedComponentsWithStats(m)
        if n < 2: continue
        x, y, w, h, _ = st[1 + int(np.argmax(st[1:, 4]))]; H, B = im.shape[:2]; R.append([round(float(t), 4), round(max(0, x / B - .004), 4), round(max(0, y / H - .006), 4), round(min(1, (x + w) / B + .004), 4), round(min(1, (y + h) / H + .006), 4)])
    if len(R) < 3: sys.exit("no single shape on black between %.2f and %.2f s of %s. Write the box by hand, nothing was changed" % (t0, t1, name))
    return R
keeps = []
for k in K:
    if not (0 <= k["t0"] < k["t1"] <= info["duration"] + .05) or k["t1"] - k["t0"] < .35: sys.exit("%s: %.2f to %.2f s is not possible (at least 0.35 s, the clip has %.2f s). Nothing was changed" % (name, k["t0"], k["t1"], info["duration"]))
    b = black_box(k["t0"], k["t1"]) if k.get("box") == "black" else k.get("box")
    if not b and k.get("role") != "intro": sys.exit("%.2f s has no box, nothing was changed" % k["t0"])
    # auto: the box is taken as it is and not moved to the next edge
    keeps.append(dict(src=new_idx, t0=float(k["t0"]), t1=float(k["t1"]), rating=k.get("rating", 4), role=k.get("role", "third"), what=k["what"], who=k.get("who", cfg.get("main", "")), scene=k.get("role") == "intro", box=b or [[k["t0"], 0., 0., 1., 1.]], auto=True))
# All marks, including actual black-box tracks, have passed before staging.
if not os.path.exists(dst):
    with open(clip,"rb") as a, open(dst,"xb") as b: shutil.copyfileobj(a,b,1024*1024)
if sha256(dst)!=sha256(clip):sys.exit("STOP: staged file hash mismatch; original untouched")
if have is None:
    have=ingest.analyse_video(dst,new_idx,cfg);foot=foot+[have]
import time
backup_tag=stem+"_"+str(time.time_ns())
for n in ("moments.json", "footage.json"):
    backup=W(n[:-5]+"_before_"+backup_tag+".json")
    with open(W(n),"rb") as a,open(backup,"xb") as b:shutil.copyfileobj(a,b)

try:
    jdump(foot, W("footage.json")); review.to_moments(cfg, foot if all(f["idx"] == i for i, f in enumerate(foot)) else sorted(foot, key=lambda f: f["idx"]), keeps); new = jload(W("moments.json"))
except BaseException:
    for n in ("moments.json", "footage.json"): shutil.copy2(W(n[:-5] + "_before_" + backup_tag + ".json"), W(n))
    print("metadata restored; newly staged source/features may remain, original untouched"); raise
add = {m["id"]: m for k in ("hero", "action") for m in new[k]}; out = dict(old)
for k in ("hero", "action"): out[k] = [m for m in old[k] if m["id"] not in add] + new[k]
jdump(out, W("moments.json"))
for m in add.values(): print("%s  %.2f to %.2f s  cut-out %.2f  %s" % (m["id"], m["t0"], m["t1"], m["iso"], m["what"]))
print("%d of %d moments are in. Review before pinning; RUN.py receipt needs verified restaging when a new source was added." % (len(add), len(K))); sys.exit(0 if len(add) == len(K) else 4)
