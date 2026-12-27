# JUNO V10.4 verification — 27 December 2026

**Portable controller passed; native Windows P0 and actual production P1 remain blocked, not certified.**

- Exact prior V10.3.1 SHA-256: `af13e7fbbb3a911fa79086ab027153d5994a0b0c77320bbf7572cccc4735e7a1`.
- V10.4 exact owner controller: `0ba97e5cd1a2b322b95945e59b8e77104a05476460951987cc1dd71689227c6d`.
- Public source template: `bc0d4d5aec022259e40fb095ba3393e514a40306e3381296e03805d922a7f9fa`.
- Reassembled the exact controller from the unchanged V10.3.1 local owner payload and compared all bytes.
- 114 prior top-level functions/classes retained, 96 AST-identical, 18 changed, 3 added. All 7 protected literal constants including payload, manifest and FFmpeg pins unchanged. JavaScript parses under Node.
- Linux, Python 3.12.16, FFmpeg 7.1.6, actual loopback HTTP, actual FFmpeg decoding. Windows APIs and native owner engine installation are simulated in the portable tests.

| Verification | Results |
|---|---|
| Exact local assembler | 6/6 |
| FFmpeg download/cache and failure recovery | 3/3 |
| Role venv | 2/2 |
| Prior focused hardening | 11/11 |
| Lifecycle/path/log and job recovery | 8/8 |
| Durable journal and true legacy file lock | 3/3 |
| Actual forced process exit and telemetry unwinding | 3/3 |
| Earlier recovery | 14/14 |
| Faults | 10/10 |
| Simulated upstream P0 | 14/14 |
| Storage checks | 13/13 |
| Damaged records and command fuzz | 3,000 records, 200,000 commands; zero unexpected crashes and unsafe accepts |
| Real HTTP dashboard authorization, receipt fault, mutation and saturation | 9/9; 32 slow clients and recovery |
| Concurrent HTTP load | 3,000 requests across 20 clients; 569 x 200, 1,468 x 400, 963 x 403; responsive afterward |
| Actual SIGINT / active owner simulation | controller held its lock until mutation finished |
| Historical simulated setup | 13 assertions passed |
| Real media packet timeline | valid cases accepted; invalid timeline/duration/demo rejected |
| Real edit preflight | 303 seconds distinct video, 3 songs, duplicates/invalid selection/damaged video and audio rejected |
| Four actual synthetic-format final QA checks | 4,020 decoded frames plus full audio, exact contact-sheet coverage |
| Prior sheet equivalence on same input | 4/4 byte-identical JPEG and frames.json |

## Performance evidence

Single reference run per format on the same Linux container. Peak Python process RSS (not FFmpeg child RSS) in KiB: ShoeBilly 105148 → 81412, Ashen 104764 → 80424, edit 107192 → 80544, Minecraft 70772 → 59560. The 15.8–24.9% decrease concerns contact-sheet controller memory only. Wall timings varied; no native Windows speedup or whole-engine benchmark is claimed. Full staged video validation adds computation and hashing I/O; this is intentional integrity checking. No final render settings or frame quality were reduced.

## Source coverage and release boundaries

Fork mailbox baseline `5a3076c97ff99594c0d523dd3f65911e2e66055c`: all 27 V10.3.1 release blobs matched the actual local files. Earlier audit inventoried 11,139 paths across upstream mailbox/channel-videos/main and fork mailbox/channel-videos; 4,495 distinct blobs with 3,469 full-content SHA verification receipts and 1,026 binary/archive/media blobs metadata only. Existing unchanged SHA receipts are not a claim of rereading every historical line. Both current upgrade and production guides were read in full; the complete current baseline controller was parsed/reviewed with embedded binary asset integrity separately verified. Private owner source ledger and test evidence retained separately. No native Windows hardware, owner master archive execution or live production acceptance established by these tests. Old runtime locks cover known existing folders; a never-before-created legacy runtime needs manual exclusion. No automatic production retry, publication or scheduling is enabled.
