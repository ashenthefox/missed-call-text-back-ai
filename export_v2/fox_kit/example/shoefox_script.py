"""ASHEN flagship (2026-12-22): The Fox That Stole 100 Shoes. Pack L8 SHOE THIEF.
Sources (searched 2026-12-22): BBC https://bbc.in/2D999nB ; Smithsonian https://www.smithsonianmag.com/smart-news/fox-snags-and-stores-more-100-shoes-180975528/ ;
Live Science https://livescience.com/fox-steals-100-shoes.html ; NPR https://www.npr.org/transcripts/898496946 ; CTV https://www.ctvnews.ca/mobile/lifestyle/fox-in-germany-discovered-with-hoard-of-100-shoes-1.5048358
Facts: over 100 shoes, left outside homes, Berlin-Zehlendorf, July 2020 (all); caught carrying two blue flip-flops (BBC, NPR, Smithsonian); the man's own running shoe was not in the hoard (BBC, CTV); slippers, sandals, running shoes (CTV, Fox News).
Gag (fiction, visual only): the fox still has the missing shoe. The man is never named and is an invented cartoon person."""
import json, os, sys
SCRIPT = [
 ('hook', ['This fox stole over', 'one hundred shoes.']),
 ('b1',   ['Porch by porch,', 'he grabbed them, and ran.']),
 ('b2',   ['Slippers, sandals, sneakers.', 'He built a mountain.']),
 ('b3',   ['Then one man, missing a running shoe,', 'went looking.']),
 ('b4',   ['He caught the fox', 'holding two blue flip-flops.']),
 ('b5',   ['And behind him?', 'The whole pile.']),
 ('b6',   ["But the man's own shoe", "wasn't there."]),
 ('end',  ['Berlin.', 'True story.']),
]
GAP = 0.25
GAPS = {'hook': .30, 'b1': .25, 'b2': .45, 'b3': .30, 'b4': .35, 'b5': .45, 'b6': .75, 'end': .2}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
