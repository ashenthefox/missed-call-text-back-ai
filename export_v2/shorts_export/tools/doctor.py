#!/usr/bin/env python3
"""Detect this computer (never assume). Prints a report and writes out/machine.json with recommended settings.
usage: python tools/doctor.py"""
import os, sys, json, platform, shutil, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent; (ROOT / "out").mkdir(exist_ok=True)
def sh(c):
    try: return subprocess.run(c, capture_output=True, text=True, timeout=20, shell=isinstance(c, str)).stdout.strip()
    except Exception: return ""
m = {"os": platform.system(), "os_version": platform.platform(), "arch": platform.machine(), "python": sys.version.split()[0], "cpus": os.cpu_count(),
     "free_disk_gb": round(shutil.disk_usage(ROOT).free / 1e9, 1)}
try:
    import psutil; m["ram_gb"] = round(psutil.virtual_memory().total / 1e9, 1)
except Exception:
    if m["os"] == "Linux":
        try: m["ram_gb"] = round(int(open("/proc/meminfo").readline().split()[1]) / 1e6, 1)
        except Exception: pass
    elif m["os"] == "Darwin": m["ram_gb"] = round(int(sh("sysctl -n hw.memsize") or 0) / 1e9, 1)
    elif m["os"] == "Windows": m["ram_gb"] = round(int((sh("wmic computersystem get TotalPhysicalMemory").split() or ["0", "0"])[-1] or 0) / 1e9, 1)
m["ffmpeg"] = bool(shutil.which("ffmpeg")); m["ffprobe"] = bool(shutil.which("ffprobe")); m["git"] = bool(shutil.which("git"))
gpu = ""
if shutil.which("nvidia-smi"): gpu = sh(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
m["nvidia_gpu"] = gpu or None
if m["os"] == "Darwin" and m["arch"] == "arm64": m["apple_silicon"] = True
if m["os"] == "Windows" and not gpu: m["gpu_wmic"] = sh("wmic path win32_VideoController get name").replace("Name", "").strip() or None
rec = "CPU"
if gpu: rec = "OPTIX"
elif m.get("apple_silicon"): rec = "METAL"
m["recommended_ZS_DEVICE"] = rec
m["recommended_CB_DEVICE"] = "cuda" if gpu else ("mps" if m.get("apple_silicon") else "cpu")
cpu_spf = 2.0 * (2 / max(m["cpus"] or 2, 2)) ** 0.8
m["estimate"] = {"cpu_sec_per_frame_540x960_4spp": round(cpu_spf, 2), "note": "very rough; simple scene ~2 s/frame on 2 cores, model-heavy scene ~6 s/frame. Frames per short ~850-950."}
sup = "ok"
if m["os"] == "Darwin" and m["arch"] != "arm64": sup = "UNSUPPORTED: Intel Mac (no bpy/torch 2.6/onnxruntime wheels exist). Use Apple Silicon, Windows x64 or Linux x64."
if m["os"] == "Windows" and m["arch"].lower() not in ("amd64", "x86_64"): sup = "UNSUPPORTED: Windows on ARM (no bpy wheel). Use x64 Windows, WSL2 or Linux x64."
if m["os"] == "Linux" and m["arch"] not in ("x86_64", "amd64"): sup = "UNSUPPORTED: Linux " + m["arch"] + " (no bpy wheel). Need x86_64."
m["platform_support"] = sup
m["venv_python_ok"] = sys.version_info[:2] == (3, 13)
m["problems"] = [p for p, bad in [("platform " + sup, sup != "ok"), ("ffmpeg not on PATH (install ffmpeg)", not m["ffmpeg"]), ("python must be exactly 3.13 (bpy 5.3.0 wheel is cp313 only)", not m["venv_python_ok"]),
                  ("less than 15 GB free disk (frames add up; frames are deleted after upload)", m["free_disk_gb"] < 15)] if bad]
(ROOT / "out" / "machine.json").write_text(json.dumps(m, indent=1)); print(json.dumps(m, indent=1))
print("\nRECOMMEND: set ZS_DEVICE=%s CB_DEVICE=%s (GPU path is untested; if a render errors or looks wrong, unset them and use CPU)" % (rec, m["recommended_CB_DEVICE"]))
