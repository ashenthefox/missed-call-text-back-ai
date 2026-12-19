"""SHOEBILLY SHORT (slot 1, 2026-12-19): why are train tracks built on rocks? Street Object Secrets #4.
Sources (all opened 2026-12-19; every spoken claim is in at least 2):
(1) Mental Floss 'Why Are Train Tracks Built on Rocks?' https://www.mentalfloss.com/transportation/trains/why-train-tracks-are-built-on-rocks : ballast evenly spreads the pressure and weight of a passing train, keeps rails and ties from warping/misaligning; drains rain so water does not weaken ties; discourages plants (blocks sunlight); must be 'sharp' (angular stones lock together, smooth ones slide); needs replacing more often than any other track part.
(2) Gizmodo 'Why you always see crushed stones alongside railroad tracks' https://gizmodo.com/why-you-always-see-crushed-stones-alongside-railroad-tr-1404579779 : purpose is to hold the ties (and so the rails) in place; distributes the ties' load across the foundation; crushed stone with sharp edges; lets rain and snow drain; inhibits weeds and vegetation.
(3) Interesting Engineering 'Why are the sides of railroad tracks always littered with crushed stones' https://interestingengineering.com/innovation/why-are-the-sides-of-railroad-tracks-always-littered-with-crushed-stones : holds ties in position; helps transfer the load to the foundation; drainage system; weeds/plants from underneath.
Claim map: ties sink/shift without ballast (1 'misaligning', 2 'hold ties in place', 3 'holds ties'); rocks spread the weight (1,2,3); sharp edges lock together (1 angular lock, 2 sharp edges); rain drains through (1,2,3); weeds kept out (1,2). Gag (stake only): 'a pile of rocks running a railway'. No numbers spoken.
Tease (not a claim): bridge expansion gaps (next, queued).
Search phrase: 'Why Are Train Tracks Built on Rocks?' is the title wording of Mental Floss, Ground News and 1885 Train Depot pages (search results 2026-12-19); autocomplete tool not reachable in this run, demand UNKNOWN."""
import json, os, sys
SCRIPT = [
 ('hook', ['Loose rocks hold up', 'this whole train.']),
 ('b1',   ['Well, that sounds terrible.', 'Take them away,', 'and the ties sink.']),
 ('b2',   ['The rocks spread the weight', 'across the ground.']),
 ('b3',   ['Sharp edges lock together,', 'so nothing slides.']),
 ('b4',   ['Rain drains through,', 'and weeds stay out.']),
 ('b5',   ['Honestly, a pile of rocks running a railway.', 'Secret four done.', 'Next, why bridges have gaps.']),
 ('end',  ['Sharp rocks,', 'and that is why tracks sit on them.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
