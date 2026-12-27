# JUNO V10.3.1 verification

**Portable controller: passed. Native Windows and actual productions: blocked, not certified.**

- Prior V10.3 baseline SHA-256: `5f963ff27a88153c9c1c43e3c795e19d0870c996b6b527a373ad605d451f02c4`.
- Exact generated V10.3.1 SHA-256: `af13e7fbbb3a911fa79086ab027153d5994a0b0c77320bbf7572cccc4735e7a1`.
- Public complete source template SHA-256: `a082de3c3a7c1d87dbb63a66a49d7ac7ca3c9b8b3d844a75d4ac6555dd38f8b8`.
- All 114 previous top-level functions/classes and seven protected constants retained. Only eight functions changed (two bootstrap fixes and version-folder isolation/callsite updates). The local builder reproduced the controller byte-for-byte from the V10.2 owner package.
- Prior reproducible defects: two FFmpeg transfer-preservation failures and incompatible role venv handling. Three download tests and two role-version tests pass in the fixed controller. Six additional local-builder tests pass.
- Executed Linux / Python 3.12.16 / FFmpeg 7.1.6 portable tests; native Windows calls are mocked where applicable.

| Check | Result |
|---|---|
| Local builder integrity / fail-closed tests | 6/6 |
| Download retry, cached asset, permanent failure | 3/3 |
| Exact version venv recovery | 2/2 |
| V10.3 hardening | 11/11 |
| Recovery, atomicity, frame resume | 14/14 |
| Fault tests | 10/10 |
| Upstream P0 fixture (simulated) | 14/14 |
| Disk policy | 13/13 |
| Damaged records + commands | 3,000 records and 200,000 commands, zero unexpected crashes and unsafe accepts |
| HTTP dashboard security | 6 checks |
| HTTP load | 3,000 requests / 20 concurrent clients, responsive afterward; no unexpected response status |
| Historical simulated setup | 13 assertions, zero failures |
| Actual FFmpeg timing | 3 valid cases pass; 6 damaged/timing/demo cases rejected |
| Actual staged-media preflight | 8 cases pass including duplicate input and damaged AAC |
| Four actual synthetic-media final QA checks | 4,020 frames and audio fully decoded; independent receipt hashes and exact contact-sheet frame coverage |

The four synthetic formats retain the baseline: ShoeBilly 540×960/60, Ashen 1080×1920/60, edit 1080×1920/60, Minecraft 1280×720/30. The contact sheets were checked visually for coverage and layout. No generated test pattern is a real channel video.

## Git source inspection

Pinned trees before this release: upstream mailbox `cc8107f8355e5e45ba01ae7359c76839e52caaf6`, channel-videos `ab58fad3e1c25eb13c38d45bc1e5f6383068ba53`, main `2da046a313297bba404bc73ef593989d8d4f42a7`; fork mailbox `5a44ace4b96b65f9b2171b642d5fb6c09a5e6153`, channel-videos `74dbcf6d6185ecc15c1760eba18e2d928c172a4b`.

All 11,139 blob paths across those trees inventoried; 4,495 distinct blob hashes. 3,469 distinct UTF-8/source blobs have full-content verification (3,421 unchanged SHA receipts and 48 freshly verified in the recovered work and continuation). 1,026 distinct binary/archive/media blobs have metadata-only coverage; their raw bytes were not obtained. This is not a claim of semantic line-by-line review of every historical source or reading binary media. The only upstream engine-branch change since the previous audit was `state/topic_queue.md`, independently verified at 11,861 bytes, Git blob `5241d2c47feca9aec7fad249732ae1415bbfba7f`. Both current upgrade and production guides were read in full. The full path ledger and raw test evidence are retained privately; no private archive, voice, soundtrack, footage or receipts pushed.
