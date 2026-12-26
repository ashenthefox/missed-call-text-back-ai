# P0 verification record

**BLOCKED for native Windows acceptance.** The Acer's Chrome bridge remained disconnected. The actual Windows launcher, existing and clean starts, fresh free space, temperature and installed master hashes were unavailable. No production video, daily producer or account action was attempted. P1 through P4 remain blocked by the target order.

## Source coverage

The private inventory covers 564 Git blobs, 17,032,405 bytes. All requested branch paths were retrieved. The complete text set was processed programmatically, with Python and JSON parsing, targeted source review and comparison of the embedded resources. The 27 binary assets were byte-verified. This is not a claim of manually reviewing every image or every line of historical material.

| Source | Files | Retrieved tree |
| --- | ---: | --- |
| pbisjoint mailbox, tool, speed, Meowzzz brief, kit and master RUN.py | 194 | b6996967fa46ac6340bdf14f5b4af3be672123c4 |
| ashenthefox mailbox, ACCEPT and Windows handoff | 7 | 3067cb6be1a5c88608d6b2b717b209238b86264a |
| pbisjoint channel-videos, export_v2/shorts_export | 363 | 65fca674c077166b4b955cc710088dfc1e5e4e34 |

The V8 SHA-256 matched its README. The private recovery ZIP had SHA-256 8e9d3570ace5bfe348a5efe4537a3fb29c2a0d8222f6dd0936eb8bce5298dd2b. Its 7,155-entry nested subset plus three separately stored documents supplied 7,158 verified files. The full 7,841-entry archive was unavailable here. RUN.py correctly reports 683 missing, zero changed. All currently required document paths existed in the resulting subset. No read status was marked. The reference comparison matched 354 of 364 files including RUN.py in the denominator. Owner versions were retained. Differences are listed in proof/reference-comparison.json.

## Findings and experiments on Linux

* The reduced 50-entry preflight and 44-entry public read set each contain RUN.py without a sibling CSV. Both runners resolve the list next to their own source. This explains the reduced-copy failure. The archive already contains the CSV and the V8 complete restore already includes it. The PC's original extraction was not shown to be broken. V9 recovered the missing manifest in a scratch copy, verified the original SHA on repeat, rejected tampering and left a conflicting file intact.
* V8 set the dashboard ready after injected nonzero Shorts preflights and permitted a job at 19.6 GiB. The same injected case on V9 stayed blocked. See v8-fault.txt and v9-fault.txt. In real Linux readiness checks with the installed dependencies, both Shorts failed solely on the unchanged 20 GiB requirement. Minecraft and edit passed only their preflights. The work volume had about 6 GiB free at the final check. A full job on each lane is still needed for any revised disk policy.
* The 29-document Ashen check fell from 753.78 to 15.49 ms median in five trials on this host. It returned the same order, hashes and reading flags. This measures document checks only.
* The owner test scene reproduced a missing relative HDR from an unrelated directory. Its own wrapper already changes directory, so that result alone cannot establish the reason for the old Windows failure. The V9 localized helper resolved the verified asset and reused the two exact textures. The same wrong-directory launch then passed. The first original and corrected runs logged 74.780 and 40.561 seconds. Cache and network conditions differed. These times do not establish a production speedup.
* Blender 5.3.0 rendered the reference and localized frame 30 at 180 by 320, four samples. All 57,600 RGBA pixels matched, including a repeat. The PNG files contain different metadata. The localized engine self-test reported ALL PASS, including the actual denoised Cycles still. The example video was absent from this owner package. The engine self-test therefore had no example-video QA result.
* Chatterbox generated 1.88 s of default speech at 24 kHz with the five pinned files. Whisper base.en returned the exact expected transcript and valid word times. See both JSON receipts. No audio included. The real receipt set passed the V9 cache reader. A changed render log invalidated it. A nonfatal UCX socket diagnostic appeared on this Linux host.
* A real FFmpeg finish and gate ran on a synthetic 2.07 s clip. After the injected interruption the frames were drawn once. The deliberately failing export was refused and never marked done. FFmpeg emitted broken-pipe messages during that rejection. See shipped/finisher.log. The sampled fixture directory grew by about 16 MiB. The separate volume-wide readings included concurrent downloads. Neither metric establishes a safe production reserve.

## Regression checks

* Four Windows x64 package sets resolved in dry runs with binary-only hash locks. No Windows binaries were executed. The CMD file passed static CRLF, filename and exit-propagation checks.
* 14 additional tests passed including low memory, full disk, offline download failure, a temporary file lock, non-English and long paths, two launches, a simulated wake with a changed disk budget, proof damage and scoped metering. OS-specific events were simulated on Linux.
* Randomized upstream SIGKILL workers recovered in 60 setup and 60 render scenarios. A deterministic sweep covered 118 setup and 46 render interruption points. The remaining indices were past worker exit. This is simulated process termination, not an actual Windows window-close test.
* 3,000 damaged records and 200,000 randomized commands produced zero crashes and zero unsafe acceptances by the upstream definitions. An earlier load test had four connection resets. After increasing the backlog, the last 3,000 requests from 20 threads all received HTTP responses, including expected refusals. Playwright exercised the actual local dashboard with simulated lane responses, including recheck and invalid-command handling.
* One original assertion in test_v3_simulated_setup.py still fails. It expects an empty mock response to turn the dashboard green. The original output is kept under shipped. The updated test changes only that expectation and reports zero failures. A separate simulation tests positive responses, two starts of each type, cached proofs and partial failure. The four simulated launches do not count as P0 acceptance.
* In the 19.6 GiB coordinator simulation, the two installed cases ran and blocked. The clean copy was held back to prevent further pressure on the same volume. At 60 GiB, four simulated launches completed. The extra reserve for retaining a separate clean copy is a V9 staging decision. The owner master was not edited.

## Recheck independently

Every packaged file except the checksum index is covered by SHA256SUMS.txt. Linux developers can run python tests/rerun.py from the extracted folder using Python 3.12 or newer, FFmpeg and FFprobe. It stages temporary copies and exercises the portable tests. The real engine and voice integration scripts also require the original private lab files and installed environments. Keep personal run logs private. This public copy omits the detailed source inventory and redacts local workspace paths.
