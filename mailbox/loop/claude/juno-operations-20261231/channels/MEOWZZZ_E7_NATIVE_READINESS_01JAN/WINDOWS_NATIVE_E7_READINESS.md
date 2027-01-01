# Native Windows E7 readiness
A source-only operator guide for the Juno edit workflow. No actual Windows launch, media inspection, completed render, or release is asserted.

## Before launch
- Use an authorized existing local Juno installation. The original V10.4 launcher is per its source README at JUNO_V10_4/START_JUNO.cmd. The public reference controller lacks private runtime inputs and is deliberately not a complete executable substitute.
- Source reference: the earlier handoff's windows/E7_exact_source tree provides 25 ordinary text files (262,463 bytes) whose exact Git blob SHA/byte counts were independently checked. Its 21 protected manifest entries matched SHA256. Original font binaries are omitted; restore licensed local font assets from the authorized original. Exact source does not establish runtime readiness.
- Wait until any browser/native render finishes and shared workspace locks, memory, free disk, and current media rights are verified. Launching the controller may bootstrap automatically. Do not bypass Windows executable security. Preserve previous versions and jobs.
- Original E7 doctor.py --strict is not a read-only operation: it can install dependencies and create outputs. Use a local read-only preflight first; no unexpected package installation.
- The E7 interpreter and FFmpeg paths below are defaults from the original controller source; actual existence, version, and execution must be checked on the authorized Windows computer.

## Future CMD read-only checks
Replace the root with the actual authorized local project if nonstandard. Do not run during active production.

    set "JUNO=%USERPROFILE%\Downloads\Juno"
    set "EDITPY=%JUNO%\03_WORK\JUNO_NATIVE_RUNTIME_V10_4\_runtime\edit312\Scripts\python.exe"
    set "PATH=%JUNO%\03_WORK\JUNO_NATIVE_RUNTIME_V10_4\_runtime\ffmpeg;%PATH%"
    set "PYTHONHOME="
    set "PYTHONPATH="
    set "PYTHONOPTIMIZE="
    set "PYTHONUTF8=1"
    set "PYTHONIOENCODING=utf-8"
    "%EDITPY%" -I -B -c "import sys,struct;print(sys.version);print(struct.calcsize('P')*8)"
    where ffmpeg.exe
    where ffprobe.exe

Verify the protected E7 manifest against the original, check exact staged input bytes and ffprobe stream metadata. No launch or render is implied by these checks.

## Future authorized single native job
After existing work is complete, use the actual local controller folder and call START_JUNO.cmd normally. Do not use --setup or --p0 unless specifically intended. The native controller selects one runtime, checks locks, and produces queue/readiness evidence.
Dashboard commands, not shell commands:

    check
    read edit
    readiness edit
    new edit <unique-slug>
    edit setup <unique-slug>
    edit go <unique-slug> --watermark meowzzz

Use only permitted local sources staged in the new job's Footage and Music directories, a fresh real creative-input record, and current queue evidence. The controller's edit preflight checks staged hashes, distinct inputs, minimum 300 seconds of video, at least three distinct eligible songs, full decode, and hash recheck. Do not use no-eyes, below-floor, fresh-reset overrides, synthetic review entries, or modify protected E7 files. Never assume a successful process authorizes publication.

## Full sheet structural gap correction
The original E7 review reader can stop on a short raw read without checking decoder exit status, while a nominal full_index may still exist. Independently run:

    python -B AUDIT_E7_FULL_INDEX.py --work <actual-native-job-work-folder>

The auditor checks contiguous source-time ranges, each nonterminal 64-cell sheet, terminal duration within one sample, unique JSON keys, physical JPEG boundary markers, and SHA256 for each sheet. It does not validate actual visual inspection, source decoding, identity, music rights, or E7 acceptance. For minimum 2fps, a 300-second source should be about 600 cells/10 sheets; reconcile actual sample counts rather than fabricating them.
Each actual sheet and printed code still requires honest visual review and unique observations. Follow all E7 keep/identity/shot/final quality gates; inspect the complete final output and independently verify actual frame/time/audio/rights evidence. Structural checks only always remain HOLD.
