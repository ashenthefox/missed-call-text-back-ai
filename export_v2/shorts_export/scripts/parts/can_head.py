"""Short: how a soda can is made (v9.8 build format, treatment arm build_format, 14 shots). usage: short_can.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Object lane, look L3-studio-white. Procedural geometry only (lathe profiles); the can grows step by step: disc, cup, ironed wall, dome, neck, lid. Loop: last shot pans back to the frame-0 composition (disc on the die, punch coming down)."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo19"); LOOK_ID = "L3-studio-white"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(c, after=0.0, before=1e9, default=None):
    cands = tuple(norm(x) for x in (c if isinstance(c, (tuple, list)) else (c,)))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    if default is not None: return default
    raise KeyError(c)
def fr(t): return int(round(t * FPS)) + 1
def W_(line, c, dflt=0.3):
    return word(c, T[line]["start"] - 0.05, T[line]["end"] + 0.3, T[line]["start"] + dflt)
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
t_disc = W_("answer", "disc", 1.6); t_three = W_("answer", "three", 2.3); t_hit = T["punch"]["start"] + 0.9
t_rings = W_("iron", "rings", 0.0); t_wall = W_("iron", "wall", 1.1); t_tenth = W_("iron", "tenth", 2.0)
t_dome = W_("dome", "dome", 1.8); t_trim = W_("neck", "trim", 0.0); t_narrow = W_("neck", "narrow", 1.2); t_ready = W_("neck", "ready", 2.4)
t_poke = W_("flat", "poke", 1.7); t_flat = W_("flat", "flattens", 2.1)
t_seal = W_("seal", "seal", 1.0); t_press = W_("seal", "pressure", 2.2); t_holds = W_("seal", "holds", 2.9)
t_fizz = W_("twist", "fizz", 2.3)
CUT = {"S1": 0.0, "S2": T["answer"]["start"] - 0.10, "S2b": T["answer"]["end"] + 0.15, "S3": T["punch"]["start"] - 0.10, "S3b": T["punch"]["end"] + 0.20,
       "S4": T["iron"]["start"] - 0.10, "S4b": t_tenth - 0.45, "S4c": T["iron"]["end"] + 1.6, "S4d": T["iron"]["end"] + 4.7, "S5": T["dome"]["start"] - 0.10, "S5b": T["dome"]["end"] + 0.20, "S6": T["neck"]["start"] - 0.10,
       "S6b": T["neck"]["end"] + 0.20, "S7": T["flat"]["start"] - 0.10, "S7b": t_flat + 1.0, "S8": T["seal"]["start"] - 0.10, "S8b": t_press + 0.35, "S9": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
_prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_disc, t_tenth, t_dome, t_press]; NU = [t_three, t_tenth]
    ZM = [[t_disc, 0.16, 1.12], [t_tenth, 0.18, 1.14], [t_dome, 0.16, 1.12], [t_flat, 0.16, 1.12], [t_fizz, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_can.json", "w")); sys.exit()

