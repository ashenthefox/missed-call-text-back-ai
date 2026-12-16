"""HYBRID FACT SHORT 1: The first computer bug was a real bug (Harvard Mark II moth, 9 Sep 1947; 'bug' already engineering slang: Edison 1878).
Sources: Smithsonian NMAH log book object; JSTOR Daily 'The bug in the computer bug story'; Computer History Museum 'This day in history, Sept 9'; IEEE Spectrum 'Did you know Edison coined the term bug'; Computerworld. Each phrase = one camera."""
import json, os, sys
SCRIPT = [
 ('hook', ['The first computer bug', 'was a real bug.']),
 ('a1',   ['September, nineteen forty-seven.', "Harvard's giant Mark Two computer", 'kept failing.']),
 ('a2',   ['Engineers traced the fault', 'to relay seventy.']),
 ('a3',   ['Inside the relay:', 'a moth.']),
 ('a4',   ['They pulled it out', 'and taped it into the logbook.']),
 ('a5',   ['Then they wrote,', 'first actual case', 'of bug being found.']),
 ('a6',   ['Actual?', 'Because engineers', 'already called faults bugs.']),
 ('a7',   ['Thomas Edison used the word', 'back in eighteen seventy-eight.']),
 ('a8',   ['So the moth', "didn't invent the word.", 'It made the joke real.']),
 ('a9',   ['The page is now kept', 'by the Smithsonian.']),
 ('end',  ['So next time your code breaks,', 'at least it', "probably isn't a moth."]),
]
GAP = 0.30
GAPS = {'hook': .40, 'a1': .30, 'a2': .25, 'a3': .35, 'a4': .30, 'a5': .30, 'a6': .30, 'a7': .30, 'a8': .30, 'a9': .30, 'end': .30}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    L = [dict(id=i, text=' '.join(p), gap=GAPS.get(i, GAP), phrases=p) for i, p in SCRIPT]
    json.dump(L, open(os.path.join(out, 'lines.json'), 'w'), indent=1)
    n = sum(len(x['text'].split()) for x in L); ph = sum(len(p) for _, p in SCRIPT)
    print(len(L), 'lines', n, 'words', ph, 'phrases; est sec @3.6w/s+gaps', round(n / 3.6 + ph * .3, 1))
