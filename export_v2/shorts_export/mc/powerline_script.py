"""SHOEBILLY SHORT (slot 2, 2026-12-17): why do power lines have orange balls? Street Object Secrets #2.
Sources (pages opened 2026-12-17; every spoken claim is in at least 2):
(1) Snopes 'Red Balls on Power Lines: Why Are They Up There?' https://www.snopes.com/articles/388945/red-balls-power-lines/ : visibility/marker balls help pilots of airplanes and helicopters see lines; used at mountain passes, deep valleys, freeway crossings, airports; FAA calls for aviation orange, white or yellow; at least 36 in (91 cm) across on extensive wires over canyons, lakes or rivers.
(2) Mental Floss 'colored balls power lines reason' https://www.mentalfloss.com/culture/design/colored-balls-power-lines-reason : makes lines easier for low-flying aircraft to see; FAA Advisory Circular 70/7460-1L; at least 36 in across on wires crossing canyons, lakes, rivers; fewer than four balls all aviation orange, otherwise alternate orange/white/yellow; installation sometimes from a helicopter.
(3) Popular Science 'What are those orange balls on some power lines?' https://www.popsci.com/technology/what-are-those-orange-balls-on-some-power-lines/ : spherical aviation markers help pilots, especially low-flying aircraft and helicopters, see power lines; used near rivers, valleys, airports; orange most common because it stands out against sky; crews often work from helicopters clamping two halves round the wire.
Claim map: thin wire hard for low pilots to see (1,2,3); balls at least three feet wide over canyons, rivers and lakes (1,2); orange/white/yellow (1,2); helicopter installation (2,3).
Search phrase (Google suggest 2026-12-17 'why do power lines have'): 'why do power lines have balls on them', 'why do power lines have colored balls on them'."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why do power lines', 'have balls on them?']),
 ('b1',   ['Well, if you flew low,', 'a thin wire is nearly invisible.']),
 ('b2',   ['So crews hang balls,', 'at least three feet wide,', 'over canyons, rivers and lakes.']),
 ('b3',   ['Aviation rules pick', 'orange, white or yellow.']),
 ('b4',   ['Crews often fit them', 'from helicopters.']),
 ('b5',   ['Secret two done.', 'Next, storm drains.']),
 ('end',  ['Visible wires mean safe skies,', 'and that is why those balls hang there.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
