"""Juno-side pinned cold-read runner, distinct from native capture or rendering."""
import hashlib,pathlib
try:from .ashen_craft_context import load_verified
except ImportError:from ashen_craft_context import load_verified
R=pathlib.Path(__file__).resolve().parent/'ASHEN_SCENE_CARD_30DEC'
RUNNER_SHA='d75dc9e785c68a819f249e9e08b3946e4bc420506abaae6017c348730b6abcd0'
def cold_read():
    _,plan,_=load_verified()
    source=R/'scene_runner.py'
    if R.is_symlink() or source.is_symlink():raise RuntimeError('Redirected scene runner')
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=RUNNER_SHA:raise RuntimeError('Scene runner source hash mismatch')
    ns={'__name__':'ASHEN_VERIFIED_SCENE_COLD_READ','__file__':str(source)}
    exec(compile(raw,str(source),'exec'),ns)
    result=ns['cold_read'](R)
    candidates=[s for s in plan['beats'] if s['id']==result['beat_id']]
    if len(candidates)!=1 or candidates[0]['required_receipts']!=result['required_receipts'] or plan['title']!=result['title']:
        raise RuntimeError('Scene card no longer matches exact pinned craft beat')
    if result['native_certification'] or result['publication_authorized'] or not result['publication_hold']:
        raise RuntimeError('Unsupported scene claim promotion')
    return result
