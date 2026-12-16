"""GENERIC robust word alignment. usage: python mc/align_robust.py <vo_dir>   (reads lines.json + raw_words.json, writes words.json)
Why: Whisper writes digits ("1907", "12,000"), splits words ("o" "clock", "thirty" "-three"), drops small words and hallucinates tails after silence.
The strict aligner (scripts/align_reconcile.py) then crashes. This one expands digits to spoken words, aligns script tokens to Whisper tokens by DP
(1-1, k-to-1 merges, skipped extras, missing words interpolated) per line, and never raises. Output words.json = [{"w","s","e"}] in script order."""
import json, re, sys, difflib
d = sys.argv[1]; lines = json.load(open(f"{d}/lines.json", encoding="utf-8")); raw = json.load(open(f"{d}/raw_words.json", encoding="utf-8"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def below100(n): return ONES[n] if n < 20 else TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
def below1000(n): return below100(n) if n < 100 else ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + below100(n % 100))
def cardinal(n):
    if n < 1000: return below1000(n)
    if n < 1_000_000: return below1000(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + below1000(n % 1000))
    return below1000(n // 1_000_000) + " million" + ("" if n % 1_000_000 == 0 else " " + cardinal(n % 1_000_000))
def year(n): a, b = divmod(n, 100); return below100(a) + " " + ("oh " + ONES[b] if 0 < b < 10 else "hundred" if b == 0 else below100(b))
def spoken(tok):
    t = tok.strip().strip(".,;:!?\"'").replace(",", "")
    if re.fullmatch(r"\d+", t):
        n = int(t)
        return (year(n) if 1100 <= n <= 2099 and len(t) == 4 else cardinal(n)).split()
    m = re.fullmatch(r"(\d+)(st|nd|rd|th)", t)
    if m: return (cardinal(int(m.group(1))) + "th").split()
    m = re.fullmatch(r"\$(\d+)", t)
    if m: return (cardinal(int(m.group(1))) + " dollars").split()
    m = re.fullmatch(r"(\d+)%", t)
    if m: return (cardinal(int(m.group(1))) + " percent").split()
    return None
def expand(rw):
    out = []
    for r in rw:
        sp = spoken(r["word"])
        if sp:
            for i, w in enumerate(sp): out.append({"word": w, "start": r["start"] + (r["end"] - r["start"]) * i / len(sp), "end": r["start"] + (r["end"] - r["start"]) * (i + 1) / len(sp)})
        else:
            out.append(dict(r))
    return out
def align(exp, rw):
    """DP over (i expected, j raw). returns list of (start,end) or None per expected token."""
    E = [norm(e) for e in exp]; R = [norm(r["word"]) for r in rw]; n, m = len(E), len(R); INF = 1e9
    cost = [[INF] * (m + 1) for _ in range(n + 1)]; back = [[None] * (m + 1) for _ in range(n + 1)]; cost[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            c = cost[i][j]
            if c >= INF: continue
            def upd(i2, j2, c2, mv):
                if c2 < cost[i2][j2]: cost[i2][j2] = c2; back[i2][j2] = (i, j, mv)
            if j < m: upd(i, j + 1, c + 1.0, ("skip_raw",))                     # extra / hallucinated raw word
            if i < n: upd(i + 1, j, c + 1.5, ("miss", i))                       # script word Whisper missed
            if i < n and j < m:
                s = 0 if E[i] == R[j] else (0.6 if difflib.SequenceMatcher(None, E[i], R[j]).ratio() >= 0.75 else 3.2)
                upd(i + 1, j + 1, c + s, ("m", i, j, j))
            if i < n:
                for k in (2, 3):
                    if j + k <= m and "".join(R[j:j + k]) == E[i]: upd(i + 1, j + k, c + 0.1, ("m", i, j, j + k - 1))
    i, j = n, m; res = [None] * n
    while (i, j) != (0, 0):
        pi, pj, mv = back[i][j]
        if mv[0] == "m": res[mv[1]] = (rw[mv[2]]["start"], rw[mv[3]]["end"])
        i, j = pi, pj
    return res
out = []; tot_missing = 0
for L in lines:
    exp = L["text"].split(); rw = expand([r for r in raw if r["line"] == L["id"]])
    got = align(exp, rw) if rw else [None] * len(exp)
    lo = L.get("start", 0.0); hi = L.get("end", lo + 0.3 * len(exp))
    for k, m in enumerate(got):
        if m is None:
            tot_missing += 1
            p = next((got[j][1] for j in range(k - 1, -1, -1) if got[j]), lo); q = next((got[j][0] for j in range(k + 1, len(got)) if got[j]), hi)
            q = max(q, p + 0.05); got[k] = (p, min(q, p + 0.25))
    for e, m in zip(exp, got): out.append({"w": e, "s": round(m[0], 3), "e": round(max(m[1], m[0] + 0.03), 3)})
json.dump(out, open(f"{d}/words.json", "w", encoding="utf-8"), indent=0)
print(f"{len(out)} words aligned; {tot_missing} interpolated (Whisper missed them)")
