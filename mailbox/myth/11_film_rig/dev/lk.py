import sys
c=None
for l in open('/home/claude/film/dev/map.tiny'):
    p=l.rstrip('\n').split('\t')
    if p[0]=="tiny": continue
    if p[0]=="c": c=p
    else:
        for q in sys.argv[1:]:
            C,m=q.split('.')
            if c[3].endswith('/'+C) and p[5]==m: print(q,c[2],p[4],p[2])
