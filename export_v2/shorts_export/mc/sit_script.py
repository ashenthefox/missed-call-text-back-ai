"""Original story on the Gelo engine: 'In this town, nobody has sat down in 100 years.'  Each line = phrases; one camera per phrase."""
import json, os, sys
SCRIPT = [
 ('hook',   ['In this town,', 'nobody has sat down', 'in 100 years.']),
 ('g1',     ['Lunch is eaten standing.']),
 ('g2',     ['Class is taught standing.']),
 ('g3',     ['Weddings are four hours of standing.']),
 ('g4',     ['Benches are just for decoration.']),
 ('g5',     ['Grandma knits on one leg.']),
 ('g6',     ["The mayor's throne is a standing desk."]),
 ('g7',     ['Chairs are sold as art.']),
 ('they',   ['They say if you sit,', 'something enormous sits down next to you.']),
 ('moved',  ['We moved in on a Monday', 'and nobody told us the rule.']),
 ('broke',  ['I got tired', 'and sat on a bench.']),
 ('crowd',  ['Nothing happened.', 'But a man fainted.', "A woman covered her baby's eyes."]),
 ('school', ['At school,', 'they put my desk in the hallway.', 'Alone.', 'They called me Sitty.']),
 ('night',  ['Something felt off.', 'At night, the whole town sighed, super low.']),
 ('thu',    ['On Thursday, Gus the farmer', 'sat on his hay.']),
 ('lock',   ['He ran into his barn', 'and locked the door. For good.']),
 ('ult',    ['The town surrounded me.', 'Since you came, the ground is angry.', 'Tonight, sit in the square.', 'Alone.']),
 ('mid',    ['At midnight, the ground shook,', 'and the iron house opened.']),
 ('real',   ['It was the Iron Golem.', 'Taller than the town hall.', 'He looked at me,', 'then at the bench.']),
 ('reveal', ['Then I got it.', 'He had been standing for 100 years.', 'Waiting for someone to sit first.']),
 ('sat',    ['So I sat. He sat.', 'The whole town felt it.']),
 ('open',   ['And the town sighed for the first time in a century.', 'Gus came out of his barn,', 'crying.']),
 ('end1',   ['Kids learned chairs exist.', 'Grandma learned she hated standing.']),
 ('mayor',  ['And the mayor?', "He'd had a secret recliner", 'the whole time.']),
 ('cta',    ['Like and subscribe. Or stand there.']),
]
GAP = 0.38
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAP, phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); print(len(L), 'lines', n, 'words', sum(len(p) for _, p in SCRIPT), 'phrases(=cams)')
