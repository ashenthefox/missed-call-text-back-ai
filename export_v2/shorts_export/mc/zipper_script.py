"""ASHEN SHORT (Ashen Secrets #1, 2026-12-18): why do your zippers say YKK on them?
Sources (pages opened 2026-12-17/18; every spoken claim is in both):
(1) Smithsonian Magazine 'One Japanese Company Makes Half of the World's Zippers' https://www.smithsonianmag.com/smart-news/one-japanese-company-makes-half-worlds-zippers-180956482/ : YKK = Yoshida Kogyo Kabushikigaisha, roughly 'Yoshida Manufacturing Shareholding Company'; acronym stamped on some 7 billion zippers a year; headline: makes half of the world's zippers.
(2) Mental Floss 'Why Do All Zippers Have the Letters YKK on Them?' https://www.mentalfloss.com/article/68451/why-do-all-zippers-have-letters-ykk-them : same name translation; 'By one estimate, YKK makes half the zippers on Earth, more than 7 billion a year' (cites Slate).
Search phrase: YouTube autocomplete 2026-12-18 for 'why do zippers' -> 'why do zippers have ykk on them'."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why do your zippers', 'say YKK on them?']),
 ('b1',   ['Well, YKK stands for', 'Yoshida Manufacturing,', 'a Japanese company.']),
 ('b2',   ['By one estimate,', 'it makes half of Earth\'s zippers.']),
 ('b4',   ['Secret one done.', 'Next, QR codes.']),
 ('end',  ['That is why your', 'zippers say YKK.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
