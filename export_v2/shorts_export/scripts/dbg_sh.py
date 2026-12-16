import sys
sys.argv = ["short_hydrant.py", "x", "out/dbg", "200", "360", "1"]
exec(open("/home/claude/work/scripts/short_hydrant.py").read().split("if mode ==")[0])
for f in (150, 300, 555, 600, 700):
    s.frame_set(f); cam = s.camera
    print("F", f, "cam", s.camera.name, [round(v, 2) for v in cam.matrix_world.translation], "hero", [round(v, 2) for v in hero.matrix_world.translation], "scale", round(hero.scale.x, 3))
for o in zh._desc(HY["blue"]["root"]):
    if o.type == "MESH" and "_aged" not in o.name:
        ws = [o.matrix_world @ Vector(c4) for c4 in o.bound_box]; print("PART", o.name, [round(sum(p[i] for p in ws) / 8, 2) for i in range(3)])
for c, h in HY.items():
    ws = [o.matrix_world @ Vector(c4) for o in zh._desc(h["root"]) if o.type == "MESH" and "_aged" not in o.name and "chain" not in o.name for c4 in o.bound_box]
    xs = [p.x for p in ws]; ys = [p.y for p in ws]; zs = [p.z for p in ws]
    print("HY", c, "x", round(min(xs), 2), round(max(xs), 2), "y", round(min(ys), 2), round(max(ys), 2), "z", round(min(zs), 2), round(max(zs), 2))
print("HB", [b.name for b in arm.pose.bones if "head" in b.name.lower()], "helmet" in bpy.data.objects)
