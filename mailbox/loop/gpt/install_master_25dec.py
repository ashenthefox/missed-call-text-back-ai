"""Verified offline installer. Makes a new folder; never overwrites or deletes."""
import pathlib, sys, zipfile, stat, re, hashlib, shutil, subprocess, csv, os
SHA='23a60c91aad266b1952349d136e9ea8a98d2649885fd8aad0266e9a754704daa'
SIZE=1309154094
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 if len(sys.argv)!=3:
  print('Usage: python install_master_25dec.py MASTER_25DEC_COMPLETE.zip NEW_FOLDER');return 2
 archive=pathlib.Path(sys.argv[1]).resolve();dest=pathlib.Path(sys.argv[2]).resolve()
 if not archive.is_file() or archive.stat().st_size!=SIZE or digest(archive)!=SHA:raise SystemExit('STOP: archive SHA or size mismatch')
 if dest.exists():raise SystemExit('STOP: target exists; use new folder, no overwrite')
 with zipfile.ZipFile(archive) as z:
  entries=z.infolist(); seen=set();total=0
  for x in entries:
   p=pathlib.PurePosixPath(x.filename)
   if not p.parts or p.parts[0]!='MASTER' or any(q in ('.','..') or re.search(r'[<>:"\\|?*\x00-\x1f]',q) or q.endswith((' ','.')) or re.match(r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)',q,re.I) for q in p.parts) or stat.S_ISLNK(x.external_attr>>16):raise SystemExit('STOP: unsafe archive path '+x.filename)
   if x.filename.casefold() in seen:raise SystemExit('STOP: case collision '+x.filename)
   seen.add(x.filename.casefold());total+=x.file_size
  if len(entries)!=7835 or len(seen)!=7835:raise SystemExit('STOP: bad entry count')
  if shutil.disk_usage(dest.parent).free<total+128*2**20:raise SystemExit('STOP: not enough disk space')
  dest.mkdir(exist_ok=False)
  for x in entries:
   p=dest.joinpath(*pathlib.PurePosixPath(x.filename).parts)
   if x.is_dir():p.mkdir(parents=True,exist_ok=True);continue
   p.parent.mkdir(parents=True,exist_ok=True)
   with z.open(x) as a,p.open('xb') as b:shutil.copyfileobj(a,b,1024*1024)
 root=dest/'MASTER';rows=list(csv.DictReader((root/'MASTER_LIST.csv').open(encoding='utf-8')))
 assert len(rows)==7834
 for x in rows:
  p=root/x['file']
  if not p.is_file() or p.stat().st_size!=int(x['bytes']) or digest(p)!=x['sha256']:raise SystemExit('STOP: verified extract mismatch '+x['file'])
 env={**os.environ,'CHANNEL_WORK':str(dest/'ChannelWork')}
 rc=subprocess.run([sys.executable,str(root/'RUN.py'),'check'],cwd=root,env=env).returncode
 print('EXTRACTION VERIFIED',len(rows),'RUN.py check exit',rc);return rc
if __name__=='__main__':sys.exit(main())
