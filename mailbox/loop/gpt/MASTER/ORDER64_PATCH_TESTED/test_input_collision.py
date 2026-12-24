import hashlib,importlib.util,json,os,pathlib,sys,tempfile
from unittest.mock import patch
spec=importlib.util.spec_from_file_location("run_candidate",sys.argv[1]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def stop(label,call,expected):
    try:call()
    except (SystemExit,FileExistsError) as e:
        assert expected in str(e),(label,str(e))
        print(label,"REJECT",str(e))
    else:raise AssertionError(label+" failed to reject")

with tempfile.TemporaryDirectory(prefix="order64-test-") as temp:
    t=pathlib.Path(temp); footage=t/"footage"; songs=t/"songs"; (footage/"a").mkdir(parents=True); (footage/"b").mkdir();songs.mkdir()
    a=footage/"a/shared.mp4"; b=footage/"b/shared.mp4"; a.write_bytes(b"fake A");b.write_bytes(b"fake B"); (songs/"sound.opus").write_bytes(b"fake song")
    job=t/"job"
    stop("differing_hash_collision",lambda:m.input_preflight(job,footage,songs),"ambiguous duplicate basename")
    assert not job.exists()
    b.write_bytes(a.read_bytes())
    stage=m.input_preflight(job,footage,songs)
    assert not stage[2]; m.stage_inputs(job,*stage)
    before={x.relative_to(job).as_posix():(m.sha(x),x.stat().st_mtime_ns) for x in job.rglob("*") if x.is_file()}
    r=json.loads((job/"INPUT_SOURCE_MANIFEST.json").read_text())
    assert len(r["input"])==2 and len(r["songs"])==1
    assert m.staged_files(job/"input")=={"shared.mp4":m.sha(a)}
    match=m.input_preflight(job,footage,songs);assert match[2]
    m.stage_inputs(job,*match)
    after={x.relative_to(job).as_posix():(m.sha(x),x.stat().st_mtime_ns) for x in job.rglob("*") if x.is_file()}
    assert after==before
    print("byte_identical_duplicate_and_rerun_PASS",len(before),"files incl receipt; zero changed bytes/mtime")
    (job/"input/stale.mp4").write_bytes(b"stale")
    stop("post_receipt_extra",lambda:m.input_receipt(job),"stale or changed")
    (job/"input/stale.mp4").unlink()
    (job/"input/shared.mp4").write_bytes(b"modified")
    stop("post_receipt_tamper",lambda:m.input_receipt(job),"stale or changed")
    stale=t/"stale";(stale/"input").mkdir(parents=True);(stale/"input/stale.mp4").write_bytes(b"stale")
    stop("prior_unverified",lambda:m.input_preflight(stale,footage,songs),"unverified existing")
    assert not (stale/"songs").exists()
    # After a source race the partial exclusive-created file remains, but no receipt.
    partial=t/"partial"; plan=m.input_preflight(partial,footage,songs);a.write_bytes(b"race")
    stop("source_race",lambda:m.stage_inputs(partial,*plan),"source changed")
    assert not (partial/"INPUT_SOURCE_MANIFEST.json").exists()
    a.write_bytes(b.read_bytes())
    stop("partial_rerun",lambda:m.input_preflight(partial,footage,songs),"unverified existing")
    # File unexpectedly appears between preflight and staged write: no data overwritten.
    late=t/"late"; plan=m.input_preflight(late,footage,songs);(late/"input").mkdir(parents=True);target=late/"input/shared.mp4";target.write_bytes(b"late")
    stop("exclusive_create",lambda:m.stage_inputs(late,*plan),"File exists")
    assert target.read_bytes()==b"late" and not (late/"INPUT_SOURCE_MANIFEST.json").exists()
    # Case-only collision applicable on a case-sensitive test host.
    c=footage/"b/SHARED.mp4";c.write_bytes(a.read_bytes())
    stop("case_collision",lambda:m.input_preflight(t/"case",footage,songs),"ambiguous duplicate basename"); c.unlink()
    ext=t/"external.mp4";ext.write_bytes(b"outside");link=footage/"link.mp4";link.symlink_to(ext)
    stop("symlink",lambda:m.input_preflight(t/"link",footage,songs),"symlink or reparse");link.unlink()
    # Test dispatch preflight happens before copy/bootstrap/engine.
    m.W=t/"work";m.K=t/"kit";m.gate=lambda *a:None
    with patch.dict(os.environ,{"EDIT_JOB":"job-one"}):
        b.write_bytes(b"different")
        with patch.object(m,"go",side_effect=AssertionError("engine invoked")):
            stop("main_preflight_before_engine",lambda:m.main(["edit","setup",str(footage),str(songs)]),"ambiguous duplicate basename")
        assert not (m.W/"edit_jobs/job-one").exists()
    b.write_bytes(a.read_bytes())
    with patch.dict(os.environ,{"EDIT_JOB":"job-two"}):
        assert m.edit_workspace()==m.W/"edit_jobs/job-two"
        with patch.object(m,"go",side_effect=AssertionError("engine invoked")):
            stop("edit_go_without_receipt",lambda:m.main(["edit","go"]),"no verified staged")
    # Integrity status and static readiness distinct; no modules/tools/network invoked.
    with patch("shutil.which",return_value=None),patch("importlib.util.find_spec",return_value=None):
        assert m.main(["readiness","edit"])==1
    print("READINESS_RC1_WITH_MISSING_DEPENDENCIES")
print("ORDER64_FIXTURE_OK")
