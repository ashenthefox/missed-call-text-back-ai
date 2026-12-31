#!/usr/bin/env python3
"""doctor.py - environment + integrity check. Run first. Fixes what it can (python packages, fonts).
usage: python scripts/doctor.py [--strict]   (--strict also fails on any protected-file hash mismatch)"""
import importlib, os, shutil, subprocess, sys, urllib.request
from common import *

def main():
    strict = "--strict" in sys.argv; lines = []; ok = True
    for tool in ("ffmpeg", "ffprobe"):
        p = shutil.which(tool); lines.append("%s %s" % ("OK  " if p else "FAIL", tool + (" -> " + p if p else " NOT FOUND: install ffmpeg (https://ffmpeg.org) and put it on PATH"))); ok &= bool(p)
    if shutil.which("ffmpeg"):
        enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
        for e in ("libx264", "aac"):
            has = e in enc; lines.append("%s encoder %s" % ("OK  " if has else "FAIL", e)); ok &= has
    pk = {"numpy": "numpy", "cv2": "opencv-python", "PIL": "pillow", "scipy": "scipy", "librosa": "librosa", "soundfile": "soundfile"}
    for mod, pipn in pk.items():
        try:
            importlib.import_module(mod); lines.append("OK   python module %s" % mod)
        except Exception:
            r = subprocess.run([sys.executable, "-m", "pip", "install", pipn, "-q"], capture_output=True, text=True)
            if r.returncode != 0:
                r = subprocess.run([sys.executable, "-m", "pip", "install", pipn, "-q", "--break-system-packages"], capture_output=True, text=True)
            try:
                importlib.invalidate_caches(); importlib.import_module(mod); lines.append("OK   python module %s (installed)" % mod)
            except Exception:
                lines.append("FAIL python module %s: pip install %s" % (mod, pipn)); ok = False
    try:
        importlib.import_module("faster_whisper"); lines.append("OK   faster_whisper (lyric captions on)")
    except Exception:
        lines.append("note faster_whisper not installed: captions come from hook formulas + picks.json (optional: pip install faster-whisper)")
    for role, (fn, fb) in FONT_SPECS.items():
        try:
            lines.append("OK   font %s -> %s" % (role, os.path.basename(font_path(role)))); 
            continue
        except RuntimeError:
            pass
        lines.append("FAIL font %s missing: run the bootstrap again (fonts are inside the TXT)" % role); ok = False
    man = jload(os.path.join(ROOT, "manifest.json"))
    if man:
        bad = [f for f, h in man["files"].items() if not os.path.exists(os.path.join(ROOT, f)) or sha256(os.path.join(ROOT, f)) != h]
        lines.append("%s protected files: %d checked, %d changed %s" % ("OK  " if not bad else ("FAIL" if strict else "WARN"), len(man["files"]), len(bad), bad[:6]))
        if bad and strict:
            ok = False
    lines.append("%s inputs: %d video file(s) in input/, %d audio file(s) in songs/" % ("OK  ", len(list_media(INPUT, VIDEO_EXT)), len(list_media(SONGS, AUDIO_EXT))))
    write_result("doctor", ok, lines, "python scripts/next_step.py" if ok else "fix the FAIL lines above, then: python scripts/doctor.py")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
