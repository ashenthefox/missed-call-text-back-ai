"""Original script planning only. No actual voice file or source audio inferred."""
from pathlib import Path
import json,re,hashlib
p=Path(__file__).resolve().parent;f=p/'43_FLAGSHIP_ORIGINAL_SERIOUS_VO_SCRIPT_V2_CONDITIONAL.md'
sections=f.read_text().split('### ')[1:]
bounds=[(0,51),(51,102),(102,124),(124,194),(194,275),(275,322),(322,382),(382,451)]
jobs=[
 'Actual historical vista and comparison. One labeled native diagnostic result; then show ordinary terrain.',
 'Existing adjacent native data, false-color models and separate axis comparison; remaining time requires actual client progression.',
 'Four finite measured data phases; no simulated travel and no excessive still hold.',
 'Actual historical client boundary setup and labeled one-block accessor insert, preserve true transition and collision/lookup uncertainty.',
 'Separate actual modern version, distinguish native view and generator stage. Show ordinary empty End control only under correct labeled condition.',
 'Actual matched rendering control plus toggle-only base-column comparison, not full world.',
 'Actual native feature-stage and farther counterexample data, missing authentic same-axis view between inserts.',
 'Actual client outcome if captured; concise positive scoped conclusion, optional earned sequel question and no generic outro.']
assert len(sections)==len(bounds)==len(jobs)==8
rows=[]
for i,(s,(a,b),job)in enumerate(zip(sections,bounds,jobs),1):
 v=s.split('## Scope gate')[0];lines=v.splitlines()[1:]
 text=' '.join(x for x in lines if x.strip()and not x.startswith('['));count=len(text.split())
 if i==2:
  # Separate V11 candidate overlay; still private pending verified media.
  text+=" Even in another seed, the first sampled ceiling-height column differed by four blocks between two axes."
  count=len(text.split())
 dur=b-a;rng={str(wpm):round(count*60/wpm,2)for wpm in (130,145,170)}
 rows.append({'segment':i,'start':a,'end':b,'picture_seconds':dur,'original_conditional_words':count,'voice_estimated_seconds_at_wpm':rng,'unvoiced_visual_budget_145wpm':round(dur-rng['145'],2),'picture_job':job,'actual_voice':False,'actual_client_verified':False})
 assert rng['130']<dur
assert sum(x['picture_seconds']for x in rows)==451
out={'source_script_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'conditional_geometry_addendum':'47_FLAGSHIP_GEOMETRIC_INSERT_TIMING_AND_SCOPE.md','sections':rows,'total_picture_plan_s':451,'total_estimated_voice_s_145wpm':round(sum(x['voice_estimated_seconds_at_wpm']['145']for x in rows),2),'scope':'Unrecorded original duration estimates. Real client movements/evidence holds use remaining visual time, not frozen frames or arbitrary padding. Measure actual voice and footage before EDL.'}
(p/'FLAGSHIP_VOICE_AND_VISUAL_TIME_BUDGET_RECEIPT.json').write_text(json.dumps(out,indent=2));print(out['total_estimated_voice_s_145wpm'],[(x['segment'],x['unvoiced_visual_budget_145wpm'])for x in rows])
