#!/usr/bin/env python3
"""Append a public-stats snapshot of @shoebilly_67 to state/stats_log.json (needs /home/claude/work/.yt_key). Run every daily run and every check."""
import json,sys,datetime as D,os
sys.path.insert(0,'/home/claude/work/scripts'); sys.path.insert(0,os.path.dirname(__file__))
from yt import uploads
P='/home/claude/host/state/stats_log.json'
st,o=uploads('shoebilly_67',50)
now=D.datetime.now(D.timezone.utc)
snap={'ts':now.isoformat(timespec='minutes'),'channel':{k:st.get(k) for k in ('viewCount','subscriberCount','videoCount')},
 'videos':{x['id']:{'t':x['title'][:60],'pub':x['publishedAt'],'v':x['views'],'l':x['likes'],'c':x['comments'],'d':x['dur_s']} for x in o}}
log=json.load(open(P)) if os.path.exists(P) else []
log.append(snap); json.dump(log,open(P,'w'))
print(len(o),'videos',snap['channel'])
