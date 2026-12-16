"""Short: the skyscraper secretly fixed at night (v9.8, people lane, loopback treatment, 13 shots). usage: short_citicorp.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Look L6-night-neon. Procedural tower (stilts, slanted roof, window shader), steel joint, plates, sparks, wind arrows, hurricane map. Loop: last shot pushes back in to the frame-0 welding close-up. Engineer unnamed, no real faces."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = os.environ.get("VO_DIR", "vo20"); LOOK_ID = "L6-night-neon"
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
t_think = W_("hook", "think", 1.9); t_year = W_("flaw", ("seventyeight", "seventy"), 0.9); t_flaw = W_("flaw", "flaw", 3.0)
t_corner = W_("wind", "corner", 0.0); t_bolted = W_("wind", "bolted", 1.6); t_power = W_("power", "power", 0.2); t_sixteen = W_("power", ("sixteenyear", "sixteen"), 0.9)
t_two = W_("fix", "two", 1.0); t_steel = W_("fix", ("steel", "twoinch"), 2.4); t_all = W_("night", "all", 0.9); t_stop = W_("night", "stopping", 1.5)
t_hurr = W_("storm", "hurricane", 0.2); t_veer = W_("storm", "veered", 1.9); t_twenty = W_("secret", "twenty", 2.1); t_fixed = W_("twist", "fixed", 2.2)
CUT = {"S1": 0.0, "S1b": t_think - 0.10, "S2": T["flaw"]["start"] - 0.10, "S2b": t_flaw - 0.35, "S3": T["wind"]["start"] - 0.10, "S3b": t_bolted - 0.15, "S4": T["power"]["start"] - 0.10,
       "S5": T["fix"]["start"] - 0.10, "S5b": t_steel - 0.30, "S6": T["night"]["start"] - 0.10, "S7": T["storm"]["start"] - 0.10, "S8": T["secret"]["start"] - 0.10, "S9": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
_prev = -1
for n in ORDER: assert CUT[n] > _prev + 0.7, ("shot too short", n, CUT[n], _prev); _prev = CUT[n]
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s", "start_s", round((a - 1) / FPS, 2)) for n, (a, b) in SHOT.items()]
    GL = [t_flaw, t_sixteen, t_steel, t_twenty]; NU = [t_year, t_sixteen, t_two, t_twenty]
    ZM = [[t_flaw, 0.16, 1.12], [t_sixteen, 0.16, 1.12], [t_two, 0.18, 1.14], [t_twenty, 0.16, 1.12], [t_fixed, 0.18, 1.14]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": [], "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta_citicorp.json", "w")); sys.exit()

