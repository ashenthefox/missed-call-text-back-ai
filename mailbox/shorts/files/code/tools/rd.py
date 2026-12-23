import sys,glob,re
vid=sys.argv[1]; off=int(sys.argv[2]) if len(sys.argv)>2 else 0; n=int(sys.argv[3]) if len(sys.argv)>3 else 30000
f=glob.glob('/home/claude/repo_tmp/reference/yt_transcripts_batch2/*/captions/*'+vid+'*')[0]
t=re.sub(r'\[\d+:\d+(:\d+)?\] ','',open(f).read()).replace('\n',' ')
print(f'[{vid} chars {off}-{off+n} of {len(t)}]'); print(t[off:off+n])
