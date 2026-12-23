# Zack D. Films: forensic Shorts case study

**Observation date:** 14 December 2026. **Scope:** public channel evidence, public video metadata, directly measured decoded video and audio, and independently inspected creator/contributor sources. This is an evidence snapshot, not access to the creator's private analytics or project files. The work is separate from the user's requested 300-minute audited minimum, which must be verified by Caffeinate before any claim of timed completion.

## Executive findings

1. **The production unit is a visual explanation, not a fixed editing preset.** Very high performers include continuous macro animation (Stitches), mixed live action and graphics (McFlurry), and relatively simple illustrations (Bees). A fixed high-cut-rate rule is contradicted by the samples.
2. **The channel has a repeatable professional production organization.** The creator's expired animator recruitment listing confirms contract work, 20–45-second 3D clips, rapid test turnaround, and skill across animation, cameras, lookdev, shaders and simulation. Contributor Chris Reilly documents a reusable Blender-centered workflow, while Nate Ladd independently reports creating over 100 animations for the channel. The evidence supports distributed specialized production, not a claim that every video uses exactly the same software or artist.
4. **Audio level is notably consistent in the modern measured examples.** Median short-window RMS clusters near −18 dBFS, with almost no sampled clipping. This is measured mixed decoded audio, not the source stem levels, integrated LUFS, voice identity, or a secret compressor setting.
5. **Private analytics are not derivable from popularity.** A public view count now counts starts/replays; exact stayed-to-watch, swiped-away, retention, traffic-source and engaged-view reports require legitimate owner access. Public likes and views cannot identify those variables.

## 1. Channel and sampling

| Public field | Observed value |
|---|---|
| Name / handle | Zack D. Films / @zackdfilms |
| Channel ID | UCvz84_Q0BbvZThy75mbd-Dg |
| Subscribers | 30m (rounded display) |
| Published video count | 4,365 |
| Channel cumulative views | 85,179,979,309 |
| Joined | 8 June 2021 |
| About description | A Collection of Things I Find Interesting |
| Visible off-platform routes | Patreon, merchandise |

Source: [official channel](https://www.youtube.com/@zackdfilms/shorts), [channel identity](https://www.youtube.com/channel/UCvz84_Q0BbvZThy75mbd-Dg). The site's domain redirects to the official channel. Counts change over time. The first visible Short in the Oldest sort is not necessarily the channel's first-ever upload, since deletions, privacy settings and non-Shorts are not represented.

The dataset has three deliberate cohorts: the 48 latest Shorts, the 48 most popular Shorts, and the 48 oldest currently visible Shorts. Two early videos overlap the popular sample; the total is **142 distinct IDs**, not 144 unique uploads. Exact views, likes, duration, timestamp, offered format dimensions/frame rate, keyword count, description length and caption-track count were collected from public watch-page metadata. Public player responses were checked against the requested video ID. The dataset retains displayed rounded views separately from exact values. Temporary missing fields and failed requests were retried rather than guessed.

These samples are not random samples of 4,365 uploads. Latest has age variation and one endpoint; Popular is selected on the outcome; Oldest is historical, not a record of all content previously published. Use them to falsify simplistic claims and guide experiments, not estimate the causal effect of tags or animation on the recommendation system.

## 2. Performance and historical evolution

| Metric | Oldest (48) | Popular (48) | Latest (48) |
|---|---:|---:|---:|
| Median public views | 19,152,344 | 99,937,517 | 3,914,802 |
| Median duration | 32.5 s | 30 s | 35 s |
| Median likes / public views | 5.003% | 3.165% | 3.616% |
| Offered 2160×3840 | 0 | 15 | 48 |
| Nonempty public keyword list | 30 | 2 | 0 |
| Nonempty public description | 13 | 0 | 0 |
| 30 fps delivery | 48 | 48 | 48 |

The Oldest sample spans 9 February through 20 April 2022, 48 Shorts on 42 active dates. 20 titles contain “explained” and three include a Shorts hashtag. Its first Short uses simple overhead physical demonstrations and composited portraits, rather than the modern 3D aesthetic. The older sample still has tens of millions of lifetime views. The early 2023 Bees example reached over 116m views with a maximum public format of 720×1280. Therefore complex photorealistic 3D and 4K are not necessary conditions for large reach. Modern 4K offerings do indicate an evolution in delivery quality and/or production practice.

The latest 48 videos run from 4–13 December 2026. Across complete interior dates, seven days show five uploads, and one shows four. Median interval is about two hours among the observed consecutive publications; overnight intervals are longer. Many timestamps cluster near 05:30, 07:30, 10:30, 12:30 and 14:30 in the public timestamp's UTC−08:00 clock. That is **observed scheduling**, not proof that these are optimal upload times for another channel or a creator's physical location.

### Recent performance distribution

Latest range: 1,087,008 to 27,604,526 public views. Median 3.915m, mean 5.164m. Median lifetime views per day at approximate common cutoff: 996,847. Chipotle is a clear high outlier: 27.605m public views after approximately 35.36 hours, equivalent to 18.735m lifetime views/day at that snapshot. This is not its instantaneous daily velocity. At the same time, other recent videos have very different exposure ages. Use matched 24-hour or 7-day observations in owned-channel experiments.

In the latest sample, Spearman correlation of duration with raw public views is only about 0.111 and with lifetime views/day about 0.079. Title word count with raw views is about −0.059. These are weak descriptive relationships, not proof that duration or title length never matter. The latest top outlier changes the mean much more than the median. Correlations of ratios such as likes/views are particularly vulnerable to denominator and audience-selection effects.

### Matched and contrasting examples

- **Hornbill vs Eagle:** both are bird-related rescue narratives, both about 30 seconds, with clinical/outdoor environments and high-quality 3D. Hornbill had 15.352m views, Eagle 1.087m, a 14.12× raw gap. Their ages differ substantially (234.37 h vs 37.36 h); lifetime view/day ratio is only 2.25×. Eagle has the higher like/view ratio (5.418% vs 2.610%). Neither result identifies which had the higher viewed-versus-swiped rate.
- **Chipotle vs Blocks:** approximately 27.605m vs 7.385m raw views, both recent. Age-normalized lifetime views/day ratio is about 19.12×. Yet Blocks' measured visuals are much steadier, with zero threshold large-change clusters, while Chipotle has 15. This shows that different formats can achieve meaningful reach; it does not isolate the effect of edits.
- **Stitches vs McFlurry:** 256.051m vs 167.420m views; Stitches has zero detected large-change clusters in its sampled adjacent frames, and McFlurry has six. Both are exceptionally popular despite their different visual grammar.

## 3. What the frames actually reveal

The sample measurements use real decoded playback, not thumbnail inference. A Chrome `MediaStreamTrackProcessor` captures video frames and a Web Audio analyser samples decoded audio. Image features are measured at 96×170. Contact sheets are reviewed at 36 sample times, and the numerical frame/audio data are saved locally where capture succeeded. The structured tables contain timestamps, not copied video clips or scripts.

The image features measure luminance, RGB/luminance differences, histogram distance, contrast, saturation, edges and sampled frame hashes. Large-change candidates require adjacent capture gap ≤70 ms, average luma difference ≥24 on a 0–255 scale and histogram distance ≥0.15; nearby candidates within 180 ms cluster. This detector is intentionally conservative. It can miss low-contrast edits and flag motion, effects or changes in lighting. A zero count does not mean an edit-free video.

The frame count ratio uses records divided by nominal duration×30. It is not unique-frame coverage: capture clocks, repeats and missing frames matter. Initial browser callbacks proved sparse; switching to track processing improved capture. Every sample reports gaps and duplicate-hash behavior. See `visual_audio_samples.csv` and `visual_annotations.tsv` for the precise numbers and observed sequence.

### Visual grammar: three production families

**Continuous explanation.** Stitches begins at exterior scale, then draws attention to a localized detail and moves inward before returning to the exterior. Blocks uses a persistent blue background, simple wooden geometry, a stable tabletop, arrows, labels and a hand. Gas Pumps uses a familiar object and then a cutaway with colored internal channels. These sequences demonstrate that changing scale, state or spatial relationships can convey a new idea without an abrupt edit.

**Multi-angle demonstration.** Chipotle uses recurring customer/server roles, overhead ingredient inserts, alternating points of view, and a second environment. McFlurry, an earlier hybrid, interleaves live footage, a presenter, isolated object graphics and a final demonstration. Soap uses an everyday action, recurring character, macro particle visualization, and return to the original setup. The camera and edit direct attention to meaningful details rather than merely creating motion.

**Character and emotional story.** Hornbill and Eagle establish an animal's distinctive state, introduce another environment, use close-up and full-object scales, and finish with an observable recovery outcome. Stray Cat (explicitly marked fiction) establishes an atmospheric opening, recurring characters and rooms, then shifts to darker lighting and suspense. These longer stories require character continuity and a payoff rather than a purely technical diagram.

### Composition, lighting, materials, models

Repeated patterns: isolate the focal object; use clean negative space; choose a readable silhouette; maintain color contrast; use selective highlights and false-color labels to distinguish explanatory elements. Blue/cyan backgrounds are frequent in mechanism clips, especially where warm skin, wood or machinery stands out. However, warm interiors, neutral white tabletop graphics, dark blue product scenes and more natural environments are also observed. Color is a communicative choice, not a rigid branding requirement.

The newer character work contains coherent body proportions, eye-lines, hand interactions, clothing, materials and repeated roles. Clinical sequences use gloves and equipment as spatial cues. The animal clips use readable species silhouettes and feather detail. Fiction uses indoor lighting and repeated props. Some visuals are deliberately stylized cross-sections, not photoreal reconstructions. Exact mesh IDs, topology, rig assets, shader node settings, renderer, samples, color management, texture maps and project source files were not available. Those cannot be reconstructed reliably from a final compressed render alone.

### Transitions and typography

Observed transitions include direct cuts, push-ins/pullbacks, shifts to sectional geometry, matching object orientation across scale, environment changes, and returns to the opening location. The central rule is **maintain the viewer's mental model**. Change the view if it reveals new information. Do not force a cut if an uninterrupted animation communicates it better.

The sampled titles/captions use emotional punctuation and often white, dark-outlined burned-in text. Many captions sit below the primary subject and appear in compact word groups. Some high-performing samples have no visible burned-in captions in the observed frames. Public closed-caption metadata is a separate layer from burned-in text. Exact font family, type size, timing of every word and creator captioning workflow remain unverified.

## 4. Sound and narration

The audio signal is the decoded mixed track at AudioContext sample rate 48 kHz. Analyser FFT length 2048 and approximately 20 ms sampling are used. Each numerical record includes short-window RMS and peak in dBFS, centroid and power fractions in five frequency bands. Quantiles are across sample windows, not integrated loudness measurements. Capture gaps and audio routing are recorded. A silent all-zero spectral window has no defined nonzero normalized spectrum, so its stored band vector is zeros; the average of band vectors can therefore sum to less than one. The Gas Pumps raw readback confirmed eight such windows out of 1,244, resolving a real QA failure without changing the measured data.

Recent examples show remarkably similar median RMS: Stitches −18.018, Splinters −18.158, McFlurry −18.004, Chipotle −17.959, Blocks −17.860, Eagle −17.772, Hornbill −17.896, Soap −17.643, fiction Stray Cat −18.416 dBFS. The oldest 2022 overhead example is quieter by this metric (−21.050 dBFS) with sampled peak close to full scale (−0.171 dBFS), and the 720p Bees example has median −17.455. The variation is useful as a reference range, not an exact mixing preset.

Across the sample, low-to-mid frequency power is substantial, and centroid distributions are broad. This is compatible with narration-oriented audio plus transients and other mixed material, but does not identify the voice, music track, effects library or individual stem gains. A directly accessible English automatic transcript was attempted on an official retrospective; the public caption endpoint returned an empty response. In the Bees playback attempt, the subtitle control was unavailable at initiation and no caption events were captured. Do not fabricate exact narration WPM, script text, audio library identity or word-level audiovisual synchronization. For an original production, record actual timed narration, preserve separate stems, then measure integrated LUFS/true peak and align effects/captions from those assets.

## 5. Verified production pipeline evidence

### Direct source: contributor Chris Reilly

[Portfolio page](https://supersets.chrisreillyportfolio.com/zackdfilms.php) documents his own work for the channel. He reports over 100 Shorts and over 3 billion cumulative views for those projects at the time of his portfolio; these are contributor claims, not independent accounting. His described stack includes Blender, Cascadeur for animation, BlenderKit, After Effects, EmberGen, Blender Studio Flamenco, custom Python syncing and template-based finishing/export. He describes reusable base scene/compositing/editing templates, character animation, custom modeling, motion capture/retargeting and physical effects. His stated creative concern is the opening 1–2 seconds and sustaining attention for roughly 30–60 seconds.

### Direct source: channel recruiting

[Expired ArtStation role](https://www.artstation.com/jobs/Br8v) seeks multiple experienced contract 3D animators working with producers, with 20–45-second clips and fast turnaround. It requests character animation, camera work, look development, shader effects, and simulation competence, and lists Blender proficiency as advantageous. It mentions a one-day high-standard test and flat project rates, but no actual rate. This corroborates a scalable network of artists and rapid execution requirements. It does **not** prove that each video is made in one day or that the test duration equals final production time.

### Independent contributor: Nate Ladd

[Portfolio](https://www.nateladd.art/3d-animation) reports creating over 100 animated Shorts for the channel across many themes/styles and over a billion cumulative views. The same portfolio discusses Blender compositing on a separate project; that separate statement cannot be generalized to all Zack D. Films projects. The relevant claim supports a multi-artist production approach.

Together these sources explain how high output can coexist with detailed visuals: reusable infrastructure, specialized assets and skills, multiple producers/artists, and high-throughput review. A practical independent pipeline is given in `production_playbook.md`. It proposes original scenes, not copying models or scripts. Exact render-farm size, GPU/CPU, artist count, revenue, contracts and per-video costs are unknown.

## 6. Packaging and distribution

The recent catalog is remarkably consistent in vertical aspect ratio and frame rate: 2160×3840 at 30 fps maximum delivery for all 48 latest. Earlier popular examples vary among 720×1280, 1080×1920, 1296×2304 and 2160×3840; all sampled public maxima are 30 fps. Actual decoded browser resolution may be lower than the advertised maximum. Public response formats include H.264, VP9 and AV1 video, and AAC/Opus audio in inspected examples. These are platform delivery encodings, not proof of the creator's master codec.

Public captions and audio tracks indicate a multilingual distribution layer. Four videos were inspected in more detail: Chipotle exposed 21 automatic caption tracks but only English original audio label in its response; Hornbill and Stray Cat each exposed 21 automatic caption tracks and 21 audio labels including English original; McFlurry exposed one English automatic caption track yet 12 audio labels. This demonstrates why caption count cannot proxy the number of dubbed audio tracks or languages of actual viewers. The generation method of each audio track, quality, performance by language and audience geography were not independently verified.

Title packaging in recent uploads uses recognizable “How” and “Why” questions, with concrete objects and emotional emojis. The 96 latest+popular titles each include emoji, but this common property cannot explain differences in view counts within that sample. The Oldest sample has several titles without emoji; many use stronger capitalization or “EXPLAINED.” No current tag hack is supported by the metadata.

## 7. Exact swipe-away rate: what can and cannot be recovered

[YouTube Shorts analytics help](https://support.google.com/youtube/answer/12942217?hl=en&co=YOUTUBE._YTVideoType%3Dshorts) describes shown-in-feed and viewed-versus-swiped behavior in Studio. [Analytics API reports](https://developers.google.com/youtube/analytics/reference/reports/query) require authorized channel/content-owner access. [Metrics documentation](https://developers.google.com/youtube/analytics/metrics) defines engaged views, average view percentage and other measures. The [public Videos resource](https://developers.google.com/youtube/data/reference/rest/v3/videos) does not provide competitor retention or swipe-away reports.

Since 31 March 2025, public Shorts views count starts and replays without minimum watch time; the former measure is retained as engaged views in Analytics ([official help](https://support.google.com/youtube/answer/10059070?hl=en)). Thus a public view count of 10m could be consistent with many combinations of exposure, starts, replays, engagement and retention. Without the corresponding Studio denominator and user-level behavior, no unique swipe-away rate follows. Even a high like/view ratio cannot resolve this.

An actual owner-authorized export should include shown in feed, stayed to watch, engaged views, duration and percentage viewed, retention curve, traffic source, shares, returning viewers, subscriber conversion and timestamps. Match date windows and definitions. If a third-party site gives competitor swipe-away rates, ask for its authorized data source and method before treating the numbers as evidence. No third-party private metric was verified in this investigation.

## 8. Practical breakthrough and experiments

The evidence supports a **visual causal communication engine** rather than a universal flashy editing recipe. The repeatable process is: find a recognizable object or emotionally legible problem; establish it in the first seconds; direct attention to the missing explanation; make the mechanism or state change visible; preserve continuity; return to the question with a concrete payoff. Choose the appropriate production family and reuse only infrastructure and licensed original assets.

The most valuable tests for an independent channel are matched first-frame treatments, clear versus cluttered staging, continuous versus edited explanatory motion, caption placement and narration clarity, and duration appropriate to actual informational density. Compare real owner analytics at fixed exposure windows, record failure examples as well as winners, and control topic/publishing-time confounding. Avoid copying the creator's identity, exact scripts, sound design files or artwork. See `production_playbook.md` for a complete original workflow, suggested render/audio starting values, storyboard and measurable quality gate.

## 9. Evidence package and unresolved items

- `catalog_enriched.csv`: 96 latest/popular rows, exact public metrics and calculated fields.
- `oldest_cohort.tsv`: 48 chronological historical rows; two duplicates against the popular sample intentionally retained within cohort.
- `catalog_topic_coded.csv`: title-based single-label grouping for exploratory comparisons, not content-level ground truth.
- `catalog_statistics.json`, `oldest_statistics.json`, `topic_statistics.json`, `comparisons.json`: reproducible cohort summaries.
- `visual_audio_samples.csv`, `visual_annotations.tsv`, `localization_samples.tsv`: direct numeric and visual observations.
- `sources.tsv`: source register with claims and qualifications.
- `task_ledger.csv`, `qa_summary.json`, `validate_and_compare.py`: acceptance ledger, assertions, observed and unavailable items. Row validations are independent data checks, not hundreds of separately rendered videos.
- `production_playbook.md`: original engineering and experimentation specification.
- Raw numeric captures were downloaded to the user's Chrome Downloads folder with names `ZDF_OPERATION_20261214_<video_id>_measurements.json`; the first dense Splinters raw file was not saved, so its summary is retained instead. Raw file download verification is distinguished from local artifact contents.

Private competitor analytics, exact project assets and render settings, individual source audio stems, the full timed narration transcript, and actual cost/revenue cannot be confirmed from the collected public evidence. Caffeinate's audit determines the time criterion separately; a passing data QA result cannot substitute for 300 minutes of accepted productive coverage.

## 12. Full visible Shorts corpus and publishing history

A later pass traversed the channel’s Oldest-sort list through normal continuation scrolling, until no continuation element remained. This yielded 4,323 distinct public Shorts, each with a valid eleven-character video ID, visible title and displayed views. Every member of the original three 48-video cohorts was present. The complete 326,278-byte CSV was exported to the user's Downloads and independently read back using a local file input: 4,324 lines including the header, SHA-256 `1a850ee6d235a6ab59b8179540a9d77b2bc005e6fdea4e4cf85cee21dcf0df83` matched. The raw corpus file is `ZDF_OPERATION_20261214_FULL_PUBLIC_SHORTS.csv` on the user's computer. `full_corpus_statistics.json` in this report package preserves its verified summary, chronological bins, year grouping and integrity result. These are rounded displayed counts; they are not exact counts for every video, a complete history including removed videos, or a claim that every actual lifetime view count exceeds exactly one million.

| Rounded displayed views | Shorts |
|---|---:|
| 1m–<5m | 334 |
| 5m–<10m | 1,080 |
| 10m–<25m | 1,877 |
| 25m–<50m | 764 |
| 50m–<100m | 244 |
| 100m+ | 24 |

Total displayed views are about 83.602 billion; median 14 million, p10 5.5 million, p90 40 million, maximum 256 million. This approximate sum should not be subtracted from the exact channel cumulative view count as if both used identical definitions or snapshot precision. It is a useful coverage check, not an accounting reconciliation.

The full corpus uses emojis in 4,316 titles (99.84%), “How” as the first word in 1,235, “Why” in 500, “What” in 218, and a literal question mark in 459. Only four titles contain a hashtag, all within the earliest visible year. Median title length is six words. The most common first emoji is 🤔 (968), followed by 😮 (831), 😨 (706) and 😱 (441). These describe packaging conventions; the first emoji is not a validated emotion label.

Publication years were inferred by checking public timestamps at 30 chronological anchor ranks and binary-searching the Jan 1 boundaries; both adjacent ranks were verified for all four year changes. Counts assume the channel's Oldest list is chronologically sorted, as supported by the anchor checks. All year populations sum to 4,323; all title counts and rounded view totals reconcile to the full corpus. Dates use the public source timestamp's displayed calendar date, not a claim about the producer's location.

| Year | Currently visible Shorts | Median rounded lifetime views | Titles with “explained” | Titles beginning “How” | Median words |
|---|---:|---:|---:|---:|---:|
| 2022 (from Feb 9) | 184 | 12m | 95 | 1 | 6 |
| 2023 | 280 | 18m | 40 | 31 | 6 |
| 2024 | 740 | 21m | 52 | 294 | 5 |
| 2025 | 1,476 | 15m | 18 | 367 | 6 |
| 2026 (through Dec 13) | 1,643 | 10m | 3 | 542 | 7 |

The annual cohort patterns are confounded by exposure age, the March 2025 public view-definition change, evolving topic mix, survivorship, distribution and platform growth. The title style changed substantially, but neither growth nor lower lifetime medians in newer cohorts establish a causal effect. Production volume increased from roughly half a visible upload per active calendar day in 2022's observed window to about 4.7 per calendar day in 2026. One public contributor claims a particular project took four weeks and used supplied character models, BlenderKit assets, a procedural crowd addon and a mandatory style guide. The contributor names Cycles and occasional Unreal Engine use; this is a self-reported project account, not independently verified universal renderer settings. Their linked published Short was verified in the full catalog. [Source](https://www.reddit.com/r/blender/comments/1ufn5pp/breakdown_of_my_first_3d_animation_project_for/). The existence of concurrent production and reusable assets is a much stronger explanation of throughput than attempting to build every model and shot from scratch. Do not convert one project's duration into an estimated headcount.

## 13. Temporal structure and robustness checks

Fifteen saved raw measurement files were independently reopened locally. All frame and audio record counts matched their corresponding summary records. No decreasing timestamp was found in either stream. All nonzero normalized spectral vectors summed to one within tolerance; all-zero windows were counted separately. This readback establishes raw-record integrity, not perfect frame capture or source audio provenance.

Opening (0–1s), early (1–3s), setup (3–5s), body (5s to one second before end), and ending (last second) features were measured. Across these fifteen samples:

- 11/15 have greater median adjacent-frame luminance change in the first second than the body.
- 13/15 have greater median RMS in the first second than the body; median across the sample is −16.473 dBFS opening versus −17.808 dBFS body.
- 14/15 have lower median RMS in the last second than the body; median across clips is −24.793 dBFS in the last second.
- 10/15 have no strict large-change candidate in the first three seconds, despite substantial opening motion in some clips.
- The strongest absolute zero-lag correlation of 100ms-binned visual change and positive audio-RMS rise is only 0.087. None of the descriptive circular-shift comparisons yields a value below 0.05 (minimum 0.1585). This is not a test of semantic alignment of speech, captions or individual effects; audio is mixed, the signal feature is crude and the null is exploratory. The result does not support a universal rule that every visual cut must coincide with an audio amplitude peak.

A threshold-sensitivity grid tests luminance difference 12, 18, 24, 30 and 36 against histogram distances 0.10, 0.15 and 0.20, with candidate clustering within 180 ms. For Stitches, Blocks and Gas Pumps, candidate count remains zero even at the lower luminance threshold with histogram distance 0.15. For Hornbill the count changes from 15 at threshold 12 to 10 at 24 and one at 36. This demonstrates the danger of presenting automated large-change counts as ground-truth cuts. See `temporal_analysis.tsv` and `temporal_summary.json`; the full local JSON contains all threshold combinations and candidate times.

The practical takeaway is a stronger opening visual/audio emphasis followed by clear explanation, not an instruction to insert an arbitrary number of edits or inflate loudness. Use original stems, actual word timings and controlled retention experiments to refine the workflow.
