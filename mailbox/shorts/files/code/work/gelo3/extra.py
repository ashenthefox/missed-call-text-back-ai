import re, json, statistics as st
from datetime import date
D='/home/claude/work/gelo3/'
P=json.load(open(D+'parsed.json'))
es={r['id']:r for r in P['es']}
en={r['id']:r for r in P['en_lat']+P['en_pop']}
# confident December pairs (title translation matches exactly in meaning)
pairs=[('Wq0LGIZdMAM','Uv61ok45xS4'),('tfPKd81eOeE','mne1KGH2ts4'),('JuCwjovDz3Q','XEa_cfDg3J0'),('CRgJ3ftSIUE','LG2SUMch4bs'),
('LpeB2QlV5HA','8DEUVU7tKaA'),('tnXAZcfLCsg','kj2gHhjih6I'),('S5sUE3hjr9w','ExnlcU-kfCQ'),('A9TdRJSc5Iw','giJLvirlw2o'),
('1BYdxBCpuEQ','dxEJpVAbTAc'),('BvMVgPQBk2g','6h1AJjmk6Z8'),('Ogc5XZYQE0c','Ki2o3moCfyA')]
def endate(s):
    m=re.match(r'(\d+) hours? ago',s)
    if m: return date(2026,12,12)
    from datetime import datetime
    return datetime.strptime(s,'%d %b %Y').date()
lags=[];dd=[]
for e,s in pairs:
    se=es[s]; ee=en[e]
    sd=date.fromisoformat(se['ts'][:10]); ed=endate(ee['date'])
    lags.append((ed-sd).days); dd.append(se['dur']-ee['dur'])
    print('%s <- %s  es %s  en %s  lag %dd  es %.2fM en %dk  dur diff %.0f'%(e,s,sd,ed,(ed-sd).days,se['views']/1e6,ee['views']/1e3,se['dur']-ee['dur']))
print('Dec lag days: median',st.median(lags),'min',min(lags),'max',max(lags))
print('Spanish minus English duration (s): mean %.1f median %.1f'%(st.mean(dd),st.median(dd)))
# October pairs duration diff
tab=P['tabD']
od=[]
for t in tab:
    if t['en_id'] in en and t['es_id'] in es:
        od.append(es[t['es_id']]['dur']-en[t['en_id']]['dur'])
print('Oct duration diff mean %.1f'%st.mean(od), od)
# comments: scan Spanish file lines for catchphrase quotes in top-2 comments
lines=[l for l in open(D+'es_record.txt',encoding='utf8').read().splitlines() if l.startswith(('POPULAR |','LATEST |')) and l.count(' | ')>20]
pat=re.compile(r'desde que llegaste|desde que llegastes|nadie nos cont|alcalde|en este pueblo',re.I)
struct=re.compile(r'estos videos|sus v[ií]deos|todos los videos|todos los v[ií]deos|trama|en todos los shorts|el ciclo es|se repiten|repetitiv',re.I)
cp=cs=0; tot=0; hits=[];sh=[]
for l in lines:
    p=[x.strip() for x in l.split(' | ')]
    top, tl, sec, sl = p[-5], p[-4], p[-3], p[-2]
    tot+=1
    if pat.search(top) or pat.search(sec): cp+=1; hits.append((p[0],p[1],tl,sl))
    if struct.search(top) or struct.search(sec): cs+=1; sh.append((p[0],p[1],tl,sl))
print('shorts with catchphrase/mayor in top-2 comments: %d of %d'%(cp,tot))
print(hits)
print('shorts with a structure-exposé/repetitive comment in top-2: %d of %d'%(cs,tot)); print(sh)
# likes of catchphrase comments
def lk(s):
    s=s.lower().replace(',','')
    m=re.match(r'([\d.]+)([km]?)',s)
    return float(m.group(1))*{'':1,'k':1e3,'m':1e6}[m.group(2)] if m else None
print('max catchphrase-comment likes:', max(lk(h[2]) or 0 for h in hits))
# English: top-3 comments, count mentions of sameness, mayor, "no one told us"
en_raw=open(D+'en_audit.txt',encoding='utf8').read()
tops=re.findall(r'- Top comment \d \((\d[\d.,k]*) likes?\): (.*)',en_raw)
same=re.compile(r'always|same|every story|script|usual|ends up in the',re.I)
sm=[(a,b[:70]) for a,b in tops if same.search(b)]
print('english top-3 comments total',len(tops),'sameness/formula mentions',len(sm)); print(sm)
# pet short
for r in P['en_pop']:
    if r['id']=='ZyoWLmHTaWk': print('pet', r['views'],r['comments'],r['likes'])
# 344 shorts / days
from datetime import date as d_
print('English shorts per day since 12 Oct:', 344/((d_(2026,12,12)-d_(2026,10,12)).days))
