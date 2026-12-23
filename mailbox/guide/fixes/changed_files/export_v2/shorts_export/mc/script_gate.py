"""SCRIPT GATE v4 (2026-12-23). Defaults now match STRATEGY_V2: 42-80 words, hook 5-18, no forced pivot word (it put "Well," second in 13 of 22 scripts), stock phrases banned.
GATE_CLASSIC=1 brings the v3 numbers back.
Old text: SCRIPT GATE v3 (Zach-derived). usage: python3 script_gate.py <script_module>   (module must define SCRIPT = [(id, [phrases])])
Hard checks: 80-95 words, hook 11-18 words, pivot sentence (2nd) starts But/You see/Well/Now/Then and lands at 5-7 s (est 2.8-3.2 wps),
no CTA / 'in this town', 3-gram overlap <5% vs earlier scripts, no more than one digit-number cluster per sentence, last line is not a question/CTA."""
import sys, re, importlib, glob, os
sys.path.insert(0, '/home/claude/export_v2/shorts_export/mc')
S = importlib.import_module(sys.argv[1]); name = sys.argv[1]
sents = [' '.join(p) for _, p in S.SCRIPT]; words = ' '.join(sents).split(); ok = True
def chk(c, msg):
    global ok
    print(('PASS ' if c else 'FAIL ') + msg); ok = ok and c
L24 = os.environ.get('GATE_LEN') == '24'  # 2026-12-16 compare report: ~24 s target, 27 s cap -> 58-80 words, hook 5-18 words
OLD = os.environ.get('GATE_CLASSIC') == '1'
lo, hi = ((58, 80) if L24 else (80, 95)) if OLD else (42, 80); hlo = 5 if (L24 or not OLD) else 11
if os.environ.get('GATE_WORDS'): lo, hi = (int(x) for x in os.environ['GATE_WORDS'].split('-'))
if os.environ.get('GATE_HOOK'): hlo = int(os.environ['GATE_HOOK'].split('-')[0])
chk(lo <= len(words) <= hi, f'words {len(words)} ({lo}-{hi})')
hook = len(sents[0].split()); chk(hlo <= hook <= 18, f'hook {hook} words ({hlo}-18)')
if OLD: chk(re.match(r"(but|you see|well|now|then|so)\b", sents[1].lower()) is not None, f'pivot sentence starts with a pivot word: "{sents[1]}"')
else: chk(re.match(r"(well|you see)\b", sents[1].lower()) is None, f'second sentence does not open with the worn-out "Well," / "You see," : "{sents[1]}"')
t_piv = len(sents[0].split()) / 2.9; plo = 1.5 if (L24 or not OLD or os.environ.get('GATE_PIVOT')) else 4.5
chk(plo <= t_piv <= 7.2, f'pivot lands at ~{t_piv:.1f}s ({plo}-7.2)')
txt = ' '.join(sents).lower()
chk(not re.search(r'in this town|subscribe|follow (me|us|for|the channel|this channel)|like and|comment below|watch till|part 2', txt), 'no CTA / banned openers')
chk(not sents[-1].strip().endswith('?'), 'last line is a statement (payoff), not a question')
if not OLD:
    worn = re.findall(r"and that is why|that's why|honestly|secret \w+ done|\bnext[:,]|did you know|believe it or not|fun fact|crazy, right|mind.?blow", txt)
    chk(not worn, f'no stock phrases {sorted(set(worn))}')
    first = [x.lower().split()[0].strip(",.") for x in sents]; chk(max(first.count(w) for w in first) <= 3, 'no more than three sentences start with the same word')
    fact_first = re.findall(r'\b(sixteen|seventeen|eighteen|nineteen|twenty) (hundred|oh|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|twent\w+|thirt\w+|fort\w+|fift\w+|sixt\w+|sevent\w+|eight\w+|ninet\w+)', ' '.join(' '.join(sents).lower().split()[:12])); chk(not fact_first, f'no year in the first 12 words {fact_first}')
nums = [len(re.findall(r'\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|nineteen|\d+)\b', s.lower())) for s in sents]
chk(sum(1 for n in nums if n) >= 1, f'has at least one hard number (sentences with numbers: {sum(1 for n in nums if n)})')
def grams(t):
    w = re.findall(r"[a-z0-9']+", t.lower()); return {tuple(w[i:i + 3]) for i in range(len(w) - 2)}
mine = grams(txt); worst = (0, '')
for f in glob.glob('/home/claude/export_v2/shorts_export/mc/*_script.py') + glob.glob('/home/claude/export_v2/shorts_export/pipeline/*.py'):
    if os.path.basename(f).startswith(name) or 'script_gate' in f: continue
    try: o = grams(open(f).read())
    except Exception: continue
    ov = len(mine & o) / max(1, len(mine))
    if ov > worst[0]: worst = (ov, os.path.basename(f))
chk(worst[0] < .05, f'3-gram overlap {worst[0]*100:.1f}% vs {worst[1]} (<5%)')
print('RESULT:', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
