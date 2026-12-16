"""ASHEN SHORT: why a spray paint can rattles (agitator ball).
Sources: Rust-Oleum label text ('shake vigorously for one minute after mixing ball begins to rattle');
Bunnings DIY advice (rattle is a small steel ball mixing the paint; too little shaking = thin paint);
US patents 3087707 / 4641974 / 4640623 (single steel ball or glass marble agitator; at least one minute of shaking)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why does a full can of spray paint', 'rattle like that when you shake it?']),
 ('b1',   ['Well, there is one loose ball', 'sealed inside with the paint.']),
 ('b2',   ['Left on a shelf, the heavy pigment', 'settles into a thick sludge at the bottom.']),
 ('b3',   ['Spray it like that,', 'and the color comes out thin and streaky.']),
 ('b4',   ['So you shake the can,', 'and the ball smashes the sludge', 'back into the liquid.']),
 ('b5',   ['Most labels say keep shaking for one full minute', 'after the ball starts to rattle.']),
 ('end',  ['That one ball is why', 'the color comes out even.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
