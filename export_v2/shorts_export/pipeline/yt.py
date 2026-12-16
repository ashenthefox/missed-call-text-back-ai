#!/usr/bin/env python3
"""Read-only YouTube Data API v3 helper. Key is read from /home/claude/work/.yt_key (never commit it).
usage: yt.py HANDLE [N=50]  -> JSON lines: publishedAt(UTC), dur_s, views, likes, comments, title, tags, desc[:200]"""
import sys,json,re,urllib.request,urllib.parse
K=open('/home/claude/work/.yt_key').read().strip()
def api(path,**q):
    q['key']=K
    with urllib.request.urlopen('https://www.googleapis.com/youtube/v3/'+path+'?'+urllib.parse.urlencode(q),timeout=30) as r: return json.load(r)
def dur(s):
    m=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',s); h,mi,se=[int(x or 0) for x in m.groups()]; return h*3600+mi*60+se
def uploads(handle,n=50):
    c=api('channels',part='contentDetails,statistics,snippet',forHandle=handle.lstrip('@'))['items'][0]
    pl=c['contentDetails']['relatedPlaylists']['uploads']; ids=[]; tok=None
    while len(ids)<n:
        r=api('playlistItems',part='contentDetails',playlistId=pl,maxResults=50,**({'pageToken':tok} if tok else {}))
        ids+=[i['contentDetails']['videoId'] for i in r['items']]; tok=r.get('nextPageToken')
        if not tok: break
    out=[]
    for i in range(0,min(n,len(ids)),50):
        for v in api('videos',part='snippet,contentDetails,statistics',id=','.join(ids[i:i+50]))['items']:
            s=v['statistics']; out.append(dict(id=v['id'],publishedAt=v['snippet']['publishedAt'],dur_s=dur(v['contentDetails']['duration']),views=int(s.get('viewCount',0)),likes=int(s.get('likeCount',0)),comments=int(s.get('commentCount',0)),title=v['snippet']['title'],tags=v['snippet'].get('tags',[]),desc=v['snippet']['description'][:200]))
    return c['statistics'],out
if __name__=='__main__':
    st,o=uploads(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 50)
    print(json.dumps(st))
    for x in o: print(json.dumps(x))
