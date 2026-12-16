"""TREND-FACT SHORT: why Japan eats KFC on Christmas (trend: Christmas week, window to Dec 24 2026). Each phrase = one camera.
Sentence table (Zach format): hook 15 words, pivot at ~5.5 s, cause->effect body, payoff = one number + one comparison, no CTA.
Sources: Smithsonian Magazine 'Why Japan Is Obsessed With KFC on Christmas' (1970 Nagoya, 1974 campaign, Christmas Eve highest sales, long lines);
Fast Company 'It's not Christmas in Japan without KFC' (1974 campaign Kentucky for Christmas, chicken bucket + bottle of wine combo);
GaijinPot 'The True Story of Why People in Japan Eat KFC at Christmas' (first store Nagoya Nov 1970; 2018 sales 6.9 billion yen Dec 21-25);
The Daily Meal (2018: 6.9 billion yen, about 63 million dollars in five days; Christmas Eve 5-10x usual); Japan Times (1970 barrels, 1974 ad campaign)."""
import json, os, sys
SCRIPT = [
 ('hook', ['If you visit Japan on Christmas Eve,', 'you will see huge lines', 'outside K F C.']),
 ('b1',   ['But this', 'is not an old tradition.']),
 ('b2',   ['K F C opened in Japan', 'in nineteen seventy.']),
 ('b3',   ['Then in nineteen seventy four,', 'an ad told the whole country,', 'Kentucky for Christmas.']),
 ('b4',   ['The meal was a chicken bucket', 'and a bottle of wine.']),
 ('b5',   ['It worked so well', 'that Christmas Eve is now', "the chain's busiest day."]),
 ('b6',   ['In twenty eighteen,', 'it made about sixty million dollars', 'in five days.']),
 ('end',  ['All because one ad', 'said chicken is Christmas.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @2.8w/s+gaps', round(n / 2.8 + ph * .2, 1))
