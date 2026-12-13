s = open('mc_ice.py').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING ' + a[:80]; s = s.replace(a, b, 1)
rep("SIGN_OBJS.append(ob); return ob", "ob.hide_render = True; SIGN_OBJS.append(ob); return ob")
rep("ob.rotation_euler = (0, 0, D(rot[0]) if rot else 0)", "ob.rotation_euler = (ob.get('rx', 0.0), 0, D(rot[0]) if rot else 0)")
rep("'night': ((0.07, 0.15, 0.10, 1), (0.015, 0.045, 0.035, 1))", "'night': ((0.10, 0.20, 0.42, 1), (0.02, 0.05, 0.14, 1))")
mark = "# ---------------------------------------------------------------- timings"
rep(mark, open('ann_lib.py').read() + '\n' + open('ice3_labels.py').read() + '\n' + mark)
open('mc_ice3.py', 'w').write(s); print('mc_ice3.py', len(s.splitlines()))
