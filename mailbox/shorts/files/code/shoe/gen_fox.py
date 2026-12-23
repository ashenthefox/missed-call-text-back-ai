"""Sculpt the Ashen v2 fox as smooth signed-distance shapes -> meshes + fur strands (npz). system python3"""
import numpy as np, sys, os
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter, map_coordinates
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); R = np.random.default_rng(5)
def ell(P, c, r):
    q = (P - np.array(c)) / np.array(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.array(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(P, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def grid(lo, hi, h):
    ax = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; return np.stack(np.meshgrid(*ax, indexing="ij"), -1), np.array(lo), h
def mesh(f, lo, hi, h):
    P, o, h = grid(lo, hi, h); D = f(P.reshape(-1, 3)).reshape(P.shape[:3]); v, fa, n, _ = marching_cubes(D, 0.0, spacing=(h,) * 3, gradient_direction="ascent"); return v + o, fa[:, ::-1], D
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
NG = gaussian_filter(R.normal(size=(48, 48, 48)), 1.3, mode="wrap"); NG /= NG.std()
def nz(p, s): return map_coordinates(NG, (np.asarray(p) * s).T % 48, order=1, mode="grid-wrap")
def vnorm(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, i], fn) for i in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
SLATE, SILV, WHITE, DARK = np.array([.115, .135, .20]), np.array([.36, .39, .48]), np.array([.92, .89, .84]), np.array([.018, .018, .026])
mix = lambda a, b, t: a * (1 - t[:, None]) + b * t[:, None]
def fur(name, v, f, n_str, length, flow, color, keep=None, rad=.0016, seg=4, lift=.55, wild=.25):
    N = vnorm(v, f); a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); idx = R.choice(len(f), n_str, p=a / a.sum())
    u, w = R.random(n_str), R.random(n_str); sw = u + w > 1; u[sw], w[sw] = 1 - u[sw], 1 - w[sw]
    tri = f[idx]; bc = np.stack([1 - u - w, u, w], 1); p = (v[tri] * bc[..., None]).sum(1); nn = (N[tri] * bc[..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    if keep is not None: k = keep(p); p, nn = p[k], nn[k]
    L = length(p) * (0.72 + .5 * R.random(len(p))) * (1 + .18 * nz(p, 60)); fl = flow(p); fl = fl - (fl * nn).sum(1, keepdims=True) * nn; fl /= np.maximum(np.linalg.norm(fl, axis=1, keepdims=True), 1e-6)
    cl = np.stack([nz(p + k, 34) for k in (0, 3.3, 7.7)], 1) * wild; d0 = nn * lift + fl * (1 - lift) + cl * .5; d0 /= np.linalg.norm(d0, axis=1, keepdims=True)
    d1 = nn * lift * .25 + fl + cl + np.array([0, 0, -.12]); d1 /= np.linalg.norm(d1, axis=1, keepdims=True)
    pts = [p - nn * .004]; 
    for s in range(1, seg): t = s / (seg - 1); d = d0 * (1 - t) + d1 * t; pts.append(pts[-1] + d * (L / (seg - 1))[:, None])
    c = np.clip(color(p) * (1 + .16 * R.normal(size=(len(p), 1))), 0, 1)
    np.savez_compressed(f"{OUT}/{name}_fur.npz", pts=np.stack(pts, 1).astype(np.float32), col=c.astype(np.float32), rad=np.float32(rad)); print(name, "strands", len(p))
def save(name, v, f, col): np.savez_compressed(f"{OUT}/{name}.npz", v=v.astype(np.float32), f=f.astype(np.int32), col=np.clip(col, 0, 1).astype(np.float32)); print(name, len(v), "verts")
EYE = np.array([.128, -.205, .285])
# ------------------------------------------------ HEAD (neck pivot at origin, front = -y)
def f_head(P):
    X = np.abs(P[:, 0:1]); Q = np.concatenate([X, P[:, 1:]], 1)
    d = ell(P, (0, .03, .285), (.315, .285, .265)); d = smin(d, ell(Q, (.185, -.045, .165), (.175, .165, .125)), .09)
    d = smin(d, cap(Q, (.25, -.02, .15), (.385, .03, .085), .075, .012), .06); d = smin(d, cap(Q, (.22, -.03, .10), (.32, .0, .015), .06, .010), .05)
    d = smin(d, cap(P, (0, -.17, .185), (0, -.415, .150), .125, .058), .075); d = smin(d, cap(P, (0, .02, .53), (0, -.05, .60), .05, .008), .06)
    d = smax(d, -(ell(Q, EYE + np.array([0, -.03, 0]), (.098, .08, .108))), .02)
    return d
v, f, _ = mesh(f_head, (-.45, -.55, -.08), (.45, .40, .68), .0105)
def c_head(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; j = .012 * nz(p, 55)
    c = mix(np.tile(SLATE, (len(p), 1)), np.tile(SILV, (len(p), 1)), ss(z + j, .30, .52) * .55 + .25 * ss(x, .12, .28))
    line = .175 + .10 * ss(x, .10, .30) - .035 * ss(-y, .25, .42); w = ss(line - z + j, -.018, .022) * ss(-y + .14, .0, .12); c = mix(c, WHITE, w)
    brow = np.exp(-(((x - .125) / .05) ** 2 + ((z - .425) / .022) ** 2)) * ss(-y, .05, .15); c = mix(c, WHITE, np.clip(brow * 1.2, 0, 1))
    st = ss(.035 - np.abs(x - .075 - .12 * (y + .38)) + j * .5, 0, .02) * ss(-y, .22, .30) * ss(z, .165, .20); c = mix(c, DARK, st * .75); return c
save("head", v, f, c_head(v))
def k_head(p):
    q = p.copy(); q[:, 0] = np.abs(q[:, 0]); e = np.linalg.norm((q - EYE - [0, -.02, 0]) / [.112, .13, .122], axis=1) > 1; return e & ~((p[:, 1] < -.445)) 
fur("head", v, f, 46000, lambda p: .018 + .040 * ss(p[:, 1], -.30, -.02) + .050 * ss(np.abs(p[:, 0]), .20, .34), lambda p: np.stack([np.sign(p[:, 0]) * (.25 + 2.2 * np.abs(p[:, 0])), np.full(len(p), .9), -.55 + 0 * p[:, 0]], 1), c_head, k_head, rad=.0019)
# jaw (pivot at its back)
def f_jaw(P): return smax(cap(P, (0, .02, 0), (0, -.205, .002), .072, .036), P[:, 2] - .012, .012)
v, f, _ = mesh(f_jaw, (-.12, -.28, -.12), (.12, .13, .06), .007); save("jaw", v, f, np.tile(WHITE, (len(v), 1)))
fur("jaw", v, f, 3500, lambda p: .018 + .02 * ss(p[:, 1], -.12, .03), lambda p: np.tile([0., .9, -.5], (len(p), 1)), lambda p: np.tile(WHITE, (len(p), 1)), lambda p: p[:, 2] < -.002, rad=.0017)
# ear (base pivot), tall pointed, cupped
def f_ear(P):
    d = cap(P * np.array([1, 1.75, 1]), (0, 0, .0), (0, .02, .37), .135, .014); return smax(d, -(cap(P * np.array([1, 1.3, 1]), (0, -.085, .03), (0, -.045, .29), .092, .012)), .012)
v, f, _ = mesh(f_ear, (-.18, -.14, -.16), (.18, .14, .42), .0085)
def c_ear(p):
    inn = ss(-p[:, 1], .004, .03) * ss(.085 * (1 - p[:, 2] / .36) - np.abs(p[:, 0]), 0, .02); c = mix(np.tile(SLATE * 1.1, (len(p), 1)), np.array([.80, .42, .38]), inn); return mix(c, DARK, ss(p[:, 2] + .01 * nz(p, 60), .20, .245))
save("ear", v, f, c_ear(v)); fur("ear", v, f, 7000, lambda p: .016 + .016 * ss(.12 - p[:, 2], 0, .1), lambda p: np.tile([0., .15, 1.], (len(p), 1)), c_ear, None, rad=.0016, lift=.35)
# body
def f_body(P):
    X = np.abs(P[:, 0:1]); Q = np.concatenate([X, P[:, 1:]], 1); d = ell(P, (0, .015, .44), (.225, .195, .235)); d = smin(d, ell(P, (0, 0, .68), (.165, .145, .20)), .10); return smin(d, ell(Q, (.125, 0, .30), (.105, .125, .12)), .06)
v, f, _ = mesh(f_body, (-.30, -.28, .12), (.30, .30, .95), .011)
def c_body(p): return mix(mix(np.tile(SLATE, (len(p), 1)), SILV, .3 * ss(p[:, 2], .5, .8)), WHITE, ss(-p[:, 1] - .055 - .55 * np.abs(p[:, 0]) + .014 * nz(p, 50), 0, .03) * ss(p[:, 2], .24, .32))
save("body", v, f, c_body(v)); fur("body", v, f, 30000, lambda p: .030 + .035 * ss(-p[:, 1], .05, .14) * ss(p[:, 2], .55, .7), lambda p: np.stack([.4 * p[:, 0], 0 * p[:, 0], np.full(len(p), -1.)], 1), c_body, None, rad=.0019)
# tail: three rigid chunks along +y, each pivots at its base; very fluffy
for i, (la, ra, rb, n, wl) in enumerate([(.24, .055, .125, 9000, .055), (.24, .125, .135, 15000, .075), (.27, .13, .022, 14000, .085)]):
    fn = lambda P: cap(P, (0, 0, 0), (0, la, 0), ra, rb); v, f, _ = mesh(fn, (-.2, -.2, -.2), (.2, la + .16, .2), .011)
    col = (lambda p, i=i: np.tile(SLATE * 1.05, (len(p), 1)) if i == 0 else (mix(np.tile(SLATE * 1.05, (len(p), 1)), SILV, .35 * ss(p[:, 1], 0, .2)) if i == 1 else mix(np.tile(DARK * 2, (len(p), 1)), WHITE, ss(p[:, 1] + .02 * nz(p, 45), .045, .075))))
    save(f"tail{i}", v, f, col(v)); fur(f"tail{i}", v, f, n, lambda p, wl=wl: np.full(len(p), wl), lambda p: np.tile([0., 1., -.05], (len(p), 1)), col, None, rad=.0021, lift=.5, wild=.35)
