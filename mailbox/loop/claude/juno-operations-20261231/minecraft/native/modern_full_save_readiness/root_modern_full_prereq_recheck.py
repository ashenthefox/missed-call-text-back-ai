import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
s=p/'NATIVE_MODERN_FULL_SAVE_READINESS_RECEIPT.json';assert sha(s)=='9d42f9baf126bb4fd1a7fca73def2e013695fbadb16d8684d618a1893880bd6e'
r=json.loads(s.read_text());a=(p/'native_prereqs.log').read_text();b=(p/'native_prereqs_cold.log').read_text()
def canon(q):return [x.strip()for x in q.splitlines()if x.startswith(('META,','STATUS,','STEP,','DIM,','SAVED_DATA,'))or 'PASS_NO_WORLD_CREATED' in x]
aa=canon(a);bb=canon(b);assert aa[:-1]==bb[:-1] and 'PASS_NO_WORLD_CREATED' in aa[-1] and 'PASS_NO_WORLD_CREATED' in bb[-1]
assert len(aa)==36
statuses=[x.split(',') for x in aa if x.startswith('STATUS,')];assert len(statuses)==10 and all(x[-1]=='PROTOCHUNK' for x in statuses[:-1]) and statuses[-1][2]=='minecraft:full' and statuses[-1][-1]=='LEVELCHUNK'
step=[x.split(',')for x in aa if x.startswith('STEP,generation,minecraft:full,')][0];assert int(step[4])==0 and int(step[5])==11 and len(step[7].split(';'))==12
end=[x.split(',')for x in aa if x.startswith('DIM,minecraft:the_end,')][0];assert int(end[2])==0 and int(end[3])==256 and int(end[8])==128 and end[9].endswith('/dimensions/minecraft/the_end')
ss=r['existing_native_partial_region_recheck'];counts={}
for variant in ss:
 rows=variant['rows'];assert len(rows)==variant['strict_full_rejected'] and all(x['status']!='minecraft:full' and x['lightCorrect'] is False for x in rows)
 assert variant['level_dat_files']==0
 for x in rows:counts[x['status']]=counts.get(x['status'],0)+1
assert sum(counts.values())==144 and r['authenticated_owner_session_verified_in_current_context'] is False and not any(r['current_launcher_executables_in_PATH'].values())
o={'source_receipt_sha256':sha(s),'canonical_native_rows_exact':len(aa),'native_status_count':10,'full_generation_accumulated_radius':11,'dependency_square_side':23,'existing_partial_count':sum(counts.values()),'partial_status_counts':counts,'strict_full_rejected':144,'level_dat_files':0,'source_only_end_height':256,'source_only_end_active_noise_height':128,'launcher_verified':False,'scope':'Independent native cold metadata and exact prior partial receipt reconciliation. Existing actual disk parser in source receipt verified bytes; this root check does not create a world or certify FULL.'}
(p/'ROOT_MODERN_FULL_PREREQ_RECHECK.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
