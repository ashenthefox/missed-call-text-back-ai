"""Exact current evidence-first script, matched diagnostics and quiet release packet."""
import hashlib,json,pathlib
R=pathlib.Path(__file__).resolve().parent/'ASHEN_LATEST_SCRIPT_30DEC'
PIN='f26813ba79262c6701e81cd8dff94db1a10a63412ee342314391c8193bd478a7'
GATE_SHA='2bc2e7e6276650c726fd85e307e6b87ae5e96831b55698ebf5757081d434e800'
GATE_DOC_SHA='52794eb52c06d69947afd438c2d26aa5734c3fa0a566e946bb09055cbb0aaf01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(x,msg):
    if not x:raise RuntimeError(msg)
def path(n):
    rel=pathlib.PurePosixPath(n);require(not rel.is_absolute() and '..' not in rel.parts,'Unsafe latest script member')
    p=R.joinpath(*rel.parts);require(p.is_file() and not any(z.is_symlink() for z in (p,*p.parents) if z.is_relative_to(R)), 'Missing or redirected script member')
    return p
def j(n):return json.loads(path(n).read_bytes())
def status():
    require(sha(path('MANIFEST.json'))==PIN,'Latest script manifest digest mismatch')
    m=j('MANIFEST.json');require(m['schema']=='ASHEN_LATEST_SCRIPT_RELEASE_HOLD_1' and m['publication_hold'] is True and m['release_authorized'] is False
        and m['native_capture_certified'] is False and m['title']=='The Minecraft Farlands is Not Infinite' and len(m['entries'])==10,'False latest script promotion')
    for n,rec in m['entries'].items():
        p=path(n);require(p.stat().st_size==rec['bytes'] and sha(p)==rec['sha256'],'Latest script member digest mismatch: '+n)
    N='03_WORK/NATIVE_TECHNICAL/'
    q=j(N+'NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json');audit=j(N+'NATIVE_GENERATOR_INDEPENDENT_CONSISTENCY_RECEIPT.json')
    require(q['java_source_sha256']==sha(path(N+'ModernNativeProtoChunkSweep.java')) and q['script_sha256']==sha(path(N+'run_modern_native_proto_sweep.py')),'Latest sweep source linkage')
    rows=q['rows'];keys={(r['condition'],r['seed'],r['dimension'],r['origin_x'],r['origin_z']):r for r in rows}
    require(len(rows)==len(keys)==524 and all(('farlands_debug' if k[0]=='control' else 'control',*k[1:]) in keys for k in keys),'Unique paired native rows mismatch')
    count=sum(r['height']*256 for r in rows)
    require(count==28966912 and all(r['height']*256==r['solid']+r['air']+r['water']+r['lava']==sum(r['block_counts'].values()) for r in rows),'Native sweep block counts mismatch')
    require(audit['modern_matched_protochunks']==524 and audit['modern_noise_fill_block_states']==count and audit['negative_z_reappearance_verified'] is True and
            all(audit[k] is False for k in ('native_playback_verified','native_graphics_verified','full_saved_chunk_verified','render_distance_runtime_stability_verified','release_authorized')),
            'Native consistency scope mismatch')
    a=keys[('farlands_debug',1337,'overworld',0,-2900000)];b=keys[('farlands_debug',1337,'overworld',0,-3000000)]
    c=keys[('control',1337,'the_end',12564992,0)];d=keys[('farlands_debug',1337,'the_end',12564992,0)]
    require(a['solid']==0 and b['solid']==16209 and b['max_top_y']==253 and b['columns_without_solids']==192 and c['solid']==d['solid']==0,
            'Latest measured reappearance/negative control contradicts source')
    rdist=j(N+'NATIVE_RENDER_DISTANCE_STATIC_RECEIPT.json')
    require(rdist['modern_exact_constant']['version']=='26.3-pre-2' and rdist['modern_exact_constant']['max_render_distance']==32,'Static max render constant mismatch')
    script=path('07_EVIDENCE_FIRST_SCRIPT_REVISION.md').read_text();insert=path('08_MATCHED_NATIVE_REGION_INSERT.md').read_text();release=path('09_RELEASE_PACKET_PRIVATE.md').read_text()
    require('reappear' in script and 'HOLD' in script and '16,209' in script and '16,209' in insert and 'Status: HOLD' in release and 'Do not post' in release,'Script/release evidence scope mismatch')
    media=j('05_EVIDENCE_VISUALS/BETA_WORLD_ACCESSOR_DATA_INSERT_RECEIPT.json')
    require(media['frames_decoded']==240 and media['fps']==30 and media['duration_s']==8 and 'not gameplay' in media['scope'],'Accessor original insert scope mismatch')
    gate=R.parent/'ashen_native_visual_gate_v2.py';doc=R.parent/'ASHEN_NATIVE_VISUAL_GATE_V2.md'
    require(not gate.is_symlink() and not doc.is_symlink() and sha(gate)==GATE_SHA and sha(doc)==GATE_DOC_SHA,'Strict visual gate source or guide digest mismatch')
    try:from .ashen_production_ledger_context import status as production_status
    except ImportError:from ashen_production_ledger_context import status as production_status
    production=production_status()
    return {'authored_production_ledger':production,'strict_visual_gate_source_sha256':GATE_SHA,'strict_visual_gate_guide_sha256':GATE_DOC_SHA,'status':'LATEST_AUTHORED_SCRIPT_AND_SWEEP_SOURCE_VERIFIED_ONLY','manifest_sha256':PIN,'verified_members':len(m['entries']),
        'title':m['title'],'matched_noise_fill_rows':524,'raw_states_local_receipt':count,'raw_bytes_local_receipt':count*4,
        'native_source_reexecuted_in_portable_bundle':False,'negative_axis_reappearance':{'seed':1337,'dimension':'overworld','x':0,'z_first':-2900000,'first_solid':0,'z_farther':-3000000,'farther_solid':16209,'farther_solid_columns':64,'stage':'initial native noise fill only'},
        'ordinary_end_control_already_empty':{'seed':1337,'x':12564992,'z':0,'ordinary_solids':0,'debug_solids':0},
        'strict_visual_schema':'ASHEN_NATIVE_VISUAL_PROOF_2','static_render_distance_max':32,'actual_max_stable_render_distance_verified':False,
        'script_files':{n:str(path(n).relative_to(R)) for n in ('07_EVIDENCE_FIRST_SCRIPT_REVISION.md','08_MATCHED_NATIVE_REGION_INSERT.md','09_RELEASE_PACKET_PRIVATE.md')},
        'native_certification':False,'actual_footage_verified':False,'publication_authorized':False,'publication_hold':True,'release_promotion_allowed':False,
        'resolution_branch':'unresolved','interpretation':'Observed noise-fill disappearance/reappearance is not a universal cutoff. Actual client and final loaded-world evidence still required. No released media.'}
def strict_candidate(file,root):
    status()
    source=R.parent/'ashen_native_visual_gate_v2.py';raw=source.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==GATE_SHA,'Strict visual gate changed during read')
    ns={'__name__':'ASHEN_PINNED_NATIVE_VISUAL_GATE_V2','__file__':str(source)}
    exec(compile(raw,str(source),'exec'),ns)
    return ns['cli'](file,root)
if __name__=='__main__':print(json.dumps(status(),ensure_ascii=False,indent=2))
