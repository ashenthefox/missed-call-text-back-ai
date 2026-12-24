"""captions.py <voice folder> <out folder> <w> <h> <seconds>     word by word, the spoken word in yellow. CAPFPS=60
The voice folder needs timings.json (lines) and words.json (every word with its seconds). A card disappears 0.28 s after its last word when the pause is longer than 0.55 s: old words over a new picture say the wrong thing."""
import sys, os, re, json, difflib
from PIL import Image, ImageDraw, ImageFont
FPS = int(os.environ.get("CAPFPS", 24)); WHITE = (255, 255, 255, 255)
def _accent():
    h = os.environ.get("CAP_ACCENT", "#FFE11A").lstrip("#")
    try: return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
    except Exception: return (255, 225, 26, 255)
YELLOW = _accent()   # current-word colour; override per look with CAP_ACCENT=#RRGGBB
_HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = [os.path.join(_HERE, "assets", "Montserrat.ttf"), "C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
def font(size):
    for p in FONTS:
        if os.path.exists(p):
            f = ImageFont.truetype(p, size)
            try: f.set_variation_by_name("ExtraBold")
            except Exception: pass
            return f
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word_times(vo_dir):
    lines = json.load(open(os.path.join(vo_dir, "timings.json"))); wh = json.load(open(os.path.join(vo_dir, "words.json")))
    sw = []                                                     # script words with line index
    for li, L in enumerate(lines):
        for w in L["text"].split(): sw.append({"w": w, "line": li, "s": None, "e": None})
    a, b = [norm(x["w"]) for x in sw], [norm(x["w"]) for x in wh]
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n): sw[i + k]["s"], sw[i + k]["e"] = wh[j + k]["s"], wh[j + k]["e"]
    for i, x in enumerate(sw):                                  # interpolate unmatched words inside their line window
        if x["s"] is None:
            p = next((k for k in range(i - 1, -1, -1) if sw[k]["s"] is not None and sw[k]["line"] == x["line"]), None)
            q = next((k for k in range(i + 1, len(sw)) if sw[k]["s"] is not None and sw[k]["line"] == x["line"]), None)
            L = lines[x["line"]]; t0 = sw[p]["e"] if p is not None else L["start"]; t1 = sw[q]["s"] if q is not None else L["end"]
            run = [k for k in range(len(sw)) if sw[k]["s"] is None and sw[k]["line"] == x["line"] and (p is None or k > p) and (q is None or k < q)]
            idx = run.index(i); step = (t1 - t0) / len(run); x["s"], x["e"] = t0 + idx * step, t0 + (idx + 1) * step
    return sw, lines
def chunks(sw, W=360, maxw=3):
    f = font(int(W * 0.13)); out, cur = [], []
    wid = lambda ws: sum(f.getlength(t) for t in ws) + f.getlength(" ") * (len(ws) - 1)
    for x in sw:
        x["t"] = re.sub(r"[.,!?;:]", "", x["w"]).upper()
        if cur and (wid([c["t"] for c in cur] + [x["t"]]) > W * 0.88 or len(cur) >= maxw or cur[-1]["line"] != x["line"]): out.append(cur); cur = []
        cur.append(x)
        if re.search(r"[.!?,]$", x["w"]): out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def draw_chunk(W, H, chunk, active, scale=1.0):
    words = [c["t"] for c in chunk]; size = int(W * 0.13 * scale); f = font(size); sp = f.getlength(" "); ws = [f.getlength(t) for t in words]; tot = sum(ws) + sp * (len(words) - 1)
    while tot > W * 0.86 and size > 12:   # auto-shrink so long words never clip
        size = int(size * 0.92); f = font(size); sp = f.getlength(' '); ws = [f.getlength(t) for t in words]; tot = sum(ws) + sp * (len(words) - 1)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - tot) / 2; y = int(H * float(os.environ.get("CAP_Y", "0.64"))); sw_ = max(3, int(size * 0.16))
    for i, t in enumerate(words):
        col = YELLOW if i == active else WHITE
        d.text((x + 2, y + 4), t, font=f, fill=(0, 0, 0, 150), stroke_width=sw_, stroke_fill=(0, 0, 0, 150))       # soft drop shadow
        d.text((x, y), t, font=f, fill=col, stroke_width=sw_, stroke_fill=(0, 0, 0, 255)); x += ws[i] + sp
    return im
if __name__ == "__main__":
    vo, out, W, H, D = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
    sw, lines = word_times(vo); ch = chunks(sw, W); n = int(D * FPS) + FPS; blank = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cache = {}
    for i, c in enumerate(ch):                                  # chunk window: first word start -> (hold to next chunk if close)
        c0 = c[0]["s"] if i else 0.0; c1 = c[-1]["e"] + 0.28   # first chunk visible from frame 0 (question caption at frame 0)
        if i + 1 < len(ch) and ch[i + 1][0]["s"] - c[-1]["e"] < 0.55: c1 = ch[i + 1][0]["s"] - 0.01      # hold through short pauses: never a blank gap
        for x in c: x["_w"] = (c0, c1)
        c.append({"_chunk": (c0, c1)}) if False else None
    face_path = os.environ.get("CAP_FACE_BOXES")
    if not face_path:
        sys.exit("CAPTION PREFLIGHT FAIL: CAP_FACE_BOXES required; no output written")
    spec = json.load(open(face_path))
    refw, refh = spec["reference_size"]
    if refw <= 0 or refh <= 0: sys.exit("CAPTION PREFLIGHT FAIL: invalid reference size")
    spans = spec["intervals"]
    if not spans or abs(spans[0]["start"]) > 1e-6 or spans[-1]["end"] < D - 1e-6:
        sys.exit("CAPTION PREFLIGHT FAIL: missing face timeline coverage")
    last=0.
    for item in spans:
        a,b=item["start"],item["end"]
        box=item["face"]
        if abs(a-last)>1e-5 or b<=a or len(box)!=4 or not all(__import__("math").isfinite(v) for v in box) or box[0]>=box[2] or box[1]>=box[3]:
            sys.exit("CAPTION PREFLIGHT FAIL: invalid face box or interval")
        last=b
    margin=8
    def draw_at(t):
        state=None
        for c in ch:
            c0,c1=c[0]["_w"]
            if c0 <= t < c1:
                act=max([k for k,x in enumerate(c) if x["s"]<=t] or [0]);pop=min((t-c0)*24,3.0)
                scale=[.82,1.08,1.0,1.0][int(pop)];state=(id(c),act,scale)
                if state not in cache: cache[state]=draw_chunk(W,H,c,act,scale)
                return cache[state]
        return blank
    bad=[]; tested=0
    j=0
    for fi in range(round(D*FPS)):
        t=fi/FPS
        while j+1<len(spans) and t>=spans[j]["end"]:j+=1
        b=spans[j]["face"]
        x0=max(0,int((b[0]-margin)*W/refw));y0=max(0,int((b[1]-margin)*H/refh))
        x1=min(W,__import__("math").ceil((b[2]+margin)*W/refw));y1=min(H,__import__("math").ceil((b[3]+margin)*H/refh))
        im=draw_at(t)
        if im.getchannel("A").getbbox():tested+=1
        if x0<x1 and y0<y1 and im.getchannel("A").crop((x0,y0,x1,y1)).getbbox():bad.append(fi)
    result={"fps":FPS,"duration_s":D,"tested_caption_frames":tested,"face_margin_ref_px":margin,"overlap_count":len(bad),"overlap_frames_first_50":bad[:50],"mode":spec.get("mode","unknown"),"caption_y":float(os.environ.get("CAP_Y","0.64"))}
    print("CAPTION_PREFLIGHT "+json.dumps(result),flush=True)
    if bad:sys.exit("CAPTION PREFLIGHT FAIL: caption alpha overlaps face; no output written")
    os.makedirs(out,exist_ok=True)
    for fi in range(n):
        draw_at(fi/FPS).save(os.path.join(out,f"cap_{fi+1:04d}.png"))
    print("captions", len(ch), "chunks,", n, "frames")
