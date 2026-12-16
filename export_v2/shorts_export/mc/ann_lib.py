# ================= ANNOTATION LIBRARY (ShoeBilly style): 3D pop-in text, glow frames, arrows, no wall signs =================
FONTA = bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf")
COLS = {'cyan': (.25, .75, 1.0), 'yellow': (1.0, .85, .1), 'red': (1.0, .22, .18), 'white': (1.0, 1.0, 1.0), 'green': (.3, 1.0, .45), 'orange': (1.0, .5, .1), 'purple': (.75, .4, 1.0)}
TEXTP = {}
def text_pool(text, col='white', size=1.0, strength=0.85):
    key = (text, col)
    if key in TEXTP: return key
    size = min(size, 14.0 / (0.58 * len(text)))
    face, shad = [], []
    for nm, rgb, st, ext, off in (('f', COLS[col], {'red': .4, 'orange': .5, 'purple': .5}.get(col, strength), .05, 0), ('s', (.02, .02, .03), 1.0, .03, .12)):
        cu = bpy.data.curves.new(f't{nm}_{text}', 'FONT'); cu.body = text; cu.font = FONTA; cu.size = size; cu.extrude = ext; cu.bevel_depth = .015; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        ob = bpy.data.objects.new(f't{nm}_{text}', cu); sc.collection.objects.link(ob); ob['rx'] = math.radians(90)
        m = bpy.data.materials.new(f'm{nm}_{text}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1); e.inputs['Strength'].default_value = st
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); cu.materials.append(m)
        ob.hide_render = True; (face if nm == 'f' else shad).append(ob)
    PROPS[f'tf_{len(TEXTP)}'] = face; PROPS[f'ts_{len(TEXTP)}'] = shad; TEXTP[key] = len(TEXTP); return key
def T3(text, pos, ct, t0=0.0, dur=9.0, col='white', size=1.0):
    """3D text that pops in (0 -> 125% -> 100%) at camera-time t0, with a dark extruded shadow behind it."""
    key = text_pool(text, col, size); n = TEXTP[key]; u = ct - t0
    if u < 0 or u > dur: return []
    k = min(1.0, u / .09) * 1.25 if u < .09 else 1.25 - .25 * min(1.0, (u - .09) / .12)
    if u > dur - .12: k *= max(0.0, (dur - u) / .12)
    x, y, z = pos; bob = .05 * math.sin(u * 3.0)
    return [(f'tf_{n}', 0, (x, y, z + bob), 1, k), (f'ts_{n}', 0, (x + .07, y + .11, z + bob - .08), 1, k)]
HB = prop_pool('fh', 2, [((0, -.04, -.04), (1, .04, .04))], (1.0, .85, .1), 3.0)
VB = prop_pool('fv', 2, [((-.04, -.04, 0), (.04, .04, 1))], (1.0, .85, .1), 3.0)
ARW = prop_pool('arw', 1, [((-.07, -.07, .45), (.07, .07, 1.1)), ((-.30, -.07, .25), (.30, .07, .45)), ((-.20, -.07, .10), (.20, .07, .25)), ((-.08, -.07, 0), (.08, .07, .10))], (1.0, .85, .1), 2.6)
PROPS.update({'fh': HB, 'fv': VB, 'arw': ARW})
def FRAME(cx, y, z0, w, h, ct, t0=0.0, dur=9.0):
    """glowing highlight rectangle around a subject: x-centre cx, floor z0, width w, height h"""
    u = ct - t0
    if u < 0 or u > dur: return []
    k = (min(1.0, u / .15)) * (1.0 + .04 * math.sin(u * 8)); x0 = cx - w / 2 * k
    return [('fh', 0, (x0, y, z0), 1, (w * k, 1, 1)), ('fh', 1, (x0, y, z0 + h * k), 1, (w * k, 1, 1)), ('fv', 0, (x0, y, z0), 1, (1, 1, h * k)), ('fv', 1, (x0 + w * k, y, z0), 1, (1, 1, h * k))]
def ARROW(x, y, z, ct, t0=0.0, dur=9.0, s=1.0):
    """bobbing arrow pointing down at (x,y,z)"""
    u = ct - t0
    if u < 0 or u > dur: return []
    return [('arw', 0, (x, y, z + .25 + .12 * math.sin(u * 7)), 1, s * min(1.0, u / .12))]
def LABEL(line_id, cam, items):
    """attach annotation items to one camera of an existing shot: items = list of callables(ct) -> fx entries"""
    for s_ in SHOTS:
        if s_['line'] != line_id: continue
        old = s_['fx']
        def fx(lt, dur, k, ct, old=old, cam=cam, items=items):
            base = list(old(lt, dur, k, ct)) if old else []
            if k == cam:
                for it in items: base += it(ct)
            return base
        s_['fx'] = fx
