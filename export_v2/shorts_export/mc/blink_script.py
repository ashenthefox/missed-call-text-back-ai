"""In this town, nobody has blinked in 100 years.  Gelo template, original story. Each phrase = one camera."""
import json, os, sys
SCRIPT = [
 ('hook',  ['In this town,', 'nobody has blinked', 'in 100 years.']),
 ('g1',    ['Everyone sleeps with their eyes open.']),
 ('g2',    ['Eye drop fountains on every corner.']),
 ('g3',    ['The town clock counts the days.']),
 ('g4',    ['Even the dog stares at the wall.']),
 ('g5',    ['Weddings are staring contests.']),
 ('g6',    ['Sunglasses need a permit.']),
 ('they',  ['They say if anyone blinks,', 'the Statue takes a step.']),
 ('moved', ['We moved in on a Monday', 'and nobody told us the rule.']),
 ('broke', ['I got something in my eye', 'and blinked.']),
 ('crowd', ['Nothing happened.', 'But a man fainted.', "A woman held her baby's eyes open."]),
 ('school',['At school,', 'nobody sat near me.', 'They called me Blinky.']),
 ('omen',  ['Something felt off.', 'Every night, someone sniffled on the hill.', 'And every morning, the Statue was closer.']),
 ('thu',   ['On Thursday,', 'Pip the baker sneezed.', 'And blinked.']),
 ('step',  ['The ground shook.', 'A giant foot came down', 'right on him.']),
 ('ult',   ['The town surrounded me.', 'Since you came,', 'the Statue is closer.', 'Tonight, blink in the square.', 'Alone.']),
 ('mid',   ['At midnight,', 'the hill stood up.']),
 ('real',  ['It was huge.', 'Taller than the town hall.', 'It reached for me.', 'I blinked.']),
 ('reveal',['Then I got it.', 'It only moved when nobody looked.', 'It was never hunting us.', 'It was shy.']),
 ('fix',   ['So I told the town to blink.', 'All at once.', 'A hundred years of tears.']),
 ('fin',   ['The Statue stepped in,', 'set Pip down,', 'and waved.']),
 ('epi',   ['Kids learned eyelids exist.', 'Grandma learned she hated eye drops.']),
 ('mayor', ['And the mayor?', 'He blinked the whole time,', 'behind his sunglasses.']),
 ('cta',   ['Like and subscribe.', 'Or blink.']),
]
GAP = 0.38
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAP, phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.7w/s+gaps', round(n / 3.7 + ph * .3, 1))
