"""In this town, every lie makes you smaller.  Gelo template, original story. Each phrase = one camera."""
import json, os, sys
SCRIPT = [
 ('hook',  ['In this town,', 'every lie makes you smaller.']),
 ('g1',    ["Say I'm fine,", 'lose an inch.']),
 ('g3',    ['The mayor lied once in 1998.', 'Now he fits in a carrot.']),
 ('g4',    ['Even the dog lied about the cake.', 'Now he is a pebble with ears.']),
 ('g5',    ['Weddings are the tiniest events.']),
 ('g6',    ['Nobody has said nice haircut since 2009.']),
 ('they',  ['They say if anyone shrinks to nothing,', 'the Big Honest wakes up.']),
 ('moved', ['We moved in on a Monday', 'and nobody told us the rule.']),
 ('broke', ['A neighbor made casserole.', 'I said I loved it.']),
 ('crowd', ['I shrank to knee height.', 'A kid called me Shorty.']),
 ('school',['At school, I needed a ladder to reach my desk.']),
 ('omen',  ['Then the whispers started.', 'Tell the truth.']),
 ('thu',   ['Pip the baker', 'said he was not hungry.']),
 ('step',  ['The ground shook.', 'A giant hand grabbed him.']),
 ('ult',   ['You woke it up.', 'Fix it. Tonight.']),
 ('mid',   ['At midnight,', 'the sand split open.']),
 ('real',  ['It was gigantic.', 'It reached for me.']),
 ('reveal',['Then I got it.', 'It was never angry.', 'It just wanted honesty.']),
 ('fix',   ['So I said it.', 'The casserole was disgusting.']),
 ('plop',  ['Then everyone confessed.']),
 ('fin',   ['The Big Honest smiled', 'and gave me a thumbs up.']),
 ('epi',   ['Everyone grew back.', 'Then someone said nice haircut.']),
 ('mayor', ['And the mayor?', 'He said he was fine.', 'And shrank again.']),
 ('cta',   ['Like and subscribe.', 'I promise this is not a lie.']),
]
GAP = 0.34
GAPS = {'hook': .45, 'g1': .25, 'g2': .25, 'g3': .3, 'g4': .3, 'g5': .3, 'g6': .3, 'they': .45, 'moved': .35, 'broke': .4, 'crowd': .35, 'school': .35, 'omen': .45, 'thu': .35, 'step': .35, 'ult': .4, 'mid': .5, 'real': .3, 'reveal': .35, 'fix': .4, 'plop': .3, 'fin': .3, 'epi': .35, 'mayor': .35}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.6w/s+gaps', round(n / 3.6 + ph * .3, 1))
