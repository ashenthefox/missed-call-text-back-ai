"""SHOEBILLY-STYLE SHORT: why a ball drops at midnight on New Year's Eve (seasonal, window to Jan 1 2027).
Sources: Times Square Alliance (first ball 1907, 5 ft, 700 lb, 100 bulbs; time ball idea from Greenwich 1833);
Royal Museums Greenwich (time ball 1833, dropped at 1 pm daily so ships could set chronometers);
CBS New York (fireworks banned after hot ashes singed the crowd); KSL/CBS (2025 ball ~12,000 lb)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why do we drop a giant glowing ball', 'at midnight to start the new year?']),
 ('b1',   ['Well, it started', 'as a clock for sailors.']),
 ('b2',   ['In eighteen thirty-three, a red ball', "on a roof fell at one o'clock daily."]),
 ('b3',   ['Captains on the river watched it fall,', 'then set their clocks to match.']),
 ('b4',   ['In nineteen oh seven, New York banned fireworks,', 'so a newspaper owner needed a show.']),
 ('b5',   ['He copied the sailors: a seven hundred pound ball', 'with a hundred light bulbs.']),
 ('end',  ['Today it weighs about twelve thousand pounds,', 'but it is still just a clock.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
