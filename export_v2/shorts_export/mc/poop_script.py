"""In this town, nobody has blinked in 100 years.  Gelo template, original story. Each phrase = one camera."""
import json, os, sys
SCRIPT = [
 ('hook',  ['In this town,', 'nobody can poop.']),
 ('g1',    ['Toilets are museum exhibits.']),
 ('g2',    ['Everyone walks with crossed legs.']),
 ('g3',    ['A scoreboard counts the days since the last flush.']),
 ('g4',    ['Even the dog holds it.']),
 ('g5',    ['Bushes have security guards.']),
 ('g6',    ['Flushing needs a permit.']),
 ('they',  ['They say if anyone poops,', 'the Gurgler wakes up.']),
 ('moved', ['We moved in on a Monday', 'and nobody told us the rule.']),
 ('broke', ['I ate a bad taco', 'and I went.']),
 ('crowd', ['Nothing happened.', 'But a man fainted.', "A woman covered her baby's nose."]),
 ('school',['At school,', 'nobody sat near me.', 'They called me Stinky.']),
 ('omen',  ['Something felt off.', 'Every night, something gurgled under my floor.', 'And every morning, the pipes were louder.']),
 ('thu',   ['On Thursday,', 'Pip the baker laughed', 'too hard.']),
 ('step',  ['The ground shook.', 'A giant hand burst out', 'and grabbed him.']),
 ('ult',   ['The town surrounded me.', 'Since you came,', 'the pipes are louder.', 'Tonight, come to the square.', 'Alone.']),
 ('mid',   ['At midnight,', 'the square split open.']),
 ('real',  ['It was huge.', 'Taller than the town hall.', 'It reached for me.', 'I flinched.']),
 ('reveal',['Then I got it.', 'The gurgling was a cry for help.', 'It was never angry.', 'It was constipated too.']),
 ('fix',   ['So I told the town to help.', 'Everyone pushed.', 'Together.']),
 ('plop',  ['And out came', 'the biggest poop in history.']),
 ('fin',   ['The Gurgler sighed,', 'put Pip down,', 'and waved.']),
 ('epi',   ['Toilets became public.', 'Grandma still prefers bushes.']),
 ('mayor', ['And the mayor?', 'He had a private bathroom', 'the whole time.']),
 ('cta',   ['Like and subscribe.', 'Or hold it.']),
]
GAP = 0.38
GAPS = {'hook': .45, 'g1': .3, 'g2': .3, 'g3': .3, 'g4': .3, 'g5': .3, 'g6': .3, 'they': .5, 'moved': .35, 'broke': .4, 'crowd': .4, 'school': .45, 'omen': .5, 'thu': .35, 'step': .4, 'ult': .5, 'mid': .55, 'real': .35, 'reveal': .55, 'fix': .35, 'plop': .45, 'fin': .3, 'epi': .3, 'mayor': .5, 'cta': .2}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.7w/s+gaps', round(n / 3.7 + ph * .3, 1))
