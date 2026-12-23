import subprocess, sys, json, os, time
out, W, H, SP, half = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5].split(",") if len(sys.argv) > 5 and sys.argv[5] != "-" else []
only = sys.argv[6].split(",") if len(sys.argv) > 6 else None; P = json.load(open("/home/claude/shoe/plan_grape.json")); step = int(os.environ.get("STEP", 1)); os.makedirs(out, exist_ok=True); log = open(out.rstrip("/") + ".log", "a", buffering=1); t0 = time.time()
def miss(n, h): a, b = P["shots"][n]; return [f for f in list(range(a, b + 1))[::step] if not os.path.exists(f"{out}/{'h' if h else 'f'}_{f:04d}.jpg")]
for h, L in ((False, only or P["order"]), (True, half)):
    for n in L:
        for k in range(60):
            m = miss(n, h)
            if not m: break
            r = subprocess.run(["/home/claude/work/venv/bin/python", "-I", "/home/claude/shoe/grapefilm.py", "anim", out, W, H, SP, n], env=dict(os.environ, HALF="1" if h else "0"), stdout=open(out.rstrip("/") + ".blend.log", "a"), stderr=subprocess.STDOUT); log.write(f"{n} half={h} try{k} rc={r.returncode} left={len(miss(n, h))} t={time.time()-t0:.0f}\n")
            if r.returncode == 1 or (len(miss(n, h)) == len(m) and k > 8): log.write("STUCK " + n + "\n"); break
log.write("ALLDONE\n")
