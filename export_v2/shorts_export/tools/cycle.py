#!/usr/bin/env python3
"""Cross-platform stage runner (Windows / macOS / Linux). Replaces run_cycle.sh.
usage: python tools/cycle.py <slug> <stage> [args]
stages: gate | lines | voice | words | plan | stills <frames..> | render | status | finish | all-pre
The AI authors two files per short:  mc/<slug>_script.py (copy mc/nye_script.py)  and  scripts/short_<slug>.py (copy scripts/short_nye.py).
Env: ZS_DEVICE=OPTIX|CUDA|HIP|METAL (GPU Cycles), CB_DEVICE=cuda|mps (voice), see out/machine.json from tools/doctor.py."""
import os, sys, subprocess, pathlib, json, glob, time, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROOT)
WIN = os.name == "nt"
def vpy(name):
    p = ROOT / name / ("Scripts/python.exe" if WIN else "bin/python")
    return str(p) if p.exists() else None
PY_BPY = os.environ.get("PY_BPY") or vpy("venv"); PY_TTS = os.environ.get("PY_TTS") or vpy("venv_tts"); PY = sys.executable
if len(sys.argv) < 3: sys.exit(__doc__)
slug, stage, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
VO, FR, ST, META, FINAL = f"{slug}_vo", f"{slug}_frames", f"{slug}_st", f"out/s{slug}_meta.json", f"{slug}_final.mp4"
env = dict(os.environ, VO_DIR=VO, ZS_CACHE=os.environ.get("ZS_CACHE", str(ROOT / "assets")), PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
def run(cmd, cwd=None, e=None):
    print("$", " ".join(map(str, cmd)), flush=True)
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, env=e or env)
    if r.returncode: sys.exit(r.returncode)
def need(p, what):
    if not p: sys.exit(f"missing {what}: run  python setup.py  first")
    return p
def detached(cmd, log):
    f = open(log, "w"); kw = dict(stdout=f, stderr=subprocess.STDOUT, env=env)
    if WIN: kw["creationflags"] = 0x00000008 | 0x00000200   # DETACHED_PROCESS | NEW_PROCESS_GROUP
    else: kw["start_new_session"] = True
    return subprocess.Popen([str(c) for c in cmd], **kw)
def alive(pidfile):
    try: pid = int(open(pidfile).read())
    except Exception: return False
    try:
        import psutil; return psutil.pid_exists(pid) and psutil.Process(pid).status() != "zombie"
    except ImportError: pass
    if WIN:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
        return str(pid) in out
    try: os.kill(pid, 0); return True
    except OSError: return False
def shots_total():
    try: return max(v[1] for v in json.load(open(META, encoding="utf-8"))["shots"].values())
    except Exception: return "?"

if stage == "gate":
    run([PY, "script_gate.py", f"{slug}_script"], cwd=ROOT / "mc")
elif stage == "lines":
    run([PY, f"mc/{slug}_script.py", VO])
elif stage == "voice":
    if not os.path.exists(f"{VO}/lines.json"): run([PY, f"mc/{slug}_script.py", VO])
    e = dict(env, CB_WPS="3.0", CB_MAXSTRETCH="1.4", CB_TRIES="3", CB_WORDS="0")
    run([need(PY_TTS, "venv_tts"), "scripts/cb_vo.py", VO, "0.35", "0.5", "0.7", "7"], e=e); shutil.copy(f"{VO}/vo.wav", f"{VO}/v48.wav")
elif stage == "words":
    # align_words.py writes raw_words.json first and then often CRASHES in its strict reconcile step when Whisper drops a word or hallucinates a tail
    # (seen on the nye short). That is expected: the generic aligner below only needs raw_words.json, so do not stop on that crash.
    r = subprocess.run([str(need(PY_TTS, "venv_tts")), "scripts/align_words.py", VO], env=env)
    if r.returncode and not os.path.exists(f"{VO}/raw_words.json"): sys.exit("align_words failed before writing raw_words.json (whisper model download? ffmpeg?)")
    if r.returncode: print("NOTE: strict alignment crashed (normal); continuing with mc/align_robust.py")
    subprocess.run([PY, "mc/build_words.py", VO, f"{slug}_script"], env=env)
    run([PY, "mc/align_robust.py", VO])   # GENERIC numeral-aware DP aligner from raw_words.json (never raises)
    print(len(json.load(open(f"{VO}/words.json", encoding="utf-8"))), "words aligned")
elif stage == "plan":
    run([need(PY_BPY, "venv (bpy)"), "-I", f"scripts/short_{slug}.py", "plan"])
elif stage == "stills":
    if not rest: sys.exit("give frame numbers")
    shutil.rmtree(ST, ignore_errors=True)
    run([need(PY_BPY, "venv (bpy)"), "-I", f"scripts/short_{slug}.py", "stills", ST, "360", "640", "6", *rest])
    r = subprocess.run([PY, "mc/sheet.py", ST, f"{slug}_sheet.jpg", "6"], env=env)
    if r.returncode: print(f"make a contact sheet of {ST}/*.png yourself and LOOK at them")
elif stage == "render":
    if not os.path.exists(META): run([need(PY_BPY, "venv (bpy)"), "-I", f"scripts/short_{slug}.py", "plan"])
    os.makedirs(FR, exist_ok=True)
    if os.path.exists("STOPCONV"): os.remove("STOPCONV")
    a = detached([need(PY_BPY, "venv (bpy)"), "-I", f"scripts/short_{slug}.py", "anim", FR, "540", "960", "4"], f"{slug}_render.log"); open(f"{slug}_render.pid", "w").write(str(a.pid))
    b = detached([PY, "mc/conv_frames.py", FR], f"{slug}_conv.log"); open(f"{slug}_conv.pid", "w").write(str(b.pid))
    print(f"render started pid {a.pid}. Poll:  python tools/cycle.py {slug} status   (do NOT start another render meanwhile)")
elif stage == "status":
    d = len(glob.glob(f"{FR}/*")); n = shots_total(); run_ = alive(f"{slug}_render.pid")
    print(("RENDERING" if run_ else "NOT RUNNING"), f"{d} / {n} frames"); print("disk free GB:", round(shutil.disk_usage(".").free / 1e9, 1))
    if not run_ and os.path.exists(f"{slug}_render.log"): print("log tail:", open(f"{slug}_render.log", errors="ignore", encoding="utf-8").read()[-300:].strip())
elif stage == "finish":
    open("STOPCONV", "w").close(); time.sleep(15)
    try:
        import psutil; psutil.Process(int(open(f"{slug}_conv.pid").read())).terminate()
    except Exception: pass
    if os.path.exists("STOPCONV"): os.remove("STOPCONV")
    import cv2
    for f in glob.glob(f"{FR}/f_*.png"): cv2.imwrite(f[:-4] + ".jpg", cv2.imread(f), [cv2.IMWRITE_JPEG_QUALITY, 96]); os.remove(f)
    print(len(glob.glob(f"{FR}/*.jpg")), "jpg frames")
    run([PY, "scripts/assemble60b_jpg.py", FR, VO, FINAL, "540", "960", META])
    ds, dl = (json.load(open(META, encoding="utf-8")).get("demo") or [12.5, 2.5])[:2]
    os.makedirs("shorts_out", exist_ok=True); shutil.copy(FINAL, "shorts_out/")
    run([PY, "scripts/gate60.py", FINAL, META, os.environ.get("DEMO_START", ds), os.environ.get("DEMO_LEN", dl)], e=dict(env, GATE_V9="1"))
elif stage == "all-pre":
    for s in ("gate", "lines", "voice", "words", "plan"): run([PY, __file__, slug, s])
else: sys.exit("unknown stage\n" + __doc__)
