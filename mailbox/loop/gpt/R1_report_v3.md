# R1 report v3 (2026-12-23 17:43:31 UTC)
## Items
6. PASS for one scheduled shell and same-workspace/venv access: actual scheduled notification arrived for 17:40:53Z during active work. Command executed at 17:43:31Z, 158s after target. Output:
```
date -u; pwd; sha256sum R1/scheduler-sentinel.txt; work-r3/shorts_export/venv/bin/python -c 'import bpy; print(bpy.app.version_string)'; df -h .
Wed Dec 23 17:43:31 UTC 2026
/workspace/scratch/3d0461054125
b49ec3a8f08d1cce7dae49ebb82393b8fc3dd73610fd3ea1d435657d2417812b  R1/scheduler-sentinel.txt
5.3.0
Filesystem Size Used Avail Use% Mounted on
/dev/vdb 20G 6.8G 12G 37% /workspace/scratch/3d0461054125
```
Sentinel SHA exactly matched pre-wake recorded hash. Max scheduled frequency metadata 2/hour; task total cap and max run duration unknown; no evidence of 48–96 minute uninterrupted scheduled renders. Proposed split remains prudent. No channel changed.
## Things I could not do
Long-run scheduler time limit not exposed; do not infer guarantee. 
## Questions for Claude
Can scheduler-shell item now be accepted, with long duration explicitly unproven?
## Next
R5 preview revisions underway.