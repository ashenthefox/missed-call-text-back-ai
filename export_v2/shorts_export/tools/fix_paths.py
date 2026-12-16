"""Rewrite old absolute paths to this folder. Idempotent AND safe after moving the folder (remembers the previous root in tools/.root).
usage: python tools/fix_paths.py   (any cwd)"""
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
rp = root.as_posix()
marker = root / "tools" / ".root"
olds = ["/home/claude/work", "/home/claude/host"]
if marker.exists():
    prev = marker.read_text(encoding="utf-8").strip()
    if prev and prev != rp: olds.append(prev)
n = 0
for sub in ("scripts", "mc", "pipeline", "state", "tools"):
    for p in (root / sub).rglob("*"):
        if p.suffix not in (".py", ".md", ".json", ".txt", ".sh") or not p.is_file() or p.name == "fix_paths.py": continue
        try: t = p.read_text(encoding="utf-8")
        except Exception: continue
        new = t
        for o in sorted(set(olds), key=len, reverse=True): new = new.replace(o, rp)
        if new != t: p.write_text(new, encoding="utf-8", newline=""); n += 1
marker.write_text(rp, encoding="utf-8")
print(f"paths rewritten in {n} files; ROOT={rp}")
