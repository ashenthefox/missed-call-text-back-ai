"""framecheck.py - per-frame safe-margin verification (idea adopted from the ChatGPT repo's all-frame bounds check).
Catches clipped hero objects and 3D text BEFORE the long render.

Use inside a Blender scene script after the cameras/markers are built:
    import framecheck as fc
    rep = fc.check(scene, heroes=[hero_root, ...], texts=[text_obj, ...], margin=0.08, step=3)
    fc.report(rep)            # prints a summary, raises SystemExit(1) when anything leaves the safe area

margin = fraction of the frame kept free on every side (0.08 = 8%). The 60 fps assembly may zoom up to 1.06x, so use >= 0.06.
Text objects are only judged on frames where they are visible (scale > 0.5 of their key size).
"""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def _descendants(o):
    out = [o]
    for c in o.children: out += _descendants(c)
    return out

def _points(objs):
    pts = []
    for root in objs:
        for o in _descendants(root):
            if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render:
                pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts

def _excursion(scene, cam, pts):
    pr = [world_to_camera_view(scene, cam, p) for p in pts]
    if not pr or any(v.z <= 0 for v in pr): return None
    lo = [min(v[i] for v in pr) for i in (0, 1)]; hi = [max(v[i] for v in pr) for i in (0, 1)]
    return lo, hi

def check(scene, heroes=(), texts=(), margin=0.08, step=3, first=None, last=None):
    """Return dict: {'bad': [(frame, name, lo, hi)], 'frames': n, 'margin': margin}.
    heroes: objects that must sit inside the safe area whenever they are on screen (overlap the frame centre).
    texts : 3D text objects, judged only while visible (evaluated scale > half of custom prop key_fit, default 1)."""
    first = first or scene.frame_start; last = last or scene.frame_end; bad = []; n = 0
    for f in sorted(set(list(range(first, last + 1, step)) + [last])):
        scene.frame_set(f); bpy.context.view_layer.update(); cam = scene.camera; n += 1
        for kind, group in (("hero", heroes), ("text", texts)):
            for o in group:
                if kind == "text" and o.scale.x <= 0.5 * o.get("key_fit", 1.0): continue
                ex = _excursion(scene, cam, _points([o]))
                if ex is None:
                    if kind == "text": bad.append((f, o.name, "behind camera", None))
                    continue
                lo, hi = ex
                if kind == "hero" and not (lo[0] < 0.5 < hi[0] and lo[1] < 0.5 < hi[1]): continue   # not the subject of this shot
                if min(lo) < margin - 1e-3 or max(hi) > 1 - margin + 1e-3:
                    bad.append((f, o.name, [round(x, 3) for x in lo], [round(x, 3) for x in hi]))
    return {"bad": bad, "frames": n, "margin": margin}

def report(rep, fail=True):
    print(f"FRAMECHECK frames={rep['frames']} margin={rep['margin']} problems={len(rep['bad'])}", flush=True)
    for b in rep["bad"][:30]: print("  OUT OF SAFE AREA", b, flush=True)
    if rep["bad"] and fail: raise SystemExit("framecheck failed: fix framing/size, then re-run")
