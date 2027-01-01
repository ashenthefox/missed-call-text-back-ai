# Manual prismatic interior rearview mirror — primary-source notes

Original schematic, no exact commercial design, measurements, patent figures, vehicle logos or external media copied.

- Donnelly US5327288A, 1994: glass/plastic transparent wedge with nonparallel surfaces 92/94, reflective metal rear face; actuator toggles case and glass about pivot axle when lever pivots. https://patents.google.com/patent/US5327288
- Ford US3542455A, 1970, background discussion of conventional **interior** mirrors (not the outside mirror invention itself): one mirrored prism face for day, plain glass surface near 4% reflectance for night, strong rear path directed away from occupant. https://patents.google.com/patent/US3542455A/en
- Toyota owner's digital manual, 2025 GR Corolla, distinguishes manual lever from auto anti-glare, warns not to adjust driving mirror while driving, explains lever reduces rear headlight reflection. https://www.toyota.com/owners/warranty-owners-manuals/digital/article/gr-corolla/2025/om12s98u/ch03se040402/ . Pinned Toyota PDF result was indexed but direct open unavailable in search; separate official manual corroborates. Parked stationary schematic only.
- Numerical illustration n=1.52, wedge=3°, day tilt approximately −4.563°, night tilt=0°, not universal dimensions. Front Fresnel reflection approximately4.26% at selected angles. Actual rear coating throughput varies; bright ray direction and relative intensity are explanatory. No automatic electronic dimming or guarantee of glare removal. Two visible reflection paths are the first-order front and primary rear paths; weaker higher-order paths are not exhaustively illustrated.

Pinned contract and original independent JS ray trace exact Git blob bytes at commit c11562058cc6f02ca7833d420c42b3e1a9efac98. Independently reran 401 states; two floating results differ only by ≤1.78e−15 degrees across runtimes, all geometry gates pass.
