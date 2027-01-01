"""Structural read-only check for native full_index; never establishes visual review."""
from pathlib import Path
import argparse,json,math,re,hashlib
def req(ok,msg):
 if not ok:raise ValueError(msg)
def parse(s):
 def nodup(rows):
  d={}
  for k,v in rows:req(k not in d,'duplicate key '+k);d[k]=v
  return d
 return json.loads(s,object_pairs_hook=nodup,parse_constant=lambda v:(_ for _ in ()).throw(ValueError('nonfinite '+v)))
def verify(index,foot):
 fps=float(index['_fps']);req(math.isfinite(fps) and fps>=2,'review floor')
 req(re.fullmatch('[0-9a-f]{64}',index['_sig']) is not None,'invalid index signature')
 ids={x['idx']:x for x in foot};req(len(ids)==len(foot) and foot,'duplicate source index')
 sheets=[(k,v) for k,v in index.items() if not k.startswith('_')];req(len(sheets)>0,'no full sheets')
 sheets.sort();req([k for k,v in sheets]==[f'full_{n:04d}' for n in range(1,len(sheets)+1)],'noncontiguous sheet names')
 src={i:[] for i in ids}
 for k,v in sheets:
  req(v['file'] in src,'unknown source');a,b=float(v['t0']),float(v['t1']);req(math.isfinite(a) and math.isfinite(b) and 0<=a<b,'invalid bounds')
  req(re.fullmatch('[0-9a-f]{64}',v['code']) is not None,'invalid printed-code digest')
  n=round((b-a)*fps);req(1<=n<=64 and abs((b-a)*fps-n)<1e-4,'invalid native cell count')
  src[v['file']].append((k,a,b,n))
 result=[]
 for i,rows in src.items():
  req(bool(rows),'source has no sheets')
  req(abs(rows[0][1])<1e-4,'missing source start')
  req(all(abs(a[2]-b[1])<1e-4 and a[3]==64 for a,b in zip(rows,rows[1:])),'gap, overlap or partial nonterminal sheet')
  dur=float(ids[i]['duration']);req(math.isfinite(dur) and dur>0,'invalid source duration')
  req(abs(rows[-1][2]-dur)<=1/fps+1e-4,'source coverage truncated or excessive')
  result.append({'source_index':i,'declared_duration_s':dur,'sample_cells':sum(r[3] for r in rows),'end_s':rows[-1][2],'sheets':len(rows)})
 return {'scope':'Structural index reconciliation only. No visual review, actual source decode, hero proof or E7 certification.','review_fps':fps,'sources':result,'sheet_count':len(sheets),'actual_visual_review':False,'e7':'HOLD'}
def main():
 a=argparse.ArgumentParser();a.add_argument('--work',type=Path,required=True);q=a.parse_args()
 p=q.work/'review';i=parse((p/'full_index.json').read_text());f=parse((q.work/'footage.json').read_text());r=verify(i,f)
 # Exact physical file presence and hash only. JPG header, not visual certification.
 hashes={}
 for n in i:
  if n.startswith('_'):continue
  q=p/(n+'.jpg');req(q.is_file() and not q.is_symlink(),'missing JPG '+n);b=q.read_bytes();req(b[:2]==bytes([255,216]) and b[-2:]==bytes([255,217]),'invalid JPEG boundary '+n);hashes[n]=hashlib.sha256(b).hexdigest()
 r['physical_sheet_sha256']=hashes;print(json.dumps(r,indent=2))
if __name__=='__main__':main()
