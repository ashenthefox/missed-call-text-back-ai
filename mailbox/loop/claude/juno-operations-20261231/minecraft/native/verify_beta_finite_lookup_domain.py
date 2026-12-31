"""Prove the finite predicate of the exact official historical world block lookup.
This is not a proof of the terrain function's mathematical asymptotics, client
rendering, collision, movement or every other historic block-access method."""
from pathlib import Path
import subprocess,re,hashlib,json,zipfile,itertools
P=Path(__file__).resolve().parent
jar=P/'downloaded_binaries/b1.7.3-client.jar'; j=next(P.glob('jdk25_local/*/bin/javap'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(jar)=='af1fa04b8006d3ef78c7e24f8de4aa56f439a74d7f314827529062d5bab6db4c'
raw=subprocess.check_output([str(j),'-classpath',str(jar),'-c','fd'],text=True)
method=raw.split('public int a(int, int, int);',1)[1].split('public boolean d(',1)[0]
# Require the exact branch predicates, integer constants, failure returns and
# subsequent local chunk access. Reject a silent >= vs > or X/Z transposition.
checks=[r'0: iload_1\s+1: ldc\s+#\d+\s+// int -32000000\s+3: if_icmplt\s+24',r'6: iload_3\s+7: ldc\s+#\d+\s+// int -32000000\s+9: if_icmplt\s+24',r'12: iload_1\s+13: ldc\s+#\d+\s+// int 32000000\s+15: if_icmpge\s+24',r'18: iload_3\s+19: ldc\s+#\d+\s+// int 32000000\s+21: if_icmple\s+26\s+24: iconst_0\s+25: ireturn',r'26: iload_2\s+27: ifge\s+32\s+30: iconst_0\s+31: ireturn',r'32: iload_2\s+33: sipush\s+128\s+36: if_icmplt\s+41\s+39: iconst_0\s+40: ireturn',r'41: aload_0.*?invokevirtual.*?Method c:\(II\)Llm;.*?invokevirtual.*?Method lm.a:\(III\)I']
assert all(re.search(k,method,re.S) for k in checks)
domain=lambda x,y,z:-32000000<=x<32000000 and 0<=y<128 and -32000000<=z<=32000000
receipt=P/'NATIVE_BETA_WORLD_COORDINATE_BOUNDARY_RECEIPT.json'; rows=json.loads(receipt.read_text())['rows']
assert len(rows)==91 and len({(v['x'],v['y'],v['z']) for v in rows})==91
assert all(domain(v['x'],v['y'],v['z'])==v['expected_domain_by_static_fd_method'] for v in rows)
assert all(v['native_world_accessor_block_id']==(v['raw_generator_block_id'] if domain(v['x'],v['y'],v['z']) else 0) for v in rows)
d=[(-32000001,-32000000,31999999,32000000,32000001),(-1,0,127,128),(-32000001,-32000000,31999999,32000000,32000001)]
# 100 symbolic edge combinations, cross-check the branch form without making
# any additional native call claims.
branch=lambda x,y,z:not (x < -32000000 or z < -32000000 or x >= 32000000 or z > 32000000 or y < 0 or y >= 128)
assert all(domain(x,y,z)==branch(x,y,z) for x,y,z in itertools.product(*d))
nx=64000000; nz=64000001; ny=128
with zipfile.ZipFile(jar) as z: class_sha=hashlib.sha256(z.read('fd.class')).hexdigest()
r={'scope':'Exact official Beta1.7.3 fd.a(int,int,int) normal-world block lookup only. Outside this finite integer domain it returns numeric air ID 0 before chunk access. Not a finite loaded world, traversal proof, visible endpoint of formation, or a claim about raw generator function beyond it.','jar_sha256':sha(jar),'class_sha256':class_sha,'native_direct_91_receipt_sha256':sha(receipt),'bytecode_branch_patterns_verified':len(checks),'native_rows_crosschecked':len(rows),'symbolic_edge_combinations_checked':len(list(itertools.product(*d))),'accepted_coordinate_domain':{'x_inclusive':[-32000000,31999999],'y_inclusive':[0,127],'z_inclusive':[-32000000,32000000]},'coordinate_counts':{'x':nx,'y':ny,'z':nz},'finite_coordinate_slots_upper_bound':nx*ny*nz,'positive_axis_asymmetry':'X +32,000,000 excluded; Z +32,000,000 included. Negative edge inclusive on both.','narrative_claim':'The specific normal-world block lookup is bounded. A finite lookup domain is not proof that the Farlands formation itself stops at a single geometric distance.'}
(P/'ROOT_BETA_FINITE_LOOKUP_DOMAIN_RECEIPT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
