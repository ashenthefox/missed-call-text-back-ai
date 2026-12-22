"""SHOEBILLY SHORT (12:30 ET slot, 2026-12-22): why do jeans have a tiny pocket? Everyday Object Secrets #3. Bet SB-1 'THE FAMOUS QUESTION'.
search_phrase: "why do jeans have a tiny pocket" (YouTube + Google autocomplete via suggestqueries, 2026-12-22).
Sources (all opened 2026-12-22):
(1) Levi Strauss & Co 'pockets full history' https://levistrauss.com/2017/01/12/pockets-full-history/ : the small pocket was intended to store a pocket watch, a typical possession in the late 1800s; original pants had four pockets (three front incl. this one); the back left pocket came in 1901.
(2) Reader's Digest https://www.rd.com/?p=255893 : designed to hold a pocket watch; added around 1879; second back pocket came in 1901.
(3) Marie Claire https://www.marieclaire.co.uk/news/fashion/551722/what-is-the-little-pocket-in-our-jeans-for-we-have-the-answer.html : quotes Levi's: 'originally included as protection for pocket watches'; 'to keep them from getting broken'.
(4) Gear Patrol https://www.gearpatrol.com/style/jeans-watch-pocket/ : watch pocket, offered convenience and protection; work pants for cowboys, miners, factory workers in the later 1800s.
(5) Mental Floss https://www.mentalfloss.com/culture/fashion-beauty/what-little-pocket-on-jeans-was--made-for : made for pocket watches carried daily by farmers, miners, carpenters, railroad workers; 1873 patent.
(6) Laughing Squid https://laughingsquid.com/tiny-pocket-denim-jeans/ : 1873, pouch to accommodate a pocket watch.
Claim map: made to protect a pocket watch (1,3,4); 1870s workers carried one (1,4,5); loose watch could break (3,4: protection); Levi's small front pocket (1,2); beat the second back pocket by decades (1,2: 1870s vs 1901). Gag: the lonely coin. 1873 vs 1879 disputed: we say 'the eighteen seventies'."""
import json, os, sys
SCRIPT = [
 ('hook', ['That tiny jeans pocket', 'was made to protect a pocket watch.']),
 ('b1',   ['You see, in the eighteen seventies,', 'many workers carried one.']),
 ('b2',   ['Loose in a big pocket,', 'a watch could easily break.']),
 ('b3',   ["So Levi's gave it", 'a snug home up front.']),
 ('b4',   ['That little pocket', 'beat the second back pocket by decades.']),
 ('b5',   ['Now it mostly guards', 'one very lonely coin.']),
 ('end',  ['The watches left.', 'The pocket stayed.']),
]
GAP = 0.28
GAPS = {'hook': .32}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
