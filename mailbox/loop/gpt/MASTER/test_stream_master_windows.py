import hashlib, json, os, pathlib, subprocess, sys, tempfile, zipfile

utility = pathlib.Path(sys.argv[1]).absolute()
with tempfile.TemporaryDirectory(prefix="master-fixture-") as temp:
    root=pathlib.Path(temp); a=root/"A"; b=root/"B"; out=root/"out"
    for p in (a,b,out):p.mkdir()
    (a/"same.bin").write_bytes(b"duplicate content")
    (b/"same.bin").write_bytes(b"duplicate content")
    (a/"backup.zip.001").write_bytes(b"split fixture")
    raw=root/"raw.bin";raw.write_bytes(bytes(range(251)))
    x=out/"good.zip"
    def invoke(label,argv,want):
        result=subprocess.run([sys.executable,str(utility),*map(str,argv)],capture_output=True,text=True)
        assert (result.returncode==0)==want,(label,result.returncode,result.stdout,result.stderr)
        print(label,result.returncode,(result.stdout+result.stderr).strip())
    base=["--root",f"A={a}","--root",f"B={b}","--file",f"raw={raw}"]
    invoke("all_paths",base+["--out",x],True)
    before=hashlib.sha256(x.read_bytes()).hexdigest()
    expected={"A/same.bin":b"duplicate content","B/same.bin":b"duplicate content","A/backup.zip.001":b"split fixture","raw/raw.bin":raw.read_bytes()}
    def check(path,excluded=None):
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None
            m=json.loads(archive.read("MASTER_MANIFEST.json"))
            assert len(m["files"])==4 and archive.namelist().count("MASTER_MANIFEST.json")==1
            for row in m["files"]:
                data=expected[row["path"]]
                assert row["sha256"]==hashlib.sha256(data).hexdigest() and row["bytes"]==len(data)
                if row["path"]==excluded:
                    assert row["excluded"] is True and row["path"] not in archive.namelist()
                else:
                    assert row["excluded"] is False and archive.read(row["path"])==data
            assert len(archive.namelist())==(4 if excluded else 5)
            print("external_manifest_sha_crc_PASS",len(m["files"]),excluded)
    check(x)
    y=out/"excluded.zip"
    invoke("explicit_split_only",base+["--exclude-split","A/backup.zip.001","--out",y],True);check(y,"A/backup.zip.001")
    invoke("no_overwrite",base+["--out",x],False)
    assert hashlib.sha256(x.read_bytes()).hexdigest()==before
    invoke("duplicate_namespace",["--root",f"A={a}","--root",f"a={b}","--out",out/"bad.zip"],False)
    invoke("inside_input",base+["--out",a/"bad.zip"],False)
    invoke("unknown_exclusion",base+["--exclude-split","A/missing.zip.001","--out",out/"bad.zip"],False)
    invoke("non_split_exclusion",base+["--exclude-split","A/same.bin","--out",out/"bad.zip"],False)
    (a/".env").write_bytes(b"dummy synthetic credential marker");invoke("credential_rejected",base+["--out",out/"bad.zip"],False);(a/".env").unlink()
    link=a/"escape.bin"
    try:link.symlink_to(raw)
    except OSError as ex:print("symlink_fixture_unavailable",type(ex).__name__)
    else:
        invoke("source_symlink_rejected",base+["--out",out/"bad.zip"],False)
        link.unlink()
    assert not (out/"bad.zip").exists()
    assert sorted(x.name for x in out.iterdir())==["excluded.zip","good.zip"]
print("FIXTURES COMPLETE")
