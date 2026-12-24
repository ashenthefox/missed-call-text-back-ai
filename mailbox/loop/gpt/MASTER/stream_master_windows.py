#!/usr/bin/env python3
"""Create a new, verified, streaming ZIP from explicitly named roots/files.

Examples (choose your own paths, never include credentials):
 python stream_master_windows.py --root PROJECT=C:\\Media\\Project --file recording=E:\\media\\clip.mp4 --out E:\\out\\Master.zip
 Logical duplicate paths are never dropped. Optional exclusions must name an
 exact split archive entry: --exclude-split PROJECT/parts/archive.zip.001
 Exclusions are recorded, not proof that the split chunk is redundant.
"""
import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import stat
import tempfile
import zipfile

BLOCK = 1024 * 1024
MANIFEST = "MASTER_MANIFEST.json"
# Sensitive path names are denied before opening any files.
DENY = re.compile(r"(?:^|[._ -])(?:credentials?|secrets?|tokens?|passwords?|oauth|cookies?|session|private.key|api.key)(?:$|[._ -])", re.I)
SPLIT = re.compile(r"(?:\.zip\.\d{3,}|\.7z\.\d{3,}|\.z\d{2,}|\.part\d+\.zip)$", re.I)
ROOTNAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
WIN_RESERVED = re.compile(r"^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.I)

def fail(s):
    raise ValueError(s)

def check_name(name):
    if (name in ("", ".", "..") or name.endswith((" ", ".")) or
            any(c in name for c in '<>:"/\\|?*') or any(ord(c) < 32 for c in name) or
            WIN_RESERVED.match(name)):
        fail("unsafe Windows path component: " + name)
    if (DENY.search(name) or name.lower() in {".env", ".ssh", ".aws", ".git", ".gnupg", ".netrc", "id_rsa", "id_ed25519", ".npmrc"} or
            name.lower().startswith(".env.") or name.lower().endswith((".pem", ".pfx", ".p12", ".key", ".kdbx"))):
        fail("credential-like path rejected: " + name)

def stat_safe(p):
    s = p.lstat()
    if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 0x400:
        fail("symlink or Windows reparse point rejected: " + str(p))
    return s

def absolute_safe(p):
    # Inspect every component before resolving; do not follow junctions.
    p = pathlib.Path(os.path.abspath(os.fspath(p)))
    for q in list(reversed(p.parents)) + [p]:
        stat_safe(q)
    return p

def below(p, root):
    return p == root or root in p.parents

def spec(s):
    n, sep, p = s.partition("=")
    if not sep or not ROOTNAME.fullmatch(n) or not p:
        fail("expected NAME=PATH: " + n)
    check_name(n)
    return n, absolute_safe(p)

def snapshot(p, _expected):
    s = stat_safe(p)
    if not stat.S_ISREG(s.st_mode):
        fail("not a regular file: " + str(p))
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def collect(roots, files, excluded):
    rows, names, excluded_found = [], set(), set()
    namespaces = set()
    def add(p, name, base):
        if not below(p, base):
            fail("outside source root: " + str(p))
        parts = name.split("/")
        for x in parts:
            check_name(x)
        key = name.casefold()
        if key in names or key == MANIFEST.casefold():
            fail("logical name collision: " + name)
        names.add(key)
        s = snapshot(p, None)
        if name in excluded:
            if not SPLIT.search(name):
                fail("exclusion does not name a split archive chunk: " + name)
            excluded_found.add(name)
        rows.append((name, p, base, s, name in excluded))
    for n,p in roots+files:
        check_name(p.name)
        if n.casefold() in namespaces:
            fail("duplicate namespace: " + n)
        namespaces.add(n.casefold())
    def walk(n, root):
        pending = [root]
        while pending:
            d = pending.pop()
            if not below(d, root):
                fail("outside source root")
            stat_safe(d)
            for p in sorted(d.iterdir(), key=lambda x: x.name.casefold()):
                check_name(p.name)
                s = stat_safe(p)
                name = n + "/" + p.relative_to(root).as_posix()
                if stat.S_ISDIR(s.st_mode):
                    pending.append(p)
                else:
                    add(p,name,root)
    for n,p in roots:
        if not stat.S_ISDIR(stat_safe(p).st_mode):
            fail("source root must be a directory")
        walk(n,p)
    for n,p in files:
        add(p,n+"/"+p.name,p.parent)
    if excluded_found != excluded:
        fail("unmatched explicit exclusions: " + repr(sorted(excluded-excluded_found)))
    if not rows:
        fail("no source files")
    # A case-insensitive prefix collision means one member is a parent file.
    for name in names:
        parts=name.split("/")
        if any("/".join(parts[:i]) in names for i in range(1,len(parts))):
            fail("file/directory collision: " + name)
    return sorted(rows,key=lambda x:x[0].casefold())

def stream(row, z):
    n,p,base,old,excluded=row
    # Reinspect parents to catch changed source directories.
    absolute_safe(p)
    if not below(p,base) or snapshot(p,None) != old:
        fail("source changed before read: "+str(p))
    h=hashlib.sha256(); count=0
    zi=zipfile.ZipInfo(n,(1980,1,1,0,0,0))
    zi.compress_type=zipfile.ZIP_STORED
    zi.external_attr=(stat.S_IFREG | 0o644) << 16
    zi.file_size=old[2]
    with p.open("rb") as f:
        opened=os.fstat(f.fileno())
        if (opened.st_dev,opened.st_ino,opened.st_size,opened.st_mtime_ns,opened.st_ctime_ns)!=old:
            fail("source changed during open: "+str(p))
        dest=None if excluded else z.open(zi,"w",force_zip64=True)
        try:
            while True:
                b=f.read(BLOCK)
                if not b: break
                h.update(b); count+=len(b)
                if dest is not None: dest.write(b)
            end=os.fstat(f.fileno())
            if (end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns,end.st_ctime_ns)!=old:
                fail("source changed during read: "+str(p))
        finally:
            if dest is not None: dest.close()
    if snapshot(p,None)!=old or count!=old[2]:
        fail("source changed after read: "+str(p))
    return {"path":n,"bytes":count,"sha256":h.hexdigest(),"mtime_ns":old[3],"excluded":excluded}

def verify(path, expected):
    with zipfile.ZipFile(path,"r") as z:
        members=z.namelist()
        got=json.loads(z.read(MANIFEST))
        if got!=expected: fail("manifest readback mismatch")
        want={x["path"]:x for x in got["files"] if not x["excluded"]}
        if len(members)!=len(want)+1 or set(members)!=set(want)|{MANIFEST}:
            fail("archive member set mismatch")
        for n,row in want.items():
            h=hashlib.sha256(); count=0
            with z.open(n) as f: # reads through EOF, CRC verified by zipfile
                while True:
                    b=f.read(BLOCK)
                    if not b: break
                    h.update(b);count+=len(b)
            if count!=row["bytes"] or h.hexdigest()!=row["sha256"]:
                fail("archive readback mismatch: "+n)
        return len(want)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",action="append",default=[],metavar="NAME=DIR")
    p.add_argument("--file",action="append",default=[],metavar="NAME=FILE")
    p.add_argument("--exclude-split",action="append",default=[])
    p.add_argument("--out",required=True)
    a=p.parse_args()
    roots=list(map(spec,a.root)); files=list(map(spec,a.file))
    out=pathlib.Path(os.path.abspath(a.out))
    check_name(out.name)
    if out.suffix.lower()!=".zip": fail("output must be a .zip")
    parent=absolute_safe(out.parent)
    if os.path.lexists(out): fail("output already exists")
    if any(below(out,r) for _,r in roots) or any(out==f for _,f in files):
        fail("output must be outside all input roots and files")
    if len(a.exclude_split)!=len(set(a.exclude_split)): fail("duplicate exclusion")
    rows=collect(roots,files,set(a.exclude_split))
    total=sum(r[3][2] for r in rows if not r[4])
    # ZIP_STORED size bound + per-entry central/local headers, names and JSON.
    overhead=1024*1024+sum(8192+32*len(r[0].encode("utf-8")) for r in rows)
    if shutil.disk_usage(parent).free < total+overhead:
        fail("insufficient output disk space")
    fd,tmp=tempfile.mkstemp(prefix=".building-master-",suffix=".part",dir=parent)
    os.close(fd); tmp=pathlib.Path(tmp)
    try:
        with zipfile.ZipFile(tmp,"w",allowZip64=True) as z:
            entries=[stream(row,z) for row in rows]
            manifest={"format":"stream-master-v1","files":entries}
            payload=json.dumps(manifest,ensure_ascii=True,sort_keys=True,indent=2).encode("utf-8")
            z.writestr(MANIFEST,payload,compress_type=zipfile.ZIP_STORED)
        with tmp.open("rb+") as f:
            f.flush(); os.fsync(f.fileno())
        verified=verify(tmp,manifest)
        # Atomic publication without replacement on NTFS and POSIX. Fail closed
        # on filesystems without hardlink support; an existing target is untouched.
        os.link(tmp,out)
        print(json.dumps({"verified_members":verified,"excluded":sum(x["excluded"] for x in entries),"payload_bytes":total,"zip_bytes":out.stat().st_size}))
    finally:
        # Delete only the temporary file created by this invocation.
        tmp.unlink(missing_ok=True)
if __name__=="__main__":
    try: main()
    except (ValueError,OSError,zipfile.BadZipFile) as exc:
        raise SystemExit("STOP: "+str(exc))
