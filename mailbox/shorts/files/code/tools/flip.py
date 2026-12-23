import csv,sys
q='/home/claude/repo_tmp/state/transcript_review_queue.csv'
r=list(csv.reader(open(q)))
d=set(sys.argv[1:])
n=0
for x in r:
    if len(x)>1 and x[1] in d: x[0]='FULL'; n+=1
csv.writer(open(q,'w',newline='')).writerows(r)
left=[x for x in r if len(x)>5 and x[0]!='FULL' and x[0]!='status']
print('flipped',n,'FULL',sum(1 for x in r if x[0]=='FULL'),'left',len(left),'words',sum(int(x[3]) for x in left if x[3].isdigit()))
