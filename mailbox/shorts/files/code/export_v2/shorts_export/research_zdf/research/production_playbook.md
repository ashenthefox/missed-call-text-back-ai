# Original 3D Shorts production playbook

**Purpose:** reproduce the useful communication principles observed in the audit, not any creator's exact scripts, likeness, music, graphics or proprietary assets. Recommendations are engineering starting points and experiment designs, not claims about Zack D. Films' private production settings.

## 1. Choose the visual question before writing the words

Create a brief with a one-sentence question, one focal object, one invisible mechanism, and one observable payoff. Good topics pass four tests: the viewer recognizes the object quickly; the missing explanation creates an information gap; the mechanism is genuinely visual; the answer can be shown rather than merely asserted. A safety/health claim needs authoritative source review; an invented story needs an explicit fiction label. Reject a topic if its visual treatment depends on unlicensed assets or unverified claims.

Score each original concept from 0–3 on recognizability, novelty, visual explainability, emotional relevance, source quality and production feasibility. An initial internal gate is at least 13/18 plus a nonzero source score. This is a prioritization heuristic, not a measured platform threshold. Keep the rejected ideas and reason codes so the team learns from failures as well as successes.

## 2. Three distinct visual formats

| Format | Use | Camera/edit grammar | Example from the audit |
|---|---|---|---|
| Continuous mechanism | Mechanical/physical/anatomical explanation | Establish object, move closer, reveal hidden structures, selectively highlight, pull back | Blocks, Gas Pumps, Stitches |
| Multi-angle process | Several discrete actions or environments | Alternate context, hand/object detail, reaction, intermediate state, next location | Chipotle, Hornbill, Soap |
| Character-driven story | Fiction or documented human/animal story | Establish character identity, recurring object/environment, escalation, meaningful reversal | Stray Cat; animal rescue videos |

There is no compulsory cut-every-second rule. Maintain **causal information density**, not maximum pixel change. Continuous movement can be preferable when cuts would destroy spatial understanding. A reaction shot is useful only if it changes what the viewer understands or feels.

## 3. Original 30-second example: why suction cups hold

Original script concept (not a source transcript): a cup pressed against smooth glass traps a smaller amount of air under its flexible lip. As the cup rebounds slightly, the internal pressure drops. The higher pressure outside pushes the cup toward the glass; if air leaks beneath the lip, the difference disappears and it releases. The mechanism is pressure difference and seal integrity, not a mysterious pulling force. Confirm factual details from a reliable physics source before publishing.

| Beat | Time | Visual objective | Audio objective |
|---|---:|---|---|
| A | 0–2 s | Show a recognizable cup against glass, with a hanging lightweight object | Direct question, no introductory logo |
| B | 2–6 s | Side view, cup deforms against surface | Name the action before revealing cause |
| C | 6–12 s | Sectioned cup, show internal volume changing; restrained arrows | Explain what changes and why |
| D | 12–19 s | Contrasting arrows show the net pressure difference | Emphasize mechanism with a brief pause |
| E | 19–25 s | A visible leak path opens, pressure equalizes | Explain the failure condition |
| F | 25–30 s | Return to the real object and show release | Close the question; do not add a lengthy CTA |

This storyboard is a testable original design, not a claim that the reference creator uses this script or timing.

## 4. 3D project architecture

Use reusable scene templates with separate collections for `CAMERA`, `LIGHT`, `ENV`, `HERO`, `CHARACTERS`, `PROPS`, `CUTAWAYS`, `FX`, `LABELS`, and `REFERENCE`. Use logical asset IDs and versioned files; do not hardcode absolute paths. Each asset manifest records source, license, version, units, topology/rig details, texture resolution and modifications. A release must fail if an unlicensed or missing asset is present.

Recommended baseline: vertical 9:16 framing, 30 fps, 1080×1920 previews and 2160×3840 optional final. The sampled channel's 4K public delivery is a ceiling observation, not proof of native render resolution. On modest hardware, use 540×960 draft previews, 1K/2K textures where sufficient, proxy characters, linked instances, and view-dependent mesh/particle detail. Prefer a stable 1080p finished render over a poorly lit 4K one.

**Camera:** start with a 35–65 mm equivalent field of view for an environment, 65–100 mm for a readable macro; use orthographic/near-orthographic side views for comparative diagrams. Treat these as starting values. Maintain subject screen position across adjacent explanatory shots; use matching orientation to prevent accidental mental remapping. Set near/far clips, depth of field and focal distances intentionally. Avoid focus blur hiding the mechanism.

**Geometry:** make a low-complexity silhouette first. Build specific internal geometry only when it appears on camera. Use a duplicate cutaway model, material mask or animated section object with deliberate cross-section material. Check intersections, nonmanifold edges, normals, and object scales; do not reveal impossible interiors. Label an illustrative reconstruction if exact anatomy or engineering geometry is simplified.

**Materials:** distinguish material identities with color, roughness, metalness, scale-appropriate normal detail, and thickness. Warm skin or wood against cool blue/cyan improves contrast in many observed examples but is not universal. Use a small purposeful palette. Maintain consistent lighting and exposure across shots; do not mistake a reference's blue background for evidence of a specific HDRI or renderer.

**Characters:** use rigged licensed or self-built characters, normalized skeleton naming, motion retargeting and hand IK. Validate foot contact, joint constraints, motion continuity, gaze and grip. Use close-ups of hands only if hand-object contact survives frame-by-frame inspection. Reuse a character as a role cue, not a substitute for good acting. Do not copy a real creator's recognizable likeness without permission.

**Animation:** block with stepped key poses, then spline interpolation, refine anticipation and follow-through only where they improve comprehension. Use meaningful velocity curves, avoid unwanted camera wobble, and limit fast camera moves that impair readability. Cache simulations deterministically; bake approved motion and store seeds. Use a simple diagram animation instead of expensive physical simulation when the pedagogical purpose is equivalent. Avoid unnecessary realism for internal microscopic visualizations; clear symbolic color coding may communicate better.

**Effects:** separate smoke, water, sparks, particles and highlight passes from base shading. Use geometric or shader-based FX when they suffice; reserve heavy volumetrics or simulations for genuinely necessary shots. Avoid bright effects obscuring the hero object. The contributor portfolio confirms use of EmberGen and other tools for particular work, not every clip.

## 5. Audio workflow

Write and fact-check the narration before animation blocking. Record or synthesize an original licensed voice; do not clone a creator's voice. Aim for an initial 140–180 words/minute experiment, then tune to comprehension and language. This is a proposed range, not a measured competitor WPM. A 30-second clip at 150 WPM has roughly 75 words. Remove redundant explanatory clauses and leave short pauses at important visual changes.

Keep narration, music, ambience, and synchronized action effects on separate tracks. Use noise reduction only if needed, gentle EQ, controlled compression, and a limiter; audition on phone speakers, earbuds and mono. The measured recent samples cluster near −18 dBFS median short-window RMS; that is **not** LUFS and must not be directly copied as a music fader level. Measure integrated loudness and true peak from the exported original mix (e.g. FFmpeg `ebur128=peak=true` or equivalent). As initial delivery experiments, test −16 and −14 LUFS integrated with true peak ≤−1 dBTP, then evaluate intelligibility and platform playback. These are proposed targets, not observed Zack D. Films integrated loudness.

Use short effects to punctuate state changes, and keep the primary explanation intelligible during them. Do not assume every transition needs a whoosh. Compare original versions with and without nonessential music. For caption timing, align the actual words to narration; use short readable groups and high-contrast type. Keep important content clear of Shorts interface overlays. Sample captions in the audit were white/outlined and usually in the lower-middle, but one strong medical example showed no burned-in text in sampled frames. Test both caption strategies.

## 6. Render and editing pipeline

1. Brief and factual source sheet → one approved question and payoff.
2. Original script and narration scratch track → timed shot list.
3. Asset selection and legal manifest → reusable environment/character/object files.
4. Low-resolution storyboard and animatic → check first two seconds and all causal beats.
5. Blocking and layout → camera, silhouette, scale, object/character continuity.
6. Lookdev and lighting → approval at representative frames, then motion polish.
7. Cache simulation, render draft sequence, review at phone size.
8. Render final shots as image sequences or high-quality intermediates, with frame manifest and recoverable missing-frame jobs.
9. Edit against final narration; captions, sound design, mix, QC.
10. Export, decode test, metadata check, publish only after approval.

A render farm is optional. The actual contributor documented Flamenco, custom Python syncing, After Effects templates and Adobe Media Encoder. An independent free workflow can instead use Blender with its render queue and FFmpeg or a local NLE. Choose based on performance and actual shot needs. Use deterministic render output folders and per-shot manifests; keep render settings versioned. Do not invent exact reference render engines, samples, GPU usage, color management or scene files.

## 7. Quality gate (each original upload)

- **Story:** one unambiguous premise, one primary payoff, no delayed opening logo, no false promise, fact-check complete.
- **First frame:** focal subject obvious in grayscale and at small phone size; no important content hidden by interface.
- **Spatial continuity:** mechanism can be followed with sound muted; before/after states make sense; no accidental axis reversal.
- **Visual correctness:** appropriate materials and geometry; no obvious intersection, floating prop, rig failure, incorrect simulation or camera clipping.
- **Motion:** frame timing and interpolation stable; no missing animation or accidental still sections; each shot has a purposeful informational change.
- **Text:** readable and correctly synchronized; no inaccessible color-only encoding; proper safe area and spelling.
- **Audio:** intelligible narration, no clipped samples or unacceptable true peak, music/effects do not obscure words, mono compatible.
- **Technical:** 9:16, intended resolution, 30 fps constant rate, no decode errors, expected duration, correct audio track and final frame.
- **Rights:** valid license for every model, texture, sound, music, image and voice.
- **Evidence:** keep source links, asset manifest, narration, scene versions, test output, and analytics snapshots.

## 8. Experiment design and channel analytics

Use actual owned-channel Studio exports, never fabricated competitor swipe metrics. Record `video_id`, topic/format, publishing UTC time, duration, opening type, first meaningful visual change, caption mode, narration rate, final integrated loudness, total render time and cost, and exposure checkpoints at 1h, 6h, 24h, 72h and 7d.

Primary outcomes: stayed-to-watch percentage and engaged views, with average view duration/percentage and retention curve. Secondary: raw views, likes per engaged view where available, shares, subscribers gained, traffic source, returning viewers and production time. Keep denominators explicit. Since 31 March 2025, Shorts public views count starts and replays without a minimum watch time; raw views cannot be used as a direct engaged-view proxy.

Example staged tests using original distinct topics and matched topic difficulty: compare a first-frame close-up against a context-first opening; continuous camera versus several coherent cuts; concise captions against no burned-in captions; 25–35 s versus 45–60 s when both explain the same amount; a dramatic sound accent versus none. Use blocked randomization by topic class and posting slot, keep the rest of the pipeline stable, and report confidence intervals rather than declaring a winner after one upload. Do not upload duplicate spam for the sake of A/B testing. Start with a pilot and estimate variability before formal sample size planning.

For an owned channel, an observed stayed-to-watch rate of 70% with 1,000 qualifying opportunities has approximate independent-binomial standard error 1.45 percentage points; at 10,000, about 0.46. Actual platform data may be clustered, repeated, nonrandom or use different denominators, so do not use that approximation as definitive significance. Match exposure windows, avoid peeking/stopping early, and use a holdout set of future videos to test whether a rule generalizes.

## 9. Operating principle

The repeatable advantage is a system that turns a research-backed idea into a visually clear causal explanation with few needless production steps. The creator's observed variation shows that both simple diagrams and complex stories can work; the choice depends on the topic. Build your own assets, voice, topics and visual identity. Keep measurements and QA in the pipeline rather than chasing a supposedly universal cut rate, emoji formula or secret tag list.
