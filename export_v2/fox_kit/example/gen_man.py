import sys; sys.argv = ["x", "/home/claude/fox_kit/gen"]; exec(open("/home/claude/fox_kit/gen_fox.py").read().split("# ------------------------------------------------ HEAD")[0])
SK = np.array([.80, .42, .27]); BL = np.array([.90, .30, .22])
def fh(P):
    X = np.abs(P[:, 0:1]); Q = np.concatenate([X, P[:, 1:]], 1); d = ell(P, (0, 0, .30), (.225, .215, .255)); d = smin(d, ell(P, (0, -.02, .15), (.215, .20, .155)), .08); d = smin(d, ell(Q, (.11, -.13, .19), (.095, .085, .075)), .05)
    d = smin(d, ell(P, (0, -.255, .255), (.068, .075, .060)), .03); d = smin(d, ell(Q, (.235, .01, .27), (.035, .055, .07)), .025); return smin(d, cap(P, (0, .02, .05), (0, .02, -.12), .10, .10), .05)
v, f, _ = mesh(fh, (-.33, -.38, -.16), (.33, .30, .62), .011); c = mix(np.tile(SK, (len(v), 1)), BL, .55 * np.exp(-((np.abs(v[:, 0]) - .13) / .05) ** 2 - ((v[:, 2] - .20) / .045) ** 2) * (v[:, 1] < -.08) + .45 * np.exp(-(np.linalg.norm(v - [0, -.31, .25], axis=1) / .05) ** 2)); save("mhead", v, f, c)
def fb(P): d = smin(ell(P, (0, -.02, .30), (.30, .25, .30)), ell(P, (0, 0, .62), (.235, .175, .22)), .14); return d
v, f, _ = mesh(fb, (-.4, -.4, -.05), (.4, .4, .95), .014); save("mbody", v, f, np.ones((len(v), 3)))
def fs(P): d = ell(P, (0, -.03, .055), (.078, .165, .062)); d = smin(d, cap(P, (0, .07, .06), (0, .07, .24), .062, .060), .05); return d
def ftoes(P):
    d = fs(P)
    for i, x in enumerate((-.052, -.026, 0, .025, .048)): d = smin(d, ell(P, (x, -.185 + .22 * abs(x), .045), (.0165, .030, .024)), .010)
    return d
v, f, _ = mesh(ftoes, (-.12, -.26, -.03), (.12, .18, .32), .0075); save("msock", v, f, np.ones((len(v), 3)))
