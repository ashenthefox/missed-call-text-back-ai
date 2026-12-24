# Order 64 — V2 input collision and readiness patch proposal

**Status:** source audit + exact AST stub regression only. No patch applied, native Windows filesystem test, media run, installation or network operation. All fixture bytes are synthetic; no private paths/content.

## Reproduction

V2 RUN.py lines 99–105 copy each permitted source to `E / dst / f.name`, incrementing the counter even when the destination already exists; neither existing inputs nor directories are cleared or compared. Lines 53–70 return solely on manifest bad/changed counts despite printing missing dependencies.

Exact original loop was extracted using Python AST, not manually rewritten:

```python
import ast, hashlib, pathlib, types
# code = text of V2 RUN.py (only source)
tree = ast.parse(code)
main = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == 'main')
loop = next(x for x in ast.walk(main) if isinstance(x, ast.For) and x.lineno == 99)
files = {'/tmp/fixture/footage/a/shared.mp4': b'fake MP4 A',
         '/tmp/fixture/footage/b/shared.mp4': b'fake MP4 B',
         '/tmp/fixture/songs/song.wav': b'fake WAV',
         '/tmp/fixture/work/input/stale.mp4': b'prior stale'}
class P:
    def __init__(self, p): self.p = str(p)
    def __str__(self): return self.p
    def __truediv__(self, n): return P(self.p + '/' + n)
    @property
    def suffix(self): return pathlib.PurePosixPath(self.p).suffix
    @property
    def name(self): return pathlib.PurePosixPath(self.p).name
    def mkdir(self, **k): pass
    def rglob(self, pat): return [P(f) for f in sorted(files) if f.startswith(self.p + '/')]
    def is_file(self): return self.p in files
calls = []
def copy2(src, dst):
    calls.append((src.p, dst.p, dst.p in files))
    files[dst.p] = files[src.p]
def die(m): raise RuntimeError(m)
exec(compile(ast.Module(body=[loop], type_ignores=[]), 'RUN.py', 'exec'),
     {'a':['setup','/tmp/fixture/footage','/tmp/fixture/songs'],
      'E':P('/tmp/fixture/work'), 'pathlib':types.SimpleNamespace(Path=P),
      'shutil':types.SimpleNamespace(copy2=copy2), 'die':die})
```

Observed stdout: `2 files into input`, `1 files into songs`. Loop completed normally; doctor deliberately not invoked. New unique footage output = 1, total including stale = 2. First copy did not overwrite; second did. SHA-256:

| synthetic input/output | SHA-256 |
|---|---|
| A | 76e2212f8f142e2921c4261703b337794449c46bf1f701ee8c571b15b0dcb0dc |
| B and output shared.mp4 | 9554c82c10dbfaf3c5929b1c58a118d92a258b93915fd4238461afa3050f5dbb |
| stale.mp4 (preserved) | f1df22ca785021a4988fbda54bcb6acdfe1146f46da1db31d42c20d981039573 |

Exact check() AST (lines 53–70) used actual V2 file metadata, real dependency imports, and cached expected hash values instead of rereading media. It printed 1105 files, 0 missing/changed; 4 GB free, Python 3.12.16, cv2 NOT FOUND, soundfile NOT FOUND, no screen, then RESULT: OK and RC 0. This is not a new full archive hash verification.

## Minimal proposed implementation

Add helpers to RUN.py, before main. Preflight both source trees and existing destinations **before** bootstrapping, writing or copying any inputs. Preserve the engine's flat-directory convention; reject differing hashes for case-folded basenames, deduplicate only byte-identical same-spelling files, and reject differing-case names for portability. Use a dedicated source manifest that includes original relative filenames and SHA-256, not absolute paths. Reuse only if both the saved requested manifest and the actual staged files exactly match; partial or stale input requires a new CHANNEL_WORK, not deletion. An exclusive-create copy prevents implicit overwrite; after an interruption no incomplete batch counts as valid.

```python
EXT = {'input': {'.mp4','.mov','.mkv','.webm'},
       'songs': {'.mp3','.wav','.m4a','.flac','.ogg','.opus','.aac'}}

def source_plan(root, kind):
    root = pathlib.Path(root)
    if not root.is_dir(): die('missing source directory: ' + kind)
    rows, chosen = [], {}
    for p in sorted(root.rglob('*')):
        if p.is_symlink(): die('source symlinks are not supported')
        if not p.is_file() or p.suffix.lower() not in EXT[kind]: continue
        digest = sha(p)
        key = p.name.casefold()
        prev = chosen.get(key)
        if prev and (prev[0].name != p.name or prev[1] != digest):
            die('ambiguous duplicate basename: ' + p.name)
        chosen.setdefault(key, (p, digest))
        rows.append({'relative': p.relative_to(root).as_posix(),
                     'name': p.name, 'sha256': digest})
    if not chosen: die('no usable files: ' + kind)
    return rows, {p.name:(p,digest) for p,digest in chosen.values()}

def staged_files(directory):
    if not directory.exists(): return {}
    if directory.is_symlink() or not directory.is_dir():
        die('unexpected input destination')
    found = {}
    for p in directory.iterdir():
        if p.is_symlink() or not p.is_file():
            die('unexpected nested or nonregular staged input')
        found[p.name] = sha(p)
    return found

def input_preflight(E, footage, songs):
    pairs = {kind: source_plan(root, kind)
             for kind, root in [('input',footage),('songs',songs)]}
    requested = {kind: rows for kind,(rows,_) in pairs.items()}
    actual = {kind: staged_files(E/kind) for kind in pairs}
    expected = {kind: {name:digest for name,(_,digest) in chosen.items()}
                for kind,(_,chosen) in pairs.items()}
    receipt = E/'INPUT_SOURCE_MANIFEST.json'
    if receipt.exists():
        if receipt.is_symlink() or not receipt.is_file():
            die('invalid existing input manifest')
        if json.loads(receipt.read_text(encoding='utf-8')) != requested or actual != expected:
            die('stale or different input; use a fresh CHANNEL_WORK')
        return pairs, requested, True
    if any(actual.values()):
        die('unverified existing input; use a fresh CHANNEL_WORK')
    return pairs, requested, False

def stage_inputs(E, pairs, requested, reuse):
    if reuse: return
    for kind,(_,chosen) in pairs.items():
        (E/kind).mkdir(parents=True,exist_ok=True)
        for name,(source,digest) in chosen.items():
            dst = E/kind/name
            with source.open('rb') as original, dst.open('xb') as out:
                shutil.copyfileobj(original,out)
            if sha(dst) != digest: die('source changed during copy; use a fresh CHANNEL_WORK')
        if staged_files(E/kind) != {n:d for n,(_,d) in chosen.items()}:
            die('staged input changed; use a fresh CHANNEL_WORK')
        print(len(chosen),'unique files into',kind)
    with (E/'INPUT_SOURCE_MANIFEST.json').open('x',encoding='utf-8') as out:
        json.dump(requested,out,sort_keys=True)
```

In edit setup branch, insert `pairs, requested, reuse = input_preflight(E, a[1], a[2])` immediately after the setup argument check (before line 95); keep existing bootstrap, replace lines 99–104 with `stage_inputs(E, pairs, requested, reuse)`. Ensure a single editor instance per CHANNEL_WORK (existing workspace rule); file exclusive-create remains the last defense. Before edit go, require receipt and recheck the staged contents against receipt rows, rejecting missing/extra/changed files. Do not write receipt until both trees fully verified; a crashed partial staging is intentionally rejected. No deletes.

## Separate runtime readiness from integrity

Keep `check()` manifest RC, rename result to `INTEGRITY RESULT` and make documentation say readiness is independent. Add explicit read-only `readiness <lane>` before workspace mkdir:

```python
def readiness(lane):
    import importlib.util, struct
    if lane not in GUIDE: die('minecraft, ashen, shoebilly or edit')
    failures = []
    def need(ok, why):
        print(('OK ' if ok else 'MISSING ')+why)
        if not ok: failures.append(why)
    for cmd in ('ffmpeg','ffprobe'):
        need(bool(shutil.which(cmd)),cmd)
    if lane in ('ashen','shoebilly'):
        need(sys.version_info[:2]==(3,13) and struct.calcsize('P')==8,'64-bit Python 3.13')
        need(shutil.disk_usage(pathlib.Path.home()).free >= 20 * 2**30,'20 GiB free')
        for module in ('numpy','cv2','PIL','psutil','tzdata','googleapiclient','google_auth_oauthlib'):
            need(importlib.util.find_spec(module) is not None,module)
        X=W/'shorts'/'shorts_export'
        for name in ('venv','venv_tts'):
            need((X/name/('Scripts/python.exe' if os.name=='nt' else 'bin/python')).is_file(),name+' interpreter')
        # Doctor/self-test/model assets remain separate explicit runtime acceptance.
    elif lane == 'minecraft':
        need(bool(shutil.which('java') or os.environ.get('RIG_JAVA')) or os.name=='nt',
             'Java candidate (rig.py must validate version 21)')
        for module in ('numpy','cv2','PIL'):
            need(importlib.util.find_spec(module) is not None,module)
        if platform.system()=='Linux' and noscreen().get('RIG_NOSCREEN')=='1' or (
           platform.system()=='Linux' and os.environ.get('RIG_NOSCREEN')=='1'):
            need((T/'noscreen/libglfw_noscreen.so').is_file(),'headless library')
        # Java21, game install, owner assets and sound checks still required.
    else:
        for module in ('numpy','cv2','PIL','scipy','soundfile'):
            need(importlib.util.find_spec(module) is not None,module)
    print('READINESS PREFLIGHT:', 'FAIL' if failures else 'PASS (not production acceptance)')
    return 1 if failures else 0
```

Dispatch: after `if not a: ...`, add `if a[0]=='readiness': return readiness(a[1]) if len(a)==2 else 1` before W.mkdir. Update help/readme to distinguish static preflight, setup, doctor, actual production; expand lane requirements from actual engine doctor before release. Do not claim Java/venv interpreter existence proves the corresponding dependencies or models work. No auto-install, no generation.

Regression acceptance before merging: same basename/different hashes rejects before any copy; exact duplicate hashes produce a unique count; a stale file or changes under a recorded manifest reject; clean fixture stages exactly all unique inputs; matching rerun performs no copy; interrupted copy lacks receipt and rejects; missing required module produces nonzero readiness even when integrity passes. Native Windows and Linux disposable filesystem tests remain outstanding.
