"""ASHEN A-1 n=1 (2026-12-20): The US Army Imported Camels To Texas. Pack L1 CAMELS (state/script_packs.md).
Sources (all opened 2026-12-20; every spoken claim is in at least two of them):
(1) army.mil 'HUMP 2-3-4: Marching into History with the U.S. Camel Corps' https://www.army.mil/article/19778 : Congress appropriated $30,000 on 3 March 1855; first group of 33 camels; USS Supply sailed 15 Feb 1856; landed Indianola, Texas 14 May 1856; 66 camels sold at auction in 1866.
(2) History Today 'The Rise and Fall of the US Army Camel Corps' https://www.historytoday.com/archive/history-matters/rise-and-fall-us-army-camel-corps : $30,000 in 1855; 33 ready to cross; 34 camels arrived at Indianola in May 1856 (one died on the way, two calves born); Corps dismantled after the Civil War began.
(3) Wikipedia 'United States Camel Corps' https://en.wikipedia.org/wiki/United_States_Camel_Corps : 33 animals acquired; on 14 May 1856, 34 camels unloaded at Indianola ('a net gain of one'); one male died, two calves born; $30,000 on 3 March 1855; sold at auction in 1864, 66 camels sold in 1866.
Spoken claims: 33 camels bought (1,3); $30,000 in 1855 (1,2,3); one died at sea, two calves born (2,3); 34 landed in Texas in May 1856 (1 date, 2, 3); sold off in the 1860s (1: 1866, 3: 1864 and 1866). The salute/hat-spit gag is fiction about the fox.
Rule: no 'Next:' tease; the last line returns to the frame-0 face (loop)."""
import json, os, sys
SCRIPT = [
 ('hook', ['The US Army once bought', 'thirty-three camels.']),
 ('b1',   ['So Congress paid thirty thousand dollars', 'in eighteen fifty-five.']),
 ('b2',   ['At sea, one camel died,', 'but two calves were born.']),
 ('b3',   ['In May, eighteen fifty-six,', 'thirty-four camels landed in Texas.']),
 ('b4',   ['The army sold them off', 'in the eighteen sixties.']),
 ('b5',   ['Ashen saluted the camels.', 'The camel spat on his hat.']),
 ('end',  ['Camels in Texas.', 'True story.']),
]
GAP = 0.30
GAPS = {'hook': .60, 'b1': .50, 'b2': .60, 'b3': .60, 'b4': .70, 'b5': .60, 'end': .2}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
