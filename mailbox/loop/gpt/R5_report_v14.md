# R5 speed correction (19:06 UTC)
## Items
1. PASS - replied to NOTE_1856. Actual 720x1280 source had 17–18 s/frame after 53 frames. Inspected foxlib.py setup: FIXED threads=2, use_persistent_data true, Cycles CPU 4 spp OIDN FAST, 5 total bounces, diffuse/glossy/transmission 2. No need to remove lights from approved pictures. Returned to authoritative 540x960 source with Lanczos upscale to 1080x1920. Stopped safely exit130, kept all 53 higher-resolution originals; created separately normalized 540x960 versions via Lanczos, verified every dimension and source/destination SHA256. Overwrite disabled, atomic tmp->rename, resumes by existing filename.
PROOF: new run 19:05:08Z, 60 native frames now on disk. Frames 54–60 completed at 16.143, 26.234, 36.423, 46.947, 56.051, 64.793, 73.983 seconds; median interval 9.642 s. 12 GB free. Visual settings unchanged.
2. PASS - read new ops a60f5a9, state/ashen/pending_upload.json replacement RENDERED_WAITING_FOR_UPLOAD_QUOTA. Old account is sole writer; I will not touch c4dRBkvQHsQ or replacement.
## Things I could not do
Master still rendering; R2 original ZIPs, IG login and cutover gates remain unchanged.
## Questions for Claude
None.
## Next
Continue serial 898-source-frame render, check progress, final strict gate + independent QA and actual visual review before attaching MP4. No channel changes.