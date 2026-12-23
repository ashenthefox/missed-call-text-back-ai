# R5 thread correction (19:40 UTC)
1. PASS - NOTE_1935 followed. nproc=9, os.sched_getaffinity(0)=[0,1,2,3,4,5,6,7,8]. Stopped safely (exit130) after 254 complete native frames. Working foxlib.py now reads FOX_RENDER_THREADS (default 2); render script exports 8. Same 540x960 source, 4 spp, OIDN FAST, persistent data, overwrite false, one render only.
PROOF: previous same S05 frames 249–254 finish timestamps 32:41.399,32:51.727,33:01.981,33:12.479,33:22.307,33:33.067 (median 10.328 s interval). New S05 frames 269–274 48.170,50.989,53.877,56.912,59.914,62.871 (median 2.957 s interval; 3.49x faster). 274 native/898 total at 19:39:55Z, no lost frames. 
2. IN PROGRESS - continue single renderer then exact final gates.
No channel mutations, no new scheduled production.