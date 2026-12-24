# Order64 isolated RUN.py patch regression proof

Candidate source SHA-256: d5080bc8adfb38071a5f33fc86170a6bda8d1ad3fb19e9e0867828c2a80b497e
Scratch patched source SHA-256: 17c3daa38209f7a75b819389b2c725ec4503b97b20b95852bf9be1d8f816b673
Unified diff: 202 lines.

No original Master, Windows file, or candidate archive was modified. This is a proposed patch only. The exact original source was measured before making a separate scratch copy. Test process exit code 0, 1.465771553 seconds reported by execution tool. Linux filesystem only; no native Windows, actual engine invocation, installs, production media, network, or full readiness test. All fixture bytes synthetic.

To reproduce in a **disposable copy** of exact RUN.py, with its SHA-256 checked first:

```sh
sha256sum RUN.py
patch RUN.py < RUN.patch
sha256sum RUN.py
PYTHONDONTWRITEBYTECODE=1 python3 test_input_collision.py RUN.py
```

Use a distinct `EDIT_JOB` environment value per edit. This selects a new named work directory under a common CHANNEL_WORK; otherwise legacy path remains but unverified/stale inputs are rejected. Do not run concurrent editors against the same job. The separate `readiness <lane>` command performs conservative static preflight, not actual engine acceptance.

Observed raw output (temporary fixture prefixes elided; wording otherwise literal):

```text
original_sha256 d5080bc8adfb38071a5f33fc86170a6bda8d1ad3fb19e9e0867828c2a80b497e patched_sha256 17c3daa38209f7a75b819389b2c725ec4503b97b20b95852bf9be1d8f816b673 diff_lines 202
differing_hash_collision REJECT STOP: ambiguous duplicate basename: shared.mp4
1 unique files into input ; 1 byte-identical duplicates skipped
1 unique files into songs ; 0 byte-identical duplicates skipped
verified staged input reused; zero copies
byte_identical_duplicate_and_rerun_PASS 3 files incl receipt; zero changed bytes/mtime
post_receipt_extra REJECT STOP: stale or changed staged input; use a fresh EDIT_JOB
post_receipt_tamper REJECT STOP: stale or changed staged input; use a fresh EDIT_JOB
prior_unverified REJECT STOP: unverified existing input; use a fresh EDIT_JOB
source_race REJECT STOP: source changed during copy; use a fresh EDIT_JOB
partial_rerun REJECT STOP: unverified existing input; use a fresh EDIT_JOB
exclusive_create REJECT [Errno 17] File exists: '[temporary fixture]/late/input/shared.mp4'
case_collision REJECT STOP: ambiguous duplicate basename: SHARED.mp4
symlink REJECT STOP: symlink or reparse point: [temporary fixture]/footage/link.mp4
main_preflight_before_engine REJECT STOP: ambiguous duplicate basename: shared.mp4
edit_go_without_receipt REJECT STOP: no verified staged input; use edit setup in a fresh job
MISSING ffmpeg
MISSING ffprobe
MISSING numpy
MISSING cv2
MISSING PIL
MISSING scipy
MISSING soundfile
READINESS PREFLIGHT: FAIL
READINESS_RC1_WITH_MISSING_DEPENDENCIES
ORDER64_FIXTURE_OK
```

The readiness fixture intentionally mocks executable/module discovery to verify failure semantics. No successful production readiness claim follows from this test. The patch retains the original read gate and non-edit dispatch, and does not change existing candidate files. Native Windows staging and reparse behavior require independent testing before adoption.
