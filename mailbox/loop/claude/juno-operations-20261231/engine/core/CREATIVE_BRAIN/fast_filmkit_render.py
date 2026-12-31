#!/usr/bin/env python3
"""Opt-in original filmkit accelerator. Base and disjoint midpoint workers;
no shared writers, no previews, never overwrites complete native source frames.
Requires the official filmkit anim/half interface and measured plan.json.
"""
from pathlib import Path
import argparse,json,os,subprocess,sys,time,math,hashlib
from PIL import Image

def available_gib():
 try:
  import psutil
  return psutil.virtual_memory().available/2**30
 except ImportError:
  try:return os.sysconf('SC_AVPHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')/2**30
  except (ValueError,AttributeError,OSError):return 0.0

def cpu_budget():
 try:return len(os.sched_getaffinity(0))
 except AttributeError:return os.cpu_count() or 1

def plan_indices(p):
 n=int(p['native_frames']);shots=p['shots'];base=set(range(1,n+1));all_i=[];half=[]
 if p['output_frames']!=2*n or p['native_fps']!=30 or p['output_fps']!=60:raise ValueError('Unexpected measured frame plan')
 for q in shots:
  a,b=int(q['start']),int(q['end']);s=list(range(a,b+1))
  if len(s)!=q['frames'] or not s:raise ValueError('Shot frame range mismatch')
  all_i+=s
  if q['native60']:half+=s
 if all_i!=list(range(1,n+1)) or len(set(half))!=len(half):raise ValueError('Timeline gaps / ranges overlap')
 return base,set(half)

def ranges(seq):
 seq=sorted(set(seq));out=[]
 for x in seq:
  if out and x==out[-1][1]+1:out[-1]=(out[-1][0],x)
  else:out.append((x,x))
 return [str(a) if a==b else f'{a}-{b}' for a,b in out]

def png_ok(p,w,h):
 try:
  with Image.open(p) as im:
   if im.format!='PNG' or im.size!=(w,h):return False
   im.verify()
  with Image.open(p) as im:im.load()
  return True
 except (OSError,ValueError,SyntaxError):return False

def present(folder,prefix,indices,w,h):
 return {i for i in indices if png_ok(folder/f'{prefix}_{i:04d}.png',w,h)}

def split_indices(seq,n):
 seq=sorted(seq);return [seq[i*len(seq)//n:(i+1)*len(seq)//n] for i in range(n)]

def make_specs(base_missing,half_missing,cpus,mem):
 n=bool(base_missing)+bool(half_missing)
 if not n:return []
 # 1 worker is safe when Windows memory discovery is unavailable.
 slots=1 if mem<4.5 or cpus<5 else 2 if mem<7 or cpus<8 else 3
 slots=min(slots,bool(base_missing)+len(half_missing),cpus)
 if slots<=1:
  return ([('base',None,max(1,min(cpus,5)))] if base_missing else [])+([('half',sorted(half_missing),max(1,min(cpus,5)))] if half_missing else [])
 base_worker=int(bool(base_missing));half_workers=min(len(half_missing),max(0,slots-base_worker));threads=max(1,min(5,cpus//max(1,base_worker+half_workers)))
 out=[('base',None,threads)] if base_missing else []
 out.extend(('half',s,threads) for s in split_indices(half_missing,half_workers) if s) if half_workers else None
 return out

def run(args):
 p=Path(args.project).resolve();script=Path(args.script).resolve();plan=json.loads((p/'plan.json').read_text());base,half=plan_indices(plan)
 frames=p/'frames';mid=p/'half';frames.mkdir(exist_ok=True);mid.mkdir(exist_ok=True)
 w,h=args.width,args.height;bad=[]
 for folder,prefix,ids in [(frames,'f',base),(mid,'h',half)]:
  for i in sorted(ids):
   f=folder/f'{prefix}_{i:04d}.png'
   if f.exists() and not png_ok(f,w,h):bad.append(str(f))
 if bad:raise RuntimeError('Corrupt existing frames preserved for manual remedy: '+str(bad[:10]))
 bmiss=base-present(frames,'f',base,w,h);hmiss=half-present(mid,'h',half,w,h)
 cpus=min(cpu_budget(),args.max_threads) if args.max_threads else cpu_budget();mem=available_gib()
 specs=make_specs(bmiss,hmiss,cpus,mem);receipt={'base_expected':len(base),'half_expected':len(half),'base_missing':len(bmiss),'half_missing':len(hmiss),'cpus':cpus,'mem_available_gib':round(mem,2),'workers':[{'kind':k,'ranges':ranges(ids or []),'threads':threads} for k,ids,threads in specs]}
 print(json.dumps(receipt),flush=True)
 if args.dry_plan:return receipt
 if not specs:return receipt
 root=p/'render_workers';root.mkdir(exist_ok=True)
 # A per-project exclusive marker refuses simultaneous launch and preserves safety after crash.
 lock=root/'render.lock';fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.write(fd,str(os.getpid()).encode());os.close(fd)
 processes=[]
 try:
  sequential=bool(bmiss and hmiss and (mem<4.5 or cpus<5));start=time.monotonic()
  for idx,(kind,ids,threads) in enumerate(specs):
   out=frames if kind=='base' else root/f'half_{idx:02d}'
   out.mkdir(exist_ok=True);log=open(root/f'{kind}_{idx:02d}.log','ab')
   if kind=='half':
    for i in ids:
     f=out/f'h_{i:04d}.png'
     if f.exists() and not png_ok(f,w,h):raise RuntimeError(f'Corrupt staged frame kept: {f}')
   cmd=[args.python,str(script),'anim' if kind=='base' else 'half',str(out),str(w),str(h),str(args.samples)] + (ranges(ids) if ids else [])
   env=dict(os.environ,JUNO_THREADS=str(threads),OMP_NUM_THREADS=str(threads),MKL_NUM_THREADS=str(threads),OPENBLAS_NUM_THREADS=str(threads))
   proc=subprocess.Popen(cmd,env=env,stdout=log,stderr=subprocess.STDOUT);processes.append((proc,log,kind,ids,out))
   if sequential and proc.wait()!=0:raise RuntimeError(f'{kind} failed; read worker log')
  for proc,log,kind,ids,out in processes:
   if proc.wait()!=0:raise RuntimeError(f'{kind} failed; preserved worker log')
   log.close()
   if kind=='half':
    for i in ids:
     f=out/f'h_{i:04d}.png';dest=mid/f.name
     if not png_ok(f,w,h):raise RuntimeError(f'Bad or absent source midpoint: {f}')
     if dest.exists():
      if f.read_bytes()!=dest.read_bytes():raise RuntimeError(f'Destination changed; both retained: {dest}')
     else:os.replace(f,dest)
  if present(frames,'f',base,w,h)!=base or present(mid,'h',half,w,h)!=half:raise RuntimeError('Actual native frame count/PNG verification failed')
  receipt.update(actual_base=len(base),actual_half=len(half),elapsed_s=round(time.monotonic()-start,3),complete=True)
  (root/'render_receipt.json').write_text(json.dumps(receipt,indent=2));return receipt
 finally:
  for proc,log,*_ in processes:
   if proc.poll() is None:proc.terminate()
   try:proc.wait(timeout=15)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
   if not log.closed:log.close()
  lock.unlink(missing_ok=True)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('project');ap.add_argument('script');ap.add_argument('--python',default=sys.executable);ap.add_argument('--width',type=int,default=540);ap.add_argument('--height',type=int,default=960);ap.add_argument('--samples',type=int,default=4);ap.add_argument('--max-threads',type=int);ap.add_argument('--dry-plan',action='store_true');a=ap.parse_args();print(json.dumps(run(a),indent=2))
if __name__=='__main__':main()
