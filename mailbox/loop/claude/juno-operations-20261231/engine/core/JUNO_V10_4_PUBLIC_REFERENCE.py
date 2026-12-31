"""Juno's single-file local Windows dashboard. Run with a trusted Python interpreter after normal Windows security review.
All extracted sources, tools, caches, and reports stay in Downloads/Juno.
No uploads, posts, account changes, purchases, or deletion of originals.
"""
import base64, hashlib, io, json, os, pathlib, platform, shutil, subprocess, sys, time, urllib.request, zipfile, traceback
from pathlib import Path
for _s in (sys.stdout,sys.stderr):
    try:_s.reconfigure(errors='replace')
    except (AttributeError,ValueError):pass
HERE=Path(__file__).resolve().parent; JUNO=HERE.parent; ROOT=JUNO/'03_WORK'/('J10_4_clean' if '--clean-first' in sys.argv or '--clean-repeat' in sys.argv else 'JUNO_NATIVE_RUNTIME_V10_4'); MASTER=ROOT/'MASTER'; TOOLS=ROOT/'_bootstrap_v9'; LOG=ROOT/'JUNO_V9.log'
# Resolve the source-local creative overlay even when imported by standalone test runners.
if str(HERE) not in sys.path:sys.path.insert(0,str(HERE))
ARCHIVE=JUNO/'MASTER READY'/'MASTER_25DEC_UPDATE12_COMPLETE.zip'
ARCHIVE_BYTES=1315238264
FFMPEG_URL='https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip'
FFMPEG_SHA='b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd'
DATA_B64='__LOCAL_OWNER_PAYLOAD__'
DATA_SHA='85c63c19d092ae54c038ca28fc18846113199b3b3dc1b99ddae529d85e787f15'
# --- Embedded creative operations and complete private source corpus (owner 28 Dec) ---
CREATIVE_CONTRACT_JSON='{}'  # owner-private contract omitted; incomplete runtime reference.
CREATIVE_BRAIN_SHA='8b720708eb1965116dcaf13d4b450564e81261122f2e1c0b3138fcff789d8542'

def creative_contract(lane=None):
    c=json.loads(CREATIVE_CONTRACT_JSON)
    from CREATIVE_BRAIN.ashen_pivot_context import apply_contract
    c=apply_contract(c,lane)
    if lane is not None:
        require(lane in c['lanes'],'Unknown creative lane')
        c['active_lane']=lane;c['active_rules']=c['lanes'][lane]
    return c

def creative_brain_status(strict=False):
    # Read-only hash verification, not a claim of fresh semantic read or publication.
    root=safe_path(HERE/'CREATIVE_BRAIN');p=root/'BRAIN_MANIFEST.json'
    if not p.is_file():
        require(not strict,'Creative Brain bundle is missing: restore full owner package')
        return {'ready':False,'status':'owner brain bundle missing','embedded_contract':True}
    require(sha(safe_path(p))==CREATIVE_BRAIN_SHA,'Creative Brain manifest changed; preserve it and restore verified owner package')
    manifest=json.loads(p.read_bytes())
    for relative,entry in manifest.items():
        rel=pathlib.PurePosixPath(relative)
        require(not rel.is_absolute() and '..' not in rel.parts,'Invalid brain manifest path')
        f=safe_path(root.joinpath(*rel.parts));require(f.is_file() and f.stat().st_size==entry['bytes'] and sha(f)==entry['sha256'],'Brain source mismatch: '+relative)
    idx=json.loads((root/'FULL_CAPTION_INDEX.json').read_bytes());allm=json.loads((root/'ALL_ARCHIVE_MEMBERS_SHA256.json').read_bytes());chat=json.loads((root/'FULL_CREATIVE_CHAT_27_28DEC.json').read_bytes())
    require(len(idx)==391 and len({x['video_id'] for x in idx})==365 and len(allm)==409 and len(chat)==174,'Brain corpus count mismatch')
    return {'ready':True,'status':'complete verified owner evidence bundle','contract_version':creative_contract()['version'],'files':len(manifest),'archives':len({x['archive'] for x in idx}),'caption_occurrences':len(idx),'unique_video_ids':len({x['video_id'] for x in idx}),'archive_members':len(allm),'exact_chat_messages':len(chat),'manifest_sha256':CREATIVE_BRAIN_SHA}

def creative_transcript(video_id):
    require(re.fullmatch(r'[A-Za-z0-9_-]{11}',video_id) is not None,'Expected an exact source video ID')
    creative_brain_status(True);root=HERE/'CREATIVE_BRAIN';items=json.loads((root/'FULL_CAPTION_INDEX.json').read_bytes());matches=[x for x in items if x['video_id']==video_id];require(matches,'No collected original caption for this video')
    out=[]
    for x in matches:
        with zipfile.ZipFile(safe_path(root/'RAW_ARCHIVES'/x['archive'])) as z:raw=z.read(x['member'])
        require(len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'],'Caption checksum mismatch')
        out.append({**x,'text':raw.decode('utf-8','replace')})
    return out

def creative_feedback_path():
    return local(JUNO/'03_WORK'/'JUNO_CREATIVE_OPERATIONS_V10_4'/'OWNER_FEEDBACK_APPEND_ONLY.json')

def creative_live_feedback():
    p=creative_feedback_path()
    if not p.is_file():return []
    rows=readrec(p);require(isinstance(rows,list),'Malformed creative feedback ledger')
    for row in rows:
        require(isinstance(row,dict) and set(row)=={'utc','role','text','sha256'},'Malformed feedback record')
        val={k:row[k] for k in ('utc','role','text')};require(digest(val)==row['sha256'],'Feedback ledger hash mismatch')
    return rows

def append_creative_feedback(path):
    # Owner-visible messages supplied by the assistant/owner, never private reasoning or credentials.
    source=local(Path(path).resolve());require(source.is_file() and source.stat().st_size<=4*1024*1024,'Feedback import requires a bounded JSON file inside Juno')
    raw=json.loads(source.read_bytes());require(isinstance(raw,list) and len(raw)<=1000,'Feedback import must contain 1–1000 visible message records')
    existing=creative_live_feedback();seen={r['sha256'] for r in existing};old=list(existing)
    for row in raw:
        require(isinstance(row,dict) and set(row)=={'utc','role','text'},'Only exact UTC, role and visible text are accepted')
        require(row['role'] in ('user','Juno') and isinstance(row['text'],str) and 0<len(row['text'])<=100000,'Invalid feedback text or role')
        date=datetime.datetime.fromisoformat(row['utc'].replace('Z','+00:00'));require(date.tzinfo is not None,'Feedback timestamp needs timezone')
        k=digest(row)
        if k not in seen:existing.append({**row,'sha256':k});seen.add(k)
    record(creative_feedback_path(),existing)
    return {'previous':len(old),'imported':len(existing)-len(old),'total':len(existing),'status':'append-only verified owner-visible feedback; immutable original preserved'}

def creative_context(lane=None):
    status=creative_brain_status(True);root=HERE/'CREATIVE_BRAIN'
    return {'contract':creative_contract(lane),'brain_status':status,'full_visible_chat':json.loads((root/'FULL_CREATIVE_CHAT_27_28DEC.json').read_bytes()),'latest_append_only_feedback':creative_live_feedback(),'full_caption_index':json.loads((root/'FULL_CAPTION_INDEX.json').read_bytes()),'research_receipt_files':[str(p.relative_to(root)) for p in sorted((root/'RESEARCH_RECEIPTS').iterdir()) if p.is_file()]}

def creative_input_template(lane):
    c=creative_contract(lane)
    if lane in ('ashen','minecraft'):
        from CREATIVE_BRAIN.ashen_pivot_context import prep_template
        return prep_template(lane,c['version'])
    return {'schema':1,'lane':lane,'title':'','hook':'','shock_family':'','first_frame_action':'','first_frame_seconds':None,'payoff':'','source_receipt':'','queue_checked_utc':'','facts_or_gameplay_evidence':[],'current_owner_exact_hook':None,'contract_version':c['version'],'state':'FILL_BEFORE_PRODUCTION'}

def creative_input_errors(lane,d):
    if lane in ('ashen','minecraft'):
        from CREATIVE_BRAIN.ashen_pivot_context import blocked_execution_errors
        return blocked_execution_errors(lane,d)
    c=creative_contract(lane);r=c['active_rules'];errors=[]
    if not isinstance(d,dict):return ['creative input must be an object']
    if d.get('lane')!=lane or d.get('contract_version')!=c['version']:errors.append('Current lane/creative contract version mismatch')
    for k in ('title','hook','shock_family','first_frame_action','payoff','source_receipt','queue_checked_utc'):
        if not isinstance(d.get(k),str) or not d[k].strip():errors.append('Missing '+k)
    if d.get('shock_family') not in r['shock_families']:errors.append('Choose explicit lane-specific shock family; no lukewarm generic explanation')
    hook=d.get('hook') if isinstance(d.get('hook'),str) else '';title=d.get('title') if isinstance(d.get('title'),str) else ''
    if len(title)>100:errors.append('Title exceeds 100 characters')
    if len(hook.split())>30 and lane!='minecraft':errors.append('Too many opening words: make shock immediate')
    if lane=='shoebilly' and re.search(r'\bbutthole\b',hook+' '+title,re.I):errors.append('Owner expressly forbids this explicit word in ShoeBilly')
    supplied=d.get('current_owner_exact_hook')
    if supplied is not None and (not isinstance(supplied,str) or hook!=supplied):errors.append('Current exact owner hook must be kept verbatim')
    if lane=='minecraft' and re.search(r'\bhardest\b',hook,re.I) and d.get('owner_released_reserved_hook') is not True:errors.append('Hardest-player hook reserved for later owner instruction')
    t=d.get('first_frame_seconds');
    if isinstance(t,bool) or not isinstance(t,(int,float)) or not 0<=t<=2:errors.append('First shock event must occur within 2 seconds')
    if not isinstance(d.get('facts_or_gameplay_evidence'),list) or not d['facts_or_gameplay_evidence'] or not all(isinstance(x,str) and x.strip() for x in d['facts_or_gameplay_evidence']):errors.append('Actual factual/gameplay/footage evidence required')
    stamp=d.get('queue_checked_utc','')
    try:
        q=datetime.datetime.fromisoformat(stamp.replace('Z','+00:00'));require(q.tzinfo is not None,'Timestamp lacks timezone')
    except (ValueError,AttributeError,TypeError,RuntimeError):errors.append('Real queue check timestamp with timezone required')
    return errors

def require_creative_job(lane,name):
    from CREATIVE_BRAIN.ashen_pivot_context import guard_native_execution
    guard_native_execution(lane)
    d=job(lane,name);p=d/'creative-input.json'
    if not p.is_file():
        require(not (d/'creative-brief.json').exists(),'Creative-input document missing from a new creative job')
        return # original legacy job preserved, not retroactively mutated
    creative_brain_status(True);source=readrec(p);errors=creative_input_errors(lane,source);require(not errors,'Creative input blocked: '+' | '.join(errors));return source

def prepare_next_video(name):
    name=slug(name);status=creative_brain_status(True);c=creative_contract();d=local(JUNO/'03_WORK'/'JUNO_CREATIVE_OPERATIONS_V10_4'/name)
    require(not d.exists(),'Existing operation preserved; choose a new operation name')
    d.mkdir(parents=True);record(d/'operation.json',{'id':name,'state':'PLAN_READY_NOT_RENDERED_OR_PUBLISHED','contract':c,'brain':status,'latest_append_only_feedback':creative_live_feedback(),'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'lanes':{k:{'status':'PREPRODUCTION_ONLY_NATIVE_EVIDENCE_PENDING' if k in ('ashen','minecraft') else 'QUEUE_AND_STATS_CHECK_REQUIRED','creative_input':creative_input_template(k)} for k in c['lanes']},'notes':'This controller stores and enforces the operation. Actual creative generation, native source production and authorization still need the real assistant/owner inputs. No simulated results.'});log('Full next-video operation created '+str(d));return d

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,why):
    if not ok:raise RuntimeError(why)
def safe_path(p):
    p=Path(p).absolute()
    for q in (p,*p.parents):
        require(not q.is_symlink() and not getattr(q,'is_junction',lambda:False)() and
                not (sys.platform=='win32' and q.exists() and getattr(q.lstat(),'st_file_attributes',0)&1024),
                'Linked or redirected path refused: '+str(q))
    return p
def write_exact(p,b):
    p=safe_path(p);p.parent.mkdir(parents=True,exist_ok=True)
    if p.is_file() and p.stat().st_size==len(b) and sha(p)==hashlib.sha256(b).hexdigest():return
    tmp=p.with_name(p.name+'.new-%d'%time.time_ns())
    try:
        with tmp.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
        if p.is_file():
            backup=p.with_name(p.name+'.old-%d'%time.time_ns())
            # Preserve the old bytes without removing the canonical record before commit.
            try:os.link(p,backup)
            except OSError:
                with p.open('rb') as src,backup.open('xb') as dst:
                    shutil.copyfileobj(src,dst,1024*1024);dst.flush();os.fsync(dst.fileno())
        again(lambda:os.replace(tmp,p),'File held: '+p.name,wait=1)
    finally:
        tmp.unlink(missing_ok=True)

def log(s):
    print(s,flush=True)
    try:
        LOG.parent.mkdir(parents=True,exist_ok=True)
        with LOG.open('a',encoding='utf-8') as f:f.write(s+'\n')
    except OSError as e:print('LOG WRITE BLOCKED: '+str(e),file=sys.stderr,flush=True)
def resolve_exe(name,env=None):
    name=str(name)
    if os.path.dirname(name):return name
    path=next((v for k,v in (env or os.environ).items() if k.upper()=='PATH'),None)
    return shutil.which(name,path=path) or name
def run(args,env=None,check=True,cwd=None):
    try:
        args=[resolve_exe(args[0],env),*args[1:]]
        log('RUN '+str(args[0])+' '+ ' '.join(map(str,args[1:3])))
        from collections import deque
        out=deque(maxlen=5000)
        try:f=LOG.open('a',encoding='utf-8')
        except OSError as e:f=None;print('LOG WRITE BLOCKED: '+str(e),file=sys.stderr,flush=True)
        try:
            with subprocess.Popen([str(x) for x in args],env=env,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',bufsize=1) as proc:
                for line in proc.stdout:
                    out.append(line)
                    if f is not None:
                        try:f.write(line);f.flush()
                        except OSError as e:
                            try:f.close()
                            except OSError:pass
                            f=None;print('LOG WRITE BLOCKED: '+str(e),file=sys.stderr,flush=True)
                    print(line,end='',flush=True)
                rc=proc.wait()
        finally:
            if f is not None:
                try:f.close()
                except OSError:pass
        r=subprocess.CompletedProcess(args,rc,''.join(out))
        if check:require(r.returncode==0,'Command failed: exit '+str(r.returncode)+'; see native log')
        return r
    except FileNotFoundError:raise RuntimeError('Executable not found: '+str(args[0]))
def again(fn,what,tries=3,wait=5):
    for i in range(tries):
        try:return fn()
        except Exception as e:
            if i==tries-1:raise
            log('%s failed (%s); trying again %d of %d'%(what,e,i+2,tries));time.sleep(wait*(i+1))
def load_json(p,default):
    p=safe_path(p)
    if not p.is_file():return default
    try:
        v=json.loads(p.read_text(encoding='utf-8'))
        if isinstance(v,type(default)):return v
    except (ValueError,UnicodeError):pass
    p.rename(p.with_name(p.name+'.damaged-%d'%time.time_ns()));log('Set aside a damaged record: '+p.name);return default
def healthy_venv(d,expected_version=None):
    d=safe_path(d);cfg=d/'pyvenv.cfg';exe=d/'Scripts'/'python.exe'
    valid=bool(cfg.is_file() and cfg.stat().st_size and exe.is_file() and exe.stat().st_size)
    if valid and sys.platform=='win32':
        safe_path(cfg);safe_path(exe);valid=False
        for attempt in range(2):
            try:
                r=subprocess.run([str(exe),'-I','-c','import struct,sys,platform;sys.exit(struct.calcsize("P")!=8 or sys.version_info[:2]<(3,11) or (bool(sys.argv[1]) and platform.python_version()!=sys.argv[1]))',expected_version or ''],
                                 stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=30)
                valid=r.returncode==0
            except (OSError,subprocess.TimeoutExpired):valid=False
            if valid:break
            if attempt==0:time.sleep(1)
    if d.exists() and not valid:
        set_aside(d);log('Set aside a half-made or unlaunchable environment: '+d.name)
    return valid
def extract_data():
    raw=base64.b64decode(DATA_B64);require(hashlib.sha256(raw).hexdigest()==DATA_SHA,'Embedded resource hash mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for n in z.namelist():
            require(Path(n).name==n and not n.startswith('.'),'Unexpected embedded resource path')
            write_exact(TOOLS/n,z.read(n))
def activate_ffmpeg(env):
    # Always use both members of the verified local archive, never a stray CWD executable.
    set_path(env,[])
    d=safe_path(ROOT/'_runtime'/'ffmpeg');d.mkdir(parents=True,exist_ok=True);zpath=safe_path(d/'ffmpeg-9.1-essentials_build.zip')
    if zpath.exists() and sha(zpath)!=FFMPEG_SHA:zpath.rename(d/('ffmpeg.zip.bad-%d'%time.time_ns()))
    if not zpath.exists():
        log('Fetching pinned portable FFmpeg from its published official release.')
        temp=safe_path(d/'ffmpeg.part')
        # Preserve each failed attempt independently, including pre-existing interrupted downloads.
        def preserve_partial():
            if temp.exists():
                temp.rename(d/('ffmpeg.part.bad-'+str(os.getpid())+'-'+str(time.time_ns())))
        preserve_partial()
        def get():
            try:
                with urllib.request.urlopen(FFMPEG_URL,timeout=60) as src,temp.open('xb') as dst:
                    shutil.copyfileobj(src,dst,1024*1024);dst.flush();os.fsync(dst.fileno())
                require(sha(temp)==FFMPEG_SHA,'FFmpeg download incomplete or altered')
            except BaseException:
                preserve_partial()
                raise
        again(get,'FFmpeg download')
        temp.rename(zpath)
    require(sha(zpath)==FFMPEG_SHA,'FFmpeg archive SHA mismatch')
    with zipfile.ZipFile(zpath) as z:
        for n in ('ffmpeg.exe','ffprobe.exe'):
            matches=[x for x in z.namelist() if x.endswith('/bin/'+n)]
            require(len(matches)==1,'FFmpeg member missing')
            write_exact(d/n,z.read(matches[0]))
        lic=[x for x in z.namelist() if x.endswith('/LICENSE')]
        if len(lic)==1:write_exact(d/'LICENSE.txt',z.read(lic[0]))
    set_path(env,[d]);set_path(os.environ,[d])
    for tool in ('ffmpeg','ffprobe'):
        target=d/(tool+'.exe')
        require(target.is_file(),'Missing portable '+tool)
        run([target,'-version'],env,cwd=d)
    run([sys.executable,'-I','-c',NESTED_PROBE,str(d)],env,cwd=d)

NESTED_PROBE='''import sys,os,pathlib,shutil,subprocess
for n in ("ffmpeg","ffprobe"):
    p=shutil.which(n)
    expected=pathlib.Path(sys.argv[1])/(n+(".exe" if os.name=="nt" else ""))
    if not p or not expected.samefile(p):raise SystemExit("Wrong PATH for "+n)
    subprocess.run([p,"-version"],stdout=subprocess.DEVNULL,check=True)
    subprocess.run([n,"-version"],stdout=subprocess.DEVNULL,check=True)
    print("Nested executable verified",p)'''

def protect_install_space():
    olds=[JUNO/'03_WORK'/n for n in ('JUNO_NATIVE_RUNTIME_26DEC','JUNO_NATIVE_RUNTIME_V10_1','JUNO_NATIVE_RUNTIME_V10_2','JUNO_NATIVE_RUNTIME_V10_3','JUNO_NATIVE_RUNTIME_V10_3_1','JUNO_NATIVE_RUNTIME_V10_4')]
    olds=[p for p in olds if p.is_dir() and p!=ROOT]
    if not olds:return
    free=shutil.disk_usage(ROOT).free
    if not (ROOT/'MASTER'/'MASTER_LIST.csv').is_file():
        need=10*GIB
        for old in olds:
            measured=tree_size([old/n for n in ('MASTER','_runtime','_models','ChannelWork/shorts')])
            require(not measured['partial'],'Cannot measure the existing installation; retain it and inspect drive space.')
            need=max(need,measured['logical_bytes'])
        need+=SHORT_MIN
        require(free>=need,'Candidate install would risk the existing runtime disk reserve; need %.2f GiB, have %.2f.'%(need/GIB,free/GIB))
    else:
        installed=all(p.is_file() for p in (RENDER,TTS,EDIT))
        reserve=SHORT_MIN+(2 if installed else 10)*GIB
        require(free>=reserve,'Candidate setup needs its own working space plus the existing 6 GiB reserve.')

def main():
    require(os.name=='nt' and platform.machine().upper() in ('AMD64','X86_64'),'Windows x64 required')
    LAST_SETUP.clear()
    safe_path(ROOT).mkdir(parents=True,exist_ok=True);log('Juno native bootstrap started; source originals remain untouched.')
    protect_install_space()
    extract_data();sys.path.insert(0,str(TOOLS))
    from restore_base import master_rows, verify_archive, restore, check_path
    require(ARCHIVE.is_file() and ARCHIVE.stat().st_size==ARCHIVE_BYTES,'Exact owner master missing or size mismatch')
    check_path(ROOT);check_path(ARCHIVE)
    log('Verifying all 7,841 owner-master ZIP entries before extraction.')
    with zipfile.ZipFile(ARCHIVE) as z:
        rows=master_rows(z);verify_archive(z,rows,'MASTER/')
        missing=0
        for entry in z.infolist():
            if not entry.filename.startswith('MASTER/') or entry.is_dir():continue
            dest=MASTER/Path(entry.filename).relative_to('MASTER')
            if not dest.is_file() or dest.stat().st_size!=entry.file_size:missing+=entry.file_size
        require(shutil.disk_usage(ROOT).free>=missing+GIB,'Insufficient space for owner-master restore plus 1 GiB; prior install preserved.')
        if rows:
            check_path(MASTER);check_path(MASTER/'MASTER_LIST.csv')
            log('Original manifest '+repair_manifest(z,MASTER))
        receipt=restore(z,rows,'MASTER/',MASTER)
    reference_summary={}
    if rows:
        comparison=compare_sources()
        reference_summary={'same':sum(v['equal'] for v in comparison.values()),'total':len(comparison)}
        write_exact(ROOT/'REFERENCE_V9.json',json.dumps(comparison,indent=1).encode())
    log(json.dumps({'owner_master':receipt}))
    free=shutil.disk_usage(ROOT).free;log('Free bytes before runtime installation: '+str(free))
    if '--check-only' in sys.argv:return 0
    installed=all((ROOT/x/'Scripts'/'python.exe').is_file() for x in ('ChannelWork/shorts/shorts_export/venv','ChannelWork/shorts/shorts_export/venv_tts','_runtime/edit312'))
    need=(2 if installed else 10)*1024**3
    require(free>=need,'Less than %d GiB free; source verified, runtime setup safely stopped.'%(need//1024**3))
    env={**os.environ,'UV_PYTHON_INSTALL_DIR':str(ROOT/'_runtime'/'python'),'UV_CACHE_DIR':str(ROOT/'_runtime'/'uv-cache'),'UV_NO_CACHE':'1','UV_NO_PROJECT':'1','HF_HUB_DISABLE_IMPLICIT_TOKEN':'1','HF_HOME':str(ROOT/'_models'/'hf-cache'),'HF_HUB_DISABLE_XET':'1','XDG_CACHE_HOME':str(ROOT/'_models'/'cache'),'CHANNEL_WORK':str(ROOT/'ChannelWork'),'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8','CB_DEVICE':'cpu','ZS_DEVICE':'CPU'}
    for k in ('TOOL_TEST','CB_FAKE_DIR','CB_REF','PYTHONPATH','PYTHONHOME','PYTHONOPTIMIZE'):env.pop(k,None)
    m=mem_status()
    require(not m or m['available_bytes']>=GIB,'Less than 1 GiB RAM available. Close other programs and retry.')
    uvvenv=ROOT/'_runtime'/'uv_launcher';uv=uvvenv/'Scripts'/'uv.exe';pv=uvvenv/'Scripts'/'python.exe'
    if not healthy_venv(uvvenv):run([sys.executable,'-m','venv',uvvenv],env)
    if not uv.is_file() or run([uv,'--version'],env,check=False).returncode:again(lambda:run([pv,'-m','pip','install','--force-reinstall','--require-hashes','-r',TOOLS/'uv.windows.txt'],env),'uv install')
    uvprobe=run([uv,'--version'],env);require('uv 0.13.15' in uvprobe.stdout,'Unexpected uv version; existing tool preserved')
    versions=('3.13.5','3.12.16')
    needed=[v for v in versions if not any((ROOT/'_runtime'/'python').glob('cpython-'+v+'-*/python.exe'))]
    if needed:again(lambda:run([uv,'python','install','--no-bin','--no-registry',*needed],env),'Python install')
    activate_ffmpeg(env)
    W=ROOT/'ChannelWork';shorts=W/'shorts';X=shorts/'shorts_export';source=MASTER/'Kit'/'3 Engines'/'Shorts engine';localizer=MASTER/'Kit'/'2 Tools'/'localize.py'
    flag=ROOT/'engine_copy_unfinished'
    if flag.exists() and shorts.exists():shorts.rename(shorts.with_name('shorts.interrupted-%d'%time.time_ns()));log('Redoing an interrupted engine copy.')
    if not X.is_dir():
        flag.write_text('1')
        run([sys.executable,localizer,source,shorts,'--bpy-python',X/'venv'/'Scripts'/'python.exe'],env);flag.unlink()
    else:run([sys.executable,localizer,'--check',shorts],env)
    specs=[('render','3.13.5',X/'venv'),('edit','3.12.16',ROOT/'_runtime'/'edit312'),('tts','3.13.5',X/'venv_tts')]
    runtime={};role_errors={}
    for role,ver,d in specs:
        exe=d/'Scripts'/'python.exe';runtime[role]=exe
        try:
            check_path(d)
            if not healthy_venv(d,ver):run([uv,'venv','--python',ver,d],env)
            run([exe,'-I','-c','import struct,platform,sys;sys.exit(platform.python_version()!=sys.argv[1] or struct.calcsize("P")!=8)',ver],env)
            args=[uv,'pip','sync','--python',exe,'--require-hashes','--only-binary',':all:']
            if role=='tts':args+=['--index','https://download.pytorch.org/whl/cpu']
            again(lambda:run(args+[TOOLS/(role+'.windows.txt')],env),role+' packages')
            if sys.platform=='win32':run([exe,'-I','-c',NESTED_PROBE,str(ROOT/'_runtime'/'ffmpeg')],env,cwd=X)
        except Exception as e:
            if role=='render':raise
            role_errors[role]=role+' runtime: '+str(e);log(role_errors[role])
    run([runtime['render'],'-c','import cv2,numpy,PIL;print(cv2.__version__)'],env)
    if 'edit' not in role_errors:
        try:run([runtime['edit'],'-c','import cv2,librosa,numpy;print(cv2.__version__,librosa.__version__,numpy.__version__)'],env)
        except Exception as e:role_errors['edit']=str(e)
    blocks={}
    try:run([runtime['render'],'-c','import bpy;assert bpy.app.version[:3]==(5,3,0);print(bpy.app.version_string)'],env)
    except Exception as e:blocks['blender']=str(e)
    stamp_file=ROOT/'SETUP_PROVEN_V9.json'
    checks=ROOT/'_checks';checks.mkdir(exist_ok=True)
    env.update(PY_BPY=str(runtime['render']),PY_TTS=str(runtime['tts']),ZS_CACHE=str(X/'assets'))
    java=resolve_java(env) if sys.platform=='win32' else None
    if java:os.environ['RIG_JAVA']=java
    try:
        bind=run([sys.executable,TOOLS/'native_bindings.py',ROOT],env)
        write_exact(checks/'BINDINGS_V9.json',bind.stdout.encode())
    except Exception as e:blocks['bindings']=str(e);log('SHORTS BINDING BLOCKED: '+str(e))
    key=proof_key(runtime,env) if not blocks else None
    proof=evidence(key)
    proven=bool(proof and '--full-check' not in sys.argv and load_json(stamp_file,{})==proof)
    if proven:log('Setup proofs verified. Skipping synthesis, transcription and test render.')
    elif stamp_file.exists():set_aside(stamp_file)
    try:
        require('tts' not in role_errors,role_errors.get('tts',''))
        run([runtime['tts'],'-c','import torch,chatterbox,faster_whisper;assert torch.__version__=="2.6.0+cpu";print(torch.__version__)'],env)
        model=run([runtime['tts'],TOOLS/'isolated_voice_weights.py',TOOLS/'TTS_MODEL_PLAN.json',ROOT/'_models'/'chatterbox'],env)
        require(json.loads(model.stdout.strip().splitlines()[-1]).get('status')=='WEIGHTS_HASH_VERIFIED','Voice weights were not accepted')
        if not proven:
            for name in ('VOICE_SMOKE_TEST.wav','VOICE_SMOKE_TEST.tmp.wav','VOICE_SMOKE_RECEIPT.json','WHISPER_RECEIPT.json'):
                set_aside(checks/name)
            run([runtime['tts'],TOOLS/'voice_acceptance.py',ROOT],env)
            run([runtime['tts'],TOOLS/'whisper_acceptance.py',TOOLS/'WHISPER_MODEL_PLAN.json',ROOT],env)
    except Exception as e:
        blocks['voice']=str(e);log('VOICE BLOCKED: '+str(e))
    run([runtime['render'],MASTER/'RUN.py','check'],env)
    if not proven and 'bindings' not in blocks and 'blender' not in blocks and 'tts' not in role_errors:
        set_aside(X/'out'/'snye_meta.json')
        st=run([runtime['render'],X/'tools'/'selftest.py'],env,check=False,cwd=X)
        write_exact(checks/'V9_SELFTEST.log',st.stdout.encode())
        if st.returncode:blocks['selftest']='Shorts selftest failed. See _checks/V9_SELFTEST.log.'
    if not proven:
        proof=evidence(key) if not blocks else None
        if proof:write_exact(stamp_file,json.dumps(proof,sort_keys=True).encode())
    write_exact(ROOT/'LANE_BLOCKS.json',json.dumps(blocks,indent=2).encode())
    issues=dict(blocks)
    if not proof:issues['evidence']='Voice, Whisper or Cycles proof missing. See _checks.'
    results={}
    for lane in LANES:
        p=runtime['edit' if lane=='edit' else 'render']
        if lane=='edit' and 'edit' in role_errors:
            rr=subprocess.CompletedProcess([],1,'MISSING '+role_errors['edit'])
        else:rr=run([p,MASTER/'RUN.py','readiness',lane],env,check=False)
        item=assess(lane,rr,issues,shutil.disk_usage(ROOT).free)
        if lane=='minecraft' and sys.platform=='win32' and not java:
            item['ready']=False;item['reasons'].append('Java 21 missing. Start the licensed launcher once.')
        results[lane]=item
        log(lane+' '+('READY' if item['ready'] else 'BLOCKED '+' | '.join(item['reasons'])))
    LAST_SETUP.update(owner_master=receipt,readiness=results,free_bytes=shutil.disk_usage(ROOT).free,
                      used_cache=proven,blocks=issues,all_ready=all(i['ready'] for i in results.values()),
                      production_ready=False,controller=sha(Path(__file__)),reference=reference_summary)
    persist(LAST_SETUP)
    log('All lane preflights passed.' if LAST_SETUP['all_ready'] else 'Setup finished with blocked lanes. Review the lane results.')
    return 0

# Local-only production controller. User launches this file normally after Windows review.
import ctypes, secrets, hmac, threading, queue, collections, datetime, re, csv, runpy, shlex, html, http.server, urllib.parse, webbrowser
from http import HTTPStatus
from ctypes import wintypes
LANES=('minecraft','ashen','shoebilly','edit')
W=ROOT/'ChannelWork'; X=W/'shorts'/'shorts_export'
RENDER=X/'venv'/'Scripts'/'python.exe'; TTS=X/'venv_tts'/'Scripts'/'python.exe'; EDIT=ROOT/'_runtime'/'edit312'/'Scripts'/'python.exe'
SAFE_SLUG=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$')
RESERVED=re.compile(r'(?i)^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$')
def slug(s):
    if not SAFE_SLUG.fullmatch(s) or RESERVED.fullmatch(s):raise ValueError('Use a simple unique ASCII job name, letters/digits/-/_ only.')
    return s
def parse_command(text):
    if not isinstance(text,str) or len(text)>512 or any(c in text for c in '\r\n\x00'):raise ValueError('Invalid command.')
    a=shlex.split(text,posix=True)
    if len(a)==2 and a[0]=='next-video':return a[0],slug(a[1])
    if len(a)==3:
        if a[0]=='new' and a[1] in LANES or a[0] in SHORTS and a[1]=='stills' or a[:2]==['ashen','template'] or a[0]=='minecraft' and a[1] in ('film-job','cut-job'):
            return a[0],a[1],slug(a[2])
    if len(a)==4 and a[0] in ('ashen','minecraft') and a[1]=='register' and re.fullmatch('[a-f0-9]{64}',a[3]):return a[0],a[1],slug(a[2]),a[3]
    if len(a)==5 and a[0] in SHORTS and a[1]=='approve' and re.fullmatch('[a-f0-9]{64}',a[3]):return a[0],a[1],slug(a[2]),a[3],a[4]
    if a in (['check'],['jobs'],['bootstrap'],['devices'],['doctor']):return tuple(a)
    if len(a)==2 and a[0] in ('read','readiness') and a[1] in LANES:return tuple(a)
    if len(a)==3 and a[0] in ('ashen','shoebilly') and a[1] in ('full','status'):return a[0],a[1],slug(a[2])
    if len(a)==3 and a[0]=='edit' and a[1] in ('setup','go','fix'):return a[0],a[1],slug(a[2])
    if len(a)>3 and a[0]=='edit' and a[1]=='go':
        flags=a[3:];i=0;seen=set()
        while i<len(flags):
            require(flags[i] not in seen,'Duplicate edit option')
            seen.add(flags[i])
            if flags[i]=='--new-plan':i+=1;continue
            require(flags[i] in ('--song','--watermark','--chorus') and i+1<len(flags) and re.fullmatch(r'[A-Za-z0-9_. ()\[\]-]{1,120}',flags[i+1]) and not flags[i+1].startswith('-'),'Allowed: --song NAME, --watermark NAME, --chorus SECONDS, --new-plan')
            if flags[i]=='--chorus':require(re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',flags[i+1]) is not None,'Chorus must be nonnegative seconds')
            i+=2
        return (a[0],a[1],slug(a[2]),*flags)
    if a in (['minecraft','setup'],['minecraft','enter']):return tuple(a)
    if len(a)==3 and a[:2]==['minecraft','film']:
        p=pathlib.PurePosixPath(a[2]);require(not p.is_absolute() and '..' not in p.parts and str(p)==a[2] and re.fullmatch(r'[A-Za-z0-9_./ -]+\.py',a[2]),'Invalid film script name')
        require(((a[2].startswith('mailbox/myth/') and '/film_rig/' in a[2]) or a[2].startswith('mailbox/myth/11_film_rig/')) and re.fullmatch(r'(?:ep[0-9]+|act|lesson|shot[0-9]+)\.py',p.name),'Only known owner filming entrypoints are allowed')
        return tuple(a)
    if len(a)==4 and a[:2]==['minecraft','cut']:
        p=pathlib.PurePosixPath(a[2]);require(not p.is_absolute() and '..' not in p.parts and str(p)==a[2] and re.fullmatch(r'[A-Za-z0-9_./ -]+\.py',a[2]),'Invalid cut script name')
        require(a[2].startswith('mailbox/myth/') and ('/05_tuffest_edit/' in a[2] or '/cut/' in a[2]) and re.fullmatch(r'(?:edl|script|cut_plan)\.py',p.name),'Only known owner cut-script entrypoints are allowed')
        return a[0],a[1],a[2],slug(a[3])
    raise ValueError('Command not allowed. Use one of the displayed engine commands; no shell, arbitrary programs, upload or deletion.')
def half_affinity():
    if os.name!='nt':raise RuntimeError('Windows native controller requires Windows.')
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.GetCurrentProcess.restype=wintypes.HANDLE
    k.GetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.POINTER(ctypes.c_size_t),ctypes.POINTER(ctypes.c_size_t)]
    k.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t]
    current,system=ctypes.c_size_t(),ctypes.c_size_t();h=k.GetCurrentProcess()
    require(bool(k.GetProcessAffinityMask(h,ctypes.byref(current),ctypes.byref(system))),'Cannot measure current Windows CPU affinity.')
    ids=[i for i in range(ctypes.sizeof(ctypes.c_size_t)*8) if current.value&(1<<i)]
    selected=ids;mask=sum(1<<i for i in selected)
    require(bool(k.SetProcessAffinityMask(h,mask)),'Windows refused CPU affinity; no jobs started.')
    after,sysmask=ctypes.c_size_t(),ctypes.c_size_t()
    require(bool(k.GetProcessAffinityMask(h,ctypes.byref(after),ctypes.byref(sysmask))) and after.value==mask,'CPU affinity readback mismatch')
    for n in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','UV_CONCURRENT_BUILDS'):os.environ[n]=str(len(selected))
    return {'available_logical_cores':len(ids),'allowed_logical_cores':len(selected),'allowed_core_ids':selected,'mask':hex(mask),'policy':'all logical cores; no CPU, RAM or GPU cap'}
def mem_status():
    if sys.platform!='win32':return {}
    class MS(ctypes.Structure):
        _fields_=[('length',wintypes.DWORD),('load',wintypes.DWORD),('total',ctypes.c_ulonglong),('available',ctypes.c_ulonglong),('page_total',ctypes.c_ulonglong),('page_available',ctypes.c_ulonglong),('virtual_total',ctypes.c_ulonglong),('virtual_available',ctypes.c_ulonglong),('extended',ctypes.c_ulonglong)]
    x=MS();x.length=ctypes.sizeof(x)
    if ctypes.WinDLL('kernel32').GlobalMemoryStatusEx(ctypes.byref(x)):return {'total_bytes':x.total,'available_bytes':x.available,'load_pct':x.load,'commit_available_bytes':x.page_available,'commit_limit_bytes':x.page_total}
    return {}
REFERENCE_HASHES={'00_BOOTSTRAP_PROMPT.txt': '9ec0c747a2f8c96b8b6da0aa8f9206303fe39babdb101feb5a51fc3b7815e93b', '00_READ_ME_FIRST.md': '74955268b5a4ce94cd0b2c0739539e59aff10f2121981faa31eea82b1dbe1c80', '01_MASTER_PROMPT.md': '6dc063149e13173e3ea4defe36ddc4785cb046b156ac9fddce3cd9ed58ef350f', '02_SCHEDULE.md': '5dd4e0089832a653a35c4339780a96f207afe49a6612bbaa5a7aed7dada7419e', '03_TOOLS_AND_SETUP.md': '8feecb62832d27be86a0e82dafdb95b151070ec884e1dd777e11e78682ba6e67', '04_CHANNELS_AND_STATE.md': 'a73adad801e3bb06a4ee27c1bfa6ebf75988fe3ff72039df446de7545503bb6f', '05_RUNBOOK_DEEP.md': 'bc8232930f4901f5e90372de07370df11b14999be74df8ff9c36f0d7fed7e381', '06_RESEARCH_SUMMARY.md': '4d3e8710e0ce9fe1be1fa296d55f326f677df9cccbb8a60af51129de90a236d0', '07_LESSONS.md': 'f6d6af936dc65d400846d4f38c0b54a6e01f304cb51202482d73dc0ab4bc3b66', '08_OPEN_ITEMS_AND_RISKS.md': 'c5a9fa4e6bc8d62e767a6076c146c5ec5eb06bb968bd1f31633c285382d50d16', '09_DECISION_PROCESS.md': 'b37d7ea069f2fda2ce72c8a9412eb43500cdc4ad52da85cf8bca7e649ee3f059', 'BLENDER_RENDER_README.md': 'e6a6081594c16b4cab2b500a2085abcd1871208513109ea60db2fb8e7bb336a1', 'MANIFEST_SHA256.txt': 'f0c1f5186301d1be26d70362ac06f937dc6d33b69bb95f2d9fcb121d8f1d8a94', 'STUDIO_UPLOAD_CHECKLIST.md': '737e92bd5ebbe09e7ed5d331e13edd30268a4ece06bd8c9e7cb519e0a9010054', 'assets/ph/dikhololo_night_1k.hdr': '6861489f983cdc0c22435b781a3487171bd25f25f9cc52c46ac402d48e08249e', 'assets/ph/lightbulb_01_1k/lightbulb_01.bin': '6df75cf32b286d6ead20a98c26ddab7fd46a5742c4e4c52eeec1bbb20126b737', 'assets/ph/lightbulb_01_1k/lightbulb_01_1k.gltf': '6b17f2a316b0562fc5eeaa9a7dd64855c0f76499b64e9ad45081ed7243116826', 'assets/ph_cached_list.txt': '15b99a110bac3e54270d129064efdc7ae86dafd828ba4d878a391a2ae7240a03', 'fonts/Montserrat[wght].ttf': '0f7b311b2f3279e4eef9b2f968bcdbab6e28f4daeb1f049f4f278a902bcd82f7', 'logs/decisions_baseball.md': '17880ea24e1c7ecb5490111c8683c6d54fae1d6af48316087d94f391eda507c8', 'logs/decisions_clock1010.md': '9837896038f53edcc114d72d362f252fae7a47a77f205f22055c7c3acef87e4e', 'logs/decisions_propane.md': 'd5865d0bcf5935074d734a1616dd6b330d1511e43e5df1f6b72b2a8dc7b0cb87', 'mc/ASHEN_LOG.md': '97ce1d049f6048f085c369b034475ec6bb69893c254b99d1241386e88023f7cc', 'mc/PLAYBOOK_V2.md': '80a85611bc8d277b1bc95172fc02992c2c16428d5153af84327f80dbbf5cfa13', 'mc/SB3D_PROCEDURE.md': 'de28611e4bf8a395a7c5396a12d6fa03abdb778401decfca92e84cededcfd025', 'mc/TREND_ROUTINE.md': '560c2d9cbf08925aa2dd69b5ba20dad7f0bafb7affc7d422e8f048c0c0618b9d', 'mc/ZACH_FINAL_ANALYSIS.md': 'deb4ea5d72e349566cbb3b162f18a5962e26d98b6a6a0e8b7593854614d2ec6c', 'mc/ZACH_FULL_DOSSIER.md': '562cbc4d816b8ef84aa0fad4b3081efd75ceca40fa082cd4ab4a7c1f9ee04da4', 'mc/ZACH_SENTENCE_NOTES.md': '79583723ab958d4d9376f7850be0888a86a714a680b1dee5a259f5565561155a', 'mc/ZACH_TOP30_STUDY.md': 'c8dab239188eff61986be7aeea2e31aece6e34429a50e21006da7dd310119776', 'mc/align_robust.py': '3d4cc07a0697ba1878a59a2661e05cac5948405f8ef119f6822ac1b59d16c277', 'mc/ann_lib.py': '669d09d691c4c06f2b4461c937c184a8123503641dc261d60aa8317767bbad8e', 'mc/baseball_script.py': '1579326e447e75890f571c70150b99e3cffa5ea43353fb97d236160de1d46114', 'mc/blink_assemble.py': 'f4964bcf416047e0cf4a84a3c7800c1e0a1f75ca57f4cec66572c13dcf678b96', 'mc/blink_rest.py': '6e8adbb1ca50c7d46f2d8eecc15aaa11ad7c9f1aa2e747442460f75f381dbf82', 'mc/blink_script.py': 'a24816812f1b56f0a944cebacbcd192f59d991fba817b9a175d90330d781a4fe', 'mc/blink_shots.py': '838ba39e82f467326a1bb7683acd45ea8f7546c699a31b970e144a8a4886ee9b', 'mc/blink_world.py': '516d1ec27957c0577489896e1d230ee74cce1e36c95bac6965a84ccdd70c2fa1', 'mc/bug_assemble.py': '333cc0d6e98b63feb0ed51e57fc414821ee6c1718d955786130702f227a12eb6', 'mc/bug_script.py': '77e01ac4ace0697565a8879dcf44f7bbefc595968896a8993a8fc4213c2af764', 'mc/bug_sfx.py': 'b9436f167ea4c0fffda2cc6b6969f2c0b3907e470d6327eac255d940e98904a1', 'mc/bug_shots.py': 'adb16de0bd7abe38f0ef0981abaa10f554d14bd1eb17ad5ab6c19a3e992677bf', 'mc/build_words.py': '19e94334f5ff66da885c2b399b37c45f3de4c9a130b563a4ea49dc15c018cbcd', 'mc/camels_script.py': '2b138144c002a743825bb662ba8b20236145c1f0963f3a47dc1d74c2928872ea', 'mc/charge_assemble.py': 'efe35ddc0006363d839932684e4214877e75d340ed9c4510bc71465759bb33c4', 'mc/charge_script.py': '01e723b5c313e8ec7ddcb6bd26f01f69e37c9727859c528d0f862c37123ebf71', 'mc/charge_shots.py': '6950800ad38947a448218a4e8cd934a476547464976617499f6cff72557a2a61', 'mc/clock1010_script.py': '92499c225813a864e44e44986c28a0a05d4321d74a44e10ca642f61fbd14a546', 'mc/coinridges_script.py': '057947a50011ac8d7b6401d1802e84a93d12bbc1c9d1f361fa97235563d55dde', 'mc/conv_frames.py': 'ab3e471e25bdeeb7b56149abb32730f9506a066ad23ae344f6f68afa263f5afb', 'mc/creep_assemble.py': '8b35d1659f3d967b0a2100775f018d62ebd8be0cc0ef2fb0e671a67c0db8fcca', 'mc/creep_script.py': '5ce260ff6eb6b793ca16c37c9a19322fd09bd192e1b5b1df3f7ee7f149b43cd5', 'mc/creep_sfx.py': '7b445e65f5db24a2ac5381f54ccf8d5a9a63754865c3af72b1d8cc49443c9124', 'mc/creep_shots.py': '8cc1a36cfe5b8134271c3651349f07924d5847995e89f4a768ff63cb93f4470e', 'mc/edit_shots.py': '66c12f7118a771120d8fa8857796473f4d4992d3750509a6be618be9ca5183b3', 'mc/fart_assemble.py': '915891f2695236c19ce8e0058bafec40daf147ae691e2fc3dcdc5de5c31142f8', 'mc/fart_script.py': '5c4beebc2ffc82d42ab346a19a4982c5e34ef45f498eb3d3c8d4a7aaee4107d4', 'mc/fart_sfx.py': 'cd8d2c3e03b096a56750b09120811817e5100b671cdfaba9bc64aef6b0d242a3', 'mc/fart_shots.py': '7e5e2c6ee930650a148f5ce2a54328bb9e695d7691a6b772a092f41c6acd24ac', 'mc/gasarrow_script.py': '3a140410b621c70b3121228486780abceaa3fde63367563b2e994173e4d7b885', 'mc/goldfish_script.py': 'e621e21ea44c6d9925633c763a36612029a48f8ebfb68a3ea61a42f47d83c2af', 'mc/gram_check.py': 'cd64f57ffbbcbc0f7c929533ab242c6b0366a44b78bee27ff7dcd372fac1e879', 'mc/ice3_labels.py': 'e31cca8f3158c2d559857030f08a74853735e095b75a6d39f780cf1f3ae05263', 'mc/ice_assemble.py': '5dc27bac0e78081e69b8bf7f1026223c1e7f1b11f8ee9352c722bcf6dc887647', 'mc/ice_script.py': 'd309815912073171415190f5725624eaba52b12740e6c6e631cf95686440ea71', 'mc/ice_sfx.py': 'e8386f79c97cfef310fc652312da87bb8a1b86db82668d3501e973ce602b29c8', 'mc/ice_shots.py': '9b1ffcb5f4c77f5ecc4fc351c9251b3d81c9a3a73743f848ee719fc58f7dcd69', 'mc/jeanspocket_script.py': 'e4f822daf31f22db713f1dfbdc706b5c3b87fadd830f10fc5c7d70d7851ffea2', 'mc/jpgconv.py': '88e60303b12bf9af8d5989ff3a6dc748c8f3fa607c471dab25433ccbe555964a', 'mc/jpgconv_blink.py': 'b410efa8dfd9d3efb67134d04c030b789ffd749268adb7e8870102ac844694af', 'mc/jpgconv_bug.py': '6fe133bfb1796246fed29fd3e46fb7f4b42e88efce79cdc08b42b53c1f616cac', 'mc/jpgconv_charge.py': '7ffd8acf64154a57b46d0a902ec74463e6d9c961e8b54c074baea13daeade676', 'mc/jpgconv_creep.py': '118ab4f0cdae28f0d1b03a51bc40d5365310bde5043c64c8b9799171bf045677', 'mc/jpgconv_fart.py': '82cd6c728739e1a4c98922d11b73d15c2bb0d193f14fe352c0b90deee5b1f4b2', 'mc/jpgconv_ice.py': '7d1bc9d941177a464f30ec673380e5cf7e919bc5328f05b96c8b68e7f7289fdc', 'mc/jpgconv_kfc.py': 'c529a59b617b366a3f77e9fe18e5725ffe29caada31de6255448ecb571ab267d', 'mc/jpgconv_poop.py': '3ca19dc4a777fdab462e83d67b7273a0b69d51dd46ae15a97b10a95d6edc8d74', 'mc/jpgconv_poop2.py': 'b77c14b481874cd51f9e500e8fa0242ed69b146a0a855d2ae3dd05af92eb1c82', 'mc/jpgconv_shrink.py': '8e7db744f2ca1dd9586ce3c64e6009ae9c821c49879eba18b89cce99fe71624a', 'mc/kfc_assemble.py': '2d8e8db237161f433931f9a0727fd70f501f37b4f4ca3bda57cb8967f309b5a2', 'mc/kfc_labels.py': '7b840576ca8606237b131c53201bb304e6e6c8c29cb02519c06bcbcc11673cff', 'mc/kfc_script.py': 'f02e510944f2218991224a65697268971619d8dea9eb8bd49cf7148a2a25fbd1', 'mc/kfc_sfx.py': '72690bdc0a960d1f1fea7c3e6d2687697b987d5897b12559b3532e3e139de5a2', 'mc/kfc_shots.py': 'bde3942d52d09847f37ec62622c987f19846b5c1ff097d93fb8e56bb971486af', 'mc/kfc_world.txt': 'cc2753a08bf63ef077c744617d2e6890bb92a2c6921d16a97a66389fa0cfd92a', 'mc/mc_assemble.py': '21cfbf63e9148436d4c86b8f35ad7537fc4390a7e90aa05233c88376d8ab60eb', 'mc/mc_audio.py': 'ba81793c7675179d6c0abdff245a1f9cc95e564d30cf80f19296906916ae4180', 'mc/mc_blink.py': '1024f9eb8b75df36217e6829e38983ff19c299a1a11a273154cecd2ee3808cff', 'mc/mc_bug.py': '3c0f78fe346c7ef4f27d7b1ac3b1e9888beb3c7d88a14c017deb234b28147a81', 'mc/mc_charge.py': '1943fa9049ec9790e537e061cca002ee51e5ab30631be5d29f6f9de0dcde8eb5', 'mc/mc_creep.py': 'd222621718c3af544f38ac563f43715b6a17a5a2f1ceb7b4b232f3dfc50e6a07', 'mc/mc_fart.py': 'ab2ccbeac940aad05c2f519196b066952df4eea7cc0bb92fc48e800cb36c8274', 'mc/mc_ice.py': '6bb8737bef3a33fe6206302619adc0f27faa4fe49c1f52b22fcffa4783d25413', 'mc/mc_ice3.py': 'de3d07e301147c8130beae0a9c38d973a8b259c283f65ad33510678d7e8f2f8f', 'mc/mc_kfc.py': 'a8cab075f317a53dfad3c64c72a1d8519c92f386a0a68eef0f79090103d14272', 'mc/mc_lib.py': '7150ade616454993c2faaa42b8abbaaa492a0dc8609725b2cc75f85eba2cbbc6', 'mc/mc_poop.py': '2266dd9415261a9037427ff580d5c5e354120cdabf5eaf63946e0fc89fb32d3e', 'mc/mc_shrink.py': '6e6b56abb4a2d6024ac1c1cb6ca396288433c8387e69b16fce1792c3be8c7d29', 'mc/mc_town.py': 'be59ab39b0cf9e9614f807e5c9905af4856c6f0c752a3d76dbcfeff2ea9d84c3', 'mc/mc_town_sit.py': '0e5cbd92aef457e84f567a5cd92dce77a30cd0ea243a8ee5acf61c594fe04b52', 'mc/mkbug.py': '4c5da1b7070d8d4209b14071f01b30a2f20629016d2f209283d0246418c00b3d', 'mc/mkcharge1.py': 'd0de460329ea7ef942cda9cb923e9af37949213a3ef02113ba46e65f6ca5c43f', 'mc/mkcharge2.py': 'bad25251f60ab0b7e512cba969e1b1cca76f7f3ac1049df713fd2b974e56c5dc', 'mc/mkcharge3.py': 'd0d124434a37ea65ba4549f13ca4166795ed1d2d906300d20a52cb4696b42026', 'mc/mkcreep.py': '16bec468123c4207488ba23c637f7403e45e39e45e09c9b290d003384d194760', 'mc/mkfart.py': '9167dae790030e064fa3a170472da9a55c34fd270bcfc16343be5d0615f7f081', 'mc/mkfart_assets.py': '8de2ce1445b16c660e08e2fbaaf391d7fe3e2b3906a54ec6eb00aba63ed7ff4c', 'mc/mkice.py': '91860ab05e02bf38d1e03ee63cf7582f63f6f696d5f9d66fb59db1ba78a43ae9', 'mc/mkice3.py': '464d4880c800ffa109d2909a7f49448f1ab9b10774bc34b2b5592462f9b50b3f', 'mc/mkkfc.py': '9eb5e5ec9e631f7fda8d090066cc4711c900fa090ababd4a69e3cbf547c01597', 'mc/mkpoop.py': 'cd051f8ed18110eb70b84e759e212436c1afecb75ffadb3e879a7683214ee439', 'mc/mkpoop2.py': '5ee8f3f46fa1450d06e5b88cc05358593a3392d3aa57684b95a74c6c35cb27d8', 'mc/mkshrink.py': '79e5731866be625d20747886fdf0c46f3d9023e12c279d2d7bc81289c99501ad', 'mc/mwdoor_script.py': 'c87c0842da00ee1babb4c070969201c0498ee06647a495e3b03b5b6b782ed0f2', 'mc/new_block.py': '2c4652e5597e366e95fc22f5294d6279c861f98fe7280c23f66855080215c3e2', 'mc/nye_script.py': '2c55f2a771cea0d31db963e961083b684ad8501646dda65f3d36032f59dad5f0', 'mc/nye_words.py': '15ec5096a895438aeaf13556140adeae011b706aed728f1b905a55497e413456', 'mc/pencap_script.py': 'd7cbb04b16efd02ecce3896cb38832fe42358a4576e9a0111a087b33ac9059d7', 'mc/ph_import.py': 'af3bcbdb1aec103c0fdf631a846f8e069d1c5a13aabec6973a490e3270335a79', 'mc/plug_script.py': 'e8edb4c4611d824a8bb96d888b48973310067b73403ae981a28174bd57619754', 'mc/poop2_assemble.py': '98438523dc82c4dcad05267b0f584a99ec4dade1b18abf75d16507172b3447e1', 'mc/poop3_assemble.py': '6df6fca345de23986c821516eeab02bcea1d0e720201fe6bc27730ae15bde0ba', 'mc/poop_assemble.py': '7632a7fd673ec9bcc86c312afd1e5ddf9afc352569e58f2ae5241ccebf0d69bf', 'mc/poop_script.py': 'f24502536136dd17127a5a570296e069e9d69965d530760eb576a6e86c350479', 'mc/poop_shots.py': '2a9252021b79a2b6da52989fd805c7656c3b80dc1e3efc3a23db4629f853e7d9', 'mc/powerline_script.py': 'bebecb5e59232d6bc70f34fda5400a4994bcd6054fcf017d54e0d440e9b8ce05', 'mc/prep_tex.py': '8219e4a570725f6a59ee94c92bf3bcbd054a6f030c9619cc9e9c56d3083dd0a7', 'mc/propane_script.py': '66e317d7bbc6c9e1e070f863aced6806e86527307f275c466027dfb69fd9ef9b', 'mc/qa_poop2.py': 'f8444bcc6c76de8a7f2f18478ff9e6539f5ff2f96d7af7758a2985632d294f8c', 'mc/qa_v3.py': 'eb3eb280545b17de4d37b2f3152013493a15927bde0ae147476ed4483731e078', 'mc/roster.json': '548611c2d016c27ab174bd11345d96f0ecb5b6fe872584381aba3406ae22113c', 'mc/script_gate.py': '80e795caead0a2ab0789ca55fc1868a5f7f8a51b0a92526eb47ea644b8747c96', 'mc/sheet.py': '1cb4945f452c885e5216077b70a79fa8d23af26c9f64aacec17cc0f4204c1082', 'mc/shots.json': 'ef83bed4e91bf8baae0c408f430d5c53190d1718eef5eb342dcf875858debc96', 'mc/shots_blink.json': '525e9c6f14f6420e4aa42df451642009a7810f3e7cc0d7210754a053308c4b4e', 'mc/shrink_assemble.py': 'f0929d6875a05253925f149c46565c7b5bd0d8365cccb8a1232212124c4d2e60', 'mc/shrink_script.py': '9da02c77b43354ee6a4d5a6154aea787e6dbefb1b55d4af4529e9e5edc3d77f9', 'mc/shrink_sfx.py': '140f81056ea8b197d413465cb2a339a9eca1b51d56706adb813265e5eb5f929a', 'mc/shrink_shots.py': '44c5896a5848d2cd8a82d4dd093fc4e72b65066f17b526faf12654dc4a12d37c', 'mc/sit_assemble.py': 'a041c1826c0b6bd9cb1b306cdaad5c14c0eaaa225b20850485db6822e6e63a9f', 'mc/sit_audio.py': 'bf85055f8ede9926029da4d71ccbd78c7bcaeae878ac0d8a09d875062e703f8f', 'mc/sit_audio_music.py': 'a24292348bb6bf891dbf9e4564329c3951abb2d0f3c4ee6c96ea27f78bfba408', 'mc/sit_script.py': '481cf4db510a8bbb906034a90e103b630d3d134b6abab387533c127704d3f74c', 'mc/skingen.py': '0a7abc7b7bfd645fe6b9c60b7232b09aebe5858d536ecff7427a08ed17c36e1f', 'mc/sodacan_script.py': 'bb6f2f59aaef5296ea45108e6f55459b2ae214f5588c23138cfbbd4510c38f66', 'mc/spray_script.py': 'c79c6d953a0efb0852f2fce0fae93c7d1bf08f19561903bf0846f4000da745ac', 'mc/stopsign_script.py': '17da09362add9fc1d94531ef567fd52a51c510048cd7b0489fc803db680b63b0', 'mc/stormdrain_script.py': '019705b522703a9da7fc6aeac3eccba8129f9e98cdd12e86213b7fac6c0995e4', 'mc/traintrack_script.py': '5c1a898d2742f23c14c3a3006cd8748c94ce0470b7e65ef5183460d72fd41331', 'mc/tree.json': 'bed0a592eb3a63e0454e66e8f0ae81a568cca800a893f61cc8161c26dd9e6219', 'mc/vtune.py': '89fec00dc8eb277ef91743772f5218ef474c7b349c533ed45230d13003713d90', 'mc/xl_conv.py': '443789759f57ce8b2ec17423614835b1154075fdbe9ccd4df0aa33dd46f9cdc8', 'mc/xl_script.py': '6142ce32a59abe5a4a3443a200420dad250cb8a9a0838aabaab5c46efef0a7a6', 'mc/zipper_script.py': '0190eadc13321d08a639765df026784db87611e6166bcfafb5956eee29358fdb', 'pipeline/DAILY_RUN.md': '6238a945b09eea7d0eae61040ef2bc8584f6d2cd0a4ec6aec785bafd9c007ea6', 'pipeline/PLAYBOOK_v9.md': 'b668cd2ee59d9a5e4171f13d46afa207b9845d3698074e33454a816f65a3406d', 'pipeline/README_LEGACY.md': 'b9bf92bd59da57a3735892edf89974b67b35710c8ff6f7ecc8cd6239a0b7dfd0', 'pipeline/RULES_v7.md': '404fb92b6a7e4adbbb1c1e6f80501e228f126aa0ffe6af4fff4052a723b0bcec', 'pipeline/VERDICT_RUN.md': 'dcb08e7008cc0786ecca0697687566dd8cb110a7fe9d8e353de11d833e9900ce', 'pipeline/align_reconcile.py': 'a5044094d3f26646216302043d8d003a58b6bf0a73048e19b298822a4606c320', 'pipeline/align_words.py': '8ab77c3317e3d56730c59caeea4d4a4b97029e6db92cc19fe3d676062f7a2b34', 'pipeline/analyze.py': '7fb122e6cd0266bf35971ba1af434bff48b44658d25039eb66b3a49847f1fe58', 'pipeline/ashen/ag_assemble.py': 'c61621ea8a4da86828aa34f0b890fe397c6e1338595da5325a5c4963cf5e0d46', 'pipeline/ashen/ag_audio.py': '7a6aa64205aa90bc99696c581f21fddd81246e726e5f8a7b34e39f7611f5ab8c', 'pipeline/ashen/ashen_gravity.py': '056c42834320ec18c8f97ca3c6c241351ded4ce38628f404287ed1dea6b0b534', 'pipeline/assemble60.py': 'd64c0692d077b0e87385510255712eba329cc1c601531dc9ef0803873caaa65f', 'pipeline/assemble60b.py': '0a9964d4d0a855b1b884dafe017c0c9be879b4f43491816d3afcd792b4f6965f', 'pipeline/captions60.py': '20479308ef412535c14f8eb6da465df0c456d0fb20bdafb55cacc89265ffb9c7', 'pipeline/cb_vo.py': 'e9474fa94546bc651ee767c9452901e94afa3c7f348b5af5dbbdbc74372944b2', 'pipeline/check_script.py': '87aa65c2d9f99e838cb2453df512b4e0b1a9e57d3fa61c027f76a671dd7851ac', 'pipeline/gate60.py': '47e52d610616e86e10a091c5db95d35cb3c212c719dfb623637694dcaf119579', 'pipeline/ice_script.py': 'd309815912073171415190f5725624eaba52b12740e6c6e631cf95686440ea71', 'pipeline/looks.json': 'fd5e0fa87be0cf93d4a65994301b1ae500c69be2ff9d8e2e84c49307f914503d', 'pipeline/make_bank.py': 'de4ed56585093fdabda900b60a0503584547c8139cb2c60cc53e852319b7cc2b', 'pipeline/make_handoff.py': '49d1e56775e9828c57219744dfa9baba2289bfdae57bacf63ac4af1bdc611291', 'pipeline/reconcile_words.py': 'c17388cb9f5905ad9dc8963458ff8e4c494041d6ec934faef08cde62c4f3638e', 'pipeline/scripts_ty/lines.json': 'c3c0ad917ba5c8a67e4b8d6e4fc6a44eeddcce7cde2bfaf4afb9b00eb5cc6fbe', 'pipeline/scripts_ty/manifest.json': '987807fc1f408f054cb8b88dbd23c8f095cb65be5b5b5df4f48cda833d312980', 'pipeline/short_apollo.py': '7e259dc14dd30c7ca6d428430293df15754633121b4506ddb28300cf15d053bd', 'pipeline/short_barrel.py': '0ec5fcd0f2b78d0009b06ab9e73935615cbc9bf6ec6cf7f984156c05d3c5cb09', 'pipeline/short_can.py': '9ab70d5b33d002cfd48984def249ec5272698021f1f5bc9068d7a1fac77ab428', 'pipeline/short_citicorp.py': '00e022a0434a06642eed09e6a2f0976e0904c46c225a898d7d497766276088e5', 'pipeline/short_curie.py': 'b98ac8a00cd17536478da33c57e93a1d361694f4631b30ec0a49cba2f6cb1f15', 'pipeline/short_ducks.py': '801707fd2c57212b3f95e76998b921a289c31c533d219f29582ccdc5fd27b024', 'pipeline/short_hydrant.py': '825b69af1bd4cc0f2b7449c7e29c22eec4f5544eef191a378f16e2a24cd23193', 'pipeline/short_hydrant_v2.py': '4830b2e347d0eb9c3b6384eaf47208084cb2a5bfaa09aad3510948d4909123d7', 'pipeline/short_jerrycan.py': '7ec864cc0ae727c9b927929e18e8666bfc7235aedbadb7c9a59a3c60f3b8d89e', 'pipeline/short_marshall.py': '46d669c8f1b3b11d78f6ba4b738eda63b96b555fc2a8d1f34fb3ecbe7424a6f3', 'pipeline/short_microwave.py': '26d2562587d41f10f9fde2cad327d4e358937e357219a8c4d1cbc009dac8c4ff', 'pipeline/short_pringles.py': '9b0a1823643f549fe2ae873b7ee11e087ca392f8f3f424da19f15a0305de09f2', 'pipeline/short_streetlight.py': 'c34399395ab31ed65057714783f7417743472b9516faff84f57e5a8a42b04189', 'pipeline/short_tape.py': 'b1157b329056cd726d262ce03e17e536852eb391e428d59f09e36fdf7cabe5f0', 'pipeline/short_tyre.py': '4c695d681258e7a803db5893f7577523e6028d5c89e0578ebe18daa80fa82459', 'pipeline/stats.py': '04cf30ab336e2d7c1e4dd915d94905db2157be3450eb95b70e8d85e8eab2e2b7', 'pipeline/verify_frames.py': 'b29187ca46fb90584b89293c5338f98f879a4c512db86b1ee25e290e322bd79a', 'pipeline/yt.py': '9930c4b626b5fda8cddf7eb762c19a472ad650a81d9932b8f539ffe12cd7ac84', 'pipeline/zh.py': 'c9712cdbffec863ba82d11749435b1f3e5d9dc80caa1c3602e1acc1d8ea8ca91', 'pipeline/zshorts.py': '2718463c2c1b9ff2d138ce38fa499ef937dba8d29e788bd3bb91d3d8e489045c', 'requirements/venv_bpy.txt': '10c733b24ebe5f4563acd3ddb7c59ee8e6f01e19388a2ef645899345d9da9d12', 'requirements/venv_tts.txt': 'f18f37b737286a338e4e6c2e518e95795a4be7e16b85ecb29d7533b3e0edfbae', 'scripts/SCENE_AUTHORING_GUIDE.md': '627f6352d346209ef0a73843b4ee4bdcdda81d1c5cfc137462d252452c86673d', 'scripts/ag_assemble.py': 'c61621ea8a4da86828aa34f0b890fe397c6e1338595da5325a5c4963cf5e0d46', 'scripts/ag_audio.py': '7a6aa64205aa90bc99696c581f21fddd81246e726e5f8a7b34e39f7611f5ab8c', 'scripts/align_reconcile.py': 'a5044094d3f26646216302043d8d003a58b6bf0a73048e19b298822a4606c320', 'scripts/align_words.py': '8ab77c3317e3d56730c59caeea4d4a4b97029e6db92cc19fe3d676062f7a2b34', 'scripts/ashen_gravity.py': '056c42834320ec18c8f97ca3c6c241351ded4ce38628f404287ed1dea6b0b534', 'scripts/ashen_town.py': '0c13df8b58da25aa7c763c5a3a7a58d708a05bc86d77796f36aa81bd585c597f', 'scripts/assemble.py': 'a674b40bba49b3161108b28a11724cfaa985030518559b6e134f8d1a6f24e712', 'scripts/assemble2.py': '5eb9cdf7490218aac9d105a8893eb79663971885f77f7ad4aca0d63f1c046906', 'scripts/assemble3.py': 'b32cc74821b1fac50d4a3bb991a361a8f6d6218d30c8789905557c596d17e632', 'scripts/assemble60.py': 'd64c0692d077b0e87385510255712eba329cc1c601531dc9ef0803873caaa65f', 'scripts/assemble60b.py': 'c44bc981fbbd13f87329ecf542312bf8b731d562d498369471006e060a0357b5', 'scripts/assemble60b_jpg.py': 'cd6ae41e5afc604d1e286619a00867b1cb461d7ec2fb91c3f3ddc4e70e447522', 'scripts/bench60.py': 'b8718391abdef7cae51fe8c696b923fe507f2ed57848591b60880c3bdbd7f145', 'scripts/bis_test.py': '9d3557214cd348937874be04d8f32c75bd387282ac81437f26c8da485cceb60b', 'scripts/bones.py': '86e82dfe31eac386084ba3416727b8977ceebb7ffd7b82a9483b75ad003763b0', 'scripts/captions.py': 'd6a72212115365e75ab2004d6c190fbc921034cf55fca0866ab45743146e27bc', 'scripts/captions60.py': '65f4aa3be238134dc0e457ee96f0dccfe168d21dcc7b072e3864de204974bd20', 'scripts/cb_test.py': 'b98682313d20d8c833cc225b8b0f284eb285829dee5f62d5d9d44176fa0b44f3', 'scripts/cb_vo.py': 'bc16a8301540bf3806bca920f0a535cd9c72ab14276a828763d9c0d5fa425070', 'scripts/census.py': '0decffff34c79cccaae725d5200d64d0d824e596229be0ef1fd00dde9e51c041', 'scripts/check_script.py': 'f668b92ea42e35711b30c5239f640877e62d4408215d38e295ecf23a3afbc22e', 'scripts/dbg.py': '634442f4cdd9ddb95ba675fc895e0ee562609fba40943d74060a8fc409d094d2', 'scripts/dbg2.py': '90d77ae7d6b1769f52b5a8d5415bafe4804981017620193a41fcea47392d78b8', 'scripts/dbg_sh.py': '7a07db220ab293f71e0a6df95e10f85cdbe0d473bb7d55eee0f093f375446939', 'scripts/dims.py': 'db9e369dc8f9f8a8890e854a19f33e417fa0d7692dc283209907658fe85d8ec8', 'scripts/episode.py': 'e1ad06abec6705e36312c49d8a047fb155be3332c81982c8f3fb759ce9d5b8b3', 'scripts/episode2.py': '442e3096a7ce3a6b88a739cafec84d1148fd36f08b6536c2e9f0af6ca91761a5', 'scripts/gate60.py': '9e6a22a86173234d7839a45d2788122482da369db3e25fde3f796bf48c907970', 'scripts/hf_get.py': 'd075fb11dd02539350d6a814cedfb45a0f8e3a261801a2d3613b92e0868e936d', 'scripts/inspect_bulb.py': '8dafaff036ddd37b473a72939421961286310ea0b961bc5b4887a7c39570cd3d', 'scripts/inspect_fbx.py': '7a9dad080f57fef6eb2b8bdced15ff8943ff9696583e4992016f37a6485f4c5e', 'scripts/inspect_h.py': 'd86af7809c87ca78467785a21f1f0e39f7a91fcb2f3b45f036d8f4e88ee332ff', 'scripts/kit.py': 'd18e795bf4f7c63f11bf54a34d17985775c7fe563a95a06f0a33321bace3e846', 'scripts/kokoro_tts.py': '4012289a91eef7b6b70c301f09fd2b8d842e28613edb4938a63b8484524bfb76', 'scripts/outliers.py': '0b84fb115626498f277e4b4b1e946aec7f98ee186dec67997915e88d3d7ccee2', 'scripts/parts/build.py': '774edbd60b1c49de3a81e2dbd7bdf5be511fa39c423ff2859a4b509ead9a325d', 'scripts/parts/can_body.py': 'be5cd34ec2761a05061136abc1b825ce8d868471524b7786452066fdf3aeb0d6', 'scripts/parts/can_cams.py': '51e9f50b6514c10f59fabaffcedcbbf237b35e045af4b76378f2c69645c1aa71', 'scripts/parts/can_head.py': 'b42e79ed2b98d51f969451a55534701e6db29aad2165cf5ce9765ddeefe6e766', 'scripts/parts/cit_body.py': '0308a505845bedc12cdfc93773713dd1eb493d0cc602b81af7c162ae8d837079', 'scripts/parts/cit_cams.py': 'bbeae2f56a3cfdf8e8f632d077393d50ce2e96cee17fa1c788cbb326e069a4aa', 'scripts/parts/cit_head.py': '4b4f52099cde2f9390baa5e52788096ab1073af64805cf03e0dc1bee1c770037', 'scripts/prev_models.py': '05c468be0fba2a7d0a9fe7546e5e64c3f003e8db83bf4dc3692542d7c6d3dd75', 'scripts/proof_scene.py': '5814fed6d10643fb91b532920cf8f2fb8a6ac481c17a3745da784cee6ade76ac', 'scripts/reconcile_words.py': 'c17388cb9f5905ad9dc8963458ff8e4c494041d6ec934faef08cde62c4f3638e', 'scripts/short_apollo.py': '7e259dc14dd30c7ca6d428430293df15754633121b4506ddb28300cf15d053bd', 'scripts/short_barrel.py': '0ec5fcd0f2b78d0009b06ab9e73935615cbc9bf6ec6cf7f984156c05d3c5cb09', 'scripts/short_baseball.py': '839adfcf5c9f454812d3084d51407a2c99fd89c2c6350dc0eaa5cac350b1e78d', 'scripts/short_bulb.py': 'b1233748fa49439eba1c9c7af6265d47fc4621d73fe9ffbb8098f112e42975ae', 'scripts/short_camels.py': 'd3357a753aa27ff0f1ce83907881fe37cb24f552ff1e7f963ec6ee7bbec11243', 'scripts/short_can.py': 'a3e90b77bca2dc8825e17131f86f9c4745dec08d1c3600bf30048ad009bd95ae', 'scripts/short_citicorp.py': '00e022a0434a06642eed09e6a2f0976e0904c46c225a898d7d497766276088e5', 'scripts/short_clock1010.py': '52b86d6bc91d8cd0fcb385ebb7b4e9902c735c04c748bc5354f6f4c41eba0c43', 'scripts/short_coinridges.py': '748f2d0280b62a990e8d5a6f8d470a67115b201424de9f78d5f68782eb8a8ad1', 'scripts/short_curie.py': 'b98ac8a00cd17536478da33c57e93a1d361694f4631b30ec0a49cba2f6cb1f15', 'scripts/short_ducks.py': '801707fd2c57212b3f95e76998b921a289c31c533d219f29582ccdc5fd27b024', 'scripts/short_gasarrow.py': 'c4ea17559e545a70396a7b53fa2d06ca6be2810580ee2769a42cc4b2120d4554', 'scripts/short_goldfish.py': '7c6cddd86010c18bd3bc4e9b0787214200ea52130866afd612775c958fe465d3', 'scripts/short_hydrant.py': '825b69af1bd4cc0f2b7449c7e29c22eec4f5544eef191a378f16e2a24cd23193', 'scripts/short_hydrant_v2.py': '4830b2e347d0eb9c3b6384eaf47208084cb2a5bfaa09aad3510948d4909123d7', 'scripts/short_jeanspocket.py': '44d99274a4cb7e6eee4f5aff2f48b386da7f44ea17f3aa6679b4be25aefa5125', 'scripts/short_jerrycan.py': '7ec864cc0ae727c9b927929e18e8666bfc7235aedbadb7c9a59a3c60f3b8d89e', 'scripts/short_manhole.py': '9ce49ed5c9c4485adaa3f17c56cfb6c784cf43e663cd5f465ecdf281cef6a5b6', 'scripts/short_marshall.py': '46d669c8f1b3b11d78f6ba4b738eda63b96b555fc2a8d1f34fb3ecbe7424a6f3', 'scripts/short_microwave.py': '26d2562587d41f10f9fde2cad327d4e358937e357219a8c4d1cbc009dac8c4ff', 'scripts/short_mwdoor.py': '1ea186b2360851de670a8bf6d4cb08bc0e88ee2cd1721d87a8178c9f8d1f85a5', 'scripts/short_nye.py': 'd6ff8e363184f75ebcbd6e6f31f2581c1792e5ed99a313aa779af0a0ceecac93', 'scripts/short_pencap.py': 'fe2ff7f97c5acffa600357ee28eeeb6b795670fefc034ea2f30fb15413def714', 'scripts/short_plug.py': 'daf14793a6d524c9bc52f5bd6e550500d8d59f4a7eb9e026b33d2b011ecb8561', 'scripts/short_powerline.py': '4d2a50f816cf864114d1a4ee158d164c1c74b837f2e0942d37402ab0d1e4fec5', 'scripts/short_pringles.py': '9b0a1823643f549fe2ae873b7ee11e087ca392f8f3f424da19f15a0305de09f2', 'scripts/short_propane.py': 'b84f671a37370c9fa955922acfc23ba65cfe38da87976f08430bd98a7b141276', 'scripts/short_sodacan.py': 'a143474b1442cfe817f5235328a9ad778dfaf36d129b248f77b92e4a39fdd8cf', 'scripts/short_spray.py': 'd769d5698f3dbc3b1883dcfec214cf0ef17cf3c5d4f8f39716bcc08a1f010511', 'scripts/short_stopsign.py': '97acf0fde841f08a3f2fabd6b626f72115e64d0a1445c6825ae7f2c564efe55e', 'scripts/short_stormdrain.py': 'd822ffbd6a808785bae218e7174fd07acfff08b2f093db38a01692f55c2a6ac2', 'scripts/short_streetlight.py': 'c34399395ab31ed65057714783f7417743472b9516faff84f57e5a8a42b04189', 'scripts/short_tape.py': 'b1157b329056cd726d262ce03e17e536852eb391e428d59f09e36fdf7cabe5f0', 'scripts/short_tape_v1.py': 'b83061acd10ebfe2ebdd821de5b2d79c847b805841934c49703815ed1523232b', 'scripts/short_traintrack.py': '1ae40a6ef90af7fa5c52005f851416bb00e273cfec8bd180f7c22885250a2aaf', 'scripts/short_tyre.py': '4c695d681258e7a803db5893f7577523e6028d5c89e0578ebe18daa80fa82459', 'scripts/short_window.py': 'd9cca8f93f81deb6558ca3e4704fdabec84da44309aa6af357d1bfcb19544627', 'scripts/short_xl.py': '3cb47caa1ba0929720ffe15812705cf01065d7962449bfb41216f7d67cfa90eb', 'scripts/short_zipper.py': 'dd28c1ecd22fb4f5a6d643fb94c846b8b973e44f74f262d6154e52c6550a604d', 'scripts/test_cs.py': '78e40d41fece91e96b19f475a0b074b2e0ab1c2c34e6038f417ca0c2cba039e4', 'scripts/test_fa.py': 'dff0b811a7c4a14197f57b51f0edd4f30389fb2fcb3213eae1b87e9bf63e8e9c', 'scripts/test_gm.py': '527d68726a46d2394167ec06cbbee543c082bad56cc799bffb427d0559b59fb7', 'scripts/test_h.py': '0e0d09832737a7f051a851ef5b70d0ca9e041d974722b04da66920338c1919c6', 'scripts/test_jc.py': '4314a4ff5dbeae8dec8f455afdb8bbfbdaf67adc51c21c462917faa6ac73c794', 'scripts/test_nb.py': '528b8eabde46f58a55165175676471bea77beef69e8d2de074b9348544f14107', 'scripts/test_render.py': 'd6a36e46fbdcff965c58751a53462fd9a6dcc3ff987b3fd4d6c9bd17fe1c8058', 'scripts/test_sl.py': '00fb2dfde7089c95a449c80fd1ee8c117ba981675111ade1fc8ef0a2edeac5fc', 'scripts/test_sl2.py': '18ae27207fe86c3c744dde80fbc6fda90f3f77b444e53a4c1d8742377523b2bb', 'scripts/test_sl3.py': 'cee914aef022fd4adb1ad2ea3fbb803c572bc4ba22b1a54662a54a79f81bb344', 'scripts/verify_frames.py': 'b29187ca46fb90584b89293c5338f98f879a4c512db86b1ee25e290e322bd79a', 'scripts/vo.py': '80b8cd6dd77322444df7269d7797297ba87f75c575543a8fc34d232cf92e5087', 'scripts/vo_kokoro.py': '131368932a41e3901567bfea6ccaa121fd60f302ca2d15aaa8039dd5eb891136', 'scripts/yt.py': '9930c4b626b5fda8cddf7eb762c19a472ad650a81d9932b8f539ffe12cd7ac84', 'scripts/zh.py': 'c9712cdbffec863ba82d11749435b1f3e5d9dc80caa1c3602e1acc1d8ea8ca91', 'scripts/zshorts.py': '5bf751dba927bf4947b3426c33a59b1ceae9008f29d53f5e880255b906ec304c', 'setup.py': 'd5886fb2e98edf5ba464abd6e5ecf08960deeb9dbfaf3c87de27ac5cba39e8a6', 'state/analysis_2026-12-09.json': '93e2805bbe7b7435dbe5909bc51b4df377d660aa8133df451ff0f6ec4f45f98c', 'state/analytics_2026-12-09.json': 'a3e7963213334015ec3f50bc16eb89d32e6d944a96162f11198150f4d4f7f74d', 'state/ashen/ANALYSIS_2026-12-09.md': '24d153507a716a1d54a7f1d86e5e01db315620e5e4a31b6c132d7f805ed6e26a', 'state/ashen/ASHEN_LOG.md': '621b335a058e198d3a20249fc1fb751fbb4244483928e7f1a9c83411b5473861', 'state/ashen/GELO_ANALYSIS_2026-12-09.md': '627d330575e7ad69d26ba112d659592e211f5fda317094ce3480ee65821c7be7', 'state/ashen/GELO_STORY_ANALYSIS_2026-12-12.md': 'ec3bb456300ad74d5b50fa68e2a38985adb132b590a284eb8314c2795b80907e', 'state/ashen/OWN_VIDEO_AUDIT_2026-12-12.md': 'b065536b4177da81401296ef5bc67f01ca65063e455e4751ae8057001e206b15', 'state/ashen/PLAYBOOK_V2.md': '80a85611bc8d277b1bc95172fc02992c2c16428d5153af84327f80dbbf5cfa13', 'state/ashen/SB3D_PROCEDURE.md': 'de28611e4bf8a395a7c5396a12d6fa03abdb778401decfca92e84cededcfd025', 'state/ashen/STRATEGY_2026-12-09.md': 'b964230d1b08c0ba4aea8618126fe5ad93a47d6104df487ebc1581e99b5be319', 'state/ashen/TREND_ROUTINE.md': 'c4126cb83507f6c5d22487df192bb5e9101aaba66a08176570326ba5349185e2', 'state/ashen/ZACH_FINAL_ANALYSIS.md': 'deb4ea5d72e349566cbb3b162f18a5962e26d98b6a6a0e8b7593854614d2ec6c', 'state/ashen/ZACH_FULL_DOSSIER.md': '562cbc4d816b8ef84aa0fad4b3081efd75ceca40fa082cd4ab4a7c1f9ee04da4', 'state/ashen/ZACH_SENTENCE_NOTES.md': '79583723ab958d4d9376f7850be0888a86a714a680b1dee5a259f5565561155a', 'state/ashen/ZACH_TOP30_STUDY.md': 'c8dab239188eff61986be7aeea2e31aece6e34429a50e21006da7dd310119776', 'state/ashen/gelo_premises_taken.txt': 'fa1d3f56eca642f366ce82e5b95c693075abba1f9dcef27bb797861d12836a48', 'state/ashen/lib/ann_lib.py': '669d09d691c4c06f2b4461c937c184a8123503641dc261d60aa8317767bbad8e', 'state/ashen/lib/assemble60b_jpg.py': '621be927def063ff4e570b516085eeafd3ca22304fb581dfddd4fa25fba7e2ac', 'state/ashen/lib/ice3_labels.py': 'e31cca8f3158c2d559857030f08a74853735e095b75a6d39f780cf1f3ae05263', 'state/ashen/lib/kfc_assemble.py': '2d8e8db237161f433931f9a0727fd70f501f37b4f4ca3bda57cb8967f309b5a2', 'state/ashen/lib/kfc_labels.py': '7b840576ca8606237b131c53201bb304e6e6c8c29cb02519c06bcbcc11673cff', 'state/ashen/lib/kfc_script.py': 'f02e510944f2218991224a65697268971619d8dea9eb8bd49cf7148a2a25fbd1', 'state/ashen/lib/kfc_sfx.py': '72690bdc0a960d1f1fea7c3e6d2687697b987d5897b12559b3532e3e139de5a2', 'state/ashen/lib/kfc_shots.py': 'bde3942d52d09847f37ec62622c987f19846b5c1ff097d93fb8e56bb971486af', 'state/ashen/lib/kfc_world.txt': 'cc2753a08bf63ef077c744617d2e6890bb92a2c6921d16a97a66389fa0cfd92a', 'state/ashen/lib/mkice3.py': '464d4880c800ffa109d2909a7f49448f1ab9b10774bc34b2b5592462f9b50b3f', 'state/ashen/lib/mkkfc.py': '9eb5e5ec9e631f7fda8d090066cc4711c900fa090ababd4a69e3cbf547c01597', 'state/ashen/lib/nye_script.py': '2c55f2a771cea0d31db963e961083b684ad8501646dda65f3d36032f59dad5f0', 'state/ashen/lib/nye_words.py': '15ec5096a895438aeaf13556140adeae011b706aed728f1b905a55497e413456', 'state/ashen/lib/ph_import.py': 'af3bcbdb1aec103c0fdf631a846f8e069d1c5a13aabec6973a490e3270335a79', 'state/ashen/lib/qa_v3.py': 'eb3eb280545b17de4d37b2f3152013493a15927bde0ae147476ed4483731e078', 'state/ashen/lib/script_gate.py': '82bdbb79f0fd314cc8b43747a0b45ec36f5e9375b8e769f69e10a5e1e021fd8e', 'state/ashen/lib/short_nye.py': 'd6ff8e363184f75ebcbd6e6f31f2581c1792e5ed99a313aa779af0a0ceecac93', 'state/ashen/lib/short_xlights.py': 'f1d9d8036c37e3c33006b65c86c2011c4f4b2d1b424d0bd46bb6d47da0396780', 'state/ashen/lib/xl_conv.py': '443789759f57ce8b2ec17423614835b1154075fdbe9ccd4df0aa33dd46f9cdc8', 'state/ashen/lib/xl_script.py': '6142ce32a59abe5a4a3443a200420dad250cb8a9a0838aabaab5c46efef0a7a6', 'state/ashen/published.json': 'ada28e1164f6c6aefcc6838dcfd375dff2f11b83a801e3bcf172193683bf89c9', 'state/ashen/shorts_rows_2026-12-09.json': '708df0549d5d2c539069c086fa59892a9a60f8b70647575754d2e556c9b00faa', 'state/ashen/trend_calendar.json': '3a8302b865b33f5d64c630a7c1dd53a34fbaf16f8f1c5754c72aaa36ae2e1654', 'state/ashen/trend_ledger.json': 'e50071d789a87f62fd7f5d3b6298004397471fd5fb86b8b41d8a1d51ec42e5be', 'state/ashen/trend_queue.json': 'a4a80d19c3fe26a39c2f6adc4f3637a3a51440bd0c20c39a73caabedeec006c8', 'state/ashen_comments_2026-12-09.json': 'e565d5f5475d8a3bc4ce835e5a4f419156a028e16ed5521540210ed1a5dba93b', 'state/idea_bank.json': '1237027f420764f7d092af40ae6c34cd9916da7f5fe1884d692cb4eafc927749', 'state/outliers_2026-12-09.json': '67a4ed3c2bf12bb887c14cfefd3962b8d1a3c9716e8f4eb58917fd0d50aadb91', 'state/published.json': '4efd7dd9ce71adcb0a6015681e337f4a2dcd629c9ea733d42154e829835d5a82', 'state/queue_plan.json': '9defd9d3a2dab716d2eaa97bbf1b23a7c4a415a529a8aff00799396716ee9844', 'state/shoebilly_tasks_archive_2026-12-11.md': 'a33ab13f4779ba5406bc84b4e2eff05936e8b7f03bf6ccdba84e3a039398494f', 'state/stats_log.json': '9d99353208ffc101b3a75a502ef72769aa0845f4990b17d4e2c5bf6e509244a6', 'state/studio_2026-12-09.json': 'bf35cec435ae47021ec7ff4811d3e88dab99af62e52b1924704df17853f17b0e', 'state/windsor_latest.json': '4255cc141fcafd80dd13f728a581d55c82c58a037bd3e13dbea3358c265027dc', 'state/zack_titles.json': '469728c9cf325a026c7755d4ce0bc858bcf77495a586cdb9106a78607e07e2c5', 'tools/cycle.py': '0a486b7814cd823a87d88dd3e8bebc2fbaaa369d599a0240364308a52eb94797', 'tools/doctor.py': '723a729eaebd7694c86d99199217c9ed7ff565d665cdcb20f3866c7bfe5ac730', 'tools/due.py': '64655c7f15125704229bfa04db4d584aae095f3658878b767e054052650b323c', 'tools/fix_paths.py': 'b687873563598c9ed08a6d21a126b39e86ad49203094854d36e4cc36c64df0b8', 'tools/log_short.py': 'cd712dda33af5177cca5b6a17830233941b3e4e0b9c87eb677ebea7d0900d15d', 'tools/selftest.py': '892bae23da445e77102f9764217b30cbf4c9741c6474838da256370f733362a5', 'tools/upload_pack.py': '6571ca6b541f8e9f28ff3a6f09f67c37485a322bd730ba812589087cfcad8bea', 'tools/upload_youtube.py': '9e55ad5ff9322645fd1c652846272fe37eb959c5b1f46d811b79af22e8ec5292', 'tools/verify_manifest.py': '07f524d94146ab132f7c91a63c453bbede62359ae1d958f90edaab9b2cfbe3dc', 'tools/where.py': '64460387ba19582e482d1bea05a11112505f60b196c6428f0c414524c210b1b3', '@RUN.py': 'a47de58c52dbff2a8f9df494db325f59bc7c2788464544f92821adeed7e7fbc1'}
# P0. Only independently measured results from this launch unlock a lane.
GIB=1<<30
SHORT_MIN=6*GIB
def disk_only(rr,free):
    lines=[x.strip() for x in (rr.stdout or '').splitlines() if x.strip()]
    miss=[x for x in lines if x.startswith('MISSING ')]
    return (rr.returncode==1 and free>=SHORT_MIN and len(miss)==1
            and miss[0].startswith('MISSING 20 GiB free where the work goes (')
            and lines[-1:] == ['READINESS PREFLIGHT: FAIL']
            and sum(x.startswith('READINESS PREFLIGHT:') for x in lines)==1
            and all(x.startswith(('OK ','MISSING ','READINESS PREFLIGHT:')) for x in lines))

EXPECTED_MANIFEST='dbe7e81eccd8917068a7814b5fe83a2263b7ae4cd877c570b62cc1a4431fb4a2'
LAST_SETUP={}
def pinned_csv(z):
    name='MASTER/MASTER_LIST.csv'
    hits=[i for i in z.infolist() if i.filename.casefold()==name.casefold()]
    require(len(hits)==1 and hits[0].filename==name and hits[0].file_size<=8<<20,'Expected one original MASTER_LIST.csv')
    raw=z.read(name)
    require(hashlib.sha256(raw).hexdigest()==EXPECTED_MANIFEST,'Owner manifest digest differs. Use the original UPDATE12 archive.')
    return raw

def repair_manifest(z,root):
    # Only repair a missing file, never synthesize or replace a manifest.
    raw=pinned_csv(z)
    dst=root/'MASTER_LIST.csv'
    if dst.is_symlink() or root.is_symlink() or getattr(root,'is_junction',lambda:False)():
        raise ValueError('Redirected MASTER path refused')
    if dst.exists():
        require(dst.is_file() and sha(dst)==EXPECTED_MANIFEST,'Manifest differs. Existing file preserved.')
        return 'verified'
    root.mkdir(parents=True,exist_ok=True)
    tmp=root/('.manifest-'+str(time.time_ns()))
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    try:again(lambda:os.link(tmp,dst),'Publish verified manifest',wait=1)
    finally:tmp.unlink(missing_ok=True)
    require(sha(dst)==EXPECTED_MANIFEST,'Manifest readback failed')
    return 'restored'

def manifest_index():
    with (MASTER/'MASTER_LIST.csv').open('rb') as f:raw=f.read()
    require(hashlib.sha256(raw).hexdigest()==EXPECTED_MANIFEST,'Master manifest SHA mismatch')
    return {r['file']:r for r in csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))}

def check_source(rel,rows):
    path=pathlib.PurePosixPath(rel)
    require(not path.is_absolute() and '..' not in path.parts and str(path)==rel and '\\' not in rel,'Invalid verified source path')
    p=safe_path(MASTER/path);r=rows.get(rel)
    require(r and p.is_file() and p.resolve().is_relative_to(MASTER.resolve()),'Missing verified source: '+rel)
    digest=sha(p)
    require(p.stat().st_size==int(r['bytes']) and digest==r['sha256'],'Changed owner source: '+rel)
    return p,digest

def compare_sources():
    refs=REFERENCE_HASHES
    source=MASTER/'Kit'/'3 Engines'/'Shorts engine'/'export_v2'/'shorts_export'
    out={}
    for rel,h in refs.items():
        p=MASTER/'RUN.py' if rel=='@RUN.py' else source/rel
        actual=sha(p) if p.is_file() else None
        out[rel]={'reference':h,'owner':actual,'equal':h==actual}
    return out

def set_path(env,folders):
    entries=[str(p) for p in folders]
    for k in list(env):
        if k.lower()=='path':entries+=env.pop(k).split(os.pathsep)
    env['PATH']=os.pathsep.join(dict.fromkeys(p for p in entries if p))

def resolve_java(env):
    import glob
    choices=[env.get('RIG_JAVA'),shutil.which('java',path=env.get('PATH',''))]
    for var in ('LOCALAPPDATA','APPDATA','ProgramFiles','ProgramFiles(x86)'):
        if var not in env:continue
        for pattern in ('Packages/Microsoft.4297127D64EC6*/LocalCache/Local/runtime/java-runtime-delta/**/bin/java.exe',
                        '.minecraft/runtime/java-runtime-delta/**/bin/java.exe','Minecraft Launcher/runtime/java-runtime-delta/**/bin/java.exe',
                        'Eclipse Adoptium/jdk-21*/bin/java.exe','Java/jdk-21*/bin/java.exe'):
            choices.extend(glob.glob(glob.escape(env[var])+'/'+pattern,recursive=True))
    env.pop('RIG_JAVA',None)
    for path in dict.fromkeys(choices):
        if not path or not Path(path).is_absolute() or not Path(path).is_file():continue
        try:
            r=subprocess.run([path,'-version'],env={k:v for k,v in env.items() if k not in ('JAVA_TOOL_OPTIONS','_JAVA_OPTIONS','JDK_JAVA_OPTIONS')},capture_output=True,text=True,timeout=10)
            if not r.returncode and re.search(r'version "21[."]',r.stdout+r.stderr):
                env['RIG_JAVA']=str(path);return str(path)
        except (OSError,subprocess.TimeoutExpired):continue
    return None

def resources():
    m=mem_status(); free=shutil.disk_usage(ROOT).free
    return {'free_bytes':free,'ram_available':m.get('available_bytes'),'ram_load':m.get('load_pct'),'commit_available_bytes':m.get('commit_available_bytes')}

from time import monotonic
def output_paths(command):
    # Keep accounting scoped. Never walk the whole library of source episodes.
    if len(command)<2:return []
    lane=command[0]
    if lane in ('ashen','shoebilly') and len(command)==3:
        name=slug(command[2])
        return [X/(name+tail) for tail in ('_vo','_frames','_final.mp4')]+[X/'shorts_out'/(name+'_final.mp4'),X/'out'/('s'+name+'_meta.json')]
    if lane=='edit' and len(command)>=3:return [W/'edit_jobs'/slug(command[2])]
    if lane=='minecraft':return [W/'minecraft']
    return []

def tree_size(paths):
    # Sum logical file lengths. Junctions, symbolic links and reparse points stay outside the scan.
    total=0;seen=0;partial=False;stack=list(paths)
    while stack:
        p=stack.pop()
        try:
            info=p.lstat()
            if p.is_symlink() or getattr(info,'st_file_attributes',0)&1024:continue
            if p.is_dir():
                with os.scandir(p) as entries:
                    for entry in entries:
                        if entry.is_symlink():continue
                        try:
                            st=entry.stat(follow_symlinks=False)
                            if getattr(st,'st_file_attributes',0)&1024:continue
                            if entry.is_dir(follow_symlinks=False):stack.append(Path(entry.path))
                            elif entry.is_file(follow_symlinks=False):total+=st.st_size;seen+=1
                        except OSError:partial=True
            elif p.is_file():total+=info.st_size;seen+=1
        except FileNotFoundError:continue
        except OSError:partial=True
    return {'logical_bytes':total,'files':seen,'partial':partial}

class Meter:
    def __init__(self,name,command=(),job_id=None):
        self.output=output_paths(command);self.job_id=job_id;self.next_scan=0
        self.size_first=None;self.size_last=None;self.size_peak=0;self.size_partial=False;self.size_samples=0
        self.name=name;self.stop=threading.Event();self.error=None
    def sample(self,final=False):
        if self.output and (final or monotonic()>=self.next_scan):
            v=tree_size(self.output)
            if self.size_first is None:self.size_first=v
            self.size_last=v;self.size_peak=max(self.size_peak,v['logical_bytes'])
            self.size_partial=self.size_partial or v['partial'];self.size_samples+=1
            self.next_scan=monotonic()+5
        x=resources();self.last_free=x['free_bytes'];self.minimum=min(self.minimum,self.last_free);self.samples+=1
        if x['ram_available'] is not None:self.ram=min(self.ram,x['ram_available'])
        if x.get('commit_available_bytes') is not None:self.page=min(self.page,x['commit_available_bytes'])
    def monitor(self):
        while not self.stop.wait(.5):
            try:self.sample()
            except OSError as e:self.error=str(e);break
    def __enter__(self):
        self.start=monotonic();self.before=self.minimum=resources()['free_bytes']
        self.ram=self.page=1<<63;self.samples=0;self.sample()
        self.thread=threading.Thread(target=self.monitor,daemon=True);self.thread.start();return self
    def __exit__(self,kind,*exc):
        self.stop.set();self.thread.join()
        try:self.sample(final=True)
        except Exception as e:
            self.error='Final telemetry sample failed: '+str(e)
            if kind is None:raise
            log(self.error)
        row=dict(operation=self.name,seconds=round(monotonic()-self.start,3),samples=self.samples,
                 baseline_free_bytes=self.before,lowest_free_bytes=self.minimum,sampled_volume_drop_bytes=self.before-self.minimum,
                 remaining_bytes=self.minimum if self.error else self.last_free,min_available_ram=None if self.ram==1<<63 else self.ram,
                 min_available_commit=None if self.page==1<<63 else self.page,error=self.error,exception=kind.__name__ if kind else None)
        row['job_id']=self.job_id
        if self.size_first is not None:
            row['output_scope']={'before':self.size_first,'after':self.size_last,
                'peak_sampled_logical_bytes':self.size_peak,
                'partial':self.size_partial,'samples':self.size_samples}
        try:
            with safe_path(ROOT/'P0_USAGE.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row)+'\n');f.flush();os.fsync(f.fileno())
        except Exception as e:
            if kind is None:raise
            log('Telemetry receipt write failed while handling primary exception: '+str(e))
        self.row=row

def proof_key(runtime,env):
    # Never use a directory's mere existence as evidence.
    runtime={k:v for k,v in runtime.items() if k in ('render','tts')}
    files=[Path(__file__),MASTER/'RUN.py',MASTER/'MASTER_LIST.csv',*runtime.values()]
    files.extend(X/n for n in ('scripts/zshorts.py','scripts/short_nye.py','scripts/cb_vo.py','pipeline/cb_vo.py',
        'scripts/align_words.py','pipeline/align_words.py','tools/selftest.py','tools/cycle.py','mc/script_gate.py',
        'mc/nye_script.py','scripts/captions60.py','assets/ph/dikhololo_night_1k.hdr',
        'assets/ph/asphalt_02/diff_1k.jpg','assets/ph/asphalt_02/rough_1k.jpg','examples/nye_vo/timings.json','examples/nye_vo/words.json'))
    files.extend(sorted((X/'fonts').glob('*.ttf')))
    for name in ('ffmpeg','ffprobe'):
        path=shutil.which(name,path=env.get('PATH',''))
        if not path:return None
        files.append(Path(path))
    for p in runtime.values():
        base=p.parent.parent
        files.append(base/'pyvenv.cfg')
        files.extend(sorted((base/'Lib'/'site-packages').glob('*.dist-info/RECORD')))
    if not all(p.is_file() for p in files):return None
    data=[(str(p),sha(p)) for p in files]
    return hashlib.sha256(json.dumps([sys.version,DATA_SHA,data]).encode()).hexdigest()

def evidence(key):
    if not key:return None
    checks=ROOT/'_checks'
    try:
        wav=checks/'VOICE_SMOKE_TEST.wav'
        voice=json.loads((checks/'VOICE_SMOKE_RECEIPT.json').read_bytes())
        words=json.loads((checks/'WHISPER_RECEIPT.json').read_bytes())
        if voice.get('status')!='ACTUAL_SYNTHESIS_PASS' or voice.get('sha256')!=sha(wav) or words.get('status')!='EXACT_TRANSCRIPT_AND_TIMESTAMPS_PASS':return None
        result=(checks/'V9_SELFTEST.log').read_text(encoding='utf-8')
        if not all(m in result for m in ('PASS Cycles still rendered','PASS still not black/blank','RESULT: ALL PASS')):return None
        plan=json.loads((TOOLS/'WHISPER_MODEL_PLAN.json').read_bytes())
        for r in plan['files']:
            p=ROOT/'_models'/'whisper-base.en'/r['name']
            if p.is_symlink() or p.stat().st_size!=r['bytes']:return None
            if r['sha256']:got=sha(p)
            else:got=hashlib.sha1(('blob %d\0'%r['bytes']).encode()+p.read_bytes()).hexdigest()
            if got!=(r['sha256'] or r['blob_id']):return None
        return {'fingerprint':key,'evidence':[sha(checks/n) for n in ('VOICE_SMOKE_RECEIPT.json','WHISPER_RECEIPT.json','V9_SELFTEST.log')]}
    except (ValueError,KeyError,AttributeError,TypeError,OSError):return None

def assess(lane,rr,blocks,free):
    lines=[x.strip() for x in (rr.stdout or '').splitlines() if x.strip()]
    reasons=[x for x in lines if x.startswith('MISSING ')]
    waived=lane in ('ashen','shoebilly') and disk_only(rr,free)
    strict_pass=(rr.returncode==0 and lines[-1:] in (['READINESS PREFLIGHT: PASS'],['READINESS PREFLIGHT: PASS (not production acceptance)'])
                 and sum(x.startswith('READINESS PREFLIGHT:') for x in lines)==1
                 and all(x.startswith(('OK ','MISSING ','READINESS PREFLIGHT:')) for x in lines))
    if waived:reasons=[]
    if not waived and not strict_pass:
        if not reasons:reasons.append('RUN.py readiness did not pass. See the lane log.')
    if lane in ('ashen','shoebilly'):
        reasons.extend(blocks.values())
        if free<SHORT_MIN:reasons.append('Need %.2f GiB more on the work drive to meet 6 GiB.'%((SHORT_MIN-free)/GIB))
    return {'ready':not reasons,'exit':rr.returncode,'reasons':reasons,'report':rr.stdout,
            'owner_preflight_passed':strict_pass and not waived and not any(x.startswith('MISSING ') for x in lines),
            'disk_policy_exception':bool(waived),'production_ready':False}

def current_lanes():
    free=shutil.disk_usage(ROOT).free
    result={};memory=mem_status()
    for lane,item in LAST_SETUP.get('readiness',{}).items():
        if not isinstance(item,dict):
            result[lane]={'ready':False,'reasons':['Invalid readiness record; rerun setup.']};continue
        reasons=list(item.get('reasons',[])) if isinstance(item.get('reasons'),list) else ['Invalid readiness reasons; rerun setup.']
        if item.get('ready') is not True and not reasons:reasons.append('Setup did not pass; rerun setup.')
        minimum=SHORT_MIN if lane in ('ashen','shoebilly') else 2*GIB
        if free<minimum:reasons.append('Work drive fell below %d GiB. Recheck setup.'%(minimum//GIB))
        if memory and memory.get('available_bytes',0)<GIB:reasons.append('Less than 1 GiB RAM available; close other applications.')
        result[lane]={'ready':item.get('ready') is True and not reasons,'reasons':reasons}
    return result

def persist(obj):
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    p=ROOT/f'P0_{stamp}.json'
    write_exact(p,json.dumps(obj,ensure_ascii=False,indent=2).encode())
    log('Receipt '+p.name+' SHA256 '+sha(p))

def cli_setup():
    require(os.name=='nt','Windows x64 needed for native acceptance.')
    fresh='--clean-first' in sys.argv
    if fresh:require(not ROOT.exists(),'Clean test folder already exists. Preserve it. Use a fresh verification folder.')
    if '--existing-first' in sys.argv or '--existing-repeat' in sys.argv:
        require(all(p.is_file() for p in (RENDER,TTS,EDIT)),'Existing install missing. Run START_JUNO.cmd once first.')
    if '--clean-repeat' in sys.argv:require(ROOT.is_dir(),'Missing first clean setup')
    lock=only_one()
    no_click_freeze();keep_awake(True)
    try:
        info=half_affinity();doctor()
        log('Windows session '+str(info))
        with Meter('bootstrap') as usage:main()
        ok=LAST_SETUP.get('all_ready',False)
        if '--expect-cache' in sys.argv and not LAST_SETUP.get('used_cache'):ok=False
        persist({'platform':platform.platform(),'controller':sha(Path(__file__)),'arguments':sys.argv[1:],
                 'cpu':info,'setup':LAST_SETUP,'usage':usage.row,'passed':ok})
        return 0 if ok else 2
    except Exception as e:
        persist({'passed':False,'error':str(e),'arguments':sys.argv[1:],'controller':sha(Path(__file__))})
        raise
    finally:keep_awake(False);lock.close()

def valid_p0_receipt(obj,controller,args):
    try:
        setup=obj['setup'];lanes=setup['readiness'];usage=obj['usage'];cpu=obj['cpu']
        return (obj['passed'] is True and obj['controller']==controller and obj['arguments']==args
            and setup['controller']==controller and setup['all_ready'] is True and setup['production_ready'] is False
            and set(lanes)==set(LANES) and all(x['ready'] is True and x['reasons']==[] for x in lanes.values())
            and not setup['blocks'] and usage['exception'] is None and usage['samples']>=2
            and usage['error'] is None and cpu['allowed_logical_cores']>=1
            and cpu['allowed_logical_cores']==cpu['available_logical_cores']
            and ('--expect-cache' not in args or setup['used_cache'] is True)
            and ('--full-check' not in args or setup['used_cache'] is False)
            and 'Windows' in obj['platform'])
    except (KeyError,TypeError,ValueError,AttributeError):return False

def p0_matrix():
    """Four distinct CMD launches. Leave the clean runtime intact for inspection."""
    require(sys.platform=='win32','Use START_JUNO.cmd --p0 on Windows x64.')
    root=JUNO/'03_WORK';root.mkdir(parents=True,exist_ok=True)
    report=root/('P0_RUN_'+str(time.time_ns()))
    report.mkdir()
    print('P0 proof folder:',report,flush=True)
    summary={'sha256':sha(Path(__file__)),'launcher_sha256':sha(HERE/'START_JUNO.cmd'),'cases':[]}
    def save():
        write_exact(report/'summary.json',json.dumps(summary,indent=2).encode())
    cmd=Path(os.environ['SystemRoot'])/'System32'/'cmd.exe'
    clean=root/'J10_4_clean'
    if clean.exists():
        # Never relabel an old test workspace as a clean start.
        clean_problem='J10_4_clean already exists. Preserve it under another name before a fresh run.'
    else:clean_problem=''
    for label,folder,options in (
        ('installed_1',ROOT,'--existing-first --full-check'),
        ('installed_2',ROOT,'--existing-repeat --expect-cache'),
        ('clean_1',clean,'--clean-first --full-check'),
        ('clean_2',clean,'--clean-repeat --expect-cache')):
        case={'case':label,'passed':False,'free_before':shutil.disk_usage(root).free}
        summary['cases'].append(case)
        if folder==clean and label=='clean_1' and not clean_problem:
            # Leave the original installation enough room to satisfy its unmodified gate.
            footprint=sum(p.stat().st_size for name in ('MASTER','_runtime','_models','ChannelWork/shorts')
                          for p in (ROOT/name).rglob('*') if p.is_file() and not p.is_symlink())
            need=SHORT_MIN+max(10*GIB,footprint)
            case['existing_runtime_bytes']=footprint;case['required_free_for_second_install']=need
            if case['free_before']<need:
                clean_problem='A second retained installation risks taking the original below 6 GiB. Need %.2f GiB free, have %.2f.'%(need/GIB,case['free_before']/GIB)
        if folder==ROOT and not all(p.is_file() for p in (RENDER,TTS,EDIT)):
            case['reason']='Existing runtime absent. Install once with START_JUNO.cmd.'
        elif folder==clean and clean_problem:
            case['reason']=clean_problem
        elif label=='clean_2' and not folder.is_dir():
            case['reason']='First clean launch did not create a workspace.'
        else:
            print('Starting',label,flush=True)
            before=set(folder.glob('P0_*.json'))
            logpath=report/(label+'.log')
            with logpath.open('xb') as out:
                proc=subprocess.Popen([str(cmd),'/d','/c','START_JUNO.cmd','--setup',*options.split()],cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                for line in proc.stdout:
                    out.write(line);out.flush();print(line.decode('utf-8','replace'),end='',flush=True)
                code=proc.wait()
            case.update(exit=code,log_sha256=sha(logpath))
            matches=[]
            for source in sorted(set(folder.glob('P0_*.json'))-before):
                try:obj=json.loads(source.read_bytes())
                except (ValueError,OSError):continue
                if obj.get('arguments')==['--setup',*options.split()] and obj.get('controller')==summary['sha256']:
                    matches.append(source)
                    write_exact(report/(label+'.json'),source.read_bytes())
                    case['proof_sha256']=sha(source)
                    case['passed']=code==0 and valid_p0_receipt(obj,summary['sha256'],['--setup',*options.split()])
            if len(matches)!=1:case['passed']=False
            if not case['passed']:case['reason']='Check '+label+'.log and the run receipt.'
        case['free_after']=shutil.disk_usage(root).free
        print(label,'PASS' if case['passed'] else 'BLOCKED '+case['reason'],flush=True)
        save()
    print('Report:',report/'summary.json',sha(report/'summary.json'))
    return 0 if all(c['passed'] for c in summary['cases']) else 2

def exact_source(rel):
    return check_source(rel,manifest_index())[0]
def get_gate_lists():
    exact_source('RUN.py');d=runpy.run_path(str(MASTER/'RUN.py'),run_name='juno_read_gate_only')
    return {lane:list(dict.fromkeys(d['ALL']+d['LANE'][lane])) for lane in LANES}
def read_hist():
    return load_json(W/'read_log.json',{})
def still_open(lane):
    names=get_gate_lists()[lane];history=read_hist();idx=manifest_index();out=[]
    for i,n in enumerate(names):
        _,digest=check_source(n,idx)
        entry=history.get(n);out.append(dict(index=i,path=n,sha256=digest,done=isinstance(entry,dict) and entry.get('sha')==digest))
    return out
def require_read(lane):
    missing=[x['path'] for x in still_open(lane) if not x['done']]
    require(not missing,'Read the required owner documents first: '+str(len(missing))+' still open.')
def engine_env(gpu='CPU'):
    env={**os.environ,'CHANNEL_WORK':str(W),'HF_HUB_DISABLE_IMPLICIT_TOKEN':'1','HF_HOME':str(ROOT/'_models'/'hf-cache'),'XDG_CACHE_HOME':str(ROOT/'_models'/'cache'),'HF_HUB_DISABLE_XET':'1','PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8','CB_DEVICE':'cpu','ZS_DEVICE':gpu,'PY_BPY':str(RENDER),'PY_TTS':str(TTS)}
    for k in ('TOOL_TEST','CB_FAKE_DIR','CB_REF','PYTHONPATH','PYTHONHOME','PYTHONOPTIMIZE'):env.pop(k,None)
    d=ROOT/'_runtime'/'ffmpeg'
    if (d/'ffmpeg.exe').is_file():
        path=next((v for k,v in env.items() if k.lower()=='path'),'')
        for k in list(env):
            if k.lower()=='path':env.pop(k)
        env['PATH']=str(d)+os.pathsep+path
    return env
def detect_devices():
    result={'cycles':'CPU','cycles_devices':[],'narration':'CPU (pinned torch CPU wheel)','gpu_unrestricted':True,'ffmpeg':'Software encoder retained unless independently supported by the production engine','minecraft':'Uses the graphics driver of the authenticated Minecraft session'}
    code="""import bpy,json
p=bpy.context.preferences.addons['cycles'].preferences
rows=[]
for backend in ('OPTIX','CUDA','HIP','ONEAPI'):
 try:
  p.compute_device_type=backend;p.get_devices()
  dev=[{'name':d.name,'type':d.type} for d in p.devices if d.type!='CPU']
  if dev:rows.append({'backend':backend,'devices':dev})
 except Exception:pass
print(json.dumps(rows))
"""
    r=run([RENDER,'-I','-c',code],engine_env(),check=False)
    if r.returncode==0:
        try:result['cycles_devices']=json.loads(r.stdout.strip().splitlines()[-1])
        except (IndexError,ValueError):pass
    gpu_test = """import bpy,sys
backend=sys.argv[-1]
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type=backend;p.get_devices()
for d in p.devices:d.use=d.type!='CPU'
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=1
s.render.resolution_x=32;s.render.resolution_y=32;s.render.resolution_percentage=100
bpy.ops.render.render()
print('JUNO_GPU_RENDER_PASS')
"""
    result['cycles_gpu_probe']=[]
    for backend in ('OPTIX','CUDA','HIP'):
        if not any(x['backend']==backend for x in result['cycles_devices']):continue
        try:
            probe=subprocess.run([str(RENDER),'-I','-c',gpu_test,backend],env=engine_env(),capture_output=True,text=True,timeout=90)
            ok=probe.returncode==0 and 'JUNO_GPU_RENDER_PASS' in probe.stdout
        except (OSError,subprocess.TimeoutExpired):ok=False
        result['cycles_gpu_probe'].append({'backend':backend,'actual_render_pass':ok})
        if ok:result['cycles']=backend;break
    result['verified_hardware_encoders']=[]
    for encoder in ('h264_nvenc','h264_qsv','h264_amf'):
        try:
            p=subprocess.run([resolve_exe('ffmpeg',engine_env()),'-v','error','-f','lavfi','-i','color=c=black:s=128x128:r=30','-frames:v','1','-c:v',encoder,'-f','null','-'],env=engine_env(),capture_output=True,timeout=20)
            if p.returncode==0:result['verified_hardware_encoders'].append(encoder)
        except (OSError,subprocess.TimeoutExpired):pass
    # No ONEAPI override: owner scene environment only documents OPTIX/CUDA/HIP/METAL.
    return result
def source_pair(name):
    n=slug(name);a=local(X/'mc'/f'{n}_script.py');b=local(X/'scripts'/f'short_{n}.py')
    require(a.is_file() and b.is_file() and not a.is_symlink() and not b.is_symlink() and a.resolve().is_relative_to(X.resolve()) and b.resolve().is_relative_to(X.resolve()),'A complete local script + scene pair inside the work folder is required.')
    return a,b
def source_hashes(name):
    a,b=source_pair(name);return {'slug':name,'script_sha':sha(a),'scene_sha':sha(b)}
def approved_pairs():
    return load_json(ROOT/'APPROVED_SOURCE_PAIRS.json',{})
def verify_pair(name):
    x=source_hashes(name);d=approved_pairs()
    if d.get(name)==x:return
    prefix='Kit/3 Engines/Shorts engine/export_v2/shorts_export/'
    a,b=source_pair(name)
    # Exact archived scripts do not need a separate approval; edits/new scripts do.
    try:owner_a=exact_source(prefix+'mc/'+a.name);owner_b=exact_source(prefix+'scripts/'+b.name)
    except Exception:raise RuntimeError('Source pair not registered; inspect both files and register their exact hashes.')
    require(sha(owner_a)==x['script_sha'] and sha(owner_b)==x['scene_sha'],'Changed source pair; inspect both files and register the exact hashes.')
def record_pair(obj):
    name=slug(obj.get('slug',''));h=source_hashes(name)
    require(obj.get('script_sha')==h['script_sha'] and obj.get('scene_sha')==h['scene_sha'],'Source hash confirmation did not match.')
    require(obj.get('reviewed') is True,'Explicit source review required.')
    rows=approved_pairs();rows[name]=h;atomic_record(ROOT/'APPROVED_SOURCE_PAIRS.json',rows)
    return h
def check_storage(lane):
    f=shutil.disk_usage(W if W.exists() else ROOT).free
    need=SHORT_MIN if lane in ('ashen','shoebilly') else 2*GIB;require(f>=need,'Not enough free disk: %.1f GiB free, %d needed.'%(f/1024**3,need//1024**3))
    m=mem_status();require(not m or m['available_bytes']>=1024**3,'Less than 1 GiB RAM currently free; keep Windows responsive.')
def run_owner(args,env,interp=RENDER,check=True):
    return run([interp,exact_source('RUN.py'),*args],env,check)
def png_ok(p):
    with p.open('rb') as f:
        if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
        f.seek(0,2)
        if f.tell()<20:return False
        f.seek(-8,2);return f.read(4)==b'IEND'
def jpg_ok(p):
    with p.open('rb') as f:
        if f.read(2)!=b'\xff\xd8':return False
        f.seek(-2,2);return f.read(2)==b'\xff\xd9'
def set_aside(p):
    if p.exists():
        q=p.with_name(p.name+'.old-'+datetime.datetime.now().strftime('%Y%m%dT%H%M%S%f'));p.rename(q);log('Kept earlier partial output as '+q.name)
def frame_binding(key,vo,meta,env):
    files=[vo/'vo.wav',vo/'words.json',vo/'timings.json',meta]
    require(all(p.is_file() and not p.is_symlink() for p in files),'Voice or scene plan missing; repeat preparation')
    dependencies=[X/n for n in ('scripts/zshorts.py','tools/cycle.py','scripts/assemble60b_jpg.py','scripts/gate60.py')]
    return digest([key,[(p.name,sha(p)) for p in files],
                   [(p.relative_to(X).as_posix(),sha(p) if p.is_file() else None) for p in dependencies],
                   {k:env.get(k) for k in ('ZS_DEVICE','STEP','NOFADE','GRADE','GATE_V9','GATE_MIN_DUR','GATE_DUR_MAX')}])

def frame_range(meta):
    data=json.loads(meta.read_bytes());shots=data['shots']
    require(isinstance(shots,dict) and shots,'Missing render shot plan')
    ranges=[]
    for bounds in shots.values():
        require(isinstance(bounds,(tuple,list)) and len(bounds)>=2 and type(bounds[0]) is int and type(bounds[1]) is int,'Invalid shot bounds')
        ranges.append((bounds[0],bounds[1]))
    start=min(a for a,b in ranges);end=max(b for a,b in ranges)
    require(start in (0,1) and start<=end<=15000 and end>0 and all(a<=b for a,b in ranges),'Invalid frame plan range')
    order=data.get('order',list(shots));require(isinstance(order,list) and len(order)==len(shots) and set(order)==set(shots),'Invalid shot order')
    ordered=[shots[n][:2] for n in order]
    require(ordered[0][0]==start and ordered[-1][1]==end and all(a[1]+1==b[0] for a,b in zip(ordered,ordered[1:])),'Shot plan contains gap, overlap or wrong order')
    return range(start,end+1 if start==1 else end)

def full_short(lane,name,env):
    require_read(lane);verify_pair(name);check_storage(lane)
    blocks=load_json(ROOT/'LANE_BLOCKS.json',{})
    require(not blocks,'Fix these first: '+'; '.join(blocks.values()))
    jobs=ROOT/'JOB_STATE';jobs.mkdir(exist_ok=True);jf=jobs/f'{lane}_{name}.json';key=source_hashes(name)
    had=jf.is_file();st=load_json(jf,{})
    if had and not st:st={'key':None}
    vo=X/f'{name}_vo';frames=X/f'{name}_frames';out=X/f'{name}_final.mp4'
    old=st.get('key') if isinstance(st.get('key'),dict) else {}
    if st.get('pre') and old!=key and old.get('script_sha')==key.get('script_sha') and key.get('script_sha'):
        set_aside(frames);set_aside(out);run_owner([lane,'cycle',name,'plan'],env)
        st={'key':key,'pre':True};log('Only the scene changed: voice kept.')
        atomic_record(jf,st)
    if st.get('key')!=key:
        require(st or not (vo.exists() or frames.exists() or out.exists()),'Outputs of this name exist from before this tool. Choose a new name.')
        for p in (vo,frames,out,X/'shorts_out'/f'{name}_final.mp4'):set_aside(p)
        st={'key':key}
    def mark(k,v=True):
        st[k]=v;atomic_record(jf,st)
    if st.get('done') and out.is_file() and sha(out)==st['done']:
        if st.get('frame_binding')==frame_binding(key,vo,X/'out'/f's{name}_meta.json',env):
            log('Already finished: '+str(out));return
        log('Retained previous export but its current render inputs differ.')
    mark('started')
    if st.get('pre'):log('Resume: voice and planning already done.')
    else:set_aside(vo);run_owner([lane,'cycle',name,'all-pre'],env);mark('pre')
    meta=X/'out'/f's{name}_meta.json'
    frame_range(meta);bind=frame_binding(key,vo,meta,env)
    if frames.exists() and any(frames.glob('f_*')) and st.get('frame_binding')!=bind:
        set_aside(frames);log('Kept unbound or changed render frames; rendering a consistent set.')
    mark('frame_binding',bind)
    frames.mkdir(exist_ok=True)
    check_storage(lane);scene=X/'scripts'/f'short_{name}.py';verify_pair(name)
    provenance=frames/'.provenance.json'
    if provenance.is_file():
        try:require(isinstance(json.loads(provenance.read_text(encoding='utf-8')),dict),'Invalid frame provenance')
        except (ValueError,RuntimeError):
            set_aside(frames);frames.mkdir()
            log('Retained frames with damaged provenance; drawing a consistent set.')
    def scan():
        args=[RENDER,'-I',Path(__file__),'--scan-frames',frames,meta]
        run(args,env,cwd=X)
    def have():
        def num(p):return int(p.stem[2:]) if re.fullmatch(r'f_[0-9]+',p.stem) else None
        done={num(p) for p in frames.glob('f_*.png') if png_ok(p)}|{num(p) for p in frames.glob('f_*.jpg') if jpg_ok(p)}
        return sorted(done-{None})
    def complete():
        if not meta.is_file():return False
        return have()==list(frame_range(meta))
    scan()
    if complete():log('Resume: all frames already drawn.')
    else:
        def draw():return run([RENDER,'-I',scene,'anim',frames,'540','960','4'],{**env,'VO_DIR':str(vo),'ZS_CACHE':str(X/'assets')},check=False,cwd=X)
        r=draw()
        if r is not None and r.returncode and 'STALE FRAMES' in (r.stdout or ''):
            log('Engine changed since the old frames; keeping them aside and drawing fresh.');set_aside(frames);frames.mkdir();r=draw()
        require(r is None or r.returncode==0,'Render stopped. Run the same command again to resume; details are in the log.')
        require(meta.is_file(),'No scene metadata.')
        scan()
        require(complete(),'Frames missing (%d present). Run the same command again to resume.'%len(have()))
    require(bind==frame_binding(key,vo,meta,env),'Render inputs changed; retain output and review again')
    safe_finish(lane,name,frames,vo,meta,out,env)
    require(out.is_file() and out.stat().st_size>0,'No gate-passed export.')
    mark('done',sha(out));log('INTERNAL EXPORT READY FOR FULL VISUAL QA: '+str(out)+' SHA256 '+st['done']+'; not delivered or published.')
# V10. Review and source decisions are bound to content, never filenames alone.
SHORTS=('ashen','shoebilly')
def convert_generated_frames(folder,meta):
    import cv2,numpy as np
    from PIL import Image
    folder=safe_path(folder);ids=frame_range(meta)
    for i in ids:
        png=folder/f'f_{i:04d}.png';jpg=folder/f'f_{i:04d}.jpg'
        if png.is_file():
            safe_path(png);safe_path(jpg)
            source=cv2.imdecode(np.frombuffer(png.read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
            require(source is not None and source.shape==(960,540,3),'Cannot decode render PNG '+png.name)
            ok,encoded=cv2.imencode('.jpg',source,[cv2.IMWRITE_JPEG_QUALITY,96])
            require(ok and encoded is not None and encoded.size>0,'JPEG encoding failed '+jpg.name)
            data=encoded.tobytes()
            with Image.open(io.BytesIO(data)) as im:im.load();require(im.size==(540,960),'Invalid converted frame')
            write_exact(jpg,data);require(sha(jpg)==hashlib.sha256(data).hexdigest(),'JPEG changed during commit')
            png.unlink() # generated frame only; verified replacement already durable
        require(jpg.is_file(),'Missing JPEG '+jpg.name)
        with Image.open(safe_path(jpg)) as im:im.load();require(im.format=='JPEG' and im.size==(540,960),'Invalid JPEG '+jpg.name)
    log('All generated JPEG frames verified before assembly.')

def promote_file(pending,target):
    pending=safe_path(pending);target=safe_path(target);require(pending.is_file(),'Missing pending file')
    if target.is_file():
        backup=target.with_name(target.name+'.old-'+str(time.time_ns()))
        try:os.link(target,backup)
        except OSError:
            with target.open('rb') as fi,backup.open('xb') as fo:
                shutil.copyfileobj(fi,fo,1024*1024);fo.flush();os.fsync(fo.fileno())
    again(lambda:os.replace(pending,target),'Movie temporarily held',wait=1)

def safe_finish(lane,name,frames,vo,meta,out,env):
    require_read(lane);verify_pair(name);check_storage(lane)
    for suffix in ('_render.pid','_conv.pid'):
        require(not (X/(name+suffix)).exists(),'Legacy detached process record present. Use a new job or verify the old process has stopped.')
    run([RENDER,'-I',Path(__file__),'--convert-frames',frames,meta],env,cwd=X)
    assembler=X/'scripts'/'assemble60b_jpg.py';gate=X/'scripts'/'gate60.py'
    require(assembler.is_file() and gate.is_file(),'Missing owner assembler/gate')
    pending=out.with_name(out.stem+'.pending-'+str(time.time_ns())+'.mp4')
    run([RENDER,assembler,frames,vo,pending,'540','960',meta],env,cwd=X)
    require(pending.is_file() and pending.stat().st_size>0,'No assembled movie')
    ds,dl=(json.loads(meta.read_bytes()).get('demo') or [12.5,2.5])[:2]
    run([RENDER,gate,pending,meta,env.get('DEMO_START',ds),env.get('DEMO_LEN',dl)],dict(env,GATE_V9='1'),cwd=X)
    timeline=media_timeline(pending,lane,env,(ds,dl));decode_audio(pending,env,timeline['duration_seconds'])
    promote_file(pending,out)
    return out

def lane_env(lane,env):
    clean={k:v for k,v in env.items() if not k.upper().startswith(('GATE_','FOX_')) and k.upper() not in ('NOFADE','STEP','HALF','VO_DIR','DEMO_START','DEMO_LEN')}
    if lane in SHORTS:
        clean.update(NOFADE='1',GATE_V9='1',GATE_LEN='24',GATE_MIN_DUR='20',GATE_DUR_MIN='20',GATE_DUR_MAX='25',STEP='1')
        if lane=='shoebilly':clean['GATE_HOOK']='5-8'
    return clean

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def local(p):
    p=Path(p)
    require(p.is_relative_to(JUNO) and p.resolve().is_relative_to(JUNO.resolve()),'Outside Juno')
    safe_path(p)
    return p
def jobdir(name):
    return local(JUNO/'Jobs_V10_4'/slug(name))
def atomic_record(p,obj):
    p=safe_path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_name(p.name+'.new-%d'%time.time_ns())
    try:
        with tmp.open('xb') as f:f.write(json.dumps(obj,sort_keys=True).encode());f.flush();os.fsync(f.fileno())
        again(lambda:os.replace(tmp,p),'State temporarily held: '+p.name,wait=1)
    finally:tmp.unlink(missing_ok=True)

def record(p,obj):
    write_exact(local(p),json.dumps(obj,indent=2,sort_keys=True).encode())
def readrec(p):
    return json.loads(local(p).read_bytes())
def job(lane,name):
    d=jobdir(name);require(readrec(d/'job.json')==dict(lane=lane,name=name),'Job belongs to another operation')
    return d
def create_job(lane,name):
    require(lane in LANES,'Invalid operation')
    d=jobdir(name);d.parent.mkdir(parents=True,exist_ok=True)
    require(not any(x.name.casefold()==name.casefold() for x in d.parent.iterdir()),'Existing job preserved. Choose another name.')
    if lane in SHORTS:
        require(not any(p.exists() for p in (X/(name+'_vo'),X/(name+'_frames'),X/(name+'_final.mp4'),X/(name+'_sheet.jpg'),X/(name+'_st'),X/'out'/('s'+name+'_meta.json'),X/'shorts_out'/(name+'_final.mp4'))),'Existing output. Choose another name.')
    # Publish only a complete new job. Failed staging remains visible for manual recovery;
    # a retry of the same name never adopts partial or unowned content.
    stage=local(d.parent/('.pending-'+name+'-'+secrets.token_hex(8)))
    stage.mkdir()
    for sub in ('Footage','Music') if lane=='edit' else ('source',):(stage/sub).mkdir()
    review_header='# Serious mystery: scene, question, evidence, native build and director decisions\n' if lane in ('ashen','minecraft') else '# Champion, live queue, opening, joke and visual decisions\n'
    for n,t in [('facts.md','# Claims and two sources per fact\n'),('script.txt',''),('review.md',review_header)]:
        write_exact(stage/n,t.encode('utf8'))
    record(stage/'job.json',dict(lane=lane,name=name))
    record(stage/'creative-brief.json',{**creative_contract(lane),'latest_append_only_feedback':creative_live_feedback()})
    record(stage/'creative-input.json',creative_input_template(lane))
    require(not any(x.name.casefold()==name.casefold() for x in d.parent.iterdir()),'Existing job preserved. Choose another name.')
    stage.rename(d);log('Job created '+str(d))
    return d

def scripts(lane,name):
    d=job(lane,name)/'source'
    if lane=='minecraft':return [local(d/k) for k in ('film.py','cut.py')]
    if lane=='ashen':return [local(X/'mc'/(name+'_script.py')),local(d/'scene.py'),local(d/'finish.py')]
    raise ValueError('Use the dashboard pair review for ShoeBilly.')
def script_id(lane,name,display=False):
    values={}
    for p in scripts(lane,name):
        require(p.is_file() and p.stat().st_nlink==1 and 0<p.stat().st_size<=2**20,'Missing, linked or oversized script '+str(p))
        raw=p.read_bytes();compile(raw,str(p),'exec')
        if display:print(p,raw.decode('utf-8-sig'),sep='\n')
        values[p.name]=hashlib.sha256(raw).hexdigest()
    return digest([lane,name,values])
def register_local(lane,name,token):
    h=script_id(lane,name)
    require(constant_equal(h,token),'Source changed. Read it again.')
    record(ROOT/'V10_TRUST'/lane/(name+'.json'),{'digest':h})
def trusted(lane,name):
    h=script_id(lane,name)
    require(readrec(ROOT/'V10_TRUST'/lane/(name+'.json'))=={'digest':h},'Source changed. Inspect before registering again.')
    return h
def fox_template(name):
    d=job('ashen',name);kit=X.parent/'fox_kit'
    targets=scripts('ashen',name)
    require(not any(p.exists() for p in targets),'Existing source preserved')
    for src,dst in zip(('goat_script.py','goatfilm.py','finish_goat.py'),targets):
        body=(kit/src).read_text(encoding='utf8')
        for a,b in [(kit/'plan_goat.json',d/'plan.json'),(kit/'st',d/'stills'),(kit/'tmp60g',d/'mix'),(X/'SLUG_vo',X/(name+'_vo'))]:
            body=body.replace(a.as_posix(),b.as_posix())
        if src=='finish_goat.py':
            body=body.replace('enc.stdin.close(); enc.wait();','enc.stdin.close(); rc=enc.wait(); rc and sys.exit(rc);')
            body=re.sub('(?m)^YS = dict[(].*$', 'YS = {shot:1250 for shot in ORD}',body)
        compile(body,str(dst),'exec')
        with dst.open('x',encoding='utf8') as f:f.write(body)
    log('Reference copied. Rewrite story, timing, HUD and audio before registration.')
def spec(lane,name):
    pipeline=('tools/cycle.py','scripts/cb_vo.py','scripts/align_words.py','mc/build_words.py','mc/align_robust.py','scripts/zshorts.py','scripts/assemble60b_jpg.py','scripts/gate60.py','scripts/captions60.py')
    deps={n:sha(X/n) for n in pipeline if (X/n).is_file()}
    if lane=='shoebilly':
        verify_pair(name);return dict(source_hashes(name),pipeline=deps)
    kit=X.parent/'fox_kit'
    return dict(scripts=trusted(lane,name),pipeline=deps,kit={p.name:sha(p) for p in sorted(kit.glob('*.py'))},model=sha(kit/'dl/cartoon-fox.glb'))
def fox_env(name,env):
    d=job('ashen',name)
    return dict(lane_env('ashen',env),FOX_SCRIPT=str(scripts('ashen',name)[1]),FOX_PLAN=str(d/'plan.json'),PY_BPY=str(RENDER),VO_DIR=str(X/(name+'_vo')))
def fox_run(name,env,check=False):
    d=job('ashen',name);kit=X.parent/'fox_kit';env=fox_env(name,env)
    if check:env['FOX_CHECK_ONLY']='1'
    return run([RENDER,kit/'run_all.py',d/'frames','720','1280','4','-'],env,cwd=kit)
def planned(lane,name):
    return local(jobdir(name)/'plan.json' if lane=='ashen' else X/'out'/('s'+name+'_meta.json'))
def still_paths(lane,name):
    d=jobdir(name)
    return (d/'stills',d/'stills.jpg') if lane=='ashen' else (X/(name+'_st'),X/(name+'_sheet.jpg'))
def fingerprint(lane,name):
    d=job(lane,name);vo=X/(name+'_vo');folder,sheet=still_paths(lane,name)
    files=[planned(lane,name),sheet,vo/'vo.wav',vo/'words.json',vo/'timings.json']
    pics=sorted(local(folder).glob('*.jpg' if lane=='ashen' else '*.png'))
    require(bool(pics),'No stills to review')
    return digest([lane,name,spec(lane,name),[(p.name,sha(local(p))) for p in files+pics]])
def approve(lane,name,token,notes):
    d=job(lane,name)
    require(notes.strip() and len(notes)<=512,'Record the visual review.')
    require(readrec(d/'review-request.json')['digest']==token==fingerprint(lane,name),'Stale sheet. Rebuild and review.')
    record(d/'stills-approved.json',dict(digest=token,notes=notes))
def require_review(lane,name):
    d=job(lane,name)
    require((d/'stills-approved.json').is_file(),'Full render blocked. Make stills, inspect them and approve first.')
    token=readrec(d/'stills-approved.json')['digest']
    require(token==readrec(d/'review-request.json')['digest']==fingerprint(lane,name),'Source, voice, plan or stills changed. Review again.')
    return token

PREP_STEPS=('gate','lines','voice','words','plan')
def prep_artifacts(lane,name,vo):
    return {'gate':[], 'lines':[vo/'lines.json'], 'voice':[vo/'vo.wav',vo/'v48.wav',vo/'timings.json'],
            'words':[vo/'words.json'], 'plan':[planned(lane,name)]}
def stage_hashes(paths):
    return [sha(local(f)) for f in paths if local(f).is_file() and f.stat().st_size>0]
def prep_prefix(state,key,artifacts):
    if not isinstance(state,dict) or state.get('source')!=key:return 0
    done=state.get('done');receipts=state.get('artifacts')
    if not isinstance(done,list) or not isinstance(receipts,dict):return 0
    count=0
    for step in PREP_STEPS:
        if count>=len(done) or done[count]!=step:break
        files=artifacts[step];current=stage_hashes(files)
        if len(current)!=len(files) or receipts.get(step)!=current:break
        count+=1
    return count

def stills(lane,name,env):
    d=job(lane,name);check_storage(lane);require_read(lane)
    env=lane_env(lane,env);key=spec(lane,name);vo=local(X/(name+'_vo'))
    for filename in ('review-request.json','stills-approved.json'):set_aside(local(d/filename))
    state=d/'prep.json';had=state.exists();s=load_json(state,{})
    artifacts=prep_artifacts(lane,name,vo)
    prefix=prep_prefix(s,key,artifacts)
    if prefix<len(PREP_STEPS):
        require(had or not vo.exists(),'Voice directory belongs to another job. Choose a new name.')
        for p in (d/'frames',d/'mix',d/'final.mp4',X/(name+'_frames'),X/(name+'_final.mp4'),
                  X/'shorts_out'/(name+'_final.mp4'),ROOT/'JOB_STATE'/f'{lane}_{name}.json'):
            set_aside(local(p))
        if prefix<=1:set_aside(vo)
        else:
            for step in PREP_STEPS[prefix:]:
                for f in artifacts[step]:set_aside(local(f))
            if prefix<=3:set_aside(local(vo/'raw_words.json'))
        if prefix<=1:set_aside(local(planned(lane,name)))
        s={'source':key,'done':list(PREP_STEPS[:prefix]),
           'artifacts':{step:stage_hashes(artifacts[step]) for step in PREP_STEPS[:prefix]}}
        atomic_record(state,s)
    for step in PREP_STEPS[prefix:]:
        require(key==spec(lane,name),'Source changed during preparation')
        if lane=='ashen' and step=='plan':
            run([RENDER,'-I',scripts(lane,name)[1],'plan'],fox_env(name,env),cwd=d)
            fox_run(name,env,True)
        else:run_owner([lane,'cycle',name,step],env)
        hashes=stage_hashes(artifacts[step]);require(len(hashes)==len(artifacts[step]),'Stage produced incomplete artifacts: '+step)
        s['artifacts'][step]=hashes;s['done'].append(step);atomic_record(state,s)
    s['inputs']=[sha(local(f)) for f in (vo/'vo.wav',vo/'words.json',vo/'timings.json',planned(lane,name))]
    record(state,s)
    plan=readrec(planned(lane,name));shots=plan['shots'];order=plan.get('order') or list(shots)
    require(order and all(re.fullmatch('[A-Za-z0-9_-]+',t) for t in order),'Invalid shot names')
    folder,sheet=still_paths(lane,name)
    for p in (folder,sheet):set_aside(local(p))
    if lane=='ashen':
        run([RENDER,'-I',scripts(lane,name)[1],'stills','360','640','6',*order],fox_env(name,env),cwd=d)
        run([RENDER,'-I',Path(__file__),'--fox-grid',folder,sheet],env,cwd=d)
    else:
        ids=[str((shots[q][0]+shots[q][1])//2) for q in order]
        run_owner([lane,'cycle',name,'stills',*ids],env)
    pics=list(folder.glob('*.jpg' if lane=='ashen' else '*.png'))
    require(len(pics)==len(order) and all(p.stat().st_size for p in pics) and sheet.stat().st_size>0,'Need a still for each shot')
    if lane=='ashen':require({p.stem.rsplit('_',1)[0] for p in pics}==set(order),'Missing fox shot')
    else:require({int(re.search(r'[0-9]+$',p.stem)[0]) for p in pics}==set(map(int,ids)),'Missing object shot')
    require(spec(lane,name)==key,'Source changed. Repeat stills.')
    require(s['inputs']==[sha(local(f)) for f in (vo/'vo.wav',vo/'words.json',vo/'timings.json',planned(lane,name))],'Voice or plan changed during stills')
    token=fingerprint(lane,name);record(d/'review-request.json',dict(digest=token,shots=order))
    log('Inspect '+str(sheet)+' alongside the full-size stills. Review digest '+token)
def grid(folder,sheet):
    from PIL import Image,ImageDraw
    files=sorted(folder.glob('*.jpg'));require(files,'Missing fox stills')
    canvas=Image.new('RGB',(4*270,((len(files)+3)//4)*504),'#151820')
    draw=ImageDraw.Draw(canvas)
    for i,p in enumerate(files):
        x,y=(i%4)*270,(i//4)*504
        with Image.open(p) as im:canvas.paste(im.resize((270,480)),(x,y))
        draw.text((x+4,y+483),p.stem,fill='white')
    canvas.save(sheet,quality=95)

def sheet_worker(src,folder):
    from PIL import Image,ImageDraw
    from fractions import Fraction
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,r_frame_rate,nb_frames,duration','-of','json',str(src)],timeout=120))['streams'][0]
    rate=Fraction(info['avg_frame_rate'])
    require(0<rate<=240 and rate==Fraction(info['r_frame_rate']),'Final delivery requires constant frame rate')
    count=-(-7*rate.numerator//rate.denominator)
    w,h=(108,192) if info['height']>info['width'] else (192,108)
    n=0;last=collections.deque(maxlen=60)
    cols=20 if w<h else 12
    opening_height=36+((count+cols-1)//cols)*(h+16)
    image=Image.new('RGB',(cols*w,opening_height+36+((60+cols-1)//cols)*(h+16)),'#111820')
    draw=ImageDraw.Draw(image)
    draw.text((8,8),'FIRST SEVEN SECONDS',fill='#7ae7ca')
    draw.text((8,opening_height+8),'FINAL SIXTY FRAMES',fill='#7ae7ca')
    def tile(i,idx,raw,y):
        x=(i%cols)*w;top=y+(i//cols)*(h+16)
        image.paste(Image.frombytes('RGB',(w,h),raw),(x,top))
        draw.text((x+3,top+h),str(idx),fill='white')
    args=['ffmpeg','-nostdin','-v','error','-xerror','-i',str(src),'-map','0:v:0','-vf',f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    with subprocess.Popen(args,stdout=subprocess.PIPE) as proc:
        def stop():
            if proc.poll() is None:
                try:proc.kill()
                except OSError:pass
        try:seconds=float(info.get('duration',0))
        except (ValueError,TypeError):seconds=0
        timer=threading.Timer(max(180,seconds*8+60),stop);timer.daemon=True;timer.start()
        try:
            while True:
                raw=proc.stdout.read(w*h*3)
                if not raw:break
                require(len(raw)==w*h*3,'JUNO_VIDEO_DECODE_FAILED: truncated frame')
                if n<count:tile(n,n,raw,36)
                last.append((n,raw));n+=1
            require(proc.wait()==0 and n>=max(count,60),'JUNO_VIDEO_DECODE_FAILED: incomplete or short delivery')
        finally:
            timer.cancel()
            if proc.poll() is None:stop()
    require(info.get('nb_frames','N/A') in ('N/A',str(n)),'JUNO_VIDEO_DECODE_FAILED: frame count mismatch')
    for i,(idx,raw) in enumerate(last):tile(i,idx,raw,opening_height+36)
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/'final-sheet.jpg';buf=io.BytesIO();image.save(buf,format='JPEG',quality=94);write_exact(target,buf.getvalue())
    write_exact(folder/'frames.json',json.dumps(dict(video_sha256=sha(src),sheet_sha256=sha(target),size=[info['width'],info['height']],fps=str(rate),decoded=n,opening=list(range(count)),ending=[i for i,_ in last])).encode())
def media_timeline(src,lane,env,demo=None):
    """Demux actual timestamps (not nominal FPS alone), bounded for Shorts; no extra video decode.
    The existing owner gate and final sheet still independently decode pixels."""
    from fractions import Fraction as F
    probe=resolve_exe('ffprobe',env)
    def pull(args,timeout=120):
        r=subprocess.run([probe,'-v','error',*args,'-of','json',str(src)],env=env,
                         capture_output=True,timeout=timeout)
        require(r.returncode==0 and not r.stderr.strip(),'FFprobe reported a damaged or unreadable movie')
        return json.loads(r.stdout)
    data=pull(['-show_streams','-show_format'])
    video=[x for x in data['streams'] if x.get('codec_type')=='video']
    audio=[x for x in data['streams'] if x.get('codec_type')=='audio']
    require(len(video)==len(audio)==1,'Exactly one video and one audio stream required')
    v,a=video[0],audio[0]
    require(not v.get('disposition',{}).get('attached_pic'),'Attached image is not a video')
    rate=F(v['avg_frame_rate']);require(0<rate<=240 and rate==F(v['r_frame_rate']),'Invalid or variable nominal frame rate')
    shorts=lane in ('ashen','shoebilly')
    if lane in ('ashen','shoebilly','edit'):require(rate==60,'Expected 60 FPS')
    sizes={'ashen':(1080,1920),'shoebilly':(540,960),'edit':(1080,1920),'minecraft':(1280,720)}
    require((v['width'],v['height'])==sizes[lane],'Unexpected movie dimensions')
    duration=F(data['format']['duration']);require(0<duration,'Invalid media duration')
    if shorts:require(20<=duration<=25,'Short container must be 20–25 seconds')
    # Read packet metadata into a bounded temporary spool with a real subprocess deadline.
    # Only 64 video PTS values are retained for B-frame reorder; audio is in decode order.
    import heapq,tempfile
    class Track:
        def __init__(self,stream,kind):
            self.stream=stream;self.kind=kind;self.tb=F(stream['time_base'])
            require(0<self.tb<=1,'Invalid time base')
            self.heap=[];self.first=None;self.last=None;self.count=0
        def consume(self,pts,n):
            if self.first is None:self.first=pts
            if self.kind=='Video':
                require(abs((pts-self.first)*self.tb-F(self.count,1)/rate)<=self.tb,
                        'Video timestamp gap or duplicate at frame '+str(self.count))
                require(abs(n*self.tb-1/rate)<=self.tb,'Unexpected video frame duration')
            elif self.last is not None:
                p,k=self.last;require(abs(pts-p-k)<=1,'Audio timestamp gap or overlap')
            self.last=(pts,n);self.count+=1
        def add(self,pts,n):
            if self.kind=='Video':
                heapq.heappush(self.heap,(pts,n))
                if len(self.heap)>64:self.consume(*heapq.heappop(self.heap))
            else:self.consume(pts,n)
        def finish(self):
            while self.heap:self.consume(*heapq.heappop(self.heap))
            require(self.count>0,self.kind+' has no packets')
            start=F(self.stream.get('start_pts',self.first))*self.tb
            tail=F(sum(self.last))*self.tb
            end=F(self.stream['duration_ts'])*self.tb+start if 'duration_ts' in self.stream else tail
            require(end>start,self.kind+' invalid stream duration')
            if self.kind=='Video':
                require(abs(self.first*self.tb-start)<=self.tb,'Video stream start differs from its first packet')
                require(abs(tail-end)<=self.tb,'Video stream tail differs from its packets')
                require(self.stream.get('nb_frames','N/A') in ('N/A',str(self.count),self.count),'Video frame count differs from header')
            else:
                tolerance=max(self.tb,F(1,20))
                require(self.first*self.tb<=start+self.tb and start-self.first*self.tb<=tolerance,'Unexpected audio start / priming')
                require(abs(tail-end)<=tolerance,'Audio stream tail differs from packets')
            return start,end,self.count
    tracks={v['index']:Track(v,'Video'),a['index']:Track(a,'Audio')}
    with tempfile.TemporaryFile(dir=Path(src).parent) as spool:
        r=subprocess.run([probe,'-v','error','-show_packets','-show_entries','packet=stream_index,pts,duration',
                          '-of','compact=p=0:nk=0',str(src)],env=env,stdout=spool,stderr=subprocess.PIPE,timeout=max(240,int(duration*3)+60))
        require(r.returncode==0 and not r.stderr.strip(),'FFprobe packet scan failed')
        spool.seek(0)
        for raw in spool:
            fields=dict(x.split('=',1) for x in raw.decode('utf-8').strip().split('|') if '=' in x)
            if 'stream_index' not in fields:continue
            track=tracks.get(int(fields['stream_index']))
            if track is not None:
                require('pts' in fields and 'duration' in fields,'Missing packet timing')
                pts=int(fields['pts']);length=int(fields['duration'])
                require(length>0,'Non-positive packet duration')
                track.add(pts,length)
    vs,ve,nv=tracks[v['index']].finish();aus,aue,na=tracks[a['index']].finish()
    # One 60 FPS frame + one AAC frame of mux/trim slack; no multi-hundred-ms offsets.
    tolerance=F(1,20)
    require(abs(vs-aus)<=tolerance and abs(ve-aue)<=tolerance,'Audio / video start or end mismatch')
    require(abs(vs)<=tolerance and abs(aus)<=tolerance,'Nonzero delivery starting timestamp')
    require(abs(max(ve,aue)-duration)<=tolerance,'Container duration disagrees with streams')
    if shorts:require(20<=ve-vs<=25,'Short picture duration must be 20–25 seconds')
    if demo is not None:
        require(isinstance(demo,(list,tuple)) and len(demo)==2,'Invalid demo range')
        start,length=map(lambda x:F(str(x)),demo)
        require(start>=0 and length>=2 and start+length<=ve-vs,'Demo extends beyond real video or is under two seconds')
    return dict(schema=1,video_frames=nv,audio_packets=na,rate=str(rate),duration_seconds=float(duration),
                video_start=float(vs),video_end=float(ve),audio_start=float(aus),audio_end=float(aue),
                width=v['width'],height=v['height'],video_codec=v['codec_name'],audio_codec=a['codec_name'])

def decode_audio(src,env,duration):
    r=subprocess.run([resolve_exe('ffmpeg',env),'-nostdin','-v','error','-xerror','-i',str(src),'-map','0:a:0','-f','null','-'],
                     stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=env,
                     timeout=max(180,int(duration*3)+60))
    require(r.returncode==0 and not r.stderr.strip(),'Final movie audio failed full decode')
    return True

def final_sheet(lane,name,src,env):
    src=local(src);h=sha(src);folder=local(ROOT/'FINAL_QA'/lane/slug(name)/h)
    demo=None
    if lane=='shoebilly':
        plan=readrec(planned(lane,name));demo=(plan.get('demo') or [12.5,2.5])[:2]
    timeline=media_timeline(src,lane,env,demo)
    timeline['audio_decoded']=decode_audio(src,env,timeline['duration_seconds'])
    require(sha(src)==h,'Video changed during timeline validation')
    folder.mkdir(parents=True,exist_ok=True)
    write_exact(folder/'timeline.json',json.dumps(dict(timeline,video_sha256=h),sort_keys=True).encode())
    r=run([RENDER,'-I',Path(__file__),'--sheet-worker',src,folder],env,check=False)
    require(r.returncode==0,'JUNO_VIDEO_DECODE_FAILED: full video decode failed' if 'JUNO_VIDEO_DECODE_FAILED:' in r.stdout else 'Final sheet worker failed; see native log')
    data=readrec(folder/'frames.json')
    require(data['video_sha256']==h and sha(folder/'final-sheet.jpg')==data['sheet_sha256'],'File changed during review')
    log('Visual inspection required: '+str(folder/'final-sheet.jpg'))
    if lane in ('ashen','edit'):require(data['size']==[1080,1920] and data['fps']=='60','Expected 1080x1920 at 60 fps')
    if lane=='minecraft':require(data['size']==[1280,720],'Expected 1280x720')
    if lane=='shoebilly':require(data['size']==[540,960] and data['fps']=='60','Expected 540x960 at 60 fps')
    require(sha(src)==h and data['decoded']==timeline['video_frames'],'Timeline and sheet disagree')
    from fractions import Fraction
    rate=Fraction(data['fps']);first=-(-7*rate.numerator//rate.denominator)
    require(data['opening']==list(range(first)) and data['ending']==list(range(data['decoded']-60,data['decoded'])),'Contact sheet frame coverage mismatch')
    record(folder/'validated.json',dict(video_sha256=h,timeline_sha256=sha(folder/'timeline.json'),frames_sha256=sha(folder/'frames.json'),audio_decoded=True,visual_review_required=True))
    return data

def produce_short(lane,name,env):
    env=lane_env(lane,env);require_read(lane);check_storage(lane)
    require_creative_job(lane,name)
    token=require_review(lane,name);d=job(lane,name)
    if lane=='shoebilly':
        state=ROOT/'JOB_STATE'/('shoebilly_'+name+'.json')
        had=state.exists();old=load_json(state,{});key=source_hashes(name)
        if old.get('key')!=key or old.get('pre') is not True:
            existing=[X/(name+'_frames'),X/(name+'_final.mp4'),X/'shorts_out'/(name+'_final.mp4')]
            require(had or not any(p.exists() for p in existing),'Old unowned output. Choose a new job.')
            for p in existing:set_aside(local(p))
            atomic_record(state,dict(key=key,pre=True))
        full_short(lane,name,env)
        out=X/(name+'_final.mp4')
    else:
        out=d/'final.mp4';frames=d/'frames'
        receipt=d/'fox-finished.json';finished=load_json(receipt,{})
        if not (out.is_file() and finished==dict(video=sha(out),review=token)):
            binding=d/'fox-frames.json';old=load_json(binding,{})
            if frames.exists() and old.get('review')!=token:set_aside(local(frames))
            atomic_record(binding,{'review':token})
            if frames.is_dir():run([RENDER,'-I',Path(__file__),'--scan-fox',frames,planned(lane,name)],env)
            fox_run(name,env)
            require(token==require_review(lane,name),'Review changed during rendering')
            run([RENDER,'-I',Path(__file__),'--check-fox',frames,planned(lane,name)],env)
            pending=out.with_name(out.stem+'.pending-'+str(time.time_ns())+'.mp4')
            run([RENDER,scripts(lane,name)[2],frames,pending],fox_env(name,env),cwd=d)
            gate=X/'scripts/gate60.py';text=gate.read_text(encoding='utf8')
            require(text.count('(W, H) == (540, 960)')==1,'Unknown gate format. Inspect the installed gate.')
            code=text.replace('(W, H) == (540, 960)','(W, H) == (1080, 1920)')
            run([RENDER,'-I','-c',code,pending,planned(lane,name)],env,cwd=d)
            timeline=media_timeline(pending,lane,env);decode_audio(pending,env,timeline['duration_seconds'])
            promote_file(pending,out);record(receipt,dict(video=sha(out),review=token))
    require(token==require_review(lane,name),'Review changed during render')
    try:
        final_sheet(lane,name,out,env)
        if lane=='shoebilly':copy_verified_movie(out,X/'shorts_out'/out.name)
    except RuntimeError as e:
        if any(x in str(e) for x in ('FFprobe reported','Final movie audio failed','timestamp gap','stream duration','frame count','start or end mismatch','duration disagrees','picture duration','container must be','JUNO_VIDEO_DECODE_FAILED')):
            set_aside(out)
            if lane=='shoebilly':
                old=load_json(state,{})
                if old:old.pop('done',None);atomic_record(state,old)
            else:set_aside(receipt)
        raise

def copy_verified_movie(src,target):
    src=local(src);target=local(target);key=sha(src)
    if target.is_file() and sha(target)==key:return
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_name(target.name+'.new-'+str(time.time_ns()))
    try:
        with src.open('rb') as fi,tmp.open('xb') as fo:
            shutil.copyfileobj(fi,fo,1024*1024);fo.flush();os.fsync(fo.fileno())
        require(sha(tmp)==key and sha(src)==key,'Movie changed during validated copy')
        promote_file(tmp,target)
    finally:tmp.unlink(missing_ok=True)

def scan_frames(folder,meta):
    """Full decode of resumable object frames; retain corrupt inputs with unique names."""
    from PIL import Image,ImageFile
    ImageFile.LOAD_TRUNCATED_IMAGES=False
    folder=Path(folder)
    expected=None
    if meta.is_file():
        expected=frame_range(meta)
    checked=0;bad=0
    for p in sorted(folder.iterdir()):
        if not re.fullmatch(r'f_[0-9]+\.(png|jpg)',p.name):continue
        require(not p.is_symlink() and p.is_file(),'Redirected frame refused: '+p.name)
        checked+=1
        try:
            i=int(p.stem[2:])
            if p.stem!=f'f_{i:04d}' or (expected is not None and i not in expected):raise ValueError('invalid frame index/name')
            with Image.open(p) as im:
                if im.format!=('PNG' if p.suffix=='.png' else 'JPEG') or im.size!=(540,960):raise ValueError('frame dimensions / format')
                im.verify()
            with Image.open(p) as im:im.load()
        except (OSError,ValueError,Image.DecompressionBombError,SyntaxError):
            set_aside(p);bad+=1
    print('Frame recovery scan: %d decoded, %d quarantined (retained)'%(checked-bad,bad),flush=True)

def fox_count(plan):
    n=json.loads(plan.read_bytes())['N']
    require(type(n) is int and 1<=n<=15000,'Invalid fox frame count')
    return n

def scan_fox_frames(folder,plan):
    from PIL import Image,ImageFile
    ImageFile.LOAD_TRUNCATED_IMAGES=False
    n=fox_count(plan);folder=safe_path(folder)
    for p in sorted(folder.glob('f_*.jpg')):
        safe_path(p)
        try:
            i=int(p.stem[2:])
            require(1<=i<=n and p.stem==f'f_{i:04d}','Invalid frame index')
            with Image.open(p) as im:
                im.load();require(im.format=='JPEG' and im.size==(720,1280),'Wrong fox frame')
        except (OSError,ValueError,RuntimeError,Image.DecompressionBombError):set_aside(p)

def check_fox(folder,plan):
    from PIL import Image
    for i in range(1,fox_count(plan)+1):
        with Image.open(safe_path(folder/f'f_{i:04d}.jpg')) as im:
            im.load();require(im.format=='JPEG' and im.size==(720,1280),'Wrong native fox frame dimensions')
def minecraft_job(stage,name,env):
    require_creative_job('minecraft',name)
    d=job('minecraft',name);token=trusted('minecraft',name);check_storage('minecraft')
    i=0 if stage=='film-job' else 1
    src=scripts('minecraft',name)[i]
    p=local(ROOT/'V10_TRUST'/'snapshot'/token/src.name)
    write_exact(p,src.read_bytes());require(token==trusted('minecraft',name) and sha(p)==sha(src),'Job changed during staging')
    if i==0:run_owner(['minecraft','film',str(p)],dict(env,PYTHONPATH=str(W/'minecraft'/'rig')))
    else:
        out=d/'final.mp4'
        cut_with_resume(p,out,env,name,d/'cut-attempt.json')

def cut_with_resume(src,out,env,name,receipt):
    key=sha(src);had=receipt.is_file();old=load_json(receipt,{})
    if out.exists():
        require(had and old.get('source')==key and old.get('target')==str(out),'Unowned or changed existing cut preserved.')
        if old.get('movie')==sha(out):return final_sheet('minecraft',name,out,env)
        set_aside(out)
    atomic_record(receipt,dict(source=key,target=str(out)))
    native_cut(src,out,env)
    require(sha(src)==key,'Cut source changed while running')
    result=final_sheet('minecraft',name,out,env)
    atomic_record(receipt,dict(source=key,target=str(out),movie=sha(out)))
    return result

def native_cut(src,out,env):
    require_read('minecraft')
    rig=exact_source('mailbox/tools/rig.py')
    raw=rig.read_text(encoding='utf8')
    old="json.loads(j[j.rindex('{'):])"
    require(raw.count(old)==1,'Unknown Minecraft loudness parser. Check the rig version.')
    fixed=raw.replace(old,"json.JSONDecoder().raw_decode(j[j.rindex('{'):])[0]")
    worker=local(ROOT/'V10_TRUST'/'rig'/sha(rig)/'rig.py')
    write_exact(worker,fixed.encode())
    run([RENDER,'-I',worker,'cut',W/'minecraft',src,out],env)
    require(out.is_file() and out.stat().st_size,'Minecraft cut produced no movie')

def list_local_jobs():
    root=local(JUNO/'Jobs_V10_4')
    if root.is_dir():
        for p in sorted(root.glob('*/job.json')):
            if p.parent.name.startswith('.pending-'):continue
            try:
                item=readrec(p);log('Local job '+str(item['lane'])+' '+p.parent.name)
            except Exception:log('Unreadable job record '+p.parent.name)

def edit_preflight(engine,flags,env):
    """Read-only check of staged local sources. RUN.py still independently validates its manifest."""
    from fractions import Fraction
    engine=local(engine);probe=resolve_exe('ffprobe',env);decoder=resolve_exe('ffmpeg',env)
    opts={};i=0
    while i<len(flags):
        if flags[i]=='--new-plan':
            require(flags[i] not in opts,'Duplicate --new-plan');opts[flags[i]]=True;i+=1;continue
        require(i+1<len(flags) and flags[i] not in opts,'Missing or duplicated edit option')
        opts[flags[i]]=flags[i+1];i+=2
    def examine(p,kind):
        p=local(p)
        r=subprocess.run([probe,'-v','error','-select_streams',kind+':0','-show_entries',
                          'stream=codec_type,duration:format=duration','-of','json',str(p)],
                          capture_output=True,env=env,timeout=60)
        require(r.returncode==0 and not r.stderr.strip(),'Cannot read '+p.name)
        data=json.loads(r.stdout);require(len(data['streams'])==1,'Missing '+kind+' stream in '+p.name)
        stream=data['streams'][0];duration=stream.get('duration')
        if duration in (None,'N/A'):duration=data.get('format',{}).get('duration')
        require(duration not in (None,'N/A'),'Unknown duration: '+p.name)
        t=Fraction(str(duration));require(t>0,'Empty input: '+p.name);return t
    # Only actual staged files are checked; the source library is not scanned or copied.
    files=sorted(local(p) for p in local(engine/'input').iterdir() if p.is_file())
    songs=sorted(local(p) for p in local(engine/'songs').iterdir() if p.is_file())
    require(len(songs)>=3,'Need at least three staged songs before edit planning')
    keys={p:sha(p) for p in files+songs}
    require(len({keys[p] for p in songs})==len(songs),'Duplicate songs; stage distinct tracks.')
    require(len({keys[p] for p in files})==len(files),'Duplicate footage; stage distinct video files.')
    requested=opts.get('--song')
    if requested is not None:
        selected=[p for p in songs if p.name.casefold()==requested.casefold()]
        if not selected:selected=[p for p in songs if p.stem.casefold()==requested.casefold()]
        require(len(selected)==1,'Requested song is missing or ambiguous. Choose its staged filename.')
    else:selected=songs
    audio_lengths={p.name:examine(p,'a') for p in songs}
    video_lengths={p:examine(p,'v') for p in files};total=sum(video_lengths.values())
    require(total>=300,'Need at least five minutes of actual staged video; do not repeat footage')
    if '--chorus' in opts:
        try:chorus=Fraction(opts['--chorus'])
        except (ValueError,ZeroDivisionError):raise RuntimeError('Chorus must be nonnegative seconds')
        require(requested is not None,'Choose a song when specifying a chorus')
        require(0<=chorus<audio_lengths[selected[0].name],'Chorus starts outside the selected song')
    for p,kind,duration in [(p,'a',audio_lengths[p.name]) for p in selected]+[(p,'v',video_lengths[p]) for p in files]:
        r=subprocess.run([decoder,'-nostdin','-v','error','-xerror','-i',str(p),'-map','0:'+kind+':0','-f','null','-'],
                         stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=env,timeout=max(180,int(duration*8)+60))
        require(r.returncode==0 and not r.stderr.strip(),('Audio' if kind=='a' else 'Video')+' decode failed: '+p.name)
    require(all(sha(p)==key for p,key in keys.items()),'Staged media changed during preflight')
    return {'footage_seconds':float(total),'songs':len(songs),'selected':[p.name for p in selected]}

def command_execute(a,state):
    if a[0]=='next-video':prepare_next_video(a[1]);return
    gpu=state.get('devices',{}).get('cycles','CPU');env=engine_env(gpu)
    if a==('bootstrap',):
        state.update(ready=False,lanes={})
        rc=main();require(rc==0,'Native bootstrap did not complete')
        state['lanes']=current_lanes()
        state['ready']=LAST_SETUP.get('all_ready',False)
        try:state['devices']=detect_devices()
        except Exception as e:
            state['devices']={'cycles':'CPU','probe_error':str(e)};log('Device probe failed: '+str(e))
        return
    if a==('doctor',):
        bad=doctor();require(not bad,'; '.join(bad));return
    require(state.get('ready') or state.get('lanes'),'Setup must run before engine jobs.')
    if a==('devices',):state['devices']=detect_devices();return
    if a==('jobs',):list_local_jobs()
    if a in (('check',),('jobs',)):run_owner(list(a),env,check=a!=('jobs',));return
    if a[0]=='new':create_job(a[1],a[2]);return
    env=lane_env(a[1] if a[0] in ('read','readiness') else a[0],env)
    if a[0]=='read':run_owner(list(a),env);return
    if a[0]=='readiness':
        lane=a[1];r=run_owner(['readiness',lane],env,interp=EDIT if lane=='edit' else RENDER,check=False)
        item=assess(lane,r,LAST_SETUP.get('blocks',{}),shutil.disk_usage(ROOT).free)
        stored=current_lanes().get(lane)
        require(item['ready'] and (stored is None or stored['ready']),'Readiness failed: '+' | '.join(item['reasons']+(stored or {}).get('reasons',[])))
        return
    lane=a[0]
    if state.get('lanes'):
        item=current_lanes().get(lane,{})
        require(item.get('ready'),'Lane blocked: '+' | '.join(item.get('reasons',[])))
        r=run_owner(['readiness',lane],env,interp=EDIT if lane=='edit' else RENDER,check=False);item=assess(lane,r,{},shutil.disk_usage(ROOT).free);require(item['ready'],'Readiness failed: '+' | '.join(item['reasons']))
    require_read(lane)
    if lane in ('ashen','minecraft') and a[1]=='register':register_local(lane,a[2],a[3]);return
    if lane in ('ashen','shoebilly'):
        if lane=='ashen' and a[1] in ('full','stills','approve','template'):
            from CREATIVE_BRAIN.ashen_pivot_context import guard_native_execution
            guard_native_execution(lane)
        if a[1]=='full':produce_short(lane,a[2],env)
        elif a[1]=='stills':stills(lane,a[2],env)
        elif a[1]=='approve':approve(lane,*a[2:])
        elif a[1]=='template':fox_template(a[2])
        elif lane=='ashen':log(str(job(lane,a[2]))+' '+str(load_json(jobdir(a[2])/'prep.json',{})))
        else:run_owner([lane,'cycle',a[2],'status'],env,check=False)
    elif lane=='edit':
        check_storage('edit');name=a[2];env['EDIT_JOB']=name
        movie=W/'edit_jobs'/name/'unstable_engine'/'out'/'edit.mp4'
        before=sha(movie) if movie.is_file() else None
        if a[1]=='setup':
            own=job('edit',name)
            footage=local(own/'Footage');music=local(own/'Music')
            log('Edit sources: '+str(footage)+' | '+str(music))
            require(footage.is_dir() and music.is_dir(),'Local footage/music missing.')
            n=sum(local(p).stat().st_size for root in (footage,music) for p in root.rglob('*') if p.is_file() and p.suffix.lower() in ('.mp4','.mov','.mkv','.webm','.mp3','.wav','.ogg','.m4a','.flac','.aac','.opus'))
            E=W/'edit_jobs'/name/'unstable_engine'
            if (E/'INPUT_SOURCE_MANIFEST.json').is_file():n=0
            else:
                for part in ('input','songs'):
                    if (E/part).is_dir() and any((E/part).iterdir()):set_aside(E/part)
            require(shutil.disk_usage(W).free>=n+2*1024**3,'Not enough free disk for this edit: %.1f GiB of sources plus 2 needed. Put only the needed files in Jobs_V10_4/%s/Footage.'%(n/1024**3,name))
            run_owner(['edit','setup',str(footage),str(music)],env,interp=EDIT)
        elif a[1]=='fix':run_owner(['edit','fix','.'],env,interp=EDIT)
        else:
            require_creative_job('edit',name)
            flags=list(a[3:])
            if '--watermark' not in flags:flags+=['--watermark','meowzzz']
            log('Edit input preflight '+json.dumps(edit_preflight(movie.parent.parent,flags,env)))
            run_owner(['edit','go',*flags],env,interp=EDIT);log('Edit engine returned; required E7 visual/audio proof and full export QA remain before delivery.')
        if a[1] in ('go','fix'):
            require(movie.is_file(),'Edit did not produce a movie')
            if sha(movie)==before:log('Edit retained identical movie; revalidating full receipt.')
            final_sheet(lane,name,movie,env)
    elif lane=='minecraft':
        check_storage('minecraft')
        if a[1] in ('film-job','cut-job'):return minecraft_job(a[1],a[2],env)
        if a[1]=='setup':
            # Original verified rig source explicitly omits external game music and records.
            rig=exact_source('mailbox/tools/rig.py').read_text(encoding='utf-8')
            require('("/music/", "/records/")' in rig,'Music exclusion in owner rig missing.')
            target=W/'minecraft'
            require(not (target/'run.json').exists(),'Native rig already exists; not overwriting it.')
            run_owner(['minecraft','setup'],env)
            log('Use the official signed-in Minecraft launcher with the isolated game directory; then minecraft enter.')
        elif a[1]=='enter':
            run_owner(['minecraft','enter'],env)
        elif a[1]=='film':
            from CREATIVE_BRAIN.ashen_pivot_context import guard_native_execution
            guard_native_execution(lane)
            p=exact_source(a[2]);run_owner(['minecraft','film',str(p)],env)
        elif a[1]=='cut':
            from CREATIVE_BRAIN.ashen_pivot_context import guard_native_execution
            guard_native_execution(lane)
            p=exact_source(a[2]);out=W/'minecraft'/f'{a[3]}.mp4'
            cut_with_resume(p,out,env,a[3],ROOT/'CUT_ATTEMPTS'/f'{a[3]}.json')
            log('INTERNAL CUT READY FOR FULL QA: '+str(out)+' SHA256 '+sha(out))
def open_chrome(url):
    paths=[Path(os.environ.get('ProgramFiles','C:/Program Files'))/'Google/Chrome/Application/chrome.exe',Path(os.environ.get('ProgramFiles(x86)','C:/Program Files (x86)'))/'Google/Chrome/Application/chrome.exe',Path(os.environ.get('LOCALAPPDATA',''))/'Google/Chrome/Application/chrome.exe']
    for p in paths:
        if p.is_file():subprocess.Popen([str(p),url],shell=False);return
    webbrowser.open(url)
def logtail():
    # A writer can rotate or extend its log between stat and open. Bound the
    # read to one tail window and never let transient log I/O break state.
    try:
        with safe_path(LOG).open('rb') as f:
            f.seek(max(0,os.fstat(f.fileno()).st_size-32768))
            return f.read(32768).decode('utf-8','replace')
    except FileNotFoundError:return ''
    except (OSError,RuntimeError) as e:return 'Log temporarily unavailable: '+str(e)
def state_snapshot(state):
    a=dict(state)
    if a.get('lanes'):
        a['lanes']=current_lanes()
        a['ready']=bool(a['lanes']) and all(v['ready'] for v in a['lanes'].values())
    a['ram']=mem_status();a['free_bytes']=shutil.disk_usage(ROOT).free;a['log']=logtail();return a
DASHBOARD='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Juno | Local Production</title>\n<style>\n:root{color-scheme:dark;--base:#0c101a;--card:#141b29;--line:#2b374a;--muted:#9ba9be;--ink:#f1f5f9;--green:#65e0ac;--orange:#ffb16a}\n*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at top,#18223a 0,var(--base) 52%);font:15px system-ui;color:var(--ink)}main{max-width:1180px;margin:auto;padding:30px 20px}header{display:flex;align-items:center;justify-content:space-between;gap:12px}h1{font-size:28px;margin:0}small,p{color:var(--muted)}.badge{padding:8px 12px;border-radius:99px;background:#222d43;border:1px solid var(--line);font-size:13px}.green{color:var(--green)}.orange{color:var(--orange)}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:24px 0}.card,section{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px}.card span{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.05em}.num{margin-top:5px;font-weight:650;font-size:19px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:14px 0}section h2{font-size:17px;margin:0 0 12px}label{color:var(--muted);display:block;margin:8px 0}input,select,textarea{width:100%;border:1px solid var(--line);background:#0c121e;color:var(--ink);padding:11px;border-radius:8px;font:inherit}textarea{resize:vertical;min-height:72px}button{cursor:pointer;border:0;border-radius:8px;background:#327ddd;color:white;font-weight:650;padding:10px 14px;margin:7px 4px 0 0}button.secondary{background:#263449}button:disabled{opacity:.5;cursor:not-allowed}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#080c14;border:1px solid var(--line);border-radius:9px;padding:12px;color:#cad7e8;font:12px/1.5 ui-monospace,Consolas,monospace;max-height:380px;overflow:auto}.smalllog{max-height:200px}footer{color:var(--muted);font-size:12px;margin-top:20px}.row{display:flex;gap:8px;flex-wrap:wrap}.row>*{flex:1}.error{color:var(--orange);min-height:20px}code{color:var(--green)}@media(max-width:800px){.cards{grid-template-columns:1fr 1fr}.grid{grid-template-columns:1fr}}\n</style><main><header><div><h1>JUNO <span class="green">/ V10 LOCAL</span></h1><p>Windows-native production · protected loopback · no publishing</p></div><div id="badge" class="badge">Connecting…</div></header>\n<div class="cards"><div class="card"><span>CPU affinity</span><div id="cpu" class="num">—</div></div><div class="card"><span>RAM available</span><div id="ram" class="num">—</div></div><div class="card"><span>Cycles device</span><div id="gpu" class="num">—</div></div><div class="card"><span>Work disk free</span><div id="disk" class="num">—</div></div></div>\n<div class="grid"><section><h2>Native commands</h2><p>Only approved engine operations. No arbitrary shell or external publication.</p><label for="command">Command</label><input id="command" placeholder="new ashen story1"><button id="submit">Queue command</button><button class="secondary" id="recheck">Recheck all lanes</button><div id="commandError" class="error"></div><details><summary>Available commands</summary><pre id="help">V10 local\nnext-video operation1\nnew shoebilly job1\nshoebilly stills job1\nshoebilly approve job1 DIGEST "review notes here describing each inspected scene and remaining risks"\nnew ashen story1\nashen template story1\nashen stills story1\nashen approve story1 DIGEST "review notes here describing each inspected scene and remaining risks"\nnew minecraft mace1\nminecraft film-job mace1\nminecraft cut-job mace1\nnew edit edit1\nbootstrap\ncheck\ndevices\njobs\nread ashen\nreadiness shoebilly\nashen full &lt;approved-job&gt;\nshoebilly full &lt;approved-job&gt;\nashen status &lt;slug&gt;\nedit setup &lt;job-slug&gt;\nedit go &lt;job-slug&gt;\nminecraft setup\nminecraft enter\nminecraft film "mailbox/myth/11_film_rig/ep1.py"\nminecraft cut "&lt;verified owner script&gt;" &lt;output-slug&gt;</pre></details></section>\n<section><h2>Actual activity</h2><label>Currently executing</label><pre id="active" class="smalllog">Waiting for startup</pre><label>Lane readiness, queue and last results</label><pre id="queue" class="smalllog">—</pre><small>Command completion is not release approval. All outputs stay private until full QA.</small></section></div>\n<div class="grid"><section><h2>Required reading gate</h2><label>Production lane</label><select id="lane"><option>ashen</option><option>shoebilly</option><option>minecraft</option><option>edit</option></select><button id="getgate">Load documents</button><select id="doc"></select><button id="read">Read exact file</button><button id="more" class="secondary">Next section</button><pre id="document">No file selected</pre><label>Actual takeaways (at least eight words)</label><textarea id="notes"></textarea><button id="mark">Record read, with exact SHA</button><div class="error" id="gateError"></div></section>\n<section><h2>Approved script + scene pair</h2><p>Locally placed source pairs only. Inspect both complete sources before registering their exact hashes. The controller never accepts arbitrary terminal commands.</p><input id="slug" placeholder="your_video_slug"><div class="row"><button id="script">Read script</button><button id="scene">Read scene</button><button class="secondary" id="srcmore">Next section</button></div><pre id="source">No source selected</pre><button id="register">Register reviewed hashes</button><div class="error" id="sourceError"></div></section></div>\n<section><h2>Creative Brain · No Lukewarm</h2><p>Full next-video operation, exact owner feedback, 365 unique research video IDs. Engine gate: current queue, shock, real first frame and payoff.</p><button id="brainshow">Read engine contract</button><button id="nextoperation">Prepare full next-video operation</button><pre id="creativebrain" class="smalllog">Loading verified creative context…</pre></section><section><h2>Live native command log</h2><pre id="log">Connecting to your local Windows process…</pre></section><footer>Loopback only. No admin, security-setting changes, firewall rules, startup persistence, account creation or automatic publishing. Close the native console only after work completes.</footer></main>\n<script nonce="__NONCE__">\nconst csrf=\'__CSRF__\', el=id=>document.getElementById(id);let gate=[],doc=null,src=null,srcKind=\'script\',srcSlug=\'\';let readDocs=new Set();\nasync function api(path,body){const opt=body?{method:\'POST\',headers:{\'Content-Type\':\'application/json\',\'X-Juno-CSRF\':csrf},body:JSON.stringify(body)}:{};const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),30000);let r;try{r=await fetch(path,{...opt,signal:controller.signal})}finally{clearTimeout(timeout)};let x=await r.json();if(!r.ok||x.error)throw Error(x.error||\'Request failed\');return x}\nconst gb=n=>n==null?\'—\':(n/1073741824).toFixed(1)+\' GiB\';\nlet refreshing=false;async function refresh(){if(refreshing)return;refreshing=true;try{let s=await api(\'/api/state\');let a=s.affinity||{};el(\'badge\').textContent=s.ready?(s.active?\'WORKING\':\'READY · WAITING FOR JOB\'):(s.active?\'WORKING\':s.lanes?\'CHECK BLOCKED LANES\':\'SETUP REQUIRED\');el(\'badge\').className=\'badge \'+(s.ready?\'green\':\'orange\');el(\'cpu\').textContent=a.allowed_logical_cores? a.allowed_logical_cores+\' / \'+a.available_logical_cores:\'—\';el(\'ram\').textContent=gb(s.ram?.available_bytes)+\' / \'+gb(s.ram?.total_bytes);el(\'gpu\').textContent=s.devices?.cycles||\'Detecting\';el(\'disk\').textContent=gb(s.free_bytes);el(\'active\').textContent=s.active? s.active.command.join(\' \')+\'\\nStarted \'+s.active.time:\'No running command\';el(\'queue\').textContent=Object.entries(s.lanes||{}).map(([k,v])=>k+\'  \'+(v.ready?\'READY\':\'BLOCKED  \'+v.reasons.join(\' | \'))).join(\'\\n\')+\'\\n\'+JSON.stringify({queue:s.queue,mutation:s.mutation,interrupted:s.interrupted,last:s.history?.slice(-4)},null,2);let q=el(\'log\'),bottom=q.scrollTop+q.clientHeight>=q.scrollHeight-25;q.textContent=s.log||\'No native log yet.\';if(bottom)q.scrollTop=q.scrollHeight;}catch(e){el(\'badge\').textContent=\'DISCONNECTED\';el(\'commandError\').textContent=e.message}finally{refreshing=false}}\nasync function queue(c){try{el(\'commandError\').textContent=\'\';await api(\'/api/queue\',{command:c});await refresh()}catch(e){el(\'commandError\').textContent=e.message}}\nel(\'submit\').onclick=()=>queue(el(\'command\').value);el(\'command\').onkeydown=e=>{if(e.key===\'Enter\')queue(el(\'command\').value)};el(\'recheck\').onclick=()=>queue(\'bootstrap\');\nel(\'getgate\').onclick=async()=>{try{el(\'gateError\').textContent=\'\';gate=await api(\'/api/gate?lane=\'+el(\'lane\').value);el(\'doc\').replaceChildren(...gate.map(d=>{let o=document.createElement(\'option\');o.value=d.index;o.textContent=(d.done?\'✓ \':\'○ \')+d.path;return o}));}catch(e){el(\'gateError\').textContent=e.message}};\nasync function getDocument(offset=0){try{let i=el(\'doc\').value;doc=await api(\'/api/document?lane=\'+el(\'lane\').value+\'&index=\'+i+\'&offset=\'+offset);el(\'document\').textContent=doc.text;el(\'more\').disabled=doc.next==null;if(doc.next==null)readDocs.add(el(\'lane\').value+\':\'+i+\':\'+doc.sha256);el(\'gateError\').textContent=\'\'}catch(e){el(\'gateError\').textContent=e.message}}\nel(\'read\').onclick=()=>getDocument();el(\'more\').onclick=()=>doc?.next!=null&&getDocument(doc.next);\nel(\'mark\').onclick=async()=>{try{if(!doc||!readDocs.has(el(\'lane\').value+\':\'+doc.index+\':\'+doc.sha256))throw Error(\'Open the complete document before recording.\');await api(\'/api/mark-read\',{lane:el(\'lane\').value,index:doc.index,sha256:doc.sha256,notes:el(\'notes\').value});el(\'gateError\').textContent=\'Reading record saved\';}catch(e){el(\'gateError\').textContent=e.message}};\nlet pairSeen=new Set();async function readSource(kind,offset=0){try{srcKind=kind;srcSlug=el(\'slug\').value;src=await api(\'/api/source?slug=\'+encodeURIComponent(srcSlug)+\'&kind=\'+kind+\'&offset=\'+offset);el(\'source\').textContent=src.text;el(\'srcmore\').disabled=src.next==null;if(src.next==null)pairSeen.add(srcSlug+\':\'+kind+\':\'+(kind===\'script\'?src.script_sha:src.scene_sha));el(\'sourceError\').textContent=\'\'}catch(e){el(\'sourceError\').textContent=e.message}}\nel(\'script\').onclick=()=>readSource(\'script\');el(\'scene\').onclick=()=>readSource(\'scene\');el(\'srcmore\').onclick=()=>src?.next!=null&&readSource(srcKind,src.next);el(\'register\').onclick=async()=>{try{if(!src||srcSlug!==el(\'slug\').value||!pairSeen.has(srcSlug+\':script:\'+src.script_sha)||!pairSeen.has(srcSlug+\':scene:\'+src.scene_sha))throw Error(\'Inspect both complete files first.\');await api(\'/api/register\',{slug:srcSlug,script_sha:src.script_sha,scene_sha:src.scene_sha,reviewed:true});el(\'sourceError\').textContent=\'Exact reviewed pair registered.\'}catch(e){el(\'sourceError\').textContent=e.message}};\nasync function showBrain(){try{let b=await api(\'/api/creative\');el(\'creativebrain\').textContent=JSON.stringify({brain:b.brain,meaning:b.contract.meaning,rule:b.contract.creative_rule,lanes:b.contract.lanes},null,2)}catch(e){el(\'creativebrain\').textContent=e.message}}\nel(\'brainshow\').onclick=showBrain;el(\'nextoperation\').onclick=()=>queue(\'next-video operation-\'+Date.now());showBrain();\nrefresh();setInterval(refresh,1500);\n</script></html>\n'

def keep_awake(on):
    if os.name=='nt':ctypes.WinDLL('kernel32').SetThreadExecutionState(0x80000001 if on else 0x80000000)
def no_click_freeze():
    if os.name!='nt':return
    k=ctypes.WinDLL('kernel32');k.GetStdHandle.restype=wintypes.HANDLE;h=k.GetStdHandle(-10);m=wintypes.DWORD()
    k.GetConsoleMode.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)];k.SetConsoleMode.argtypes=[wintypes.HANDLE,wintypes.DWORD]
    if k.GetConsoleMode(h,ctypes.byref(m)):k.SetConsoleMode(h,(m.value&~0x40)|0x80)
class ControllerLocks:
    def __init__(self):self.files=[]
    def acquire(self,path):
        path=safe_path(path);f=path.open('a+b')
        try:
            if sys.platform=='win32':
                import msvcrt;f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl;fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as e:
            f.close();raise RuntimeError('Another Juno controller is already open or its lock is unavailable: '+path.parent.name) from e
        self.files.append(f)
    def close(self):
        while self.files:self.files.pop().close()
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()

def only_one():
    # Future versions and clean launches share one workspace lock. Also hold
    # the same byte-range locks used by existing known legacy runtimes while
    # this controller is active, without launching or changing their source.
    work=safe_path(JUNO/'03_WORK');work.mkdir(parents=True,exist_ok=True)
    locks=ControllerLocks()
    try:
        locks.acquire(work/'juno-workspace.lock')
        safe_path(ROOT).mkdir(parents=True,exist_ok=True)
        names=('JUNO_NATIVE_RUNTIME_26DEC','JUNO_NATIVE_RUNTIME_V10_1','JUNO_NATIVE_RUNTIME_V10_2',
               'JUNO_NATIVE_RUNTIME_V10_3','JUNO_NATIVE_RUNTIME_V10_3_1','JUNO_NATIVE_RUNTIME_V10_4',
               'J10_3_clean','J10_3_1_clean','J10_4_clean')
        dirs={ROOT.absolute(),*(safe_path(work/n) for n in names if (work/n).is_dir())}
        for folder in sorted(dirs,key=lambda p:str(p).casefold()):locks.acquire(folder/'controller.lock')
        return locks
    except BaseException:
        locks.close();raise
def doctor():
    bad=[]
    def c(ok,why):
        log(('OK   ' if ok else 'FAIL ')+why)
        if not ok:bad.append(why)
    c(os.name=='nt' and platform.machine().upper() in ('AMD64','X86_64'),'Windows x64')
    c(ARCHIVE.is_file() and ARCHIVE.stat().st_size==ARCHIVE_BYTES,'Owner master archive at '+str(ARCHIVE))
    free=shutil.disk_usage(ROOT if ROOT.exists() else HERE).free
    c(free>=SHORT_MIN,'%.2f GiB free on the work drive. Shorts require 6 GiB.'%(free/GIB))
    m=mem_status();c(not m or m['available_bytes']>=1.5*1024**3,'RAM free %.1f GiB (close other programs if under 1.5)'%(m.get('available_bytes',0)/1024**3) if m else 'RAM')
    c((JUNO/'Footage').is_dir(),'Footage folder');c((JUNO/'Music').is_dir(),'Music folder')
    c(len(str(ROOT))<120,'Folder path short enough for Windows (%d characters)'%len(str(ROOT)))
    log('DOCTOR: '+('all clear' if not bad else str(len(bad))+' problem(s) listed above'))
    return bad
def constant_equal(left,right):
    if not isinstance(left,str) or not isinstance(right,str):return False
    try:return hmac.compare_digest(left.encode('utf-8'),right.encode('utf-8'))
    except UnicodeError:return False

class ReadCoverage:
    def __init__(self,max_items=4096):
        self.items=collections.OrderedDict();self.limit=max_items
    def chunk(self,key,raw,offset):
        require(type(offset) is int and 0<=offset<=len(raw),'Invalid document offset')
        previous=self.items.get(key,0)
        require(offset<=previous,'Read previous chunks before continuing')
        part=raw[offset:offset+60000];end=offset+len(part)
        self.items[key]=max(previous,end);self.items.move_to_end(key)
        while len(self.items)>self.limit:self.items.popitem(last=False)
        return part,end if end<len(raw) else None
    def complete(self,key,size):
        return key in self.items and self.items[key]==size

def queue_write(item,status,**details):
    """Durable per-command evidence, independent of the rolling dashboard log."""
    require(re.fullmatch('[a-f0-9]{12}',item['id']) is not None,'Invalid job receipt id')
    d=local(ROOT/'CONTROLLER_QUEUE')
    d.mkdir(parents=True,exist_ok=True)
    atomic_record(local(d/(item['id']+'.json')),{**item,**details,'status':status})

def queue_interrupted():
    d=local(ROOT/'CONTROLLER_QUEUE')
    if not d.exists():return []
    found=[]
    for p in d.glob('*.json'):
        try:
            item=readrec(local(p))
            require(isinstance(item,dict) and item.get('id')==p.stem and re.fullmatch('[a-f0-9]{12}',p.stem),'Invalid queue receipt')
            require(isinstance(item.get('time'),str) and isinstance(item.get('command'),list) and all(isinstance(x,str) for x in item['command']),'Invalid queue command')
            if item.get('status') in ('QUEUED','RUNNING','INTERRUPTED_RETRY_MANUALLY') and item['command']!=['bootstrap']:
                found.append({**item,'status':'INTERRUPTED_RETRY_MANUALLY'})
        except Exception as e:log('Unreadable queue receipt '+p.name+': '+str(e))
    return sorted(found,key=lambda x:(x.get('time',''),x['id']))[-50:]

def serve():
    require(os.name=='nt','Windows native controller requires Windows.')
    lock_file=only_one()
    if LOG.is_file() and LOG.stat().st_size>20*1024**2:set_aside(LOG)
    log('Juno local controller starting. No admin, public ports, publication or spending.')
    no_click_freeze();doctor()
    token=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(32);jobs=queue.Queue(16);lock=threading.RLock()
    state={'ready':False,'active':None,'queue':[],'history':[],'devices':{},'affinity':{},'mutation':None,'closing':False,'interrupted':queue_interrupted(),'creative_brain':creative_brain_status()}
    coverage=ReadCoverage()
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def headers_common(self):
            self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Frame-Options','DENY');self.send_header('Cross-Origin-Resource-Policy','same-origin')
        def host_good(self):return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
        def authed(self):
            cookies=dict(x.strip().split('=',1) for x in self.headers.get('Cookie','').split(';') if '=' in x)
            return self.host_good() and constant_equal(cookies.get('juno_session',''),token)
        def send_json(self,obj,code=200):
            b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(code);self.headers_common();self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        def do_GET(self):
            if not self.host_good():self.send_json({'error':'Invalid host'},403);return
            try:u=urllib.parse.urlsplit(self.path);q=urllib.parse.parse_qs(u.query)
            except ValueError:self.send_json({'error':'Invalid URL'},400);return
            if u.path=='/' and constant_equal(q.get('key',[''])[0],token):
                self.send_response(303);self.headers_common();self.send_header('Set-Cookie',f'juno_session={token}; HttpOnly; SameSite=Strict; Path=/');self.send_header('Location','/');self.end_headers();return
            if not self.authed():self.send_json({'error':'Local session authorization required'},403);return
            try:
                if u.path=='/api/state':
                    with lock:
                        import copy
                        snapshot=copy.deepcopy(state)
                    self.send_json(state_snapshot(snapshot))
                    return
                if u.path=='/api/creative':
                    self.send_json({'contract':creative_contract(),'brain':creative_brain_status()});return
                if u.path=='/api/gate':
                    lane=q.get('lane',[''])[0];require(lane in LANES,'Unknown lane');self.send_json(still_open(lane));return
                if u.path=='/api/document':
                    lane=q.get('lane',[''])[0];index=int(q.get('index',['-1'])[0]);offset=int(q.get('offset',['0'])[0]);require(lane in LANES and 0<=offset,'Invalid document request')
                    rr=still_open(lane);require(0<=index<len(rr),'Invalid document index');r=rr[index];blob=exact_source(r['path']).read_bytes();require(hashlib.sha256(blob).hexdigest()==r['sha256'],'Source changed during read');raw=blob.decode('utf-8-sig')
                    with lock:chunk,nxt=coverage.chunk(('doc',lane,index,r['sha256']),raw,offset)
                    self.send_json({**r,'text':chunk,'offset':offset,'next':nxt});return
                if u.path=='/api/source':
                    name=q.get('slug',[''])[0];a,b=source_pair(name);h=source_hashes(name);kind=q.get('kind',['script'])[0];require(kind in ('script','scene'),'Invalid source selection');offset=int(q.get('offset',['0'])[0]);require(offset>=0,'Invalid offset');p=a if kind=='script' else b;blob=p.read_bytes();require(hashlib.sha256(blob).hexdigest()==h[kind+'_sha'],'Source changed during read');raw=blob.decode('utf-8')
                    with lock:chunk,nxt=coverage.chunk(('source',name,kind,h[kind+'_sha']),raw,offset)
                    self.send_json({**h,'text':chunk,'offset':offset,'next':nxt});return
                if u.path=='/':
                    nonce=secrets.token_urlsafe(18);b=DASHBOARD.replace('__NONCE__',nonce).replace('__CSRF__',csrf).encode();self.send_response(200);self.headers_common();self.send_header('Content-Security-Policy',f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'");self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
                self.send_json({'error':'Unknown route'},404)
            except Exception as e:self.send_json({'error':str(e)},400)
        def do_POST(self):
            origin=f'http://127.0.0.1:{self.server.server_port}'
            if not self.authed() or self.headers.get('Origin')!=origin or not constant_equal(self.headers.get('X-Juno-CSRF',''),csrf):
                self.send_json({'error':'Request authorization failed'},403);return
            try:
                require(self.headers.get('Content-Type','').split(';')[0]=='application/json','JSON required')
                n=int(self.headers.get('Content-Length','-1'));require(0<=n<=16384,'Invalid JSON length');obj=json.loads(self.rfile.read(n));require(isinstance(obj,dict),'JSON object required')
                if self.path=='/api/queue':
                    a=parse_command(obj.get('command'));job={'command':list(a),'time':datetime.datetime.now().isoformat(timespec='seconds'),'id':secrets.token_hex(6)}
                    with lock:
                        require(not state['closing'],'Controller is closing; no new commands accepted.')
                        require(not (a==('bootstrap',) and (state['active'] or state['queue'])),'Bootstrap is already active or complete.')
                        require(list(a) not in [x['command'] for x in state['queue']+([state['active']] if state['active'] else [])],'This command is already queued or running.')
                        require(not state['mutation'],'Wait for the reading or registration operation to finish.')
                        require(not jobs.full(),'16 commands are already waiting; let some finish.')
                        queue_write(job,'QUEUED')
                        jobs.put_nowait(job);state['queue'].append(job)
                    self.send_json({'queued':job});return
                if self.path=='/api/mark-read':
                    with lock:
                        require((state['ready'] or state.get('lanes')) and not state['active'] and not state['queue'] and not state['mutation'] and not state['closing'],'Finish bootstrap and wait for all commands before recording reads');lane=obj.get('lane');index=int(obj.get('index',-1));require(lane in LANES,'Unknown lane');rows=still_open(lane);require(0<=index<len(rows),'Bad index');r=rows[index];require(obj.get('sha256')==r['sha256'],'Reading proof SHA mismatch');notes=str(obj.get('notes','')).strip();require(8<=len(notes.split()) and len(notes)<=1500,'Write the actual takeaways, at least eight words.')
                        raw=exact_source(r['path']).read_bytes();require(hashlib.sha256(raw).hexdigest()==r['sha256'] and coverage.complete(('doc',lane,index,r['sha256']),len(raw.decode('utf-8-sig'))),'Read all document chunks before recording.')
                        state['mutation']='Recording document read'
                    try:rr=run_owner(['read','done',r['path'],notes],engine_env())
                    finally:
                        with lock:state['mutation']=None
                    self.send_json({'recorded':r['path'],'exit':rr.returncode});return
                if self.path=='/api/register':
                    with lock:
                        require((state['ready'] or state.get('lanes')) and not state['active'] and not state['queue'] and not state['mutation'] and not state['closing'],'Finish bootstrap and wait for all commands')
                        name=slug(obj.get('slug',''));pair=source_pair(name)
                        for kind,p in zip(('script','scene'),pair):
                            raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
                            require(coverage.complete(('source',name,kind,h),len(raw.decode('utf-8'))),'Read both complete source files before registering.')
                        state['mutation']='Registering source pair'
                    try:result=record_pair(obj)
                    finally:
                        with lock:state['mutation']=None
                    self.send_json(result);return
                self.send_json({'error':'Unknown route'},404)
            except Exception as e:self.send_json({'error':str(e)},400)
    class Server(http.server.ThreadingHTTPServer):
        request_queue_size=128
        def __init__(self,*args,**kwargs):
            self.slots=threading.BoundedSemaphore(32)
            super().__init__(*args,**kwargs)
        def process_request(self,request,client_address):
            if not self.slots.acquire(blocking=False):
                try:
                    request.settimeout(.5)
                    request.sendall(b'HTTP/1.1 503 Service Unavailable\r\nConnection: close\r\nContent-Length: 0\r\n\r\n')
                except OSError:pass
                finally:self.shutdown_request(request)
                return
            try:super().process_request(request,client_address)
            except BaseException:
                self.slots.release();raise
        def process_request_thread(self,request,client_address):
            try:super().process_request_thread(request,client_address)
            finally:self.slots.release()
        def get_request(self):
            conn,addr=super().get_request()
            conn.settimeout(15)
            return conn,addr
        def handle_error(self,request,client_address):
            if not isinstance(sys.exc_info()[1],(ConnectionError,TimeoutError)):log('Dashboard request error: '+repr(sys.exc_info()[1]))
    server=None
    for port in range(8765,8776):
        try:server=Server(('127.0.0.1',port),Handler);break
        except OSError:continue
    require(server is not None,'No available local dashboard port')
    j={'command':['bootstrap'],'time':datetime.datetime.now().isoformat(timespec='seconds'),'id':secrets.token_hex(6)}
    queue_write(j,'QUEUED');jobs.put(j);state['queue'].append(j)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    # Start normal Chrome before setting affinity, so the user's browser is not capped.
    try:
        open_chrome(f'http://127.0.0.1:{server.server_port}/?key={token}')
        state['affinity']=half_affinity();log('Native worker CPU affinity verified: '+json.dumps(state['affinity']))
    except BaseException:
        server.shutdown();server.server_close();lock_file.close();raise
    def worker():
        while True:
            j=jobs.get()
            with lock:
                state['queue']=[q for q in state['queue'] if q['id']!=j['id']];state['active']=j
            try:
                queue_write(j,'RUNNING')
                keep_awake(True)
                log('JOB '+j['id']+' '+ ' '.join(j['command']))
                with Meter(' '.join(j['command'][:2]),j['command'],j['id']):
                    command_execute(tuple(j['command']),state)
                if j['command']==['bootstrap'] and not state['ready']:raise RuntimeError('Review blocked lanes in the dashboard.')
                result={'status':'COMMAND_COMPLETED_NOT_RELEASED','error':None}
            except Exception as e:log('JOB BLOCKED: '+str(e));result={'status':'BLOCKED','error':str(e)}
            try:keep_awake(False)
            except Exception as e:result={'status':'BLOCKED','error':'Keep-awake cleanup failed: '+str(e)}
            receipt={**j,**result,'finished':datetime.datetime.now().isoformat(timespec='seconds')}
            try:
                try:
                    with safe_path(ROOT/'CONTROLLER_JOB_RECEIPTS.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(receipt)+'\n');f.flush();os.fsync(f.fileno())
                except Exception as e:
                    receipt.update(status='BLOCKED',error='Receipt write failed: '+str(e));log(receipt['error'])
                try:queue_write(j,receipt['status'],error=receipt['error'],finished=receipt['finished'])
                except Exception as e:
                    receipt.update(status='BLOCKED',error='Queue journal write failed: '+str(e));log(receipt['error'])
            finally:
                with lock:
                    state['history']=(state['history']+[receipt])[-50:];state['active']=None
                jobs.task_done()
    threading.Thread(target=worker,daemon=True).start()
    log('Dashboard is local-only. Leave this console open while using it. Ctrl+C exits the controller; no scheduled startup was installed.')
    try:
        while True:threading.Event().wait(2)
    except KeyboardInterrupt:
        with lock:state['closing']=True
        server.shutdown();server.server_close()
        log('Dashboard closed. Finishing queued work and active source registration before releasing the controller lock.')
        jobs.join()
        while True:
            with lock:
                if not state['mutation']:break
            threading.Event().wait(.1)
        lock_file.close();log('Controller stopped safely.')

if __name__=='__main__':
    try:
        args=sys.argv[1:]
        if args and args[0]=='--ashen-latest-script-check':
            require(len(args)==1,'Expected only --ashen-latest-script-check');from CREATIVE_BRAIN.ashen_latest_script_context import status
            print(json.dumps(status(),ensure_ascii=False,indent=2));sys.exit(0)
        if args and args[0]=='--ashen-native-visual-proof-v2':
            require(len(args)==3,'Expected --ashen-native-visual-proof-v2 RECEIPTS_JSON EVIDENCE_ROOT');from CREATIVE_BRAIN.ashen_latest_script_context import strict_candidate
            r=strict_candidate(args[1],args[2]);print(json.dumps(r,indent=2));sys.exit(1 if r['errors'] else 0)
        if args and args[0]=='--ashen-evidence-check':
            require(len(args)==1,'Expected only --ashen-evidence-check');from CREATIVE_BRAIN.ashen_evidence_context import status
            print(json.dumps(status(),indent=2));sys.exit(0)
        if args and args[0]=='--ashen-scene-cold-read':
            require(len(args)==1,'Expected only --ashen-scene-cold-read');from CREATIVE_BRAIN.ashen_scene_context import cold_read
            print(json.dumps(cold_read(),ensure_ascii=False,indent=2));sys.exit(0)
        if args and args[0]=='--ashen-craft-check':
            require(len(args)==1,'Expected only --ashen-craft-check');from CREATIVE_BRAIN.ashen_craft_context import status
            print(json.dumps(status(),ensure_ascii=False,indent=2));sys.exit(0)
        if args and args[0]=='--ashen-craft-candidate':
            require(len(args)==3,'Expected --ashen-craft-candidate RECEIPTS_JSON EVIDENCE_ROOT');from CREATIVE_BRAIN.ashen_craft_context import cli_candidate
            result=cli_candidate(args[1],args[2]);print(json.dumps(result,ensure_ascii=False,indent=2));sys.exit(1 if result['errors'] else 0)
        if args and args[0]=='--wifies-catalogue-check':
            require(len(args)==1,'Expected only --wifies-catalogue-check');from CREATIVE_BRAIN.ashen_pivot_context import load_catalogue_snapshot
            print(json.dumps(load_catalogue_snapshot(),ensure_ascii=False,indent=2));sys.exit(0)
        if args and args[0]=='--ashen-preflight':
            require(len(args)==1,'Expected only --ashen-preflight');from CREATIVE_BRAIN.ashen_pivot_context import load_pivot
            print(json.dumps(load_pivot(),ensure_ascii=False,indent=2));sys.exit(0)
        if args and (args[0]=='--next-video-plan' or args[0]=='--creative-context' and ('--lane' in args or '--exact' in args or len(args)==1) or args[0]=='--creative-append-feedback' and '--input' in args):
            from CREATIVE_BRAIN.creative_context import cli as creator_cli
            sys.exit(creator_cli(args))
        if args and args[0]=='--creative-contract':
            require(len(args) in (1,2),'Expected optional lane');print(json.dumps(creative_contract(args[1] if len(args)==2 else None),ensure_ascii=False,indent=2));sys.exit(0)
        if args and args[0]=='--creative-context':
            require(len(args) in (1,2),'Expected optional lane');print(json.dumps(creative_context(args[1] if len(args)==2 else None),ensure_ascii=False,indent=2));sys.exit(0)
        if args==['--creative-brain-check']:
            print(json.dumps(creative_brain_status(True),indent=2));sys.exit(0)
        if args and args[0]=='--creative-append-feedback':
            require(len(args)==2,'Expected owner-visible JSON under Juno');
            with only_one():print(json.dumps(append_creative_feedback(args[1]),indent=2))
            sys.exit(0)
        if args and args[0]=='--research-video':
            require(len(args)==2,'Expected exact video ID');print(json.dumps(creative_transcript(args[1]),ensure_ascii=False,indent=2));sys.exit(0)
        if args and args[0]=='--next-video':
            require(len(args)==2,'Expected unique operation name');prepare_next_video(args[1]);sys.exit(0)
        if args and args[0]=='--hook-check':
            require(len(args)==3,'Expected lane and job name');d=job(args[1],slug(args[2]));errors=creative_input_errors(args[1],readrec(d/'creative-input.json'));print(json.dumps({'valid':not errors,'errors':errors}));sys.exit(1 if errors else 0)
        if len(args)==3 and args[0] in ('--fox-grid','--sheet-worker','--check-fox','--scan-fox','--scan-frames','--convert-frames'):
            {'--fox-grid':grid,'--sheet-worker':sheet_worker,'--check-fox':check_fox,'--scan-fox':scan_fox_frames,'--scan-frames':scan_frames,'--convert-frames':convert_generated_frames}[args[0]](*map(Path,args[1:]));sys.exit(0)
        if args and args[0] in ('--inspect','--register-local','--new'):
            require(len(args)==3+(args[0]=='--register-local'),'Expected lane, name and (registration only) digest')
            lane,name=args[1],slug(args[2])
            if args[0]=='--inspect':print('Review digest',script_id(lane,name,True))
            else:
                with only_one():
                    if args[0]=='--new':create_job(lane,name)
                    else:register_local(lane,name,args[3]);print('Registered local source',name)
            sys.exit(0)
        if '--doctor' in sys.argv:sys.exit(1 if doctor() else 0)
        if '--p0' in sys.argv:sys.exit(p0_matrix())
        if '--setup' in sys.argv:sys.exit(cli_setup())
        if '--check-only' in sys.argv:
            lock=only_one()
            sys.exit(main())
        serve()
    except Exception as e:
        print('JUNO_START_BLOCKED: '+str(e),flush=True)
        if ROOT.is_dir():
            with LOG.open('a',encoding='utf-8') as f:f.write(str(e)+'\n'+traceback.format_exc())
        sys.exit(1)
