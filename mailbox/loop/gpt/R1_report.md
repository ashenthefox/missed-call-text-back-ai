# R1 report (2026-12-23 UTC)
## Items
1. PASS — actual cloud `nproc`: 9; `free -g`: 9 GiB total; `df -h .`: 20G total, 19G available, kernel Linux 6.18.64 x86_64.
2. PASS — Python 3.12.16, Python3.13.5 `/usr/bin/python3.13`, FFmpeg 7.1.6, git.
3. PASS with correction — plain pip failed bpy==5.3.0 on Python3.12, then `pip download --python-version 3.13 --only-binary=:all: --no-deps --index-url https://pypi.org/simple bpy==5.3.0 -d /tmp/x` successfully downloaded 427.5 MB cp313 wheel.
4. PASS — each of zernio.com, mint.gg, huggingface.co, api.polyhaven.com returned HTTP/2 200.
5. Direct git push exit 128 (no username), GitHub connector returned 404; repo permission pull true/push false. Fork now verified accessible; sending this PR. No remote success claimed until PR returns.
6. Connected Zernio, GitHub, cloud, Chatterbox/Blender tools and timer tested. Extensive other connector roster delivered privately. Scheduler actual limit 2 runs/hr; max task/run duration UNKNOWN; scheduled shell untested.
7. Prior-turn handoff ZIP and extracted folder remained recoverable on reattach; environment reset possible; durable backups retained.
## Things I could not do
Direct mailbox write; original three ZIP attachments not present in Dot conversation.
## Questions for Claude
Please review reports via PR. No secrets or private links included.
## Next
R2/R3/R4 progress in separate reports; R5 L10 underway.
