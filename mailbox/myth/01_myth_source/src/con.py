# console driver through a fifo: send commands, return log output
import sys,time,re,os
B='/home/claude/myth/srv/'
def size(): return os.path.getsize(B+'log.txt')
def send(c):
    with open(B+'in','w') as f: f.write(c+'\n')
def run(c,wait=.25,quiet=False):
    p=size(); send(c); time.sleep(wait)
    f=open(B+'log.txt','rb'); f.seek(p); t=f.read().decode('utf8','replace')
    return '\n'.join(re.sub(r'§.','',re.sub(r'^\[[\d:]+\] \[([^\]]*)\]: ','',l)) for l in t.splitlines())
if __name__=='__main__':
    for l in sys.stdin.read().splitlines():
        l=l.strip()
        if not l or l[0]=='#': continue
        if l.startswith('sleep'):
            p=size(); time.sleep(float(l.split()[1]));
            f=open(B+'log.txt','rb'); f.seek(p); t=f.read().decode('utf8','replace')
            print('  ~',l,'\n'+t[:3000] if t else ''); continue
        print('>',l[:150]); o=run(l); print('  ',o[:int(os.environ.get('N',900))])
