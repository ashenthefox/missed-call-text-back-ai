"""In this town, nobody can say anything but skibidi.  Gelo template, original story. Each phrase = one camera."""
import json, os, sys
SCRIPT = [
 ('hook',  ['In this town,', 'nobody can say anything but skibidi.']),
 ('g1',    ['Hello is skibidi. So is goodbye.']),
 ('g2',    ['Even arguments are just skibidi.']),
 ('g3',    ['A scoreboard counts the days since the last real word.']),
 ('g4',    ['Even the dog barks skibidi.']),
 ('g5',    ['The dictionary has security guards.']),
 ('g6',    ['Speaking needs a permit.']),
 ('they',  ['They say if anyone says a real word,', 'the Shusher wakes up.']),
 ('moved', ['We moved in on a Monday', 'and nobody told us the rule.']),
 ('broke', ['I stubbed my toe', 'and said a real word.']),
 ('crowd', ['Nothing happened.', 'But a man fainted.', "A woman covered her baby's ears."]),
 ('school',['At school,', 'nobody sat near me.', 'They called me Dictionary.']),
 ('omen',  ['Something felt off.', 'Every night, something whispered under my floor.', 'And every morning, the whispers were louder.']),
 ('thu',   ['On Thursday,', 'Pip the baker', 'said bread.']),
 ('step',  ['The ground shook.', 'A giant hand burst out', 'and grabbed him.']),
 ('ult',   ['The town surrounded me.', 'Since you spoke,', 'the whispers are louder.', 'Tonight, come to the square.', 'Alone.']),
 ('mid',   ['At midnight,', 'the square split open.']),
 ('real',  ['It was huge.', 'Taller than the town hall.', 'It reached for me.', 'I flinched.']),
 ('reveal',['Then I got it.', 'The whispers were a cry for help.', 'It was never angry.', 'It was just lonely.']),
 ('fix',   ['So I said hello.', 'Everyone said hello.', 'Together.']),
 ('plop',  ['And the giant', 'said hello back.']),
 ('fin',   ['The Shusher smiled,', 'put Pip down,', 'and waved.']),
 ('epi',   ['Everyone could talk again.', 'Nobody had anything to say.']),
 ('mayor', ['And the mayor?', 'He said no comment', 'the whole time.']),
 ('cta',   ['Like and subscribe.', 'Or skibidi.']),
]
GAP = 0.38
GAPS = {'hook': .45, 'g1': .3, 'g2': .3, 'g3': .3, 'g4': .3, 'g5': .3, 'g6': .3, 'they': .5, 'moved': .35, 'broke': .4, 'crowd': .4, 'school': .45, 'omen': .5, 'thu': .35, 'step': .4, 'ult': .5, 'mid': .55, 'real': .35, 'reveal': .55, 'fix': .35, 'plop': .45, 'fin': .3, 'epi': .3, 'mayor': .5, 'cta': .2}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.7w/s+gaps', round(n / 3.7 + ph * .3, 1))
