from pathlib import Path
from collections import defaultdict,Counter
import hashlib,json
p=Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
s=p/'NATIVE_BETA_EXPANDED_GRID_RECEIPT.json';a=p/'NATIVE_BETA_COLUMN_ONSET_ADDENDUM.json';d=json.loads(s.read_text());q=json.loads(a.read_text());assert q['prior_expanded_receipt_sha256']==sha(s)
solid={1,2,3,7,12,13,24,79}
strips=defaultdict(dict);cols=0
for r in d['rows']:
 if r['phase']!='ONSET_WINDOW':continue
 b=(p/r['raw_file']).read_bytes();assert sha(p/r['raw_file'])==r['raw_sha256']
 axis=r['axis'];k=r['seed'],axis
 for x in range(16):
  for z in range(16):
   h=next((y for y in range(127,-1,-1)if b[(x*16+z)*128+y]in solid),-1)
   axial=r['block_origin'][0]+x if axis.endswith('_X')else r['block_origin'][1]+z
   cross=r['block_origin'][1]+z if axis.endswith('_X')else r['block_origin'][0]+x
   assert cross in range(16);xx=strips[k].setdefault(axial,{})
   assert cross not in xx;xx[cross]=h;cols+=1
assert len(strips)==32 and cols==90112
first=[]
for r in q['rows']:
 k=r['seed'],r['axis'];profile=strips[k];assert len(profile)==176 and all(len(x)==16 for x in profile.values())
 for z in r['axis_profile_max_top']:
  v=profile[z['axis_coordinate']].values()
  assert (max(v),sum(x>=120 for x in v),sum(x==127 for x in v))==(z['max_solid_top'],z['columns_ge120'],z['columns_at127'])
 for limit in (120,127):
  x=min((a for a,v in profile.items()if max(v.values())>=limit),key=abs)
  z=r['first_sampled'][str(limit)]
  assert x==z['first_axis_coordinate'] and sorted(y for y,h in profile[x].items()if h>=limit)==z['any_tall_transverse_coordinates']
  before=x-(1 if x>0 else -1);assert before==z['before_axis_coordinate'] and max(profile[before].values())==z['before_max_solid_top']<120
  assert max(profile[x].values())==z['first_max_solid_top']
 first.append(r['first_sampled']['120']['first_axis_coordinate'])
assert Counter(first)=={12550821:14,12550825:2,-12550825:15,-12550831:1}
out={'primary_sha256':sha(s),'addendum_sha256':sha(a),'exact_columns_checked':cols,'fixed_strips':len(strips),'first_sampled_tall_counts':dict(Counter(first)),'scope':'Exact raw continuous 176x16 strip within sampled axes/seeds, signed first measured tall proxy, not universal onset or rendered formation.'}
(p/'ROOT_ONSET_STRIP_RECHECK.json').write_text(json.dumps(out,indent=2));print(out)
