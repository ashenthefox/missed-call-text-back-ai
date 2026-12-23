import sys,json,numpy as np; sys.path.insert(0,'/home/claude/study'); import os; os.chdir('/home/claude/study')
from pix import feat
R=json.load(open('scored.json')); P=json.load(open('pix.json')); pr=json.load(open('pairs.json'))
ch={v['ch'] for v in R}
H=[P[v['id']] for v in R if v['x']>=3 and v['id'] in P]; F=[P[v['id']] for v in R if v['x']<=.5 and v['id'] in P]; A=[P[v['id']] for v in R if v['id'] in P]
fs={n:feat(f) for n,f in zip(sys.argv[1::2],sys.argv[2::2])}
K=[k for k in A[0] if isinstance(A[0][k],(int,float))]
print(f"{'feature':14}{'flop med':>10}{'hit med':>10}  "+''.join(f'{n+" (pct)":>22}' for n in fs))
for k in K:
    a=np.array([p[k] for p in A]); print(f"{k:14}{np.median([p[k] for p in F]):10.3f}{np.median([p[k] for p in H]):10.3f}  "+''.join(f"{f[k]:14.3f} ({100*(a<f[k]).mean():3.0f}%)" for f in fs.values()))
