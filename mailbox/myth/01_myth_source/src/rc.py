import socket,struct,sys,re
class R:
    def __init__(s):
        s.s=socket.create_connection(('127.0.0.1',25575),timeout=600); s.i=1; s._r(3,'x')
    def _r(s,t,b):
        b=b.encode(); s.i+=1
        s.s.sendall(struct.pack('<iii',len(b)+10,s.i,t)+b+b'\0\0'); 
        return s._g()
    def _n(s,n):
        d=b''
        while len(d)<n:
            c=s.s.recv(n-len(d)); 
            if not c: raise EOFError
            d+=c
        return d
    def _g(s):
        l,=struct.unpack('<i',s._n(4)); d=s._n(l); return d[8:-2].decode('utf8','replace')
    def __call__(s,c):
        o=s._r(2,c)
        return re.sub('§.','',o)
if __name__=='__main__':
    r=R()
    for l in (sys.argv[1:] or sys.stdin.read().splitlines()):
        if l.strip():
            if l.startswith('sleep'): import time; time.sleep(float(l.split()[1])); continue
            print('>',l); print('  ',r(l)[:1500])
