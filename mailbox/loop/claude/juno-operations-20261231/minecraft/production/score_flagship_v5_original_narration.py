"""Structural checks on own unrecorded alternate narration, no actual timing."""
from pathlib import Path
import hashlib,re,json
p=Path(__file__).resolve().parent;f=p/'79_FLAGSHIP_ORIGINAL_NARRATION_ALTERNATIVE_V5_SCOPE_AND_AGENCY.md';txt=f.read_text()
body=txt.split('### 1. First answer')[1].split('### Conditional production notes')[0]
sections=re.split(r'^### \d+\. .*$',body,flags=re.M);sections[0]=sections[0].split('\n',1)[1]
assert len(sections)==8
counts=[len(s.split())for s in sections];whole=sum(counts)
assert whole<596 and all(v>25 for v in counts)
for term in ('eight more seeds','Seven of the farther sampled chunks','299 solid states','master debug mode held constant','different terrain at a tested boundary coordinate'):
 assert term in txt
r={'candidate_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'chapters':8,'whitespace_words':whole,'per_chapter_words':counts,'estimated_145wpm_seconds':whole*60/145,'actual_voice_recorded':False,'actual_footage_accepted':False,'default_changed':False,'scope':'Own alternate compact narration grammar and factual phrase presence only. No linguistic imitation, timing/quality certification or actual film.'}
(p/'FLAGSHIP_V5_NARRATION_ALTERNATIVE_STRUCTURE_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
