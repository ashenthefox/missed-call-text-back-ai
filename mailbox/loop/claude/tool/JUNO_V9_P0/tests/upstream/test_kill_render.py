import sys,subprocess,random,tempfile,shutil,collections
random.seed(int(sys.argv[2]));bad=collections.Counter();N=int(sys.argv[3])
for t in range(N):
    d=tempfile.mkdtemp(dir='.')
    for round_ in range(12):
        k=random.randint(1,40) if round_<4 else 0
        r=subprocess.run([sys.executable,'-I','worker.py',sys.argv[1],d,str(k)],capture_output=True,text=True)
        if r.returncode==0:break
        if r.returncode!=-9:
            bad[r.stderr.strip().splitlines()[-1][:150]]+=1;break
    else:bad['never finished']+=1
    shutil.rmtree(d)
print(N,'scenarios, broken:',sum(bad.values()));[print(' ',v,'x',k) for k,v in bad.most_common(8)]
