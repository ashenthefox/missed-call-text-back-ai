"""common.py - paths, config, ffprobe, fonts, logging. PROTECTED FILE (see manifest.json)."""
import json, os, subprocess, sys, hashlib, shutil, time, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
INPUT = os.path.join(ROOT, "input")
SONGS = os.path.join(ROOT, "songs")
WORK = os.path.join(ROOT, "work")
OUT = os.path.join(ROOT, "out")
FONTS = os.path.join(ROOT, "fonts")
CONFIG_DIR = os.path.join(ROOT, "config")
for _d in (INPUT, SONGS, WORK, OUT, FONTS):
    os.makedirs(_d, exist_ok=True)

VIDEO_EXT = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".ts", ".flv")
AUDIO_EXT = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".opus", ".aac")


def load_config(extra=None):
    """engine.json (protected defaults) <- user.json (the ONLY config file you may edit) <- extra dict."""
    cfg = json.load(open(os.path.join(CONFIG_DIR, "engine.json")))
    up = os.path.join(CONFIG_DIR, "user.json")
    if os.path.exists(up):
        cfg.update({k: v for k, v in json.load(open(up)).items() if not k.startswith("_")})
    if extra:
        cfg.update(extra)
    v = version()
    if v > 1:   # another video from the same footage: other seed, other story, other hook
        cfg["seed"] = int(cfg["seed"]) + 101 * (v - 1); cfg.pop("plot", None); cfg["hook_text"] = ""
    return cfg

def H(s):
    return hashlib.sha256(s.encode()).hexdigest()

def version():
    """auto.py --versions N makes N different videos; this is the number of the one being made"""
    try: return max(1, int(os.environ.get("SMP_VERSION", "1")))
    except ValueError: return 1

def used_before():
    """moments already shown in the earlier videos of this batch -> {moment id: times}"""
    out = {}
    for k in range(1, version()):
        for i in jload(os.path.join(WORK, "used_%d.json" % k), []): out[i] = out.get(i, 0) + 1
    return out


def jdump(obj, path):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, default=float)
    os.replace(tmp, path)


def jload(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path) as f:
        return json.load(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, check=True, capture=True, timeout=None):
    r = subprocess.run(cmd, capture_output=capture, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError("command failed (%d): %s\n%s" % (r.returncode, " ".join(map(str, cmd))[:400], (r.stderr or "")[-1500:]))
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    j = json.loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    out = {"path": path, "duration": float(j["format"].get("duration", 0) or 0), "has_audio": a is not None}
    if v:
        n, d = (v.get("avg_frame_rate", "0/1") + "/1").split("/")[:2]
        out.update(width=int(v["width"]), height=int(v["height"]), fps=(float(n) / float(d)) if float(d) else 0.0, vcodec=v["codec_name"],
                   pix_fmt=v.get("pix_fmt"), nb_frames=int(v.get("nb_frames", 0) or 0))
        if v.get("duration") and out["duration"] == 0:
            out["duration"] = float(v["duration"])
    if v and (out["duration"] <= 0 or not 1 <= out.get("fps", 0) <= 240):   # webm / screen captures often carry NO duration or fps: count the packets
        r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", path])
        ts = sorted(float(x.strip(",")) for x in r.stdout.split() if x.strip(",") not in ("", "N/A"))
        if len(ts) > 1:
            out["duration"] = ts[-1] - ts[0] + (ts[-1] - ts[0]) / (len(ts) - 1)
            out["fps"] = (len(ts) - 1) / max(1e-3, ts[-1] - ts[0])
    return out


def list_media(folder, exts):
    fs = []
    for p in sorted(glob.glob(os.path.join(folder, "**", "*"), recursive=True)):
        if os.path.isfile(p) and p.lower().endswith(exts):
            fs.append(p)
    return fs


FONT_SPECS = {  # role: (file inside fonts/ - shipped in the TXT, open licence OFL -, system fallbacks)
    "hook": ("hook.ttf", ["Anton-Regular.ttf", "Impact.ttf", "impact.ttf", "DejaVuSansCondensed-Bold.ttf"]),       # League Spartan 900
    "caption": ("caption.ttf", ["Arial Black.ttf", "ariblk.ttf", "DejaVuSans-Bold.ttf"]),                          # Montserrat 900
    "pixel": ("pixel.ttf", ["DejaVuSansMono-Bold.ttf"]),                                                           # Pixelify Sans 700
    "condensed": ("condensed.ttf", ["Anton-Regular.ttf", "BebasNeue-Regular.ttf", "DejaVuSansCondensed-Bold.ttf"]),  # Anton
}


def _search_font(names):
    roots = [FONTS, "/usr/share/fonts", "/usr/local/share/fonts", os.path.expanduser("~/.fonts"), "/Library/Fonts", "/System/Library/Fonts",
             "C:\\Windows\\Fonts", os.path.expanduser("~/Library/Fonts")]
    for n in names:
        for r in roots:
            if not os.path.isdir(r):
                continue
            for dp, _, fns in os.walk(r):
                if n in fns:
                    return os.path.join(dp, n)
    return None


def font_path(role):
    fn, fallbacks = FONT_SPECS[role]
    p = _search_font([fn] + fallbacks)
    if not p:
        raise RuntimeError("no font for role %s; re-run the bootstrap (it unpacks the fonts) or put %s in %s" % (role, fn, FONTS))
    return p


def log(msg):
    line = "%s %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(os.path.join(WORK, "log.txt"), "a") as f:
        f.write(line + "\n")


def write_result(stage, ok, lines, next_cmd):
    """RESULT.md = evidence + the ONE next action. Read it; do exactly that."""
    p = os.path.join(WORK, "RESULT.md")
    body = ["# RESULT - stage %s - %s" % (stage, "PASS" if ok else "FAIL"), ""] + ["- " + l for l in lines]
    body += ["", "## NEXT STEP", "```", next_cmd, "```", ""]
    open(p, "w").write("\n".join(body))
    print("\n".join(body))


def exact_seek(ss, fps=60.0):
    """screen recordings have GAPS between frames: seeking into a gap would return the NEXT scene. Start earlier, fill the gaps, then cut exactly.
    -> (seconds for -ss, extra seconds for -t, filter prefix)"""
    pre = min(max(0.0, ss), 1.5)
    return max(0.0, ss - pre), pre, "fps=%g:start_time=0,trim=start=%.4f,setpts=PTS-STARTPTS," % (fps, pre)
