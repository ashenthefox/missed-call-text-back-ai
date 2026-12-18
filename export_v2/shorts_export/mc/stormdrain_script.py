"""SHOEBILLY SHORT (slot 1, 2026-12-18): why do storm drain grates look like that? Street Object Secrets #3.
Sources (all opened 2026-12-18; every spoken claim is in at least 2):
(1) TxDOT Roadway Design Manual 18.3.9 'Drainage Considerations' https://www.txdot.gov/manuals/des/rdw/chapter-18-bicycle-facilities-/18-3-elements-of-design.html : 'Align grate openings perpendicular to the bicyclists direction of travel'; grates smooth and flush; gap between grate and frame 0.5 in or less.
(2) Greater Greater Washington 'Parallel stormwater grates can endanger cyclists' https://ggwash.org/view/67323/see-some-stormwater-grates-that-could-endanger-cyclists-let-dc-water-know : a wheel caught in a grate brings a bicycle to an immediate halt; grates oriented in the direction of traffic are dangerous; FHWA: bars perpendicular to travel, or if bars run with travel, crossbars up to 6 in apart; DDOT stricter.
(3) FHWA Bicycle-Safe Grate Inlets Design Manual (ROSAP) https://rosap.ntl.bts.gov/view/dot/75082 : three bicycle-safe grates (parallel bar with transverse rods, parallel bar with transverse spacers, curved vane) best overall in safety, hydraulic efficiency and debris handling.
(4) BikePortland 'Activist exposes gap in safety of storm drains' https://bikeportland.org/2012/04/19/activist-exposes-gap-in-safety-of-citys-storm-drains-70598 : Oregon law ORS 810.150 requires drains designed so bicycle traffic can pass safely.
Claim map: parallel bars can trap a bike wheel (2; 4 by law's purpose); turn openings across the path (1,2); crossbars/rods across the gaps on parallel-bar grates (2,3); still drains water and is bike-safe (3; 1 'bicycle friendly drainage grates').
Tease (not a claim): train tracks sit on rocks (Mental Floss/Gizmodo, queued).
Search phrase check 2026-12-18 (Google/YouTube suggest): 'why do storm drains' -> 'steam', 'back up'; 'why are storm drains dangerous'; exact phrase has no suggest, title uses the topic words."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why do storm drain grates', 'look like that?']),
 ('b1',   ['Well, bars running along the road', 'can trap a bike wheel.']),
 ('b2',   ['So engineers turn the bars sideways,', 'across your path.']),
 ('b3',   ['Or add rods across the gaps.']),
 ('b4',   ['Water still drains,', 'and your wheel rolls on.']),
 ('b5',   ['Secret three done.', 'Next, why train tracks sit on rocks.']),
 ('end',  ['Bars across the road,', 'and that is why they look like that.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
