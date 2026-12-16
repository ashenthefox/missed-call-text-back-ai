"""usage: build_words.py <vo_dir> <script_module>. Builds words.json + phr.json from raw_words.json (ASR) with proportional fallback."""
import json, sys, importlib, os, re
sys.path.insert(0, '/home/claude/work/mc')
d = sys.argv[1]; S = importlib.import_module(sys.argv[2])
raw = json.load(open(os.path.join(d, 'raw_words.json'))); tm = {t['id']: t for t in json.load(open(os.path.join(d, 'timings.json')))}
words = []; phr = {}; stats = []
norm = lambda x: re.sub(r"[^a-z0-9']", '', x.lower())
for (lid, phrases) in S.SCRIPT:
    toks = ' '.join(phrases).split(); r = [x for x in raw if x['line'] == lid]; a, b = tm[lid]['start'], tm[lid]['end']
    ok = len(r) == len(toks)
    if ok:
        seg = [(x['start'], x['end']) for x in r]
        for i in range(len(seg) - 1): seg[i] = (seg[i][0], seg[i + 1][0])
        seg[-1] = (seg[-1][0], max(seg[-1][1], b))
    elif r:
        rs = [x['start'] for x in r] + [max(r[-1]['end'], b)]; m = len(r); n = len(toks); st_ = []
        for i in range(n):
            q = i * m / n; j = int(q); f = q - j; st_.append(rs[j] + f * (rs[j + 1] - rs[j]))
        seg = [(st_[i], st_[i + 1] if i + 1 < n else rs[-1]) for i in range(n)]
    else:
        D = b - a; n = len(toks); seg = [(a + D * i / n, a + D * (i + 1) / n) for i in range(n)]
    stats.append((lid, 'asr' if ok else 'prop'))
    for t, (s, e) in zip(toks, seg): words.append({'w': t, 's': round(s, 3), 'e': round(e, 3)})
    k = 0; st = []
    for ph in phrases:
        st.append(round(seg[k][0], 3)); k += len(ph.split())
    phr[lid] = st
json.dump(words, open(os.path.join(d, 'words.json'), 'w')); json.dump(phr, open(os.path.join(d, 'phr.json'), 'w'))
print(len(words), 'words;', [s for s in stats if s[1] == 'prop'])
