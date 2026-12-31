"""Pinned authored narration, media ledger, source diagram and sequel/sound plans."""
import hashlib,json,pathlib,struct
R=pathlib.Path(__file__).resolve().parent/'ASHEN_PRODUCTION_LEDGER_30DEC'
PIN='c209ab7efbce5eba285ddad2e15d34b4eb76bc3813559219f9fcc6ecda0ac6c4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,msg):
    if not v:raise RuntimeError(msg)
def path(name):
    p=pathlib.PurePosixPath(name);need(not p.is_absolute() and '..' not in p.parts,'Unsafe production ledger member')
    f=R.joinpath(*p.parts);need(f.is_file() and not any(x.is_symlink() for x in (f,*f.parents) if x.is_relative_to(R)),'Missing/redirected production member');return f
def j(n):return json.loads(path(n).read_bytes())
def status():
    need(sha(path('MANIFEST.json'))==PIN,'Production ledger manifest digest mismatch')
    m=j('MANIFEST.json')
    need(m['schema']=='ASHEN_PRODUCTION_LEDGER_HOLD_1' and m['title']=='The Minecraft Farlands is Not Infinite' and m['publication_hold'] is True and
        m['native_client_capture_verified'] is False and m['release_authorized'] is False and len(m['entries'])==14,'Production ledger false promotion')
    for n,v in m['entries'].items():
        f=path(n);need(f.stat().st_size==v['bytes'] and sha(f)==v['sha256'],'Production ledger member digest mismatch: '+n)
    raw=path('validate_shot_media_ledger.py').read_bytes()
    need(hashlib.sha256(raw).hexdigest()==m['entries']['validate_shot_media_ledger.py']['sha256'],'Production validator changed')
    ns={'__name__':'ASHEN_PINNED_LEDGER_CHECK','__file__':str(path('validate_shot_media_ledger.py'))}
    exec(compile(raw,str(path('validate_shot_media_ledger.py')),'exec'),ns)
    q=ns['check'](j('11_SHOT_AND_MEDIA_LEDGER.json'))
    need(q=={'planned_shots':18,'plan_seconds':451,'native_shots_missing':12,'source_graphic_uses':5,'verified_rendered_explanatory_video_uses':1,'release':'HOLD'},
        'Unexpected shot ledger count/scope')
    V='05_EVIDENCE_VISUALS/'
    ne=j(V+'MODERN_NEGATIVE_AXIS_REAPPEARANCE_RECEIPT.json')
    image=path(V+'MODERN_NEGATIVE_AXIS_REAPPEARANCE_1920x1080.png')
    need(sha(image)==ne['image_sha256'],'Negative-axis diagram hash mismatch')
    sweep=R.parent/'ASHEN_LATEST_SCRIPT_30DEC/03_WORK/NATIVE_TECHNICAL/NATIVE_MODERN_PROTOCHUNK_SWEEP_RECEIPT.json'
    need(sweep.is_file() and sha(sweep)==ne['source_sha256'],'Negative-axis diagram source sweep mismatch')
    source=json.loads(sweep.read_bytes());key=lambda r:(r['condition'],r['seed'],r['dimension'],r['origin_x'],r['origin_z'])
    index={key(r):r for r in source['rows']}
    need(len(ne['raw_receipt_rows'])==4 and all(index[key(r)]==r for r in ne['raw_receipt_rows']),'Negative-axis chart exact native receipt row mismatch')
    media=j(V+'BETA_WORLD_ACCESSOR_DATA_INSERT_RECEIPT.json')
    need(sha(path(V+'BETA_WORLD_ACCESSOR_DATA_INSERT_1080p30.mp4'))==media['asset_sha256'] and media['frames_decoded']==240 and media['duration_s']==8 and
        media['fps']==30 and 'none' in media['audio'] and 'not gameplay' in media['scope'],'Original silent explanatory graph media receipt mismatch')
    charts=[]
    for n in m['entries']:
        if not n.endswith('.png'):continue
        f=path(n)
        with f.open('rb') as stream:h=stream.read(24)
        need(h[:8]==b'\x89PNG\r\n\x1a\n' and h[12:16]==b'IHDR' and struct.unpack('>II',h[16:24])==(1920,1080),'Original evidence diagram dimensions invalid')
        charts.append({'file':n,'sha256':sha(f),'width':1920,'height':1080,'scope':'original data diagram; not gameplay'})
    need(len(charts)==4,'Original chart set mismatch')
    return {'status':'ORIGINAL_AUTHORING_AND_DATA_ASSETS_INTEGRITY_VERIFIED_ONLY','manifest_sha256':PIN,'verified_members':14,
        'shot_ledger':q,'diagram_hashes':charts,'original_silent_data_insert':{'sha256':media['asset_sha256'],'duration_seconds':8,'frames_decoded_source_receipt':240,'scope':media['scope']},
        'narration':'10_NARRATION_READABILITY_PASS.md','sequel':'12_SEQUEL/BEYOND_THE_MINECRAFT_FARLANDS_PLAN.md',
        'sound_plan':'13_ORIGINAL_SOUND_AND_VOICE_PLAN.md','actual_client_shots_verified':0,'native_certification':False,
        'publication_authorized':False,'publication_hold':True,'actual_film_complete':False}
if __name__=='__main__':print(json.dumps(status(),ensure_ascii=False,indent=2))
