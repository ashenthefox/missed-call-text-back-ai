"""Explicit newer-guide structural/timing preflight. No auto-fallback or production approval."""
import argparse,re,json,pathlib,sys
a=argparse.ArgumentParser()
a.add_argument('script',type=pathlib.Path);a.add_argument('--words-json',type=pathlib.Path,required=True);a.add_argument('--duration',type=float,required=True);a.add_argument('--history-jobs',type=pathlib.Path,required=True);args=a.parse_args()
text=args.script.read_text(encoding='utf8').strip()
sent=[x.strip() for x in re.split(r'(?<=[.!?])\s+',text) if x.strip()]
tok=lambda s:re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?",s.casefold())
words=tok(text);hook=tok(sent[0]);timing=json.load(args.words_json.open());checks={}
def test(n,v,detail):checks[n]={'result':'PASS' if v else 'FAIL','detail':detail}
test('words',45<=len(words)<=70,len(words));test('hook_words',len(hook)<=8,len(hook))
test('structure',len(sent)>=3 and not sent[-1].endswith('?'),len(sent))
test('no_CTA',not re.search(r'\b(?:in this town|subscribe|follow (?:me|us|for more)|like and|comment below|watch till|part 2)\b',text,re.I),None)
numbers=re.findall(r'\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|\d+)\b',text,re.I)
test('hard_number',bool(numbers),numbers)
toks=[w for r in timing for w in tok(r['w'])]
test('script_alignment',toks==words,{'script':len(words),'aligned':len(toks)})
if toks==words:
 hookend=float(timing[len(hook)-1]['e']);test('hook_end',hookend<=2,hookend)
 test('speech_rate',len(words)/args.duration>=2.9,len(words)/args.duration)
 gaps=[float(y['s'])-float(x['e']) for x,y in zip(timing,timing[1:])]
 test('max_gap',max(gaps)<=1.0,max(gaps))
 tail=args.duration-float(timing[-1]['e']);test('tail',0<=tail<=.4,tail)
else:
 for n in ['hook_end','speech_rate','max_gap','tail']:checks[n]={'result':'NOT TESTED','detail':'alignment mismatch'}
def grams(t):
 x=tok(t);return set(zip(x,x[1:],x[2:]))
mine=grams(text);max_overlap=0;worst='';n=0
# Explicit history: prior job scripts only, skip exact current topic by parent name/text similarity.
for p in args.history_jobs.glob('*/2 script.txt'):
 st=p.read_text(encoding='utf8',errors='replace').strip()
 if not st or st==text: continue
 other=grams(st);overlap=len(mine&other)/max(1,len(mine))
 if overlap>.8:continue # version/same concept; not a peer prior topic
 n+=1
 if overlap>max_overlap:worst=p.parent.name;max_overlap=overlap
test('history_3gram',n>0 and max_overlap<.05,{'max_overlap':max_overlap,'worst':worst,'peer_scripts':n})
checks['visual_pivot']={'result':'MANUAL','detail':'actual picture and words must show the promised reveal; no mandatory verbal pivot word'}
print(json.dumps({'checks':checks,'scope':'structure+actual supplied timestamps, not release approval'},indent=2))
sys.exit(0 if all(v['result'] in ('PASS','MANUAL') for v in checks.values()) else 1)
