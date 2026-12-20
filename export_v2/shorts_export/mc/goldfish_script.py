"""ASHEN FLAGSHIP #1 (2026-12-20): Ashen Thought Goldfish Forget In 3 Seconds. He Was Wrong.
Sources (both pages opened 2026-12-20; every spoken claim is in them):
(1) Live Science 'Do goldfish really have a 3-second memory?' https://livescience.com/goldfish-memory.html : the 3-second memory is a 'complete myth' (Culum Brown, Macquarie University: the claimed figure is 2 s in some places, 10 in others);
    goldfish learned to push a red paddle for food and not a blue one, and kept the preference after the experiment ended; memories span weeks, months and even years.
(2) Discover Wildlife 'Do goldfish really only have a 3 second memory?' https://www.discoverwildlife.com/fish/goldfish-memory : goldfish 'can retain memories for at least three months'; Plymouth University fish learned to push a lever for food.
(3) ScienceBlog https://scienceblog.com/goldfish-memory-myth-months-levers-colours/ : odour discrimination retained for at least three months when retested (supporting only).
Spoken claims: myth = three seconds (hook, Ashen's wrong claim); learned red paddle for food, not blue (1)+(2-style lever); at least three months (2),(3). The gag lines are fiction about the fox, not facts.
Rule 91 T25: no 'Next:' tease; the last line returns to the frame-0 face (loop)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Ashen says goldfish forget', 'everything in three seconds.']),
 ('b1',   ['Well, wrong.', 'They learned to push the red paddle for food,', 'not blue.']),
 ('b2',   ['They can remember things', 'for at least three months.']),
 ('b3',   ['The goldfish remembers the paddle.', 'Ashen forgot where he put it.']),
 ('end',  ['Ashen was wrong.']),
]
GAP = 0.30
GAPS = {'hook': .70, 'b1': .50, 'b2': 1.30, 'b3': .80, 'end': .2}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
