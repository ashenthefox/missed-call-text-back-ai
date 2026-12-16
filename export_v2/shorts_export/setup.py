#!/usr/bin/env python3
"""One-time, cross-platform setup (Windows / macOS / Linux). Idempotent. usage: python setup.py [--no-voice]
Creates venv (bpy 5.3.0) and venv_tts (Chatterbox + faster-whisper), installs light deps into the CURRENT python, fixes old paths, then runs the self-test.
Needs Python 3.13 (64-bit) exactly (bpy 5.3.0 only ships cp313 wheels) and a FULL ffmpeg build on PATH. Read the output: every failure prints what to do."""
import os, sys, subprocess, pathlib, shutil, platform
ROOT = pathlib.Path(__file__).resolve().parent; os.chdir(ROOT); WIN = os.name == "nt"; SYS = platform.system(); LIN = SYS == "Linux"
env = dict(os.environ, PYTHONUTF8="1")
def run(c, check=True):
    print("$", " ".join(c), flush=True); r = subprocess.run(c, env=env)
    if check and r.returncode: sys.exit(f"FAILED: {' '.join(c)}")
    return r.returncode
vp = lambda n: str(ROOT / n / ("Scripts/python.exe" if WIN else "bin/python"))
notes = []
if WIN and "microsoft" not in platform.release().lower():
    notes.append("WINDOWS: pipeline was tested on Linux; all dependencies have Windows x64 Python 3.13 wheels (checked on PyPI), so native Windows should work. If something fails twice, the fallback is WSL2 Ubuntu: `wsl --install -d Ubuntu`, put the folder under ~/ (not /mnt/c) and run the same commands there.")
run([sys.executable, "tools/fix_paths.py"])
if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
    notes.append("MISSING ffmpeg/ffprobe -> " + {"Windows": "winget install Gyan.FFmpeg (full build; reopen the terminal)", "Darwin": "brew install ffmpeg", "Linux": "sudo apt install ffmpeg"}.get(SYS, "install a full ffmpeg"))
if sys.version_info[:2] != (3, 13) or platform.architecture()[0] != "64bit" or platform.machine().lower() in ("i386", "i686", "x86"): notes.append("STOP: Python %s on %s: bpy 5.3.0 needs 64-bit Python 3.13 exactly. Install it (Windows: winget install Python.Python.3.13; macOS: brew install python@3.13) and rerun with that interpreter." % (sys.version.split()[0], platform.machine()))
run([sys.executable, "-m", "pip", "install", "-q", "--upgrade", "pip"], check=False)
run([sys.executable, "-m", "pip", "install", "-q", "numpy", "pillow", "opencv-python-headless", "psutil", "tzdata", "google-api-python-client", "google-auth-oauthlib"])
if not os.path.exists(vp("venv")): run([sys.executable, "-m", "venv", "venv"])
if (not LIN) or run([vp("venv"), "-m", "pip", "install", "-q", "-r", "requirements/venv_bpy.txt"], check=False):
    if run([vp("venv"), "-m", "pip", "install", "-q", "bpy==5.3.0", "numpy", "pillow"], check=False): notes.append("bpy install FAILED: needs 64-bit Python 3.13 and internet; read the pip error above.")
if "--no-voice" not in sys.argv:
    if not os.path.exists(vp("venv_tts")): run([sys.executable, "-m", "venv", "venv_tts"])
    if (not LIN) or run([vp("venv_tts"), "-m", "pip", "install", "-q", "-r", "requirements/venv_tts.txt"], check=False):
        if run([vp("venv_tts"), "-m", "pip", "install", "-q", "chatterbox-tts==0.1.7", "faster-whisper==1.2.1", "soundfile", "torch==2.6.0", "torchaudio==2.6.0"], check=False):
            notes.append("VOICE install FAILED (chatterbox-tts). Read the pip error; Windows fallback is WSL2 (see above). No other voice is allowed by the rules (default Chatterbox narrator), so do not swap voices without asking the owner.")
if "--no-voice" not in sys.argv and LIN: run([vp("venv_tts"), "-m", "pip", "install", "-q", "setuptools<81"], check=False)  # chatterbox/perth needs pkg_resources
(ROOT / "out").mkdir(exist_ok=True); (ROOT / "shorts_out").mkdir(exist_ok=True); (ROOT / "tokens").mkdir(exist_ok=True)
run([sys.executable, "tools/doctor.py"], check=False)
if WIN: notes.append("Windows tip: run `setx PYTHONUTF8 1` once and reopen the terminal so every python call reads/writes UTF-8 (tools/cycle.py sets it itself).")
print("\n==== NOTES ====\n" + ("\n".join(notes) or "none"))
print("\n==== SELF-TEST (proves rendering works on this machine) ====")
rc = run([sys.executable, "tools/selftest.py"], check=False)
print("\nsetup finished; self-test", "PASSED" if rc == 0 else "has FAILURES: fix them before the first real short")
