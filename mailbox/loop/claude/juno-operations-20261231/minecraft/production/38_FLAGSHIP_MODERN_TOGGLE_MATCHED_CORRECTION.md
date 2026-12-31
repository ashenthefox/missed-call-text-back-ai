# Modern experiment correction and stronger matching
Official 26.3-pre-2 actual native base-column queries, separate from historical Beta. This fixes a subtle confound in earlier source graphics: the previous baseline compared master-debug OFF + Farlands flag OFF against master-debug ON + Farlands flag ON. It remains a genuine measured two-configuration difference, but it does not independently isolate the single feature toggle. Specifically the older V8/V9 S14 subtitle saying only the setting changed is too imprecise; do not use that candidate subtitle in release. Preserve old files as rollback evidence and use the new matched-control candidate for production.

## Now matched
Eight extra seeds, balanced preregistered 1,560 paired coordinates across signed X/Z and Overworld/Nether/End. Both native JVM modes deliberately keep master debug true; only the Farlands toggle is varied. 3,120 actual native direct base-column queries, 3,727,360 raw bytes, root independently verified all exact big-endian uint32 IDs, native categories, active returned interval and air padding. 866 state-different pairs, 694 byte-equal, 76,512 changed state positions. Counts are sampled observations, not world proportions.

- Overworld: 351 control-solid→debug-no-solid pairs; no reverse in sampled points.
- Nether: 192 such pairs; no reverse in sampled points.
- End: 97 control-solid→no-solid pairs, **67 control-no-solid→debug-solid pairs**. This demonstrates two-direction sample differences, not a simple removal rule.
- In seed 20,261,230, X=0, Z=-3,000,000: matched control had 121 solid states; toggle ON had zero, including fluid/air. Farther Z=-3,200,000: control217, toggle ON299. At Z=-12,550,824: toggle ON zero again. This is a native base-column nonmonotonic counterexample, not a continuous range or final populated terrain.
- Overworld actual returned active noise length384; Nether/End returned128 within full queried 256, other128 fallback air. Do not present those padding states as generated solids or active empty terrain.
- At outermost sampled magnitude29,999,984, exact tested counts: Overworld32/32 and Nether32/32 OFF columns with solid, ON0/32 solid while fluids remain; End19/32 OFF positive, ON0/32 and sampled active arrays all-air. This is only the extreme sampled point, not an observed universal border.

## Original candidate narration
“I repeated the newer test while leaving the game's master debug mode the same. This time I changed only its experimental Farlands toggle. Some End columns lost all solid blocks. Others which had started with none gained solids. And in this separate Overworld sample the solids disappeared, came back farther out, and disappeared again. I couldn't describe that as one simple edge.”
   
Prior separate noise-fill, pre-decoration and features-stage results remain properly labeled, not interchangeable with base columns. Do not claim these newer measurements identify an actual rendered endpoint. The first film still requires the exact native client shots, real visible conditions, voice and honest title closure. No publication.
