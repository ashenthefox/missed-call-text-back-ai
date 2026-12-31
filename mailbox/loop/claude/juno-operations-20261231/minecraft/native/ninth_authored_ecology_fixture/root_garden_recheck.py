from pathlib import Path
from collections import Counter
import csv,hashlib,json
p=Path(__file__).resolve().parent
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
receipt=p/'NATIVE_AUTHORED_GARDEN_FIXTURE_RECEIPT.json'
d=json.loads(receipt.read_text())
allrows=[]
for seed in (42,1337):
 log=p/f'seed{seed}.log'
 rows=[x for x in csv.reader(log.read_text().splitlines()) if x and x[0]=='GARDEN_ROW']
 assert len(rows)==33 and [int(x[3]) for x in rows]==list(range(33))
 assert all(int(r[17])==5 and r[18:20]==['15','15'] and r[20]==r[21] for r in rows)
 writes=[r for r in rows if r[6]=='AUTHORED_EXPLICIT_NATIVE_DISPLAY_WRITE']
 assert [(int(r[3]),r[7],r[13],r[16]) for r in writes]==[(14,'event1','0','7'),(28,'event2','15','5')]
 assert [int(rows[i][16]) for i in (0,7,12,13,14,17,23,26,27,28,31)]==[5,5,5,5,7,7,7,7,7,5,5]
 assert sum(r[6]=='PAIRED_MANUAL_LOCAL_STOCK_GRASS_CALLBACKS' for r in rows)==5
 rejects=[r for r in rows if r[6]=='OBSERVED_NATIVE_PLOT_READBACK' and r[9]!='marked_native_shade_changed']
 assert len(rejects)==7
 for r in rows:
  z=d['rows'][len(allrows)]
  assert (z['seed'],z['sequence'],z['native_paired_display_meta'],z['native_witness_display_meta'])==(seed,int(r[3]),int(r[16]),int(r[17]))
  allrows.append(r)
 assert d['native_logs'][log.name]==sha(log)
assert len(allrows)==66
out={'source_sha256':sha(receipt),'native_readbacks_checked':len(allrows),'native_logs':d['native_logs'],'explicit_transitions':4,'negative_events':14,'manual_paired_stock_calls':20,'scope':'Root independent raw native CSV cross-check only; separate authored callback, no stock cross-plot or actual gameplay.'}
(p/'ROOT_AUTHORED_GARDEN_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
