"""SHOEBILLY SHORT (12:30 ET slot, 2026-12-23): why do soda cans have a concave bottom? Everyday Object Secrets #4. Bet SB-1 'THE FAMOUS QUESTION'.
search_phrase: "why do soda cans have a concave bottom" (Google autocomplete exact via suggestqueries, 2026-12-23; not offered by YouTube autocomplete).
Sources (all opened 2026-12-23):
(1) https://csmonitor.com/2005/0408/p18s02-hfgn.html : walls .005 in; concave bottom acts like an arch dam; a flat bottom would be pushed out and the can would rock.
(2) https://csmonitor.com/Science/Science-Notebook/2015/0414/The-surprising-science-behind-the-aluminum-soda-can : dome withstands greater pressure than flat; up to 90 psi.
(3) https://www.foodrepublic.com/1632680/why-canned-soda-beveled-bottom/ : concave foot handles more pressure than flat; up to 90 psi.
(4) https://99percentinvisible.org/article/canny-design-cylindrical-cans-combine-best-spheres-cubes/ : arched shape requires less material than a flat bottom.
(5) https://mashed.com/1337298/no-secret-why-soda-cans-beveled-bottom : dome handles higher pressure than flat; reduces metal needed.
Claim map: no dent = bulge and wobble (1; 2,3,5 flat is weaker); curve works like a dam (1; arch: 3,4); up to 90 psi (2,3); less metal than flat (4,5). Gag: shaking."""
import json, os, sys
SCRIPT = [
 ('hook', ['Without that little dent,', 'your soda can would bulge and wobble.']),
 ('b1',   ['But snap the dent back in,', 'and he stands up firm.']),
 ('b2',   ['Now all that fizz pushes on a curve', 'that works like a dam.']),
 ('b3',   ['It can hold up to', 'ninety pounds per square inch.']),
 ('b4',   ['Even better, it needs less metal', 'than a flat bottom.']),
 ('b5',   ['Just never ever', 'shake him.']),
 ('end',  ['So the dent stays,', 'or he goes like this.']),
]
GAP = 0.24
GAPS = {'hook': .26}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
