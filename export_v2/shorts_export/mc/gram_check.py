"""3-gram overlap of a new script vs earlier scripts. usage: python3 gram_check.py newmod oldmod1 oldmod2 ..."""
import sys, re, importlib
def words(m):
    S = importlib.import_module(m).SCRIPT; ph = [p for _, ps in S for p in ps]
    return [re.sub(r"[^a-z' ]", '', p.lower()) for p in ph]
def grams(m):
    g = set()
    for p in words(m):
        w = p.split()
        for i in range(len(w) - 2): g.add(tuple(w[i:i + 3]))
    return g
new = sys.argv[1]; G = grams(new); bad = False
for o in sys.argv[2:]:
    og = grams(o); sh = G & og; pct = 100 * len(sh) / max(1, len(G)); same = (set(words(new)) & set(words(o))) - {'in this town'}
    print(f'{o}: shared 3-grams {len(sh)}/{len(G)} = {pct:.1f}%  identical phrases {len(same)}', sorted(same)[:6])
    if pct > 5 or same: bad = True
print('FAIL (rewrite)' if bad else 'PASS')
