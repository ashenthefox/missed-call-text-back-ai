# Optional stream_master_windows.py: synthetic Linux verification

Source commit: d00be4abb141472ce5f79933c40dfdd8fb2eca97
Source blob: 434487143ab490d70584354e47a86980110ab75f

Run from the directory containing both source files:
```sh
python3 test_stream_master_windows.py stream_master_windows.py
```

The test itself uses a fresh temporary directory and synthetic data only. It independently verifies member names, per-file SHA-256, byte counts, CRC, logical duplicates, manifest exclusions, no-overwrite behavior, and no stray outputs. Local Linux fixture process exit code 0. Wall time 2.432054084 seconds (tool reported), no native Windows NTFS/junction test, no 20GB build. Temporary path elided in the symlink rejection line; remaining output literal.

```text
all_paths 0 {"verified_members": 4, "excluded": 0, "payload_bytes": 298, "zip_bytes": 1801}
external_manifest_sha_crc_PASS 4 None
explicit_split_only 0 {"verified_members": 3, "excluded": 1, "payload_bytes": 285, "zip_bytes": 1659}
external_manifest_sha_crc_PASS 4 A/backup.zip.001
no_overwrite 1 STOP: output already exists
duplicate_namespace 1 STOP: duplicate namespace: a
inside_input 1 STOP: output must be outside all input roots and files
unknown_exclusion 1 STOP: unmatched explicit exclusions: ['A/missing.zip.001']
non_split_exclusion 1 STOP: exclusion does not name a split archive chunk: A/same.bin
credential_rejected 1 STOP: credential-like path rejected: .env
source_symlink_rejected 1 STOP: symlink or Windows reparse point rejected: [temporary fixture path]/A/escape.bin
FIXTURES COMPLETE
```

Remaining validation: native Windows file system reparse behavior, hardlink publication, and free-space enforcement at actual large archive size. Test an isolated synthetic fixture before use on real files. This is an optional full-backup utility, not a prerequisite for the smaller sources-only Master.
