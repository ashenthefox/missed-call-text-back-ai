import re, os
s = open('mc_bug.py').read()
def rep(a, b):
    global s
    assert a in s, 'MISSING: ' + a[:90]; s = s.replace(a, b, 1)
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
rep("import bug_script as blink_script", "import kfc_script as blink_script")
cut("# --- computer lab (bug short)", "# --- hill with the Statue's pedestal", open('kfc_world.txt').read() + '\n')
cut("# ================= HYBRID SHORT 1: THE FIRST COMPUTER BUG", "# ---------------------------------------------------------------- timings", open('kfc_shots.py').read() + '\n')
# annotation lib patches (as mkice3)
rep("SIGN_OBJS.append(ob); return ob", "ob.hide_render = True; SIGN_OBJS.append(ob); return ob")
rep("ob.rotation_euler = (0, 0, D(rot[0]) if rot else 0)", "ob.rotation_euler = (ob.get('rx', 0.0), 0, D(rot[0]) if rot else 0)")
mark = "# ---------------------------------------------------------------- timings"
rep(mark, open('ann_lib.py').read() + '\n' + open('kfc_labels.py').read() + '\n' + mark)
open('mc_kfc.py', 'w').write(s); print('mc_kfc.py', len(s.splitlines()))
