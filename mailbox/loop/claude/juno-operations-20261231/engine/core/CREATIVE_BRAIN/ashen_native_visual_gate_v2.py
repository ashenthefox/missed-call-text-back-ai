"""Strict source-only F03/F04/F05/F06 native visual receipt candidate gate v2.

Requires matched real-client evidence artifacts and independently reads proposed
geometry/state counts, frame/load records and exact identity. It DOES NOT grant
native certification: locally supplied records are not authenticated to a trusted
actual Minecraft client even when every structural requirement is satisfied.
"""
from __future__ import annotations
import collections,datetime,fractions,hashlib,json,math,pathlib,re,shutil,struct,subprocess
SCHEMA='ASHEN_NATIVE_VISUAL_PROOF_2'
SOURCE='native_client_observation_candidate'
CLAIM_SCOPE='sampled_local_bracket_no_universal_endpoint'
HEX=re.compile(r'[a-f0-9]{64}\Z')
IDS=('F03','F04','F05','F06')
STAGE='final_loaded_generated_blocks'
MAX_RECORD=32*1024*1024
MAX_REGION_STATES=16*1024*1024
class Invalid(ValueError):pass
def check(q,msg):
    if not q:raise Invalid(msg)
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def object_sha(o):return hashlib.sha256(canonical(o)).hexdigest()
def file_sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def hex64(h):return isinstance(h,str) and HEX.fullmatch(h) is not None
def finite(x):
    if type(x) not in (int,float):return False
    try:return math.isfinite(x)
    except OverflowError:return False
def ints(v):return isinstance(v,list) and len(v)==3 and all(type(x) is int for x in v)
def finite_vec(v):return isinstance(v,list) and len(v)==3 and all(finite(x) for x in v)
def stamp(s):
    check(isinstance(s,str),'Missing UTC capture timestamp')
    try:t=datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
    except ValueError:raise Invalid('Invalid capture timestamp')
    check(t.tzinfo is not None and t.utcoffset()==datetime.timedelta(0),'Capture timestamps must be UTC')
    return t
def token(s):return isinstance(s,str) and bool(s.strip()) and len(s)<=200
def scope(r):
    s=r.get('scope')
    check(isinstance(s,dict),'Missing scope')
    check(set(s)=={'build_id','build_sha256','seed','dimension','debug_flag','world_session_id','axis','direction'},'Exact native scope fields required')
    check(s['build_id']=='26.3-pre-2' and hex64(s['build_sha256']) and type(s['seed']) is int and
          s['dimension'] in ('overworld','the_end','the_nether') and type(s['debug_flag']) is bool and
          token(s['world_session_id']) and s['axis'] in ('x','z') and type(s['direction']) is int and s['direction'] in (-1,1),
          'Invalid native identity/build/seed/dimension/axis/direction')
    return s
def camera(r):
    c=r.get('camera');a=r.get('anchor')
    check(ints(a) and isinstance(c,dict) and set(c)=={'position','yaw_deg','pitch_deg','fov_deg'},'Exact native anchor/camera pose missing')
    check(finite_vec(c['position']) and all(finite(c[k]) for k in ('yaw_deg','pitch_deg','fov_deg')) and
          -180<=c['yaw_deg']<=360 and -90<=c['pitch_deg']<=90 and 1<=c['fov_deg']<180,'Invalid native camera values')
    return c
def pose_same(a,b):return a.get('anchor')==b.get('anchor') and a.get('camera')==b.get('camera')
def relative_camera(r):
    c=camera(r);return ([x-y for x,y in zip(c['position'],r['anchor'])],c['yaw_deg'],c['pitch_deg'],c['fov_deg'])
class Evidence:
    def __init__(self,root):
        self.root=pathlib.Path(root).absolute()
        check(self.root.is_dir() and not any(p.is_symlink() for p in (self.root,*self.root.parents)),'Invalid or redirected evidence root')
        self.used=set();self.capture_ids=set();self.media_hashes=set();self.artifacts=[]
    def path(self,ref,kind,shared=False,max_bytes=None):
        check(isinstance(ref,dict) and set(ref)=={'path','sha256'} and token(ref['path']) and hex64(ref['sha256']),f'{kind}: exact file/hash required')
        rel=pathlib.PurePosixPath(ref['path'])
        check(not rel.is_absolute() and '..' not in rel.parts and '\\' not in ref['path'] and ':' not in ref['path'],f'{kind}: unsafe evidence path')
        p=self.root.joinpath(*rel.parts)
        check(p.is_file() and not any(x.is_symlink() for x in (p,*p.parents) if x.is_relative_to(self.root)),f'{kind}: missing/redirected evidence file')
        check(p.stat().st_size>0 and (max_bytes is None or p.stat().st_size<=max_bytes),f'{kind}: invalid evidence size')
        check(file_sha(p)==ref['sha256'],f'{kind}: actual file digest mismatch')
        key=str(p)
        check(shared or key not in self.used,f'{kind}: duplicate evidence artifact')
        if not shared:self.used.add(key)
        if kind.endswith('frame media'):
            check(ref['sha256'] not in self.media_hashes,kind+': duplicate frame media bytes')
            self.media_hashes.add(ref['sha256'])
        self.artifacts.append({'kind':kind,'sha256':ref['sha256'],'bytes':p.stat().st_size})
        return p
    def document(self,ref,kind,shared=False):
        try:
            raw=self.path(ref,kind,shared,MAX_RECORD).read_bytes()
            check(hashlib.sha256(raw).hexdigest()==ref['sha256'],kind+': changed during verification')
            q=json.loads(raw)
        except (json.JSONDecodeError,UnicodeError):raise Invalid(f'{kind}: invalid JSON evidence')
        check(isinstance(q,dict),f'{kind}: evidence must be object')
        return q
    def capture(self,r,where):
        check(isinstance(r,dict) and token(r.get('capture_id')) and r['capture_id'] not in self.capture_ids,where+': missing/duplicate capture ID')
        check(r.get('source_kind')==SOURCE and r.get('synthetic_fixture') is False,where+': synthetic/non-native source')
        self.capture_ids.add(r['capture_id'])
    def linked(self,d,r,kind):
        check(all(d.get(k)==r.get(k) for k in ('capture_id','source_kind','scope','anchor','camera')) and d.get('synthetic_fixture') is False,
              kind+': native capture/identity/pose mismatch')
def decoded_media(path):
    """Read exact frame hashes from local decoded video, not user-declared metadata."""
    probe=shutil.which('ffprobe');ffmpeg=shutil.which('ffmpeg')
    check(probe and ffmpeg,'Independent local FFmpeg and ffprobe required for candidate frame readback')
    try:
        pr=subprocess.run([probe,'-v','error','-protocol_whitelist','file,pipe','-count_frames','-select_streams','v:0','-show_entries',
            'stream=avg_frame_rate,nb_read_frames,duration,width,height','-of','json',str(path)],capture_output=True,text=True,timeout=60)
        check(pr.returncode==0 and not pr.stderr.strip(),'Native candidate media frame probe failed')
        streams=json.loads(pr.stdout)['streams'];check(len(streams)==1,'Exactly one selected video stream required')
        p=streams[0];fps=float(fractions.Fraction(p['avg_frame_rate']));count=int(p['nb_read_frames']);duration=float(p['duration'])
        check(1<=fps<=240 and 0<count<=100000 and duration>0,'Invalid decoded native media measurements')
        h=subprocess.run([ffmpeg,'-v','error','-nostdin','-protocol_whitelist','file,pipe','-i',str(path),'-map','0:v:0','-f','framehash','-hash','sha256','-'],capture_output=True,text=True,timeout=120)
        check(h.returncode==0 and not h.stderr.strip(),'Native candidate full video decode failed')
        hashes=[line.rsplit(',',1)[-1].strip() for line in h.stdout.splitlines() if line and not line.startswith('#')]
        check(len(hashes)==count and all(hex64(x) for x in hashes),'Decoded frame hash count mismatch')
        return {'fps':fps,'count':count,'duration':duration,'hashes':hashes,'width':p['width'],'height':p['height']}
    except Invalid:
        raise
    except (subprocess.TimeoutExpired,KeyError,ValueError,TypeError,ZeroDivisionError,OverflowError) as ex:
        raise Invalid('Native candidate media unreadable: '+type(ex).__name__) from ex
def frame_load(e,r,where):
    """Each actual client setting must have frame record, binary clip and two load snapshots."""
    e.capture(r,where);scope(r);camera(r)
    setting=r.get('actual_render_distance');requested=r.get('requested_render_distance')
    check(type(setting) is int and type(requested) is int and setting==requested and 1<=setting<=32,where+': requested/actual render settings invalid')
    media=e.path(r.get('frame_media'),where+': frame media',max_bytes=2*1024*1024*1024)
    with media.open('rb') as f:header=f.read(12)
    check(len(header)>=12 and header[4:8]==b'ftyp',where+': native frame media must be a local ISO BMFF clip')
    log=e.document(r.get('frame_log'),where+': native frame log');e.linked(log,r,where+': frame log')
    check(log.get('actual_render_distance')==setting and log.get('media_sha256')==r['frame_media']['sha256'],where+': frame media/settings linkage mismatch')
    fps=log.get('fps');frames=log.get('frames');dur=log.get('duration_seconds')
    check(finite(fps) and 1<=fps<=240 and finite(dur) and dur>=3 and isinstance(frames,list) and
          type(log.get('frame_count')) is int and len(frames)==log.get('frame_count') and len(frames)>=3 and abs(len(frames)/fps-dur)<=max(1/fps,.1),where+': insufficient/inconsistent stable frame coverage')
    check(all(isinstance(x,dict) and x.get('index')==i and hex64(x.get('frame_sha256')) and finite(x.get('delta_ms')) and x['delta_ms']>0 for i,x in enumerate(frames)),
          where+': malformed native frame evidence')
    check(abs(sum(x['delta_ms'] for x in frames)/1000-dur)<=max(1/fps,.1),where+': frame duration readback mismatch')
    measured=decoded_media(media)
    check(file_sha(media)==r['frame_media']['sha256'],where+': frame media changed during decode')
    check(abs(measured['fps']-fps)<.01 and measured['count']==len(frames) and abs(measured['duration']-dur)<=max(1/fps,.1) and
          measured['hashes']==[f['frame_sha256'] for f in frames],where+': decoded native frame metadata/hash mismatch')
    start=stamp(log.get('start_utc'));end=stamp(log.get('end_utc'))
    check(abs((end-start).total_seconds()-dur)<=max(1/fps,.1),where+': frame UTC interval inconsistent')
    loads=[]
    for n in ('load_before','load_after'):
        doc=e.document(r.get(n),where+': '+n);e.linked(doc,r,where+': '+n)
        chunks=doc.get('loaded_chunks')
        check(doc.get('actual_render_distance')==setting and type(doc.get('pending_chunks')) is int and doc.get('pending_chunks')==0 and doc.get('load_complete') is True and
              isinstance(chunks,list) and len(chunks)>0 and all(isinstance(x,list) and len(x)==2 and all(type(v) is int for v in x) for x in chunks),
              where+': missing fully loaded native chunk set')
        normalized=sorted(list(x) for x in chunks)
        check(len({tuple(x) for x in chunks})==len(chunks) and doc.get('chunk_set_sha256')==object_sha(normalized),where+': duplicate/load set hash mismatch')
        ax=r['anchor'];check([ax[0]//16,ax[2]//16] in chunks,where+': anchor chunk not loaded')
        loads.append((doc['chunk_set_sha256'],stamp(doc.get('captured_utc'))))
    check(loads[0][0]==loads[1][0] and loads[0][1]<=start and loads[1][1]>=end,where+': native load set did not remain stable during clip')
    return {'distance':setting,'chunk_set_sha256':loads[0][0],'frames':len(frames),'media_sha256':r['frame_media']['sha256']}
def region(e,r,where,expected_load=None):
    e.capture(r,where);s=scope(r);camera(r)
    d=e.document(r.get('region_receipt'),where+': native region receipt');e.linked(d,r,where+': region receipt')
    check(d.get('stage')==STAGE and d.get('native_loaded') is True and d.get('readback_method')=='independent_world_block_readback',where+': not final loaded native geometry')
    check(hex64(d.get('chunk_set_sha256')) and (expected_load is None or d['chunk_set_sha256']==expected_load),where+': geometry/load snapshot identity mismatch')
    a=d.get('min_block');b=d.get('max_block')
    check(ints(a) and ints(b) and all(x<=y for x,y in zip(a,b)) and all(x<=y<=z for x,y,z in zip(a,r['anchor'],b)),where+': invalid geometry bounds/anchor')
    dims=[y-x+1 for x,y in zip(a,b)];volume=math.prod(dims)
    check(0<volume<=MAX_REGION_STATES and type(d.get('state_count')) is int and d.get('state_count')==volume,where+': native region volume mismatch')
    mapping=e.document(r.get('state_map'),where+': build state map',shared=True)
    check(mapping.get('build_sha256')==s['build_sha256'] and isinstance(mapping.get('ids'),dict),where+': state map/build mismatch')
    mapping=mapping['ids']
    check(all(re.fullmatch(r'0|[1-9][0-9]*',k) and int(k)<=0xffffffff and isinstance(v,str) and v.startswith('minecraft:') for k,v in mapping.items()),where+': malformed state map')
    raw=e.path(r.get('region_raw'),where+': native raw states',max_bytes=MAX_REGION_STATES*4)
    check(d.get('raw_sha256')==r['region_raw']['sha256'] and d.get('encoding')=='uint32_le_state_ids' and raw.stat().st_size==volume*4,where+': raw state identity/size mismatch')
    observed=collections.Counter()
    with raw.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            observed.update(str(x[0]) for x in struct.iter_unpack('<I',block))
    check(file_sha(raw)==r['region_raw']['sha256'],where+': raw geometry changed during readback')
    check(isinstance(d.get('state_id_counts'),dict) and all(type(v) is int and v>0 for v in d['state_id_counts'].values()) and dict(observed)==d.get('state_id_counts') and all(k in mapping for k in observed),where+': independent raw geometry tally mismatch')
    states=collections.Counter()
    for k,v in observed.items():states[mapping[k]]+=v
    check(isinstance(d.get('block_counts'),dict) and all(type(v) is int and v>0 for v in d['block_counts'].values()) and dict(states)==d.get('block_counts'),where+': block identity tally mismatch')
    feature=r.get('formation')
    check(isinstance(feature,dict) and token(feature.get('definition')) and feature.get('classification') in ('present','absent','indeterminate') and
          d.get('formation')==feature and hex64(feature.get('definition_sha256')) and hashlib.sha256(feature['definition'].encode()).hexdigest()==feature['definition_sha256'],
          where+': missing exact formation observation/definition')
    # Region evidence only; linked actual client visual slot must remain separate.
    return {'offset_bounds':([x-y for x,y in zip(a,r['anchor'])],[x-y for x,y in zip(b,r['anchor'])]),'formation':feature,
            'states':volume,'chunk_set_sha256':d['chunk_set_sha256'],'block_counts':dict(states)}
def match_scope(a,b,where,condition_change=False):
    x=scope(a);y=scope(b)
    if condition_change:
        check(all(x[k]==y[k] for k in x if k not in ('debug_flag','world_session_id')) and x['debug_flag'] is True and y['debug_flag'] is False and
              x['world_session_id']!=y['world_session_id'],where+': fresh flag-off control must match build/seed/dimension/axis and use distinct world')
    else:check(x==y,where+': exact build/seed/dimension/world/axis mismatch')
def farther(a,b,where):
    s=scope(a);i=0 if s['axis']=='x' else 2
    check(all(a['anchor'][j]==b['anchor'][j] for j in range(3) if j!=i) and
          (b['anchor'][i]-a['anchor'][i])*s['direction']>0,where+': invalid same-axis/transverse bracket or reappearance order')
def strict_check(candidate,evidence_root):
    errors=[];result={'schema':SCHEMA,'status':'HELD_INVALID_CANDIDATE','errors':errors,'native_certification':False,'actual_client_independently_verified':False,'accepted_native':False,
        'publication_hold':True,'publication_authorized':False,'release_promotion_allowed':False,'claim_scope':CLAIM_SCOPE,'resolution_branch':'unresolved','maximum_stable_render_verified':False}
    try:
        check(isinstance(candidate,dict) and candidate.get('schema')==SCHEMA and candidate.get('publication_hold') is True and
              candidate.get('native_certification') is False and candidate.get('claim_scope')==CLAIM_SCOPE and candidate.get('synthetic_fixture') is False,
              'Wrong strict schema, false promotion or synthetic fixture')
        check(isinstance(candidate.get('receipts'),list) and len(candidate['receipts'])==4 and all(isinstance(r,dict) for r in candidate['receipts']),
              'Exactly four native receipt records required')
        rs={r.get('receipt_id'):r for r in candidate['receipts'] if isinstance(r.get('receipt_id'),str)}
        check(set(rs)==set(IDS) and len(rs)==4,'Duplicate/unknown/missing native receipt ID')
        e=Evidence(evidence_root);f3,f4,f5,f6=(rs[x] for x in IDS)
        for rid,r in rs.items():e.capture(r,rid);scope(r);camera(r)
        check(scope(f3)['debug_flag'] is True,'F03/F04/F05/F06 primary condition must be official debug experiment')
        for rid,r in (('F04',f4),('F05',f5),('F06',f6)):match_scope(f3,r,rid)
        check(pose_same(f3,f4),'F03/F04 exact anchor/position/yaw/pitch/FOV mismatch')
        pair=f3.get('settings');check(isinstance(pair,list) and len(pair)==2,'F03 requires two actual stable render settings')
        pair_read=[]
        for s in pair:
            match_scope(f3,s,'F03 settings');check(pose_same(f3,s),'F03 settings fixed anchor/camera mismatch')
            pair_read.append(frame_load(e,s,'F03 pair'))
        check(pair_read[0]['distance']<pair_read[1]['distance'],'F03 settings must be distinct and ascending')
        # Existing top-level IDs identify receipts, not raw captures.
        r=f4.get('region');match_scope(f4,r,'F04 independent region');check(pose_same(f4,r),'F04 independent geometry exact pose mismatch')
        g4=region(e,r,'F04 independent region',pair_read[-1]['chunk_set_sha256'])
        control=f4.get('fresh_control');match_scope(f4,control,'F04 fresh control',condition_change=True)
        check(pose_same(f4,control),'F04 fresh control exact pose mismatch')
        cv=control.get('visual');match_scope(control,cv,'F04 fresh control visual');check(pose_same(control,cv),'F04 fresh control visual pose mismatch')
        cvr=frame_load(e,cv,'F04 fresh control visual')
        check(cvr['distance']==pair_read[-1]['distance'],'F04 fresh control stable render distance mismatch')
        cr=control.get('region');match_scope(control,cr,'F04 fresh control region');check(pose_same(control,cr),'F04 fresh control region pose mismatch')
        cg=region(e,cr,'F04 fresh control region',cvr['chunk_set_sha256'])
        check(cg['offset_bounds']==g4['offset_bounds'],'F04 fresh control region geometry bounds mismatch')
        farther(f5,f6,'F05/F06');check(relative_camera(f5)==relative_camera(f6),'F05/F06 relative camera/yaw/pitch/FOV mismatch')
        compared=[]
        for rid,rec in [('F05',f5),('F06',f6)]:
            visual=rec.get('visual');match_scope(rec,visual,rid+' visual')
            check(pose_same(rec,visual),rid+': visual pose mismatch')
            vr=frame_load(e,visual,rid+' visual')
            check(vr['distance']==pair_read[-1]['distance'],rid+': visual must match highest actually stable checked distance')
            geo=rec.get('region');match_scope(rec,geo,rid+' region');check(pose_same(rec,geo),rid+': region pose mismatch')
            gr=region(e,geo,rid+' region',vr['chunk_set_sha256']);compared.append(gr)
        g5,g6=compared
        check(g5['offset_bounds']==g6['offset_bounds'] and g5['formation']['definition_sha256']==g6['formation']['definition_sha256'] and
              g5['formation']['classification']=='present' and g6['formation']['classification']=='absent','F05/F06 region bounds/formation present-absent bracket mismatch')
        reappear=f6.get('reappearance');match_scope(f6,reappear,'Reappearance')
        farther(f6,reappear,'F06 reappearance');check(relative_camera(f6)==relative_camera(reappear),'Reappearance relative camera/yaw/pitch/FOV mismatch')
        rv=reappear.get('visual');match_scope(reappear,rv,'Reappearance visual');check(pose_same(reappear,rv),'Reappearance visual pose mismatch')
        rvr=frame_load(e,rv,'Reappearance visual')
        check(rvr['distance']==pair_read[-1]['distance'],'Reappearance visual stable distance mismatch')
        rr=reappear.get('region');match_scope(reappear,rr,'Reappearance region');check(pose_same(reappear,rr),'Reappearance region pose mismatch')
        rg=region(e,rr,'Reappearance region',rvr['chunk_set_sha256'])
        check(rg['offset_bounds']==g6['offset_bounds'] and rg['formation']['definition_sha256']==g6['formation']['definition_sha256'] and
              rg['formation']['classification'] in ('present','absent'),'Reappearance region/scope remains unmeasured')
        result.update({'status':'STRUCTURAL_MATCH_ONLY_HELD_FOR_INDEPENDENT_ACTUAL_CLIENT_VERIFICATION','stable_render_distances':[x['distance'] for x in pair_read],
                       'region_states':[g4['states'],cg['states'],g5['states'],g6['states'],rg['states']],
                       'reappearance':rg['formation']['classification'],'reappearance_falsifies_simple_monotonic_cutoff':rg['formation']['classification']=='present',
                       'evidence_artifacts_read':len(e.artifacts),'native_certification':False})
    except (Invalid,KeyError,AttributeError,TypeError,ValueError,OSError,OverflowError,struct.error) as ex:
        errors.append(str(ex) if isinstance(ex,Invalid) else 'Malformed/unreadable candidate: '+type(ex).__name__)
    return result
def cli(input_file,evidence_root):
    f=pathlib.Path(input_file)
    if f.is_symlink() or not f.is_file() or f.stat().st_size>MAX_RECORD:raise RuntimeError('Missing, redirected, or oversized v2 candidate')
    return strict_check(json.loads(f.read_bytes()),evidence_root)
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('candidate');a.add_argument('evidence_root');args=a.parse_args()
    r=cli(args.candidate,args.evidence_root);print(json.dumps(r,indent=2));raise SystemExit(1 if r['errors'] else 0)
