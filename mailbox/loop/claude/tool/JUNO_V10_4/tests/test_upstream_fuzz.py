import importlib.util,sys,random,tempfile,pathlib,shutil,string,json,types
sp=importlib.util.spec_from_file_location('j',sys.argv[1]);j=importlib.util.module_from_spec(sp);sp.loader.exec_module(j)
d=pathlib.Path(tempfile.mkdtemp(dir='.')).resolve();j.ROOT=d;j.W=d;j.LOG=d/'log';random.seed(5);bad=0
for i in range(3000):
    name=random.choice(['APPROVED_SOURCE_PAIRS.json','read_log.json'])
    good=json.dumps({'a':{'sha':'x'*40}}).encode()
    blob=random.choice([good[:random.randrange(len(good))],bytes(random.randrange(256) for _ in range(random.randrange(60))),b'',b'\0'*50,b'[1,2]',b'null'])
    (d/name).write_bytes(blob)
    try:assert isinstance(j.approved_pairs() if name[0]=='A' else j.read_hist(),dict)
    except Exception as e:bad+=1
print('damaged records: 3000, crashes:',bad)
# command box: nothing outside the list may ever get through
words=['edit','ashen','minecraft','go','setup','full','film','cut','--song','--chorus','..','../x','/etc','a;b','&&','|','$(x)','`x`','"','\\','C:\\x','-rf','rm','x'*80,' ','é','\n','shoebilly','job1','a.py','status','read','fix']
ok_heads={'check','jobs','bootstrap','devices','doctor','read','readiness','ashen','shoebilly','edit','minecraft'};accepted=0;odd=0;crash=0
for i in range(200000):
    cmd=' '.join(random.choice(words) for _ in range(random.randint(1,7)))
    if random.random()<.1:cmd+=''.join(random.choice(string.printable) for _ in range(5))
    try:a=j.parse_command(cmd);accepted+=1
    except (ValueError,RuntimeError):continue
    except Exception:crash+=1;continue
    if a[0] not in ok_heads or any(x in y for y in a for x in ('..',';','|','&','$','`','\\','/etc','\n')):odd+=1
print('commands: 200000, accepted:',accepted,'unsafe accepted:',odd,'unexpected crashes:',crash)
shutil.rmtree(d)
assert (bad,odd,crash)==(0,0,0)
