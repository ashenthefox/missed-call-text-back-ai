import json,re,math
from collections import Counter
segs=json.load(open('tr2.json'))
W={'S1 ground':(0.3,116.4),'S2 names':(118.3,252.8),'S3 haunted son':(257.8,377.2),'S4 poop':(377.3,486.4),'S5 hands':(487.0,600.0),'S6 red (partial)':(607.3,648.0)}
txt={};sen={}
for k,(a,b) in W.items():
    ss=[s for s in segs if a<=s['s']<b]; sen[k]=ss; txt[k]=' '.join(s['t'].strip() for s in ss)
print('story | words | segments | words/s | words per segment')
for k,(a,b) in W.items():
    w=len(txt[k].split()); n=len(sen[k]); d=b-a
    print('%-18s %4d %3d %.2f %.1f'%(k,w,n,w/d,w/n))
F={'We moved in <day> and nobody told us the rule':r'we moved in .{0,30}(nobody|no one) (told|warned)',
 'Nothing happened':r'nothing happened',
 'A man/woman faints/dives + kid faints':r'(fainted|dove|dove into|covered)',
 'Nobody sat near me / sat me alone':r'(nobody sat near me|sat me alone|sat me behind)',
 'They called me <insult>':r'they called me',
 'Something felt off':r'something felt off',
 'The town surrounded me':r'the town surrounded me',
 'Since you came/got here (mayor blame)':r'since you (came|got here)',
 'Then I got it / understood':r'(then i got it|then i understood)',
 'Mayor last-line punchline':r'(and the mayor|in the mayor|the mayor,)',
 'Like and subscribe + joke':r'like,? and subscribe|like and subscribe',
 'A hundred/40 years waiting':r'(hundred years|40 years|100 years|99 years|50 years)',
 'Thursday event (victim taken)':r'(on thursday|wednesday, it was|thursday, my)',
 'Hero told to stay alone in the square':r'(square)',
 'It wasnt after me / didnt eat people':r"(didn't take people|wasn't after me|didn't eat people|wasn't a hill|wasn't thunder|my son wasn't)"}
print('\nformula line | stories containing it (of 6)')
for k,pat in F.items():
    hits=[n for n,t in txt.items() if re.search(pat,t,re.I)]
    print('%-48s %d  %s'%(k,len(hits),[h.split()[0] for h in hits]))
# similarity: tf-idf cosine
stop=set('the a an and of to in it he she i my was is that this with for on at they them you your his her we our as by but not'.split())
def vec(t):
    ws=[w for w in re.findall(r"[a-z']+",t.lower()) if w not in stop]
    return Counter(ws)
V={k:vec(t) for k,t in txt.items()}
df=Counter(w for v in V.values() for w in v)
N=len(V)
def tf(v): return {w:c*math.log((N+1)/(df[w]+0.5)) for w,c in v.items()}
T={k:tf(v) for k,v in V.items()}
def cos(a,b):
    num=sum(a[w]*b.get(w,0) for w in a); da=math.sqrt(sum(x*x for x in a.values())); db=math.sqrt(sum(x*x for x in b.values()))
    return num/(da*db)
ks=list(V)
print('\ncosine (tf-idf, stopwords removed):')
print(' '*18+' '.join('%-6s'%k.split()[0] for k in ks))
for a in ks: print('%-18s'%a+' '.join('%.2f  '%(1.0 if a==b else cos(T[a],T[b])) for b in ks))
# shared 3-grams across stories
def grams(t,n=3):
    ws=re.findall(r"[a-z']+",t.lower()); return Counter(tuple(ws[i:i+n]) for i in range(len(ws)-n+1))
G={k:grams(t) for k,t in txt.items()}
common=Counter()
for k,g in G.items():
    for x in g: common[x]+=1
sh=[(x,c) for x,c in common.items() if c>=3 and not set(x)<=stop]
print('\n3-grams in >=3 stories:',sorted(sh,key=lambda z:-z[1])[:25])
# shared fraction: share of each story's words inside 3-grams found in another story
for k,g in G.items():
    other=set(x for kk,gg in G.items() if kk!=k for x in gg)
    inside=sum(c for x,c in g.items() if x in other); tot=sum(g.values())
    print('%-18s %.0f%% of 3-grams appear in another story'%(k,100*inside/tot))
# sentence length
import statistics as st
for k in W:
    L=[len(s['t'].split()) for s in sen[k]]
    print('%-18s median words/seg %d  max %d'%(k,st.median(L),max(L)))
