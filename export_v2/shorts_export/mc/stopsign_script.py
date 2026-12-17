"""SHOEBILLY SHORT (slot 1, 2026-12-17): why are stop signs octagons? Street Object Secrets #1.
Sources (each claim checked in 3 pages, all opened 2026-12-17):
(1) 99% Invisible, 'Red, White & Sometimes Blue: How Safety Shaped the Octagonal Stop Sign' https://99percentinvisible.org/article/red-white-sometimes-blue-how-safety-shaped-the-octagonal-stop-sign/ : 1923 Mississippi Valley Association of State Highway Departments formalized the octagon; rule 'the more sides a sign has, the higher the danger level it invokes'; circle (infinite sides) for railroad crossings; octagon second-highest; diamond warnings; rectangle info.
(2) FHWA MUTCD history https://mutcd.fhwa.dot.gov/kno-history.htm : early-1920s report classed shapes by danger level, 'The octagon advised of the next level of danger - the need to STOP for intersections'; 1923 Mississippi Valley report.
(3) Mental Floss 'Why do stop signs have eight sides' https://www.mentalfloss.com/transportation/roads/why-do-stop-signs-have-eight-sides : 1923 suggestion; 'The more sides a sign has, the more dangerous the upcoming stretch of road is'; circle = riskiest e.g. railroad crossings; octagon = second most perilous e.g. intersections; diamond lesser; rectangle informational.
Search phrase (Google/YouTube suggest 2026-12-17): 'why are stop signs octagons' / 'why stop signs are octagons'."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why are stop signs', 'octagons?']),
 ('b1',   ['Well, in nineteen twenty-three', 'engineers decided:', 'more sides means more danger.']),
 ('b2',   ['A circle, with endless sides,', 'marked railroad crossings.']),
 ('b3',   ['Eight sides meant the next worst danger:', 'your intersection.']),
 ('b4',   ['Diamonds warned of lesser trouble,', 'and rectangles just informed.']),
 ('b5',   ['Secret one done.', 'Next, orange balls on power lines.']),
 ('end',  ['Danger has eight sides,', 'and that is why stop signs are octagons.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
