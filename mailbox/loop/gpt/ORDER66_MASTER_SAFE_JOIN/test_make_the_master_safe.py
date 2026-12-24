#!/usr/bin/env python3
import hashlib
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import zipfile

REPAIR = Path(__file__).with_name("make_the_master_safe.py")
def sha(b): return hashlib.sha256(b).hexdigest()
def make_fixture(root, *, checker_rc=0, unsafe=False, symlink=False, collision=False, films=False, reserved=False):
    root.mkdir()
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("MASTER/RUN.py", f"import sys\nprint('SYNTHETIC CHECK RC={checker_rc}')\nsys.exit({checker_rc})\n")
        z.writestr("MASTER/example.txt", "synthetic only")
        if unsafe: z.writestr("MASTER/../outside.txt", "unsafe fixture")
        if symlink:
            zi=zipfile.ZipInfo("MASTER/link")
            zi.create_system=3
            zi.external_attr=(stat.S_IFLNK|0o777)<<16
            z.writestr(zi,"../outside.txt")
        if collision: z.writestr("MASTER/Example.txt","case collision")
        if reserved: z.writestr("MASTER/con.py","reserved name fixture")
    data=buf.getvalue()
    split=len(data)//2;parts=[data[:split],data[split:]]
    spec={"size":len(data),"zip":sha(data),"pieces":[],"films":[]}
    for i,b in enumerate(parts,1):
        name=f"MASTER.zip.{i:03d}"
        (root/name).write_bytes(b)
        spec["pieces"].append([name,len(b),sha(b)])
    if films: spec["films"]=[{"name":"example.mp4","sha":sha(b"local synthetic film placeholder")}]
    (root/"pieces.json").write_text(json.dumps(spec))
    return spec

def call(src,out, extra=None):
    return subprocess.run([sys.executable,str(REPAIR),"--source",str(src),"--output",str(out),"--run-check",*(extra or [])],text=True,capture_output=True)

with tempfile.TemporaryDirectory() as td:
    base=Path(td); passed=0
    for name,options,mod,expected in [
        ("all_valid",{},None,0),
        ("corrupt_part",{},"corrupt",1),
        ("missing_part",{},"missing",1),
        ("unsafe_archive",{"unsafe":True},None,1),
        ("existing_output",{},"existing",1),
        ("checker_nonzero",{"checker_rc":9},None,9),
        ("unsafe_film_name",{"films":True},"badfilm",1),
        ("whole_sha_mismatch",{},"badwhole",1),
        ("part_size_mismatch",{},"badsize",1),
        ("reserved_windows_name",{"reserved":True},None,1),
        ("exact_rerun_refusal",{},"rerun",1),
        ("symlink_archive",{"symlink":True},None,1),
        ("case_collision",{"collision":True},None,1),
        ("missing_local_film",{"films":True},None,1),
        ("valid_local_film",{"films":True},"film",0),
    ]:
        src=base/(name+"-src");out=base/(name+"-out");manifest=make_fixture(src,**options);extra=[]
        if mod=="corrupt":
            p=src/"MASTER.zip.001";b=bytearray(p.read_bytes());b[0]^=1;p.write_bytes(b)
        if mod=="missing": (src/"MASTER.zip.002").unlink()
        if mod=="badsize":
            p=src/"MASTER.zip.001";p.write_bytes(p.read_bytes()+b"X")
        if mod=="badfilm":
            manifest["films"][0]["name"] = "../escape.mp4"
            (src/"pieces.json").write_text(json.dumps(manifest))
        if mod=="badwhole":
            manifest["zip"] = "0"*64
            (src/"pieces.json").write_text(json.dumps(manifest))
        if mod=="existing": out.mkdir();(out/"sentinel.txt").write_text("preserve")
        if mod=="rerun":
            first=call(src,out);assert first.returncode==0,first.stderr
            old_receipt=(out/"assembly_receipt.json").read_bytes()
        if mod=="film":
            films=base/"local-films";films.mkdir();(films/"example.mp4").write_bytes(b"local synthetic film placeholder");extra=["--films-dir",str(films)]
        r=call(src,out,extra)
        assert r.returncode==expected,(name,r.returncode,r.stdout,r.stderr)
        if expected==0:
            assert (out/"MASTER.zip").stat().st_size==manifest["size"]
            assert sha((out/"MASTER.zip").read_bytes())==manifest["zip"]
            assert (out/"MASTER"/"example.txt").read_text()=="synthetic only"
            assert json.loads((out/"assembly_receipt.json").read_text())["checker_rc"]==0
        elif mod=="existing":
            assert (out/"sentinel.txt").read_text()=="preserve"
            assert not (out/"MASTER.zip").exists()
        elif mod=="rerun":
            assert (out/"assembly_receipt.json").read_bytes()==old_receipt
        else: assert not out.exists()
        assert not (base/"outside.txt").exists()
        print(f"PASS {name}: rc={r.returncode}; "+ (" | ".join(r.stdout.strip().splitlines()) if expected==0 else r.stderr.strip()))
        passed+=1
    print(f"PASS {passed}/15 synthetic tests; no actual MASTER or external media used")
