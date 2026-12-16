import json, re, sys
d = sys.argv[1]; lines = json.load(open(f"{d}/lines.json")); raw = json.load(open(f"{d}/raw_words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
out = []
for L in lines:
    exp = L["text"].split(); rw0 = [r for r in raw if r["line"] == L["id"]]; rw = []
    for r in rw0:
        if norm(r["word"]) == "1907":
            for n_, ww in enumerate(("nineteen", "oh", "seven")): rw.append({"word": ww, "start": r["start"] + (r["end"] - r["start"]) * n_ / 3, "end": r["start"] + (r["end"] - r["start"]) * (n_ + 1) / 3})
        else: rw.append(r)
    i = 0; got = []
    for e in exp:
        ne = norm(e); m = None
        if i < len(rw) and norm(rw[i]["word"]) == ne: m = (rw[i]["start"], rw[i]["end"]); i += 1
        elif i + 1 < len(rw) and norm(rw[i]["word"]) + norm(rw[i + 1]["word"]) == ne: m = (rw[i]["start"], rw[i + 1]["end"]); i += 2
        elif i + 1 < len(rw) and ne in ("ohclock",): m = None
        got.append([e, m])
    # special: o'clock
    for k, (e, m) in enumerate(got):
        if norm(e) == "oclock" and m is None:
            for j in range(len(rw) - 1):
                if norm(rw[j]["word"]) == "o" and norm(rw[j + 1]["word"]) == "clock": got[k][1] = (rw[j]["start"], rw[j + 1]["end"])
    # nineteen oh seven <- 1907
    for r in rw:
        if norm(r["word"]) == "1907":
            ks = [k for k, (e, m) in enumerate(got) if norm(e) in ("nineteen", "oh", "seven") and L["id"] == "b4"]
            a, b = r["start"], r["end"]
            for n_, k in enumerate(ks): got[k][1] = (a + (b - a) * n_ / len(ks), a + (b - a) * (n_ + 1) / len(ks))
    # interpolate gaps
    for k, (e, m) in enumerate(got):
        if m is None:
            p = next((got[j][1][1] for j in range(k - 1, -1, -1) if got[j][1]), None); q = next((got[j][1][0] for j in range(k + 1, len(got)) if got[j][1]), None)
            p = p if p is not None else L.get("start", 0); q = q if q is not None else p + 0.2
            got[k][1] = (p, max(p + 0.05, min(q, p + 0.25)))
    for e, m in got: out.append({"w": e, "s": round(m[0], 3), "e": round(m[1], 3)})
json.dump(out, open(f"{d}/words.json", "w"), indent=0); print(len(out), "words")
miss = [(e) for L in lines for e in L["text"].split()]; print(len(miss))
