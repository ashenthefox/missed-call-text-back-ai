import json,sys,statistics as S,datetime as D
from yt import api,uploads
H="hisytstory herytstory lowpolyshorts nykentertain zeckfelms kubefilms24 lowpolypaws zawpolyshorts NickliesCat sambucha dailydoseofinternet kurzgesagt BrightSide Genial markrober boxtoxtv YounesZarou NoelRobinson tsurikishow Ridddle fern SickScience Onevilage notvixios".split()
# discovery
qs=["3D animated explainer shorts everyday objects","3D animation true story shorts","low poly animation shorts facts","blender 3D animation why does shorts","animated science facts shorts 3D"]
disc={}
for q in qs:
    try:
        r=api('search',part='snippet',q=q,type='channel',maxResults=15,order='viewCount')
        for i in r['items']: disc[i['snippet']['channelId']]=i['snippet']['title']
    except Exception as e: print('search fail',e)
print('discovered',len(disc),file=sys.stderr)
res=[]
def run(h=None,cid=None):
    try:
        if cid:
            c=api('channels',part='contentDetails,statistics,snippet',id=cid)['items'][0]
            h=c['snippet'].get('customUrl') or cid
            pl=c['contentDetails']['relatedPlaylists']['uploads']
            r=api('playlistItems',part='contentDetails',playlistId=pl,maxResults=50)
            ids=[i['contentDetails']['videoId'] for i in r['items']]
            vs=api('videos',part='snippet,contentDetails,statistics',id=','.join(ids))['items']
            import re
            from yt import dur
            o=[dict(publishedAt=v['snippet']['publishedAt'],dur_s=dur(v['contentDetails']['duration']),views=int(v['statistics'].get('viewCount',0)),title=v['snippet']['title'],tags=v['snippet'].get('tags',[]),desc=v['snippet']['description'][:200]) for v in vs]
            st=c['statistics']
        else:
            st,o=uploads(h,50)
        res.append(dict(handle=h,subs=int(st.get('subscriberCount',0)),videos=int(st['videoCount']),up=o))
    except Exception as e: print('skip',h or cid,str(e)[:60],file=sys.stderr)
for h in H: run(h=h)
for cid in disc: run(cid=cid)
json.dump(res,open('/home/claude/work/census.json','w'))
print(len(res))
