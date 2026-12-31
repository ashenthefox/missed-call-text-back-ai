"""Own original authored scripts, using rough spoken-text extraction; not source creator imitation."""
from pathlib import Path
from collections import Counter,defaultdict
import re,json,hashlib
p=Path(__file__).resolve().parent
s=json.loads((p/'SLATE_CURRENT_SOURCE_AND_SCRIPT_STATUS_V3.json').read_text())
data=[]
for r in s['titles_and_current_evidence']:
 f=p/(r['script_or_director_plan']if r['order']!=1 else '43_FLAGSHIP_ORIGINAL_SERIOUS_VO_SCRIPT_V2_CONDITIONAL.md')
 t=f.read_text();spoken=[]
 if r['order']==1:
  for section in t.split('### ')[1:]:
   section=section.split('## Scope gate')[0]
   lines=section.splitlines()[1:]
   spoken.extend(l for l in lines if l.strip()and not l.startswith('['))
 elif r['order']==2:
  spoken=re.findall('“([^”]+)”',t)
 elif 3<=r['order']<=8:
  spoken=[x.strip('“”')for x in re.findall(r'(?m)^(?:ASHEN|VALE|ROOK|FERN|ALYSS|HALASTAIR|NARRATOR):\s*(.*)$',t)]
  if not spoken:spoken=re.findall('“([^”]+)”',t)
 else:
  spoken=re.findall(r'(?m)^\*\*Narration:\*\*\s*(.*)$',t)
 tokens=re.findall(r"[a-z]+(?:'[a-z]+)?", ' '.join(spoken).lower().replace('’',"'"))
 if not tokens:continue
 data.append({'order':r['order'],'title':r['exact_owner_title'],'source':str(f.relative_to(p)),'approx_extracted_words':len(tokens),'sentence_line_count':len(spoken),'first_25_tokens':' '.join(tokens[:25]),'i_count':tokens.count('i'),'we_count':tokens.count('we'),'questions':sum(x.count('?')for x in spoken),'phrases':Counter(' '.join(tokens[i:i+3])for i in range(len(tokens)-2))})
ng=defaultdict(set);freq=Counter()
for r in data:
 for a,b in r['phrases'].items():
  ng[a].add(r['order']);freq[a]+=b
repeat=[{'phrase':k,'distinct_original_titles':len(v),'total_occurrences':freq[k],'orders':sorted(v)}for k,v in ng.items()if len(v)>=4]
repeat.sort(key=lambda r:(-r['distinct_original_titles'],-r['total_occurrences'],r['phrase']))
for r in data:r.pop('phrases')
o={'scope':'Rough extract of user-owned original conditional voice/script text; format differs (sequel only explicit quotes). Not actual recorded voice, not authoritative word counts, no source copied. Repeated generic phrases are not necessarily a defect; inspect meaningful motifs vs involuntary redundancy.','original_sources':data,'repeated_three_words_across_at_least_four_titles':repeat[:40]}
(p/'ORIGINAL_SERIES_LANGUAGE_QA_RECEIPT.json').write_text(json.dumps(o,indent=2));print(json.dumps({'counts':[(r['order'],r['approx_extracted_words'],r['i_count'])for r in data],'common':repeat[:18]},indent=2))
