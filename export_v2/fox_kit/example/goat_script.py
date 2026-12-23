"""Gavle Goat (weird-true-story, Christmas). Facts opened 2026-12-23: visitgavle.se/en/gavlebockens-ode (1966, 1976 car, 2010 helicopter plot, 2023 jackdaws), en.wikipedia.org/wiki/Gavle_goat (2005 flaming arrow, Santa + gingerbread man; 30 burned of 60; guards, double fence, webcam), gavlegoat.com (30 burned in 60 seasons; still standing 2026-12-22/23), theregister.com 2021/12/29 (Santa + Gingerbread Man)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Every Christmas, Sweden builds a giant straw goat,', 'and people keep burning it down.']),
 ('b1',   ['One got hit by a car.']),
 ('b2',   ['One took a flaming arrow,', 'from a fake Santa, and a gingerbread man.']),
 ('b3',   ['Somebody even planned to steal one,', 'by helicopter.']),
 ('b4',   ['Then birds ate one.']),
 ('b5',   ['Thirty goats burned, in sixty years.']),
 ('b6',   ['Now he has guards, two fences,', 'and a live camera.']),
 ('end',  ['Good luck, buddy.']),
]
GAP = 0.25
GAPS = {'hook': .30, 'b1': .30, 'b2': .30, 'b3': .35, 'b4': .35, 'b5': .40, 'b6': .45, 'end': .2}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); print(len(L), 'lines', n, 'words')
