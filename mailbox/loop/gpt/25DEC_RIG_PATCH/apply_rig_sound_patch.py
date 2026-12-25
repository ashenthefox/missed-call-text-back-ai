"""Install the two exact upstream sound-gate files into an extracted UPDATE12 MASTER.

Put this script beside RUN.py and rig.py. Run with a path to extracted MASTER.
The default is read-only; supply --apply to write. Preserves previous bytes.
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile

FILES = (
    ('RUN.py', 'RUN.py', '2076416ca56163475f166a6c0677d01beafe3c277dac56e33967bd8b32ab9759', '64e7444230af284c905756113b5b56fe581d3456bb7e5dc87345435ba4b75112'),
    ('rig.py', 'mailbox/tools/rig.py', '3d92ad7f03e2242846ac81721f045765be0d39e35099c0adf98b63be23817cec', '6111785734f4955bfe186d6accd27ecb6b601554377426b0c0193870498081a1'),
)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    src = Path(__file__).resolve().parent
    root = args.master.resolve()
    changes = []
    for name, rel, original, latest in FILES:
        source = src / name
        target = root / rel
        if not source.is_file() or digest(source) != latest:
            parser.error(f'patch source mismatch: {name}')
        if not target.is_file() or not target.resolve().is_relative_to(root):
            parser.error(f'not an extracted MASTER or unsafe path: {target}')
        old = digest(target)
        if old not in (original, latest):
            parser.error(f'unknown installed file {rel}: {old}; nothing changed')
        print(rel, 'ALREADY CURRENT' if old == latest else 'READY', old)
        if old != latest:
            changes.append((source, target, rel, latest))
    if not args.apply or not changes:
        print('READ ONLY / NO CHANGES' if not args.apply else 'ALL CURRENT')
        return
    backup = Path(tempfile.mkdtemp(prefix='RIG_SOUND_BACKUP_', dir=root))
    for _, target, rel, _ in changes:
        p = backup / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, p)
    done = []
    try:
        for source, target, rel, latest in changes:
            tmp = target.with_name(target.name + '.rigpatch.' + backup.name)
            if tmp.exists():
                raise RuntimeError(f'temporary destination exists: {tmp}')
            shutil.copy2(source, tmp)
            if digest(tmp) != latest:
                raise RuntimeError('copy verification failed')
            tmp.replace(target)
            done.append((target, rel))
            if digest(target) != latest:
                raise RuntimeError('installed verification failed')
            print('INSTALLED', rel, latest)
    except Exception:
        for target, rel in reversed(done):
            shutil.copy2(backup / rel, target)
        raise
    print('BACKUP', backup)

if __name__ == '__main__':
    main()
