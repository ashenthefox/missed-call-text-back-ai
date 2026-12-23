import sys, time; sys.path.insert(0, "/home/claude/shoe"); from foxlib import *
s = setup(360, 640, 8, exposure=.2); night_world(); t0 = time.time()
g = mat("g", (.05, .16, .10), .9); box((0, 0, -.05), (30, 30, .1), g)
light("AREA", (-1.6, -2.4, 2.4), 95, (1., .74, .46), 1.2, (0, 0, .9)); light("AREA", (1.8, 1.9, 2.6), 190, (.40, .55, 1.), 1.5, (0, 0, .9)); light("AREA", (2.2, -1.6, 1.0), 26, (.75, .45, 1.), 1.5, (0, 0, .9))
fx = Fox(); sh = Shoes()
fx.pose(1, jaw=4, tail=(38, 25, 14)); fx.pose(2, yaw=-38, jaw=26, gaze=(8, 0), big=1.12, ears=.1, tail=(45, -30, 16), hands={-1: (-.22, -.33, .62), 1: (.2, -.35, .75)}); fx.pose(3, yaw=0, jaw=13, gaze=(20, 0), up=.42, lo=.25, tilt=8, tail=(38, 25, 14))
sn = sh.add("sneaker", (1., .22, .01), (.0, -.44, .055), (0, D2R(8), D2R(90)), 1.0, fx.neck)
for i, k in enumerate(sh.k): sh.add(k, PAL[i], (-.75 + .3 * i, -1.0, 0), (0, 0, D2R(35)))
cams = {1: camera((0, -3.6, 1.25), (0, 0, .72), 40), 2: camera((0, -3.4, 1.2), (0, 0, .75), 40), 3: camera((.05, -1.75, 1.15), (0, 0, 1.06), 40), 4: camera((0, -2.6, .9), (0, -1.0, .1), 45)}
fx.pose(4, yaw=0)
print("build", round(time.time() - t0, 1))
for f in (1, 2, 3, 4):
    t0 = time.time(); s.frame_set(f); s.camera = cams[f]; s.render.filepath = f"/home/claude/shoe/t_{f}.jpg"; bpy.ops.render.render(write_still=True); print("render", f, round(time.time() - t0, 1), flush=True)
