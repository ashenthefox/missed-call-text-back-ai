"""TREND-FACT SHORT: why real ice caves glow blue (tie-in: Minecraft Deep Freeze ice caves, Dec 8 2026). Each phrase = one camera.
Sources: USGS 'Why is glacier ice blue'; WHOI 'Why is glacier ice blue'; Alaska Science Forum 'Blue snow and ice'; Wikipedia/salzburg.info Eisriesenwelt (42 km, first ~1 km ice); Petzl/bustravel.is Iceland glacier caves last one winter."""
import json, os, sys
SCRIPT = [
 ('hook', ['Blue.', 'Real ice caves glow blue,', 'and nobody painted them.']),
 ('b1',   ['Minecraft just added ice caves,', 'but the real ones', 'have a better secret.']),
 ('b2',   ['Snow is white', 'because it is full of tiny air bubbles', 'that bounce every color back at you.']),
 ('b3',   ['In a glacier,', 'the weight of new snow', 'squeezes those bubbles out.']),
 ('b4',   ['Now light travels deep into the ice,', 'and the ice soaks up', 'the red end of the rainbow.']),
 ('b5',   ['Only blue', 'makes it back to your eyes.']),
 ('b6',   ['The biggest ice cave on Earth,', 'in Austria,', 'stretches forty two kilometers,', 'but only the first kilometer is ice.']),
 ('b7',   ['And in Iceland,', 'glacier caves usually last', 'just one winter.']),
 ('end',  ['That is why', 'real ice caves', 'glow']),
]
GAP = 0.30
GAPS = {'hook': .35, 'b1': .30, 'b2': .30, 'b3': .30, 'b4': .30, 'b5': .30, 'b6': .30, 'b7': .30, 'end': .30}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.6w/s+gaps', round(n / 3.6 + ph * .3, 1))
