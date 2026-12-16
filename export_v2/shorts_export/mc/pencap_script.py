"""SHOEBILLY SHORT (slot 2, 2026-12-16): why pen caps have a tiny hole.
Sources (each number checked in 2+): ISO 11540 clause 3.3 'minimum air flow of 8 l/min at max pressure drop 1,33 kPa', clause 1 'children up to the age of 14' (SIS preview of ISO 11540:2014 https://www.sis.se/api/document/preview/917128/ ; iTeh ISO 11540:2021 catalog page; Lion Paper QC checklist 8 L/min at 1.33 kPa);
cap can lodge below the larynx and block the trachea (ISO 11540:2014 introduction, ANSI preview); hole = choking safety measure, Bic vented caps comply with ISO 11540 (Snopes fact check 'True' via Yahoo; Gear Patrol; Reader's Digest)."""
import json, os, sys
SCRIPT = [
 ('hook', ['Why do pen caps', 'have a tiny hole?']),
 ('b1',   ['Well, if a child inhales the cap,', 'it can block the windpipe,', 'so the hole lets air keep flowing.']),
 ('b2',   ['A safety standard says a cap must pass', 'eight liters of air every minute.']),
 ('b3',   ['It covers any pen that kids', 'up to fourteen might use.']),
 ('b4',   ['Bic says the hole also lets air', 'move around the pen tip.']),
 ('end',  ['So the hole in your pen cap', 'is there to keep a breath going.']),
]
GAP = 0.30
GAPS = {'hook': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec', round(n / 2.8 + ph * .2, 1))
