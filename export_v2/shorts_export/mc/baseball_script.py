"""ASHEN SHORT: why a major league baseball has 108 red stitches.
Sources: Wikipedia 'Baseball (ball)' (108 stitches, two pieces, stitching affects drag); Baseball-Reference Bullpen (108 stitches red waxed cotton);
Rawlings MLB Official Game Ball product spec (108 classic red stitches); Hibbett (stitched by hand, no machine fits a sphere); 108 double stitches = 216 individual stitches."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why does a major league baseball', 'have exactly one hundred eight red stitches', 'on its cover?']),
 ('b1',   ['Well, the cover is just two leather pieces', 'shaped like figure eights,', 'wrapped around the core.']),
 ('b2',   ['No machine can handle that round shape,', 'so workers stitch each ball by hand.']),
 ('b3',   ['Each ball gets one hundred eight double stitches,', 'which makes two hundred sixteen in total.']),
 ('b4',   ['The raised seams also catch the air,', 'which changes how the ball flies.']),
 ('end',  ['So those stitches hold the cover together', 'and shape its flight.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
