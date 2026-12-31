"""Prepare alternate own V5 exact chunks without service call; not selected/recorded."""
from pathlib import Path
import json,re,hashlib
p=Path(__file__).resolve().parent;f=p/'79_FLAGSHIP_ORIGINAL_NARRATION_ALTERNATIVE_V5_SCOPE_AND_AGENCY.md';raw=f.read_text()
time=[(0,51),(51,102),(102,124),(124,194),(194,275),(275,322),(322,382),(382,451)]
parts=re.split(r'^### \d+\. .*$',raw.split('### Conditional production notes')[0],flags=re.M)[1:]
assert len(parts)==8
out=[];src=[]
for i,(part,(start,end))in enumerate(zip(parts,time),1):
 paragraphs=[v.strip()for v in part.splitlines()if v.strip()]
 src+=paragraphs
 chunks=[]
 for text in paragraphs:
  if len(text)<=300:chunks.append(text);continue
  buf=''
  for sentence in re.split(r'(?<=[.!?])\s+',text):
   assert len(sentence)<=300
   if buf and len(buf)+1+len(sentence)>300:chunks.append(buf);buf=''
   buf=(buf+' '+sentence).strip()
  if buf:chunks.append(buf)
 assert ' '.join(chunks)==' '.join(paragraphs)
 for j,x in enumerate(chunks,1):
  out.append({'section':i,'chunk':j,'start_window_s':start,'end_window_s':end,'exact_text':x,'characters':len(x),'words':len(x.split()),'sha256_utf8':hashlib.sha256(x.encode()).hexdigest(),'delivery':'Generic original English serious/deadpan, natural factual contrast, no creator imitation.','actual_audio_generated':False})
assert ' '.join(src)==' '.join(v['exact_text']for v in out) and sum(v['words']for v in out)==537 and max(v['characters']for v in out)<=300
r={'original_script_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'chunks':out,'explicit_alternative_only':True,'default_changed':False,'voice_workflow':'Current original generic English Chatterbox workflow, no service call. Earlier actual provider output remains inaccessible locally. Do not generate batches until legitimate source transfer and selected script/actual capture clarity.','actual_audio_generated':False,'actual_voice_verified':False,'source_text_preserved':True,'scope':'Optional private source chunking with approximate V11 chapter windows only; real voice timing and actual native evidence still absent.'}
(p/'FLAGSHIP_ORIGINAL_V5_ALTERNATE_NARRATION_CHUNKS.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
print(len(out),sum(v['words']for v in out),max(v['characters']for v in out))
