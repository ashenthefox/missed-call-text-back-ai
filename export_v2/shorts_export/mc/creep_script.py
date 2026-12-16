"""HYBRID FACT SHORT 1: In this town, the scariest monster was a mistake (Creeper began as a mixed-up pig model).
Sources: minecraft.net 'Meet the Creeper' (Jens Bergensten, 2017); Wikipedia 'Creeper (Minecraft)'. Each phrase = one camera."""
import json, os, sys
SCRIPT = [
 ('hook',  ['In this town,', 'the scariest monster', 'was a mistake.']),
 ('g1',    ['It started as a pig.', 'A normal, four-legged pig.', 'Round, pink, and harmless.']),
 ('g3',    ["Then the game's creator", "mixed up the pig's", 'dimensions.']),
 ('g4',    ['The pig stood straight up.', 'Tall.', 'Thin.', 'Wrong.']),
 ('g5',    ['But it still', 'looked right at the player.']),
 ('g5b',   ['He thought that was creepy.']),
 ('g6',    ['He could have deleted it.']),
 ('g7',    ['Instead,', 'he painted it green.']),
 ('g8',    ['Then a friend said,', 'what if it exploded?']),
 ('g9',    ['Boom.', 'The creeper was born.']),
 ('end',   ['So next time one blows up your house,', 'remember:', 'it was supposed to be a pig.']),
]
GAP = 0.30
GAPS = {'hook': .40, 'g1': .25, 'g3': .25, 'g4': .20, 'g5': .30, 'g5b': .35, 'g6': .35, 'g7': .30, 'g8': .30, 'g9': .30, 'end': .30}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.6w/s+gaps', round(n / 3.6 + ph * .3, 1))
