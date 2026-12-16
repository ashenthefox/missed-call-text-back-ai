"""ASHEN SHORT: why propane smells like rotten eggs.
Sources: CDC/NIOSH ethyl mercaptan document (propane is odorless; ethyl mercaptan added as odorant; rotten egg/cabbage smell); Ferrellgas; Suburban Propane; Connecticut PURA; Elgas; Bob Vila; Wikipedia E944 (propane)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why does a tank of propane smell like rotten eggs', 'when propane itself', 'has no smell at all?']),
 ('b1',   ['Well, the smell is not natural,', 'because propane companies add', 'one sulfur chemical called ethyl mercaptan.']),
 ('b2',   ['Without it, a leaking tank', 'would fill a room with a gas', 'you could never notice.']),
 ('b3',   ['People describe the added smell', 'as rotten eggs, rotten cabbage,', 'or even skunk.']),
 ('b4',   ['That strong smell is a warning,', 'so you can catch a leak', 'before it becomes dangerous.']),
 ('end',  ['So the stink is not a flaw,', 'it is a safety feature.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
