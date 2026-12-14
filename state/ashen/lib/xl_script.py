"""SHOEBILLY-STYLE SHORT: why a Christmas light string stays lit when one bulb dies (seasonal, window to Dec 25 2026).
Sources: US Dept of Energy 'How do holiday lights work' (shunt coating melts, remaining bulbs brighter/hotter/fail sooner);
HowStuffWorks 'How Christmas Lights Work' (2.5 V bulbs, 48 x 2.5 = 120 V, 50 per strand today, pulling a bulb out darkens the strand);
US patents 7279809 / 6084357 (2.5 V bulbs, full line voltage across a broken filament, shunt wire)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why does a whole string of Christmas lights', 'stay lit when one bulb burns out?']),
 ('b1',   ['Well, every bulb hides', 'a tiny extra wire.']),
 ('b2',   ['Each bulb only needs two point five volts,', "so about fifty of them share the wall's", 'one hundred twenty.']),
 ('b3',   ['When a filament snaps,', 'the full voltage jumps the gap.']),
 ('b4',   ['That burns the coating off a shunt wire,', 'and the current takes the detour.']),
 ('b5',   ['But now every other bulb gets more power,', 'so they burn hotter and die sooner.']),
 ('end',  ['Pull one out of its socket, though,', 'and the whole string goes dark.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
