"""Read-only pinned Farlands research integration; no native success or publication.

Content and original prototype are retained byte-for-byte. This wrapper independently
checks the manifest, scope, title coverage and input format before applying the
prototype. A syntactically clean candidate only qualifies for independent review.
"""
from __future__ import annotations
import csv, hashlib, importlib.util, json, math, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent / 'WIFIES_BROAD_CRAFT_30DEC'
PIN = 'e2f8eb3bb758131c3d2b9c73ab749ba96f7bb71212a22757fbbfd1c7db8a2a4d'
TITLE = 'The Minecraft Farlands is Not Infinite'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def require(condition, message):
    if not condition:
        raise RuntimeError(message)
def member(name):
    require(isinstance(name, str) and pathlib.Path(name).name == name, 'Unsafe craft member')
    f = ROOT / name
    require(not ROOT.is_symlink() and not f.is_symlink() and f.is_file(), 'Missing/redirected craft source: '+name)
    return f
def load_verified():
    manifest = member('MANIFEST.json')
    require(digest(manifest) == PIN, 'Ashen broader craft manifest hash mismatch')
    m = json.loads(manifest.read_bytes())
    require(m['schema'] == 'ASHEN_BROADER_CRAFT_PIN_1' and m['publication_hold'] is True
            and m['native_certification'] is False, 'Craft manifest scope mismatch')
    require(all(m['coverage'][k] is False for k in ('publication_authorized','actual_native_capture','complete_catalogue_av')),
            'Unsupported scope promotion')
    require(len(m['entries']) == 13 and set(m['entries']) == {
        '01_PRIMARY_CREATOR_DECISIONS.md','02_AUDIENCE_ADVERSARIAL_TESTS.tsv','03_PUBLISHING_ERAS_AND_PACKAGING.md',
        '04_CINEMATIC_PSYCHOLOGY_TO_SHOT_DECISIONS.md','05_SECONDARY_QNA_CREATOR_TECHNICAL_OBSERVATIONS.md',
        '06_FARLANDS_DOCUMENTARY_COMPARATIVE_AND_VISUALS.md','07_CATALOGUE_FEATURE_RECEIPT.json','07_CATALOGUE_TITLE_FEATURES_539.tsv',
        '08_FARLANDS_CRAFT_GATE.json','08_STATIC_GATE_TEST_RECEIPT.txt','analyze_catalogue_packaging.py',
        'farlands_craft_gate.py','test_farlands_craft_gate.py'}, 'Craft member set mismatch')
    for name, entry in m['entries'].items():
        p=member(name)
        require(p.stat().st_size==entry['bytes'] and digest(p)==entry['sha256'], 'Craft member hash mismatch: '+name)
    receipt=json.loads(member('07_CATALOGUE_FEATURE_RECEIPT.json').read_bytes())
    features=member('07_CATALOGUE_TITLE_FEATURES_539.tsv')
    require(digest(features)==receipt['feature_sha256'], 'Catalogue feature receipt mismatch')
    with features.open(encoding='utf-8',newline='') as f:
        rows=list(csv.reader(f,delimiter='\t'))
    require(len(rows)==540 and len({x[1] for x in rows[1:]})==539 and
            [int(x[0]) for x in rows[1:]]==list(range(1,540)), 'Catalogue feature row/ID mismatch')
    require(sum(x['n'] for x in receipt['cohorts'].values())==539, 'Catalogue cohort count mismatch')
    # Native video row count includes only the 539 rows for this lexical analysis.
    # The separate existing --wifies-catalogue-check covers 540 (539 Videos + 1 Live).
    require(m['coverage']['metadata_videos_tab_rows']==539 and m['coverage']['prior_catalogue_total_including_live']==540,
            'Catalogue coverage mismatch')
    rules=json.loads(member('08_FARLANDS_CRAFT_GATE.json').read_bytes())
    require(rules['title']==TITLE and rules['resolution_branch']=='unresolved' and
            rules['native_claims_verified'] is False and rules['release_hold'] is True, 'False craft promotion')
    # Execute the exact checked prototype bytes without reading arbitrary source paths.
    # Use compile rather than loader bytecode cache, so verified source is actually executed.
    gatepath=member('farlands_craft_gate.py')
    namespace={'__name__':'ASHEN_VERIFIED_CRAFT_GATE','__file__':str(gatepath)}
    raw=gatepath.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==m['entries'][gatepath.name]['sha256'],'Craft validator source changed')
    exec(compile(raw,str(gatepath),'exec'),namespace)
    require(namespace['lint'](rules)==[], 'Craft plan gate rejected exact source')
    with member('02_AUDIENCE_ADVERSARIAL_TESTS.tsv').open(encoding='utf-8',newline='') as f:
        audience=list(csv.DictReader(f,delimiter='\t'))
    require(len(audience)==20 and [x['source_id'] for x in audience]==['e'+str(i) for i in range(1,21)], 'Adversarial ledger count mismatch')
    return m,rules,namespace
def status():
    m,p,_=load_verified()
    return {'status':'CERTIFIED_CRAFT_SOURCE_INTEGRITY_ONLY','scope':m['scope'],'publication_hold':True,
            'publication_authorized':False,'native_build_verified':False,'native_capture_verified':False,
            'native_certification':False,'release_promotion_allowed':False,'resolution_branch':'unresolved',
            'title':TITLE,'manifest_sha256':PIN,'verified_members':len(m['entries']),
            'lexical_metadata_rows':539,'prior_total_public_metadata_rows':540,'audience_adversarial_tests':20,
            'beat_order':[b['id'] for b in p['beats']],'receipt_requirements':p['receipt_requirements'],
            'hypotheses':p['hypotheses'],'rules_path':str(member('08_FARLANDS_CRAFT_GATE.json')),
            'docs':{n:str(member(n)) for n in m['entries'] if n.endswith(('.md','.tsv'))},
            'use':'Structural lint only; no title/film/native promotion without separately verified runtime evidence.'}
def check_candidate(receipts,evidence_root):
    _,p,gate=load_verified()
    errors=[]
    if not isinstance(receipts,list):
        errors=['receipts not a list']
    else:
        # Unhashable IDs, malformed fields, non-finite values and path aliases
        # must never escape as a crash or slip into a positive review result.
        def finite(x):
            if type(x) not in (int,float):return False
            try:return math.isfinite(x)
            except (OverflowError,TypeError):return False
        ids=[]
        root=pathlib.Path(evidence_root)
        if root.is_symlink() or not root.is_dir():
            errors.append('missing/redirected evidence root')
        for i,r in enumerate(receipts):
            if not isinstance(r,dict):
                errors.append(f'row {i}: malformed receipt');continue
            rid=r.get('receipt_id')
            if not isinstance(rid,str) or rid not in p['required_for_finite_branch']:
                errors.append(f'row {i}: invalid receipt ID');continue
            ids.append(rid)
            coords=r.get('coords')
            if not isinstance(coords,list) or len(coords)!=3 or not all(finite(x) for x in coords):
                errors.append(f'{rid}: nonfinite/malformed coordinates')
            if not finite(r.get('fps')):
                errors.append(f'{rid}: nonfinite/malformed fps')
            for k in ('build_id','dimension','axis'):
                if not isinstance(r.get(k),str) or not r[k].strip():
                    errors.append(f'{rid}: malformed {k}')
            if type(r.get('seed')) not in (int,str) or not str(r['seed']).strip():
                errors.append(f'{rid}: malformed seed')
            file=r.get('evidence_file')
            if not isinstance(file,str) or not file or '\x00' in file:
                errors.append(f'{rid}: malformed evidence path');continue
            rel=pathlib.Path(file)
            if rel.is_absolute() or '..' in rel.parts or '\\' in file or ':' in file:
                errors.append(f'{rid}: unsafe evidence path');continue
            f=root
            for part in rel.parts:
                f=f/part
                if f.is_symlink():errors.append(f'{rid}: redirected evidence path');break
        if len(set(ids))!=len(ids):errors.append('duplicate receipt ID')
        if not errors:
            # Don't call the original proof checker on a malformed/redirected
            # path—even if its own checks would ultimately reject the candidate.
            # Stream instead of allocating a full movie sized buffer.
            def stream_sha(path):
                h=hashlib.sha256()
                with path.open('rb') as f:
                    for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
                return h.hexdigest()
            gate['sha']=stream_sha
            try:
                errors.extend(gate['validate_native_candidate'](p,receipts,evidence_root))
            except (ValueError,TypeError,KeyError,OSError,OverflowError) as e:
                errors.append('malformed candidate: '+type(e).__name__)
    return {'status':'STRUCTURALLY_ELIGIBLE_FOR_INDEPENDENT_NATIVE_REVIEW' if not errors else 'HELD_INVALID_CANDIDATE',
            'errors':sorted(set(errors)), 'native_certification':False,'publication_hold':True,'publication_authorized':False,
            'release_promotion_allowed':False,'resolution_branch':'unresolved',
            'required_next':'Independent actual runtime verification, native receipt chain and evidence-bound revision; this checker never certifies a film or a world.'}
def cli_candidate(file,root):
    source=pathlib.Path(file)
    require(source.is_file() and not source.is_symlink() and source.stat().st_size<=2_000_000,'Missing/redirected/oversized candidate input')
    return check_candidate(json.loads(source.read_bytes()),root)
