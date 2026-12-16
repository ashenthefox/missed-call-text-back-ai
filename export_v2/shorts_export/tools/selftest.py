#!/usr/bin/env python3
"""Does THIS computer really work? No network, no uploads. Takes 1-3 minutes. usage: python tools/selftest.py
Checks: imports, tz database, ffmpeg filters used by the assembler, font, Blender/Cycles+denoiser by rendering ONE small still of the New Year
scene from the bundled example voice folder, the script gate, the QA gate on a bundled example video. Prints PASS/FAIL per line, exit code 1 on any FAIL."""
import os, sys, subprocess, pathlib, shutil, tempfile, json
ROOT = pathlib.Path(__file__).resolve().parent.parent; os.chdir(ROOT); WIN = os.name == "nt"
env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"); bad = 0
def ok(name, cond, extra=""):
    global bad; bad += (not cond); print(("PASS " if cond else "FAIL ") + name + (("  -> " + extra) if (extra and not cond) else ""), flush=True)
def sh(c, **k): return subprocess.run([str(x) for x in c], capture_output=True, text=True, env=env, **k)
vpy = lambda n: os.environ.get("PY_BPY" if n == "venv" else "PY_TTS") or str(ROOT / n / ("Scripts/python.exe" if WIN else "bin/python"))
ok("python 3.13 (bpy 5.3.0 wheel is cp313 only)", sys.version_info[:2] == (3, 13), sys.version)
for m in ("numpy", "PIL", "cv2", "psutil"):
    try: __import__(m); ok("import " + m, True)
    except Exception as e: ok("import " + m, False, str(e))
try:
    from zoneinfo import ZoneInfo; ZoneInfo("America/New_York"); ok("tz database (zoneinfo)", True)
except Exception as e: ok("tz database (zoneinfo)", False, "python -m pip install tzdata  " + str(e))
ok("ffmpeg on PATH", bool(shutil.which("ffmpeg")) and bool(shutil.which("ffprobe")), "install ffmpeg")
if shutil.which("ffmpeg"):
    f = sh(["ffmpeg", "-hide_banner", "-filters"]).stdout
    for n in ("minterpolate", "anoisesrc", "ebur128", "alimiter", "amix", "adelay"): ok("ffmpeg filter " + n, n in f, "ffmpeg build too minimal: use a full build")
    e = sh(["ffmpeg", "-hide_banner", "-encoders"]).stdout; ok("ffmpeg encoder libx264", "libx264" in e, "need libx264")
sys.path.insert(0, str(ROOT / "scripts"))
try:
    from PIL import ImageFont; import captions60; fnt = captions60.font(40); ok("caption font loads", fnt is not None)
except Exception as e: ok("caption font loads", False, str(e))
r = sh([sys.executable, "script_gate.py", "nye_script"], cwd=ROOT / "mc"); ok("script gate (nye)", "RESULT: PASS" in r.stdout, r.stdout[-200:] + r.stderr[-200:])
ev = ROOT / "examples" / "videos"; vids = sorted(ev.glob("*.mp4")) if ev.exists() else []
ok("example video present", bool(vids))
bpy = vpy("venv")
if os.path.exists(bpy):
    r = sh([bpy, "-I", "-c", "import bpy;print('bpy',bpy.app.version_string)"]); ok("import bpy in venv", r.returncode == 0 and "bpy" in r.stdout, r.stderr[-300:])
    tmpd = pathlib.Path(tempfile.mkdtemp(prefix="selftest_")); vo = ROOT / "examples" / "nye_vo"
    if vo.exists():
        e2 = dict(env, VO_DIR=str(vo), ZS_CACHE=str(ROOT / "assets"), ZS_DEVICE="CPU")
        r = subprocess.run([bpy, "-I", "scripts/short_nye.py", "plan"], capture_output=True, text=True, env=e2); ok("scene plan (886 frames expected)", r.returncode == 0, r.stderr[-300:])
        r = subprocess.run([bpy, "-I", "scripts/short_nye.py", "stills", str(tmpd), "180", "320", "4", "30"], capture_output=True, text=True, env=e2)
        pngs = list(tmpd.glob("*.png")); ok("Cycles still rendered (denoise on)", r.returncode == 0 and bool(pngs), (r.stderr or r.stdout)[-400:])
        if pngs:
            import cv2, time; im = cv2.imread(str(pngs[0])); ok("still not black/blank", im is not None and im.mean() > 8, "mean=%s" % (None if im is None else im.mean()))
            dev = os.environ.get("ZS_DEVICE", "CPU").upper()
            if dev != "CPU" and im is not None:
                g = tmpd / "gpu"; t0 = time.time()
                r = subprocess.run([bpy, "-I", "scripts/short_nye.py", "stills", str(g), "180", "320", "4", "30"], capture_output=True, text=True, env=dict(e2, ZS_DEVICE=dev)); gp = list(g.glob("*.png"))
                gi = cv2.imread(str(gp[0])) if gp else None
                ok(f"GPU ({dev}) still matches CPU still (brightness within 15%)", gi is not None and abs(gi.mean() - im.mean()) < 0.15 * im.mean() and "failed, using CPU" not in (r.stdout + r.stderr), "unset ZS_DEVICE and stay on CPU")
    shutil.rmtree(tmpd, ignore_errors=True)
    if vids and os.path.exists("out/snye_meta.json"):
        ex = [v for v in vids if "nye" in v.name]
        if ex:
            d = (json.load(open("out/snye_meta.json", encoding="utf-8")).get("demo") or [9.0, 2.6])[:2]
            r = sh([sys.executable, "scripts/gate60.py", str(ex[0]), "out/snye_meta.json", str(d[0]), str(d[1])], cwd=ROOT, ); r2 = subprocess.run([sys.executable, "scripts/gate60.py", str(ex[0]), "out/snye_meta.json", str(d[0]), str(d[1])], capture_output=True, text=True, env=dict(env, GATE_V9="1"))
            ok("QA gate on example video (measures loudness, fps, frames)", r2.returncode == 0 and "FAIL" not in r2.stdout, r2.stdout[-400:] + r2.stderr[-300:])
    for f in ("out/snye_meta.json",):
        if os.path.exists(f): os.remove(f)
else: ok("venv with bpy exists (run python setup.py)", False)
tts = vpy("venv_tts")
if os.path.exists(tts):
    r = sh([tts, "-c", "import torch,faster_whisper,chatterbox;print('torch',torch.__version__, 'cuda',torch.cuda.is_available(),'mps',getattr(torch.backends,'mps',None) and torch.backends.mps.is_available())"]); ok("import chatterbox + faster_whisper + torch", r.returncode == 0, r.stderr[-400:]); print("   ", r.stdout.strip())
else: ok("venv_tts exists (voice)", False, "python setup.py ; on Windows use WSL2 if chatterbox will not install")
print("\nDISK free GB:", round(shutil.disk_usage(ROOT).free / 1e9, 1), "| RESULT:", "ALL PASS" if not bad else f"{bad} FAIL")
sys.exit(1 if bad else 0)
