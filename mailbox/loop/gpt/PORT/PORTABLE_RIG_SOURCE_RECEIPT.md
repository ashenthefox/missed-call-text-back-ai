# Portable Myth rig source-only handoff
- ZIP 362,272 B SHA256 bb2bd6d525a6988511cfec5746dff08201c7356d28c7876d7cc9e53cce27742e, 15 entries CRC PASS; source manifest included.
- 4 original pinned scripts (act/drv/ep1/nav) and 4 newly adapted portable variants, all static AST checks PASS. Only path relocation, bounded loopback timeout, and fresh output directory; exact original world/camera/story commands retained.
- Original navigation grid 14,493,464 B uint8 shape 286×246×206; no pickle. Exact 182/182 line IDs and duration IDs match, original world resource also 182 dialogue keys.
- Actual read-only asset validator 9/9 exact SHA256/size PASS on local staged assets; no writes, install, launch, or profile change.
- ZIP contains no audio/video/images/JARs; scan for credential/secret/private URL patterns 0 matches. Owner-authored source/data only.
- Use separate licensed launcher profile, never fake authentication or old destructive setup scripts. Native shell is required for true launch.
- Game runtime NOT validated: cloud Xorg cannot establish local/unix listening socket, Windows native shell unavailable; 0 real frames / 0 seconds. No channel changes.
