"""In this town, the mayor farts on every new player.  Original story, new slot order. Each phrase = one camera."""
import json, os, sys
SCRIPT = [
 ('hook',  ['In this town,', 'the mayor farts', 'on every new player.']),
 ('g1',    ['Everyone wears a clothespin', 'on their nose.']),
 ('g2',    ['The welcome mat', 'is a gas alarm.']),
 ('g3',    ['There are no walls and no guards,', 'yet no zombie has come', 'in sixty-three years.']),
 ('rule',  ['The law says new players', 'must stand still and take it.']),
 ('arr',   ['I arrived with one bed', 'and zero warnings.']),
 ('brk',   ['The mayor lifted his coat.', 'I ran.']),
 ('chase', ['He chased me through the bakery.', 'I hid in a barrel.', 'He farted on the barrel.']),
 ('lunch', ['At lunch,', 'everyone moved to the other table.']),
 ('night', ['That night I slept in a hay pile.', 'Something groaned in the dark.']),
 ('clue',  ['A zombie.', 'The first one in sixty-three years.']),
 ('mabel', ['On the third night,', 'Mabel the beekeeper washed at the well.', 'Her bees came back alone.']),
 ('sniff', ['In the morning,', 'the whole town sniffed me.', 'Someone whispered,', 'he smells like nothing.']),
 ('may',   ['I asked the mayor what was going on.', 'Stand still, he said.', 'It is tradition.']),
 ('mid',   ['Near midnight,', 'the zombies marched in.']),
 ('wall',  ['They reached the crowd and gagged.', 'Then they turned around.']),
 ('only',  ['Then they looked at me.', 'I was the only one', 'who smelled like nothing.']),
 ('reveal',['The smell', 'was the wall.']),
 ('motive',['The mayor was not being rude.', 'He was protecting me.']),
 ('fix',   ['So I stood still.', 'He took a deep breath.']),
 ('res',   ['The zombies ran for their lives.', 'Mabel climbed out of the well', 'and hugged me.', 'She gagged, but she hugged me.']),
 ('epi',   ['The next morning,', 'a new player arrived.', 'It was a creeper.']),
 ('may2',  ['The mayor lifted his coat.', 'Candles are banned', 'for a reason.']),
 ('cta',   ['Like, subscribe,', 'and keep a window open.']),
]
GAP = 0.34
GAPS = {'hook': .45, 'g1': .25, 'g2': .25, 'g3': .3, 'rule': .4, 'arr': .3, 'brk': .35, 'chase': .3, 'lunch': .35, 'night': .45, 'clue': .5, 'mabel': .5, 'sniff': .4, 'may': .4, 'mid': .5, 'wall': .4, 'only': .5, 'reveal': .6, 'motive': .45, 'fix': .45, 'res': .3, 'epi': .4, 'may2': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.6w/s+gaps', round(n / 3.6 + ph * .3, 1))
