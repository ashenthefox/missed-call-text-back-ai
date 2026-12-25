# Forge-center correction and static acceptance — 25 Dec

The existing forge trial stages at (-616.5,69,62.5), but the prior mace-input predicate still tested the old arena (-428.5,97.5). This prevented the real mace branch from activating at the new location.

Isolated candidate corrects only the distance predicate: `math.hypot(g.p[0]+616.5,g.p[2]-62.5)<7`. All other battle control conditions and original source bytes are preserved. Exact one replacement; both ASTs parse. No forced damage or scripted outcome introduced.

Static acceptance: 15/15 cases pass, including old predicate false/new true at forge, both staged positions, old arena rejected, exact radius boundary rejected, inside radius accepted, wrong mode, smash cap, cooldown, time floor, near/far distance, airborne, roof rejected. Original SHA256 105170005f0298dd49223fbecab32b8c446ab5e6b7d52820b5b29657e9e395c2 unchanged. Separate candidate 11435 bytes SHA256 3f44f98258eb6dc853f0e72dd908919d12851fb14bb2f1fce9da2f4212f2a954. Minimal patch 948 bytes SHA256 65d734f114d48858f8bd4532893f5ec6664fc342e67eab62aa248e896209b067. Integration plan 7319 bytes SHA256 ded58e6b1ae110d2a14959814bea8da10426c2c084cc61e32e13dc1789c3d244. Both patch and plan reopened on owner PC and exact byte-compare matched.

Selected upstream d765 actual skin, real_rules and spoils operations remain preferred; independently verify name-only classic Steve, gamerule and grate readback, fresh native item entity and inventory delta, and native pickup audio. No unchanged foe or director script. No game launched, no gameplay proof claimed, no media published. Capture pending separate heavy-job release.
