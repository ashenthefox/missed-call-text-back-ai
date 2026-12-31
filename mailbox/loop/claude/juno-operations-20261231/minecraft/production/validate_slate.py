from pathlib import Path
import csv,json,hashlib
P=Path(__file__).resolve().parent
SOURCE=P/'15_ORIGINAL_SLATE_EVIDENCE_AND_MOTIVE_MATRIX.tsv'
expected=["The Minecraft Farlands is Not Infinite","Beyond The Minecraft Farlands","Something is Wrong With My World","The Last Sightings of Halastair92","Finding a Player That Doesn’t Exist","Hunting a Player That Doesn’t Exist","My Friend Is Tearing Herself Apart","The Vanishing of Alyss2008_","My Minecraft World is Alive","This Isn’t My Minecraft Dog…","The Minecraft Void Isn’t Empty","You Are Not Alone…","Something is Watching Me…"]
def check(rows):
 assert [int(x['order']) for x in rows]==list(range(1,14))
 assert [x['owner_title'] for x in rows]==expected
 for field in ('core_original_question','protagonist_motive','ordinary_explanation_first','discriminating_evidence','earned_resolution_required','execution_scope'):
  xs=[r[field] for r in rows]
  assert all(x.strip() for x in xs),field
  if field!='execution_scope': assert len(xs)==len(set(xs)),field
 assert 'HOLD' in rows[0]['execution_scope']
 assert 'plan only' in rows[1]['execution_scope']
 # This checks specific safety/lineage language rather than classifying fictional plots as factual tests.
 assert 'non-graphic' in rows[6]['execution_scope']
 assert 'fictional' in rows[3]['execution_scope'] and 'fictional' in rows[7]['execution_scope']
 return {'order_preserved':True,'distinct_titles':len(expected),'question_motive_alternative_test_resolution_fields':6,'public_release_approved':False,'native_proof_complete':False}
if __name__=='__main__':
 rows=list(csv.DictReader(SOURCE.open(),delimiter='\t'));r=check(rows)
 for case in ('swap','same_motive','drop_test','publish','invent_identity'):
  x=json.loads(json.dumps(rows))
  if case=='swap':x[0],x[1]=x[1],x[0]
  elif case=='same_motive':x[3]['protagonist_motive']=x[4]['protagonist_motive']
  elif case=='drop_test':x[5]['discriminating_evidence']=''
  elif case=='publish':x[0]['execution_scope']='Published'
  else:x[3]['execution_scope']='Real person claim'
  try:check(x)
  except AssertionError:pass
  else:raise AssertionError(case+' unexpectedly passed')
 r.update(negative_controls_rejected=5,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),scope='Metadata consistency, not a filmed or approved slate. Creative quality requires actual source, script and native evidence review.')
 (P/'SLATE_PROOF_MATRIX_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
