"""Exact Tuffest U3 replay: only local user-authorized source assets; no download or upload."""
from pathlib import Path
import argparse,ast,hashlib,math,os,zipfile,json,time
import cv2,numpy as np

def sha(b): return hashlib.sha256(b).hexdigest()
def git_blob(b): return hashlib.sha1(f'blob {len(b)}'.encode()+bytes([0])+b).hexdigest()
def verify(p,h):
    b=p.read_bytes();assert sha(b)==h,(p.name,sha(b),h);return b

def main():
    p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--port01',type=Path,required=True);p.add_argument('--port20',type=Path,required=True);p.add_argument('--snip',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    raw=a.raw.resolve();verify(raw,'6acfe3331c2c54bfcf4c0646988e68e8337dc051d734d744760153cf079fc970');verify(a.port01,'de7c8490b7f6ea3d346ae3510ddad947a342246bf06af989faa4b115c7a18c5c');verify(a.port20,'d4256a4c7d9e5bcf1f809e2b2d7b4df77aa8ca46a0f6be2bccf94b1bc6600456')
    z1=zipfile.ZipFile(a.port01);z20=zipfile.ZipFile(a.port20);assert z1.testzip() is None and z20.testzip() is None
    u=z1.read('mace/07_thumbnails/uns/u.py');g=z1.read('mace/07_thumbnails/uns/go.py');mb=z20.read('mace/07_thumbnails/uns/man.png'); assert sha(u)=='8a434cfa30abe92069018a340f404bf0a0fb4cbb6b99115da7fa11b5c93d1be8' and sha(mb)=='f130d5761bf55af9bd218d897e4e52289aa69e304216f377031b70229d4a9b6a'
    sn=a.snip.read_bytes();assert git_blob(sn)=='e9ad6dea72b85dea2b38db6ae4ab998b1435779f';ref=verify(a.reference,'8f1c23708c4f7a47f0855dd08242bfaa15890f7db8361142b988758bc59731b8');assert git_blob(ref)=='f37ffe7a11d8ebcbd891a9a4d244fc33e00c3045'
    cv2.setNumThreads(1);MAN=cv2.imdecode(np.frombuffer(mb,np.uint8),-1);assert MAN.shape==(941,1672,4);v=cv2.VideoCapture(str(raw));assert v.isOpened()
    def funcs(src,names):
        t=ast.parse(src);return '\n'.join(ast.get_source_segment(src,n) for n in t.body if isinstance(n,ast.FunctionDef) and n.name in names)
    helper=funcs(u.decode(),{'raw','scl'})+'\n'+funcs(sn.decode(),{'put'});block=g.decode().split('# U3: just standing there\n',1)[1].split('R_=lambda',1)[0];ns={'cv2':cv2,'np':np,'MAN':MAN,'v':v};exec(compile(helper,'exact_helpers','exec'),ns)
    out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);os.chdir(out);t=time.time();exec(compile(block,'original_U3','exec'),ns);elapsed=time.time()-t;v.release()
    b=Path('U3.jpg').read_bytes();x=cv2.imdecode(np.frombuffer(ref,np.uint8),cv2.IMREAD_COLOR);y=cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_COLOR); assert x.shape==y.shape==(720,1280,3);d=x.astype(np.int16)-y.astype(np.int16);rmse=float(np.sqrt(np.mean(d.astype(np.float64)**2)));r={'reference_bytes':len(ref),'output_bytes':len(b),'reference_sha256':sha(ref),'output_sha256':sha(b),'byte_identical':b==ref,'width':1280,'height':720,'mae':float(np.abs(d).mean()),'rmse':rmse,'changed_pixels':int(np.any(d!=0,axis=2).sum()),'psnr_dB':20*math.log10(255/rmse) if rmse else 'infinite','elapsed_s':elapsed,'opencv':cv2.__version__};(out/'receipt.json').write_text(json.dumps(r,indent=2));print(json.dumps(r));cv2.imwrite('side_by_side.jpg',np.hstack([x,y]),[1,95]);return 0 if b==ref else 1
if __name__=='__main__': raise SystemExit(main())
