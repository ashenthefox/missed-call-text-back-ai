# mojang names <-> intermediary, as one tiny v2 file (official, intermediary, named)
import re
P={'void':'V','int':'I','boolean':'Z','float':'F','double':'D','long':'J','byte':'B','short':'S','char':'C'}
L=open('client.txt').read().splitlines(); cls={}; 
for l in L:
    if l and not l.startswith((' ','#')): a,b=l[:-1].split(' -> '); cls[a.replace('.','/')]=b.replace('.','/')
def d(t):
    n=t.count('[]'); t=t.replace('[]',''); return '['*n+(P[t] if t in P else 'L'+cls.get(t.replace('.','/'),t.replace('.','/'))+';')
F={};M={};c=None
for l in L:
    if l.startswith('#') or not l: continue
    if not l.startswith(' '): c=cls[l.split(' -> ')[0].replace('.','/')]; continue
    s,o=l.strip().split(' -> '); s=re.sub(r'^\d+:\d+:','',s); s=re.sub(r':\d+:\d+$','',s); t,n=s.split(' ',1)
    if '(' in n: nm,ar=n[:-1].split('('); M[(c,o,'('+''.join(d(x) for x in ar.split(',') if x)+')'+d(t))]=nm
    else: F[(c,o)]=n
inv={v:k for k,v in cls.items()}
out=['tiny\t2\t0\tofficial\tintermediary\tnamed']; c=None; miss=0
for l in open('inter/mappings/mappings.tiny').read().splitlines()[1:]:
    p=l.split('\t')
    if p[0]=='c': c=p[1]; out.append(f'c\t{p[1]}\t{p[2]}\t{inv.get(p[1],p[2])}'); 
    elif p[1]=='f': out.append(f'\tf\t{p[2]}\t{p[3]}\t{p[4]}\t{F.get((c,p[3]),p[4])}')
    elif p[1]=='m': 
        k=(c,p[3],p[2]); miss+=k not in M; out.append(f'\tm\t{p[2]}\t{p[3]}\t{p[4]}\t{M.get(k,p[4])}')
open('map.tiny','w').write('\n'.join(out)+'\n'); print(len(out),'missing',miss)
