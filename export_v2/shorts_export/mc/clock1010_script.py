"""SHOEBILLY SHORT: why watches in ads always show about ten past ten.
Sources: NYT 2008 via Gizmodo/Laughing Squid (hands frame the brand/logo, symmetry); Frontiers in Psychology 2017 (Karim et al.: 10:10 raised emotion and intention to buy, 8:20 no effect);
Kottke/Business Insider/inkl (Timex sets ads to 10:09:36, Rolex 10:10:31); Scientific American (smile vs frown 8:20); Hodinkee/Gear Patrol (became common in the 1950s)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why do the watches in every ad', 'always show the same time', 'of ten past ten?']),
 ('b1',   ['Well, at ten ten, the two hands wrap around', 'the brand name under the twelve,', 'so nothing blocks it.']),
 ('b2',   ['The hands also form a smile,', 'while eight twenty looks like a frown.']),
 ('b3',   ['One study found that watches showing ten ten', 'made people feel better and more willing to buy.']),
 ('b4',   ['Timex even sets its ads', 'to nine minutes and thirty six seconds past ten.']),
 ('end',  ['So the hands keep the brand visible,', 'and make the watch look happy.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
