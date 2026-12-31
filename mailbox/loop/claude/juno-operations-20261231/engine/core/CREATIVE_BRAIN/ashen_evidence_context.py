"""Portable receipt and original chart readback: never certifies a visual endpoint."""
import csv,hashlib,json,pathlib,re,struct
R=pathlib.Path(__file__).resolve().parent/'ASHEN_EVIDENCE_BRANCH_30DEC'
PIN='f99f54cab1ebea728744e5303732b450a80e7a7c4adc71a3e913a8fc6924eead'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(x,msg):
    if not x:raise RuntimeError(msg)
def path(name):
    rel=pathlib.PurePosixPath(name)
    require(not rel.is_absolute() and '..' not in rel.parts and '\\' not in name,'Unsafe evidence branch path')
    p=R.joinpath(*rel.parts)
    require(p.is_file() and not R.is_symlink() and not any(x.is_symlink() for x in (p,*p.parents) if x.is_relative_to(R)),'Missing or redirected evidence branch member')
    return p
def load_json(name):return json.loads(path(name).read_bytes())
def status():
    require(sha(path('MANIFEST.json'))==PIN,'Evidence branch manifest hash mismatch')
    m=load_json('MANIFEST.json')
    require(m['schema']=='ASHEN_EVIDENCE_BRANCH_1' and m['title']=='The Minecraft Farlands is Not Infinite'
            and m['publication_hold'] is True and m['actual_video_capture'] is False and m['actual_render_distance_verified'] is False,
            'Invalid evidence branch scope')
    require(len(m['entries'])==24,'Evidence branch member count mismatch')
    for n,v in m['entries'].items():
        p=path(n);require(p.stat().st_size==v['bytes'] and sha(p)==v['sha256'],'Evidence branch member hash mismatch: '+n)
    N='03_WORK/NATIVE_TECHNICAL/';V='05_EVIDENCE_VISUALS/'
    beta=load_json(N+'NATIVE_BETA_CHUNK_DIAGNOSTIC_RECEIPT.json')
    world=load_json(N+'NATIVE_BETA_WORLD_COORDINATE_BOUNDARY_RECEIPT.json')
    modern=load_json(N+'NATIVE_MODERN_PROTOCHUNK_INITIAL_RECEIPT.json')
    base=load_json(N+'NATIVE_BASE_COLUMN_DIAGNOSTIC_RECEIPT.json')
    audit=load_json(V+'INDEPENDENT_NATIVE_SOURCE_AUDIT.json')
    geom=load_json(N+'NATIVE_GEOMETRY_ANALYSIS_RECEIPT.json')
    require(beta['java_source_sha256']==sha(path(N+'BetaNativeChunkProbe.java')) and
            beta['runner_source_sha256']==sha(path(N+'run_beta_native_chunk_probe.py')) and
            world['source_sha256']==sha(path(N+'BetaWorldCoordinateBoundaryProbe.java')) and
            modern['source_sha256']==sha(path(N+'ModernNativeProtoChunkProbe.java')) and
            base['source_sha256']==sha(path(N+'FarlandsBaseColumnProbe.java')), 'Pinned probe source mismatch')
    require(beta['jar_sha256']==world['beta_jar_sha256'] and modern['official_server_sha256']==base['server_bundle_sha256'],'Distinct binary identity mismatch')
    require(len(beta['rows'])==len({(r['seed'],r['chunk_x'],r['chunk_z']) for r in beta['rows']})==216 and
            set(r['seed'] for r in beta['rows'])=={42,1337} and beta['reverse_run_seed42_byte_identical'] is True,
            'Beta unique sample count mismatch')
    require(all(sum(r['block_id_counts'].values())==32768 for r in beta['rows']) and
            216*32768==audit['beta_raw_bytes_verified']==7077888 and audit['beta_repeat_byte_equal']==108,
            'Historical sample count mismatch')
    require(len(world['rows'])==len({(r['x'],r['y'],r['z']) for r in world['rows']})==91,'Historical accessor sample count mismatch')
    inside=[r for r in world['rows'] if r['expected_domain_by_static_fd_method']]
    outside=[r for r in world['rows'] if not r['expected_domain_by_static_fd_method']]
    require(sum(r['raw_generator_block_id']==r['native_world_accessor_block_id'] for r in inside)==world['inside_equal']==56 and
            sum(r['raw_generator_block_id']!=0 and r['native_world_accessor_block_id']==0 for r in outside)==world['outside_raw_nonair_accessor_air']==26,
            'Historical accessor readback count mismatch')
    require(len(base['rows'])==len({(r['condition'],r['seed'],r['dimension'],r['x'],r['z']) for r in base['rows']})==216 and
            sum(r['height'] for r in base['rows'])==audit['modern_returned_states']==64512,
            'Modern base-column diagnostic tally mismatch')
    require(len(modern['rows'])==7 and all(r['solid']+r['air']+r['water']+r['lava']==r['height']*256==sum(r['block_counts'].values()) for r in modern['rows']) and
            sum(r['height']*256*4 for r in modern['rows'])==modern['raw_byte_count']==1703936,
            'Modern native protochunk noise-fill tally mismatch')
    samples={(r['dimension'],r['origin_x']):r for r in modern['rows']}
    require(samples[('overworld',3000000)]['solid']==samples[('the_end',12600000)]['solid']==samples[('the_nether',12600000)]['solid']==0 and
            samples[('the_end',12600000)]['air']==32768 and samples[('the_nether',12600000)]['lava']==8192,
            'Modern native protochunk observation mismatch')
    require(len(geom['modern_grouped_samples'])==72 and len(geom['beta_cross_sections'])==4 and all(len(b['rows'])==96 for b in geom['beta_cross_sections']),'Original geometry summary mismatch')
    charts=[]
    for name in ('BETA_TERRAIN_MEASUREMENT_1920x1080.png','MODERN_END_BASE_COLUMN_1920x1080.png','NATIVE_RAW_CROSS_SECTIONS_1920x1080.png'):
        p=path(V+name)
        with p.open('rb') as f:header=f.read(24)
        require(header[:8]==b'\x89PNG\r\n\x1a\n' and header[12:16]==b'IHDR' and struct.unpack('>II',header[16:24])==(1920,1080),'Original evidence chart dimensions invalid')
        charts.append({'name':name,'sha256':sha(p),'width':1920,'height':1080,'scope':'original diagnostic data graphic; never gameplay image'})
    native_geom_chart=path(N+'derived_geometry/beta_native_onset_two_z_slices.png')
    require(sha(native_geom_chart)==geom['beta_diagram_sha256'],'Separate native-analysis cross-section chart linkage failure')
    with native_geom_chart.open('rb') as f:header=f.read(24)
    require(header[:8]==b'\x89PNG\r\n\x1a\n' and header[12:16]==b'IHDR' and struct.unpack('>II',header[16:24])==(1300,1540),'Native analysis chart dimensions invalid')
    scene=path('04_PROOF_SCENE_32S.md').read_text(encoding='utf-8')
    slots=[]
    for match in re.finditer(r'^\| (\d+)–(\d+) \| (.*?) \| (.*?) \|$',scene,re.M):
        a,b,description,receipt=match.groups();slots.append({'start':int(a),'end':int(b),'planned_picture_audio':description,'required_native_receipt':receipt,'actual_capture':False})
    require([(r['start'],r['end']) for r in slots]==[(0,6),(6,15),(15,24),(24,32)] and 'No direct evidence: skip the scene' in scene,'Original 32s proof scene hold/timing mismatch')
    return {'proof_scene_plan_only':{'duration_s':32,'slots':slots,'actual_render':False,'conditional_branch':'unresolved','record_narration_about_verified_result':False},'status':'SOURCE_RECEIPT_AND_ORIGINAL_CHART_INTEGRITY_ONLY','title':m['title'],'manifest_sha256':PIN,
            'verified_members':len(m['entries']),'source_scope':m['scope'],'historical_beta_raw_chunks':216,
            'historical_raw_bytes_local_audit':7077888,'historical_reverse_identical_local_audit':108,
            'historical_accessor_reads':91,'historical_outside_raw_nonair_accessor_air':26,'modern_base_column_rows':216,
            'modern_base_states':64512,'modern_initial_protochunk_rows':7,'modern_initial_protochunk_raw_bytes_local_receipt':1703936,
            'native_raw_source_reexecution_available_in_bundle':False,'native_capture_verified':False,'native_render_distance_verified':False,
            'native_certification':False,'publication_hold':True,'publication_authorized':False,'resolution_branch':'unresolved',
            'scene_card':'04_PROOF_SCENE_32S.md; no conditional outcome promoted','charts':charts,
            'native_analysis_chart':{'name':native_geom_chart.name,'sha256':sha(native_geom_chart),'width':1300,'height':1540,'scope':'separate native analysis data graphic; not gameplay image'},
            'interpretation':'Historical direct raw geometry and world accessor are different observations. Modern debug initial noise fill/base API are distinct from historical build/final world. No inferred global extent, loaded player/view or collision result.'}
if __name__=='__main__':
 print(json.dumps(status(),indent=2))
