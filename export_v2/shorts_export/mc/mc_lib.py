"""Minecraft-style Blender helpers: emission-only textured cubes (pixel exact), skinned player rigs, world builder."""
import bpy, bmesh, math, os, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
D = math.radians
LIT = os.environ.get('LIT', '0') == '1'
FULL = (0.0, 0.0, 1.0, 1.0)

# ------------------------------------------------------------------ materials
_img, _mat = {}, {}
def load_img(path):
    if path not in _img:
        im = bpy.data.images.load(path); im.alpha_mode = 'STRAIGHT'; _img[path] = im
    return _img[path]

def _shade_nodes(nt, color_out):
    """multiply colour by Minecraft-style face brightness from the world-space true normal."""
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['True Normal'], sep.inputs[0])
    def m(op, a=None, b=None, va=None, vb=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        if a is not None: nt.links.new(a, n.inputs[0])
        elif va is not None: n.inputs[0].default_value = va
        if b is not None: nt.links.new(b, n.inputs[1])
        elif vb is not None: n.inputs[1].default_value = vb
        return n.outputs[0]
    ax = m('MULTIPLY', m('ABSOLUTE', sep.outputs[0]), vb=0.76)
    ay = m('MULTIPLY', m('ABSOLUTE', sep.outputs[1]), vb=0.90)
    zp = m('MAXIMUM', sep.outputs[2], vb=0.0)
    zn = m('MULTIPLY', m('MAXIMUM', m('MULTIPLY', sep.outputs[2], vb=-1.0), vb=0.0), vb=0.62)
    b = m('ADD', m('ADD', ax, ay), m('ADD', zp, zn))
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'
    nt.links.new(color_out, vm.inputs[0]); nt.links.new(b, vm.inputs[3])
    return vm.outputs[0]

def tex_mat(path, alpha=False, shade=True, strength=1.0):
    key = ('t', path, alpha, shade, strength)
    if key in _mat: return _mat[key]
    m = bpy.data.materials.new(os.path.basename(path)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = load_img(path); tex.interpolation = 'Closest'; tex.extension = 'EXTEND'
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if LIT and strength == 1.0:
        df = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(tex.outputs['Color'], df.inputs['Color'])
        e2 = nt.nodes.new('ShaderNodeEmission'); e2.inputs[1].default_value = float(os.environ.get('AMB', 0.38)); nt.links.new(tex.outputs['Color'], e2.inputs[0])
        em = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(df.outputs[0], em.inputs[0]); nt.links.new(e2.outputs[0], em.inputs[1])
    else:
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = strength
        col = _shade_nodes(nt, tex.outputs['Color']) if shade else tex.outputs['Color']
        nt.links.new(col, em.inputs[0])
    if alpha:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(tex.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    _mat[key] = m; return m

def flat_mat(rgb, strength=1.0):
    key = ('f', rgb, strength)
    if key in _mat: return _mat[key]
    m = bpy.data.materials.new('flat'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*rgb, 1); em.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0]); _mat[key] = m; return m

# ------------------------------------------------------------------ mesh builder
class MB:
    def __init__(s): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UV')
    def quad(s, pts, uvs, midx=0):
        f = s.bm.faces.new([s.bm.verts.new(p) for p in pts]); f.material_index = midx
        for l, uv in zip(f.loops, uvs): l[s.uv].uv = uv
    def build(s, name, mats, parent=None):
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for m in mats: me.materials.append(m)
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        if parent is not None: ob.parent = parent
        return ob

def _faces(p0, p1):
    x0, y0, z0 = p0; x1, y1, z1 = p1
    return {'F': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'K': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
            'R': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'L': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
            'T': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'B': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
def add_box(mb, p0, p1, rects, faces='FKRLTB', midx=0):
    fs = _faces(p0, p1)
    for k in faces:
        u0, v0, u1, v1 = rects[k] if isinstance(rects, dict) else rects
        mb.quad(fs[k], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], midx)

def pr(px, py, pw, ph): return (px / 64, 1 - (py + ph) / 64, (px + pw) / 64, 1 - py / 64)
def player_rects(u0, v0, w, h, d):
    return {'T': pr(u0 + d, v0, w, d), 'B': pr(u0 + d + w, v0, w, d), 'R': pr(u0, v0 + d, d, h), 'F': pr(u0 + d, v0 + d, w, h),
            'L': pr(u0 + d + w, v0 + d, d, h), 'K': pr(u0 + 2 * d + w, v0 + d, w, h)}


# ------------------------------------------------------------------ face decals (expressions)
from collections import Counter
def _skin_tone(skin_path):
    from PIL import Image
    im = Image.open(skin_path).convert('RGBA').crop((8, 12, 16, 16)); c = Counter(p for p in im.getdata() if p[3] > 200)
    return c.most_common(1)[0][0][:3] if c else (200, 160, 120)
EXPR = {
 'wide':   {'w': [(1,0),(2,0),(1,1),(2,1),(5,0),(6,0),(5,1),(6,1)], 'k': [(2,1),(5,1)], 'm': [(3,3),(4,3)]},
 'red':    {'w': [(1,0),(2,0),(1,1),(2,1),(5,0),(6,0),(5,1),(6,1)], 'r': [(1,0),(2,1),(6,0),(5,1)], 'k': [(2,1),(5,1)], 'm': [(3,3),(4,3)]},
 'shut':   {'k': [(1,1),(2,1),(5,1),(6,1)], 'm': [(3,3),(4,3)]},
 'cry':    {'k': [(1,1),(2,1),(5,1),(6,1)], 'b': [(1,2),(1,3),(6,2),(6,3)], 'm': [(2,3),(3,2),(4,2),(5,3)]},
 'scared': {'w': [(1,0),(2,0),(1,1),(2,1),(5,0),(6,0),(5,1),(6,1)], 'k': [(1,1),(6,1)], 'm': [(3,2),(4,2),(3,3),(4,3)]},
 'smile':  {'k': [(1,1),(2,0),(5,0),(6,1),(2,0),(3,3),(4,3),(2,2),(5,2)]},
 'shades': {'k': [(i,j) for i in range(8) for j in (0,1)], 'g': [(1,0),(5,0)], 'm': [(3,3),(4,3)]},
 'flat':   {'k': [(1,1),(2,1),(5,1),(6,1)], 'm': [(2,3),(3,3),(4,3),(5,3)]},
 'grin':   {'w': [(1,0),(2,0),(1,1),(2,1),(5,0),(6,0),(5,1),(6,1)], 'k': [(2,1),(5,1),(1,3),(6,3)], 'wm': [(2,3),(3,3),(4,3),(5,3),(2,2),(3,2),(4,2),(5,2)]},
}
def face_path(skin_path, expr):
    from PIL import Image
    d = os.path.join(HERE, 'tex', 'faces'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, os.path.basename(skin_path)[:-4] + '_' + expr + '.png')
    if os.path.exists(p): return p
    im = Image.new('RGBA', (8, 4), (0, 0, 0, 0))
    if expr != 'neutral':
        tone = _skin_tone(skin_path); spec = EXPR[expr]
        for x in range(8):
            for y in range(4): im.putpixel((x, y), (*tone, 255))
        col = {'w': (255, 255, 255, 255), 'k': (12, 12, 12, 255), 'r': (225, 60, 60, 255), 'm': (60, 20, 20, 255), 'b': (90, 170, 255, 255), 'g': (150, 150, 160, 255), 'wm': (255, 255, 255, 255)}
        for key in ('w', 'r', 'g', 'wm', 'm', 'k', 'b'):
            for (x, y) in spec.get(key, []): im.putpixel((x, y), col[key])
    im.save(p); return p

# ------------------------------------------------------------------ player rig
PARTS = ('upper', 'head', 'body', 'armR', 'armL', 'legR', 'legL')
class Char:
    def __init__(s, name, skin_file, slim=False, scale=1.0):
        s.name = name; sc = scale * 0.9375 / 16; s.sc0 = sc; aw = 3 if slim else 4
        path = os.path.join(HERE, 'skins', skin_file); mb_ = tex_mat(path, False), tex_mat(path, True)
        s.root = bpy.data.objects.new(name + '_root', None); bpy.context.scene.collection.objects.link(s.root); s.root.scale = (sc, sc, sc)
        s.upper = bpy.data.objects.new(name + '_up', None); bpy.context.scene.collection.objects.link(s.upper); s.upper.parent = s.root; s.upper.location = (0, 0, 12)
        s.o = {'root': s.root, 'upper': s.upper}
        def part(nm, parent, loc, pivot, p0, p1, uv, ouv, infl, w, h, d):
            mb = MB(); rel = lambda p: tuple(p[i] - pivot[i] for i in range(3))
            add_box(mb, rel(p0), rel(p1), player_rects(*uv, w, h, d), midx=0)
            add_box(mb, rel(tuple(v - infl for v in p0)), rel(tuple(v + infl for v in p1)), player_rects(*ouv, w, h, d), midx=1)
            ob = mb.build(name + '_' + nm, mb_, parent); ob.location = loc; s.o[nm] = ob
        part('head', s.upper, (0, 0, 12), (0, 0, 24), (-4, -4, 24), (4, 4, 32), (0, 0), (32, 0), 0.5, 8, 8, 8)
        part('body', s.upper, (0, 0, 0), (0, 0, 12), (-4, -2, 12), (4, 2, 24), (16, 16), (16, 32), 0.25, 8, 12, 4)
        pxr = -(4 + aw / 2); pxl = 4 + aw / 2
        part('armR', s.upper, (pxr, 0, 10), (pxr, 0, 22), (-4 - aw, -2, 12), (-4, 2, 24), (40, 16), (40, 32), 0.25, aw, 12, 4)
        part('armL', s.upper, (pxl, 0, 10), (pxl, 0, 22), (4, -2, 12), (4 + aw, 2, 24), (32, 48), (48, 48), 0.25, aw, 12, 4)
        part('legR', s.root, (-2, 0, 12), (-2, 0, 12), (-4, -2, 0), (0, 2, 0 + 12), (0, 16), (0, 32), 0.25, 4, 12, 4)
        part('legL', s.root, (2, 0, 12), (2, 0, 12), (0, -2, 0), (4, 2, 12), (16, 48), (0, 48), 0.25, 4, 12, 4)
        s.skin_path = path; mbf = MB(); add_box(mbf, (-4, -4.62, 0), (4, -4.62, 4), FULL, 'F')
        s.o['face'] = mbf.build(name + '_face', [tex_mat(face_path(path, 'neutral'), True)], s.o['head']); s.expr = 'neutral'
    def set_face(s, expr):
        if expr == s.expr: return
        s.o['face'].data.materials[0] = tex_mat(face_path(s.skin_path, expr), True); s.expr = expr
    def objs(s): return list(s.o.values())
    def show(s, v):
        for k, ob in s.o.items():
            if ob.type == 'MESH': ob.hide_render = not v
    def pose(s, pos, yaw, p, scale_mul=1.0):
        s.root.scale = (s.sc0 * scale_mul,) * 3; s.root.location = pos; s.root.rotation_euler = (D(p.get('rootrot', (0, 0, 0))[0]), D(p.get('rootrot', (0, 0, 0))[1]), D(yaw))
        for k in ('upper', 'head', 'armR', 'armL', 'legR', 'legL'):
            r = p.get(k, (0, 0, 0)); s.o[k].rotation_euler = (D(r[0]), D(r[1]), D(r[2]))

# ------------------------------------------------------------------ world builder
KINDS = {  # kind: (top, side, bottom, alpha)
    'grass': ('grass_top', 'grass_side', 'dirt', 0), 'dirt': ('dirt',) * 3 + (0,), 'path': ('dirt_path_top', 'dirt_path_side', 'dirt', 0),
    'cobble': ('cobblestone',) * 3 + (0,), 'planks': ('oak_planks',) * 3 + (0,), 'spruce': ('spruce_planks',) * 3 + (0,),
    'log': ('oak_log_top', 'oak_log', 'oak_log_top', 0), 'slog': ('spruce_log_top', 'spruce_log', 'spruce_log_top', 0),
    'bricks': ('bricks',) * 3 + (0,), 'sbricks': ('stone_bricks',) * 3 + (0,), 'glass': ('glass',) * 3 + (1,), 'leaves': ('leaves',) * 3 + (1,),
    'hay': ('hay_block_top', 'hay_block_side', 'hay_block_top', 0), 'red': ('red_concrete',) * 3 + (0,), 'white': ('white_concrete',) * 3 + (0,),
    'gold': ('gold_block',) * 3 + (0,), 'iron': ('iron_block',) * 3 + (0,), 'craft': ('crafting_table_top', 'crafting_table_side', 'oak_planks', 0),
    'wred': ('red_wool',) * 3 + (0,), 'wwhite': ('white_wool',) * 3 + (0,), 'wblue': ('blue_wool',) * 3 + (0,), 'wgreen': ('green_wool',) * 3 + (0,),
    'wyellow': ('yellow_wool',) * 3 + (0,), 'smooth': ('smooth_stone',) * 3 + (0,), 'glow': ('glowstone',) * 3 + (0,), 'stone': ('stone',) * 3 + (0,),
    'cyan': ('cyan_concrete',) * 3 + (0,), 'orange': ('orange_concrete',) * 3 + (0,), 'lime': ('lime_concrete',) * 3 + (0,), 'pink': ('pink_wool',) * 3 + (0,),
    'yellowc': ('yellow_wool',) * 3 + (0,), 'blackc': ('black_concrete',) * 3 + (0,), 'water': ('water_still',) * 3 + (0,), 'brown': ('brown_wool',) * 3 + (0,),
    'gray': ('gray_wool',) * 3 + (0,), 'lgray': ('light_gray_wool',) * 3 + (0,), 'sand': ('sand',) * 3 + (0,),
    'pumpkin': ('pumpkin_top', 'pumpkin_side', 'pumpkin_top', 0), 'bookshelf': ('oak_planks', 'bookshelf', 'oak_planks', 0),
}
class World:
    def __init__(s): s.mbs = {}; s.cells = set(); s.static = []
    def _mb(s, tex, alpha, strength=1.0):
        k = (tex, alpha, strength)
        if k not in s.mbs: s.mbs[k] = MB()
        return s.mbs[k]
    def blk(s, ix, iy, iz, kind, faces='FKRLTB'):
        t, sd, b, al = KINDS[kind]; fs = _faces((ix, iy, iz), (ix + 1, iy + 1, iz + 1))
        st = 3.0 if kind == 'glow' else 1.0
        for k in faces:
            tex = t if k == 'T' else b if k == 'B' else sd
            mb = s._mb(tex, al, st); u0, v0, u1, v1 = FULL
            mb.quad(fs[k], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    def fill(s, x0, y0, z0, x1, y1, z1, kind, faces='FKRLTB'):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1): s.blk(x, y, z, kind, faces)
    def box(s, p0, p1, tex, alpha=0, faces='FKRLTB', rect=FULL, strength=1.0):
        add_box(s._mb(tex, alpha, strength), p0, p1, rect, faces)
    def flat_box(s, p0, p1, rgb, strength=1.0):
        mb = s.mbs.setdefault(('flat', rgb, strength), MB()); add_box(mb, p0, p1, FULL)
    def build(s):
        for k, mb in s.mbs.items():
            if k[0] == 'flat': m = flat_mat(k[1], k[2])
            else: m = tex_mat(os.path.join(HERE, 'tex', k[0] + '.png'), bool(k[1]), True, k[2])
            ob_ = mb.build('w_' + str(k[0]), [m]); s.static.append(ob_)
            if LIT and k[0] != 'flat' and bool(k[1]) and os.environ.get('LEAFSHADOW', '0') != '1': ob_.visible_shadow = False
        s.mbs = {}

def building(w, x0, y0, wd, dp, h, front, door_ix, wall='planks', corner='log', roof='spruce', windows=(), floor='planks', hollow=True, roof_steps=None):
    fr = y0 if front == 'N' else y0 + dp - 1; ba = y0 + dp - 1 if front == 'N' else y0
    for x in range(x0, x0 + wd):
        for y in range(y0, y0 + dp):
            w.cells.add((x, y))
            if floor: w.blk(x, y, -1, floor, 'T')
            edge = x in (x0, x0 + wd - 1) or y in (y0, y0 + dp - 1)
            if not edge:
                continue
            for z in range(h):
                if (x == door_ix and y == fr and z < 2): continue
                if (x, z) in windows and y == fr: w.blk(x, y, z, 'glass'); continue
                corner_cell = x in (x0, x0 + wd - 1) and y in (y0, y0 + dp - 1)
                w.blk(x, y, z, corner if corner_cell else wall)
    steps = (wd + 1) // 2 if roof_steps is None else roof_steps
    for s_ in range(steps):
        for x in range(x0 + s_, x0 + wd - s_):
            for y in range(y0 - (1 if s_ == 0 else 0), y0 + dp + (1 if s_ == 0 else 0)): w.blk(x, y, h + s_, roof)

# ------------------------------------------------------------------ doors, hatches, gates
class Hinged:
    """pivot Empty at the hinge; meshes extend +X (door/gate) from it. rot axis chosen by caller."""
    def __init__(s, name, pos): s.piv = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(s.piv); s.piv.location = pos; s.name = name
def make_door(name, hx, hy, sign, iron=False):
    d = Hinged(name, (hx, hy, 0.0)); t = 3 / 16; y0, y1 = (0, t) if sign < 0 else (-t, 0)
    pre = 'iron_door' if iron else 'oak_door'
    strip = (0, 0, 1 / 16, 1)
    rects = {'F': FULL, 'K': FULL, 'R': strip, 'L': strip, 'T': (0, 0, 1, 1 / 16), 'B': (0, 0, 1, 1 / 16)}
    mb = MB(); add_box(mb, (0, y0, 0), (1, y1, 1), rects); d.bot = mb.build(name + '_bot', [tex_mat(os.path.join(HERE, 'tex', pre + '_bottom.png'), False)], d.piv)
    mb = MB(); add_box(mb, (0, y0, 1), (1, y1, 2), rects); d.top = mb.build(name + '_top', [tex_mat(os.path.join(HERE, 'tex', pre + '_top.png'), False)], d.piv)
    d.sign = sign; d.iron = iron; d.base_top = pre + '_top'; d.sign_open = -1 if sign < 0 else 1
    return d
def set_face(d, kind):
    tex = d.base_top if kind in (None, 'plain') else 'door_top_' + kind
    d.top.data.materials[0] = tex_mat(os.path.join(HERE, 'tex', tex + '.png'), False)
def make_hatch(name, x, y_hinge):
    d = Hinged(name, (x, y_hinge, 0.0)); t = 3 / 16; mb = MB()
    add_box(mb, (-0.5, -1.0, 0), (0.5, 0, t), {'T': FULL, 'B': FULL, 'F': (0, 0, 1, t), 'K': (0, 0, 1, t), 'R': (0, 0, t, 1), 'L': (0, 0, t, 1)})
    d.obj = mb.build(name + '_m', [tex_mat(os.path.join(HERE, 'tex', 'oak_trapdoor.png'), False)], d.piv); return d
def make_gate(name, hx, hy):
    d = Hinged(name, (hx, hy, 0.0)); mb = MB(); tx = os.path.join(HERE, 'tex', 'oak_planks.png')
    for z0, z1 in ((0.35, 0.55), (0.8, 1.0), (1.15, 1.3)): add_box(mb, (0, -0.06, z0), (1, 0.06, z1), FULL)
    add_box(mb, (0, -0.07, 0.3), (0.12, 0.07, 1.35), FULL); add_box(mb, (0.88, -0.07, 0.3), (1, 0.07, 1.35), FULL)
    d.obj = mb.build(name + '_m', [tex_mat(tx, False)], d.piv); return d
