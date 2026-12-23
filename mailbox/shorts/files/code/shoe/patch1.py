s=open("grapefilm.py").read()
def R(a,b):
    global s
    if a not in s: raise SystemExit("MISSING: "+a[:90])
    s=s.replace(a,b)
i=s.index("GRN = ("); j=s.index("def hat(fx):")
s=s[:i]+'''def grapemat():
    m = bpy.data.materials.new("grape"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .30; b.inputs["Coat Weight"].default_value = .25; tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 26.; nz.inputs["Detail"].default_value = 4.; L(tc.outputs["Object"], nz.inputs["Vector"]); cr = nt.nodes.new("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].position = .30; e[0].color = (.13, .33, .02, 1); e[1].position = .72; e[1].color = (.36, .60, .06, 1); L(nz.outputs[0], cr.inputs[0]); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(lw.outputs["Facing"], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.07, .20, .01, 1); L(mx.outputs[2], b.inputs["Base Color"]); return m
class Grapes:
    """oval, darker at the rim, with a little brown stem scar on top"""
    def __init__(s, r=.075):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=22, v_segments=16, radius=r)
        for q in bm.verts: q.co.z *= 1.28; q.co.z -= .16 * r * math.exp(-((q.co.x ** 2 + q.co.y ** 2) / (.30 * r) ** 2)) * (q.co.z > 0)
        n0 = len(bm.faces); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=.11 * r, radius2=.08 * r, depth=.42 * r, matrix=Matrix.Translation((0, 0, 1.28 * r)))
        for k, q in enumerate(bm.faces): q.smooth = True; q.material_index = 1 if k >= n0 else 0
        me = bpy.data.meshes.new("grape"); bm.to_mesh(me); me.materials.append(grapemat()); me.materials.append(mat("stem", (.20, .11, .03), .8)); s.me = me; s.n = 0
    def add(s, loc=(0, 0, 0), sc=1., parent=None): s.n += 1; o = bpy.data.objects.new("grape", s.me); link(o, parent); o.location = loc; o.scale = (sc,) * 3; h = s.n * 2.399; o.rotation_euler = (.5 * sin(h), .5 * cos(h * 1.7), h); return o
'''+s[j:]
R("1.12 * s2)","s2)"); R("1.12 * max(1e-3, w))","max(1e-3, w))")
R('MO = (0, -.715, .055)','MO = (0, -.700, .078)')
R('m = emat("fw%d" % seed, col, 9.)','m = emat("fw%d" % seed, tuple(c * c for c in col), 2.4)'); R('r=.035): rnd','r=.055): rnd'); R(", 7 + i, .05)",", 7 + i, .085)")
for k in "1234": R("60, %s, .05)"%k,"60, %s, .09)"%k)
R('((0, y, wz + wh / 2 + 1.2), (ww, .1, 2.4))','((0, y, wz + wh / 2 + 2.4), (ww, .1, 4.8))'); R('(8 - ww / 2, .1, 7.)','(8 - ww / 2, .1, 12.)')
R('(("whole-watermelon", .46, .74, -.25), ("tangerine", .24, .52, -.62), ("red-apple", .25, -.50, -.66), ("brown-coconut", .32, -.98, .25))','(("whole-watermelon", .44, .64, -.32), ("tangerine", .22, .40, -.72), ("red-apple", .23, -.38, -.76), ("brown-coconut", .32, -.98, .25))'); R('GB.add((-.72, -.25, .10)','GB.add((-.60, -.34, .10)')
R('-2.9 - 3.3 * ease','-2.9 - 2.75 * ease')
R('V((1.02 * cos(a), -.55, 1.12 + .95 * sin(a) * .78','V((.84 * cos(a), -.55, 1.20 + .95 * sin(a) * .86')
R('tw = empty("tw", (0, 5.0, 0))','tw = empty("tw", (0, 3.6, 0))'); R('house(sx * 3.7, 7.6','house(sx * 3.9, 6.6'); R('((-.05 + .1 * u, -5.1 - .5 * ease(u), 1.05), (0, 1.2, 2.10 + .25 * ease(u))), 25)','((-.05 + .1 * u, -4.5 - .5 * ease(u), .95), (0, 1.2, 2.22 + .25 * ease(u))), 25)')
R('((.10, -4.9 + .3 * ease(u), 1.45), (.05, .7, 1.28)), 30)','((.10, -4.25 + .3 * ease(u), 1.40), (.08, .7, 1.20)), 30)')
R('rnd.uniform(-1.9, 2.6), rnd.random()) for _ in range(900)','rnd.uniform(-2.75, 2.6), rnd.random()) for _ in range(1150)')
R('head=(0, 6 * sin(t * 5) * p, 28 * lk)','head=(0, 6 * sin(t * 5) * p, -30 * lk)'); R('rnd.uniform(-1.05, 1.1), rnd.uniform(-.55, .1), 12.18 + .055 * i','(rnd.uniform(-.02, .20) if i % 3 == 0 else rnd.choice((-1, 1)) * rnd.uniform(.98, 1.25)), rnd.uniform(-.45, .1), 12.16 + .06 * i'); R('.85 + v * .95 * max(0, q))','.55 + v * 1.05 * max(0, q))')
R('for i, n in enumerate(S_): O.append((Prop(n, FH[FRU.index(n)] * 1.12)','S_ = {k: (a * .84, b) for k, (a, b) in S_.items()}\n    for i, n in enumerate(S_): O.append((Prop(n, FH[FRU.index(n)] * 1.05)'); R('((0, -4.7 + .35 * ease(u), 1.95), (0, .1, .98)), 31)','((0, -4.05 + .3 * ease(u), 1.80), (0, .1, .98)), 31)')
R('-4.9, 1.30), (-2.85 + 3.5','-4.15, 1.25), (-2.85 + 3.5'); R('.4, 1.42)), 30)','.4, 1.30)), 30)'); R('light("AREA", (-1.4, -4.4, 3.4), 520,','light("AREA", (1.2, -4.4, 3.0), 760,')
R('((0, -5.5 + .25 * u, 1.55), (0, .3, 1.52 - .10','((0, -4.9 + .25 * u, 1.50), (0, .3, 1.42 - .12'); R('((0, -5.6 + 1.0 * ease(u), 1.50 - .2 * u), (0, .2, 1.48 - .22 * u)), 29)','((0, -5.1 + .9 * ease(u), 1.45 - .2 * u), (0, .2, 1.36 - .18 * u)), 29)')
open("grapefilm.py","w").write(s)
r=open("run_goat.py").read().replace("plan_goat","plan_grape").replace("goatfilm","grapefilm"); open("run_grape.py","w").write(r); print("PATCHED")
