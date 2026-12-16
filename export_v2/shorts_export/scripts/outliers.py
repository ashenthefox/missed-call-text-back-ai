import json,sys,datetime as D,re
from yt import api,dur
qs=["why does 3D animation","low poly animation facts","how it works 3D animated","what your cat thinks","3D animated explained you","blender animation science short","everyday objects explained animation","3D animation true story","animated facts you never knew","survive 3D animation","brain facts animation","gaming physics animation explained"]
after=(D.datetime(2026,12,9,tzinfo=D.timezone.utc)-D.timedelta(days=45)).strftime('%Y-%m-%dT00:00:00Z')
ids={}
for q in qs:
    for order in ('viewCount',):
        try:
            r=api('search',part='snippet',q=q,type='video',videoDuration='short',order=order,publishedAfter=after,maxResults=50,relevanceLanguage='en')
            for i in r['items']: ids[i['id']['videoId']]=i['snippet']['channelId']
        except Exception as e: print('fail',q,str(e)[:60],file=sys.stderr)
print(len(ids),'videos',file=sys.stderr)
vl=list(ids)
V=[]
for i in range(0,len(vl),50):
    V+=api('videos',part='snippet,contentDetails,statistics',id=','.join(vl[i:i+50]))['items']
chs=list({v['snippet']['channelId'] for v in V}); C={}
for i in range(0,len(chs),50):
    for c in api('channels',part='statistics,snippet',id=','.join(chs[i:i+50]))['items']: C[c['id']]=c
rows=[]
for v in V:
    d=dur(v['contentDetails']['duration'])
    if d>75: continue
    c=C[v['snippet']['channelId']]; subs=int(c['statistics'].get('subscriberCount',0)); views=int(v['statistics'].get('viewCount',0))
    rows.append(dict(id=v['id'],title=v['snippet']['title'],ch=c['snippet']['title'],subs=subs,views=views,ratio=views/max(subs,1),dur=d,pub=v['snippet']['publishedAt'],likes=int(v['statistics'].get('likeCount',0)),com=int(v['statistics'].get('commentCount',0)),tags=len(v['snippet'].get('tags',[])),desc=v['snippet']['description'][:80]))
json.dump(rows,open('/home/claude/work/outliers.json','w'))
print(len(rows))
