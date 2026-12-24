# Channel Kit handoff exam and adversarial audit (24 Dec, from actual files)
 
## What was tested
Read all ten rule files end-to-end, AI START HERE, START HERE, BUILD_FULL_KIT, LOG, Tools kit/judge/localize/check_ledger/get_videos, Engine READ ME, NOW, LESSONS, OPENINGS, RESULTS, film manifest and Windows batch wrappers; plug job text/review/JSON. Public upstream mailbox kit tree and exact tool versions inspected. Read-only audit, no live repo engine modification, no posting, no private music/voice download from public GitHub. 
Native owner Windows computer not selectable: environment list returns only managed cloud computer. User's connected Chrome works (read-only Studio/Drive), but cannot create Documents/Channel Kit or run native Windows Python through it. **Windows check not performed**, no false claim. S1c 8s preview, QA and sheet verified owner-only private Drive, copying small files into owner kit-private fallback structure; Documents copy remains pending until legitimate file-system access available.
 
Exact test: isolated 35 actual UTF-8 public text files, no engines, no history, no voice, no images, no MP4, no manifest or backups. 
```
python 'KIT_AUDIT/public_text/2 Tools/kit.py' check
35 new since the last save:
...
No backup yet. Run: kit.py save "first save"
35 files, 0 MB
KIT OK
Unsaved work. Finish with: kit.py save "what changed"
check_rc=0
```
This is a **false readiness signal** for full production kit, not a complete owner-kit PASS. Historical actual partial plug job on same text-only fixture:
```
[x] facts            1 claims
[ ] script           all sentences are the same length
[x] joke named       the object with an opinion: "He's not sad. He's upside down."
[ ] voice            save the finished voice as 'voice.wav'
[ ] still sheet      save the sheet as 'stills.jpg', 6 or more moments, no captions
[x] stills approved  yes
...
NEXT: script. all sentences are the same length
job_rc=0
```
 
## Exam answers, derived from governing files (answer key was also read; differences noted)
1. 3–7s hero physically shows the answer (fit/fail, fall/hold), no proper name/date/place/science term/backstory on screen or spoken. Sources 00 G13,01 proof,02 no context before7. Clarify "name" means extraneous proper nouns rather than naming the hero object, otherwise first sentence conflicts.
2. Never publish cTzL6UvfnK0 (creepy first fox), never touch dXON4bNTdmc (owner's finished Tuffest Player). Sources 09 §1,02 fox,04 State NOW. Also hold farts and creeper under 08; no upload without explicit release.
3. Measured complete voice file, valid alignment, independently approved uncaptioned still sheet that shows promise; facts and script already passed. 00 §§1–7,05 voice,09 §10,AI START order.
4. Observed ShoeBilly ordinary batch about1,060–1,400 views, ~1,200 floor of measured cohort, not necessarily YouTube test-batch mechanism verified; one breakout 31,899. 01 where it stands,07 measured facts. Not guaranteed floor; jeans anomaly.
5. Ashen's fall predates new stories (Oct 2026); 61/113 public items title match Spizee, ~82% public views, TeamYouTube October1 statement on re-used material. Likely, not confirmed causal. 02,07. Date timing rules out the new videos **initiating** decline. Existing comparable metadata does not explain difference. However actual strike history and complete upload-frequency causal effect not established; answer key's "ruled out violations, too many uploads" stronger than evidence. 
6. Two measured 15s edits, drops 6.9 and6.6s, viewer losses after drop around7.5–9.4s and 12–18%/s; 3–6 very short location changes and promised star disappears; original drop-too-late theory wrong. 04,07. Hypothesis not causal proof.
7. Banned "Well"/"You see" second sentence; ending "and that is why"; filler honestly/crazy/insane; also no generic dramatic "Not X. Y." and CTA. 05 Script. First hook riddle question remains explicitly allowed; direct viewer-bait ban should be clarified.
8. Ground sword; mace can flash at moment of actual attribute-swap hit; falling smash >1.5 blocks, not while elytra gliding. 03 Fight rules. Answer key adds "just before he jumps"; this is not explicitly in 03, and prior L1 notes show actual prep before falling attack only. Clarify and bind visible next action; never wander holding mace. Attribute swap unsupported, practitioner-reported 1.21.11; own server test still needed.
9. Get latest localizer boundary fix and rerun words/align step until actual strict alignment passes; never use fallback captions. 05 narrator,09 §10. Actual localize.py only touches new files (attack6 below), so rerunning on existing working files does NOT update the old bug. Use fresh working copy or explicit tested migration, not blindly rerun.
10. Look at channel private/scheduled list after error; reconcile exact target and file before retrying; never duplicate. 09 §§3–4,AI order and user authorization. No channel change before SWITCH.
11. GUESS = hypothesis/test; HOUSE = chosen limits not causal optima. DATA also observational, not magical proof. 00 tag definitions,07 uncertainty. Exact observed 3/6/7-day performance depends date cohort. 
12. Measure complete actual file, view contact strips, write ten critique reasons/timestamps/fix top3, add lesson/result and save verified kit backup. 00 §§8–12/when good,AI after every video,08 criticism. Owner praise alone is not mechanical release authorization.
 
## Ten-plus attacks, worst-first, exact replacement sentences / implementation guard
All executable probes use disposable isolated synthetic fixtures, **not real media, approval, accounts or postings**. No user data deletion. Public kit file `2 Tools/kit.py` blob 599ec1bc3a91403c3b8d5adfc070e69f29232569; judge blob23176e..., localize c2a9fe..., ledger checker912a38... . 
| rank | flaw and actual evidence | exact wording to replace/add, implementation requirement |
|---:|---|---|
| 1 CRITICAL | kit.py steps lines171–172: nonempty OWNER YES and substring "id" means consent + posted. Attack1 "NO: synthetic denial, do not post" and malformed JSON with id -> both [x], FINISHED; rc0. 09 forbids posting without owner yes. 00 and START also require individual yes, while owner explicitly gave standing permission after literal SWITCH; contradictory scope. | **"Never post until SWITCH is verified from the owner's authenticated conversation and old posting jobs are off. Apply the owner's latest explicit per-video or standing authorization to this exact channel; unknown or withdrawn consent is BLOCKED. A local text file is never an approval receipt."** Checker must require verified human decision/receipt scoped to channel+asset hash; parse posted JSON schema and reconcile exact remote video ID, visibility, schedule. Nonempty text cannot authorize. Until clarified keep no mutations. |
| 2 CRITICAL | kit.py lines164–165 any OWNER ACCEPTS text overrides every FAIL even "no, do not publish": attack2 measured [x] FAIL all (owner accepts: no, do not publish). | **"A failed, NA or missing gate never becomes green through a note; an owner-approved diagnostic remains marked FAIL and cannot be a release master."** Explicit separately authenticated narrow waiver only if applicable policy permits; never code PASS on negation. |
| 3 CRITICAL | kit.py line129 picks nonempty named files; line162 accepts invented one-key gates. Attack1 plain text files named .wav/.jpg/.mp4 and {only_fabricated_gate:PASS} accepted; repeated placeholder critique, invalid posted log and filler results all FINISHED. | **"Bind every stage to the exact input script/voice/still/video SHA-256; decode real media, check expected codecs/dimensions/frame count, validate all required gate keys and stage provenance. A filename, stub, or mtime is not proof."** Require actual ffprobe/images/ASR/strict timings and visual review, real authenticated release receipt, typed result data. |
| 4 CRITICAL | MUST lines20–23 checks only base text. Initial exact 35-file subset without engines, manifest, media, history or backup says KIT OK exit0 and 0MB. | **"KIT TEXT OK is not FULL KIT OK: full readiness requires exact versioned manifest, private assets/engine trees, independent verified backup, required job assets and platform preflight; missing items are BLOCKED with names."** Distinct `check --text-only` / `check --full`, nonzero full missing. |
| 5 HIGH | kit.py save lines94–104 prints lost in log but refreshes manifest and saves anyway. Attack3 check lost RC1, next save RC0 with missing file removed from manifest. Attack9 synthetic backup OSError advances LOG+MANIFEST despite only one old good backup; no new complete backup. | **"Save is transactional: refuse unexpected missing files, stage LOG+MANIFEST and verified ZIP, commit both only after ZIP CRC and manifest/hash readback; retain old files and manifest on failure."** Inject failure regression. Do not physically delete any owner's file. |
| 6 HIGH | judge.py gates lines71–77 only eight automatic gates. Attack7 synthetic 8s,320x240,15fps,50 black frames,3s tail,peak−1.2 yields 8 PASS. No exact transcript vs approved script, no dimensions/FPS/canonical gate duration, no full G5–G8/G11–G15. | **"Machine checks are 8 partial gates, never release status. Release requires all applicable G1–G15 plus codec/resolution/fps/duration/black/freeze/strict transcript and visual phone-safe/hero/continuity proof. Only formative mode permits 7–8s previews."** Explicit machine PASS/missing manual fields. Use strict owner peak ≤−1.5dBTP; 00 says −1.0 aim−1.5, 06 says −1.5, choose stricter until owner resolves. |
| 7 HIGH | Existing public kit listing includes `5 Jobs/2026-12-24 ShoeBilly - plug/voice.wav` 832990 bytes; 09 prohibits public voice files, START warns voice private. Metadata only, did not open or retrieve file. Also existing review APPROVED refers to 8s preview, not new full voice/script. | **"Public kit contains only text/code and own approved still diagnostics; private voices, media, actual owner documents and kit job media stay owner-only. A new revision of script/voice/stills invalidates earlier review by SHA."** Repo owner must resolve existing public voice exposure, no unilateral deletion/rewrite. Do not assume stock versus owner voice from metadata. |
| 8 HIGH | localize.py lines20,30 applies fixes ONLY to new copies. Attack6 rerun on stale existing align_words.py returns0, copied0 rewrote0, stale bug remains. 05 advises update/rerun. README "copies and fixes every path" overclaim. | **"Never rerun localize over an existing unversioned tree and claim it patched files. Build a fresh working copy from pinned engine commit and current localize hash, verify each intended patch and test caption boundary; migrate only deliberate scene inputs without overwriting protected code."** Require expected patch count and strict align test. |
| 9 HIGH | kit.py job returns0 for failed job (attack4), changed rule file check returns0 KIT OK (attack5); old partial plug script failed same sentence length and checker still process rc0. Facts accepts two subdomains of fake example.invalid and banned 'secret' because BANNED omitted it; attack1 reports [x]. | **"job exits nonzero when any required stage is unmet; check returns a distinct UNSAVED/CHANGED code and displays exact differences. Fact independence requires two actually opened authoritative source records, not two domains. Script checklist verifies the complete rule list, not a subset of regexes."** Tests for fake URLs, banned words, empty notes, negative approval and exit code. |
| 10 HIGH | get_videos.py downloads from mutable channel-videos branch; 7 Videos excludes public-listed MP4 from backup and depends on GitHub surviving. Long and private originals excluded by public kit; owner explicitly wants kit resilient if AI/site dies. Protected songs in third-party videos cannot be fetched from external sources merely because listed. | **"A durable move-off kit has an offline copy of every owner-authorized necessary master and source plus SHA-256; public external index is only optional recovery, not sole storage. Fetch only authorized local/connected source rights; don't fetch protected music from external URLs."** Don't auto-run get_videos; check rights/provenance and pinned immutable revision; validate full offline restore. |
| 11 MED/HIGH | kit.py doesn't integrate decision checker; check_ledger.py can be gamed with 50 synthetic dummy entries +8 example.invalid URLs, FORM PASS RC0 (attack8). It describes form, user expects proof, so green is misleading if called good judgment. | **"FORM PASS checks structure only; every real decision needs true alternatives, specific evidence or judgment, a falsifiable threshold, and reviewer review. Do not fill counts with placeholders or unrelated URLs."** Link ledger hashes, check evidence content, separate form and substance. |
| 12 HIGH | Rule03 and07 equate low caption density to "almost no speech"; actual L6c 10s caption starts proxy, no audio measurement, all L6d intervals [Music] tags. 02/07 call reach problem definitely channel, answer says violations ruled out; observations only. 01 "one test batch", algorithm cause not measured. | **"Observed: low-caption-start bins 195/1199 vs30/447, not measured speech silence; 5/5 long low-density windows during action and show music markers. Quiet gameplay is a test. Channel distribution difference observed; reuse explanation likely, actual strike history unknown; normal observed range not guaranteed feed batch."** Correct tags to observational DATA/inference. |
| 13 MED/HIGH | kit rule03/08 long-form clones owner voice; 09 no public voice; current system tool requires explicitly authorized provider and no cloning unless permitted by actual user-provided authorized files. 06 effects made in code vs audio-generation plugin availability; 04 selftest produces music; user wants no music on object Shorts. | **"Use only the user's authorized existing voice asset/provider and authorized existing audio assets. No cloned voices or protected music fetched from outside. Music-producing fixtures are omitted or run by owner separately, not faked. No music in 3D Shorts. Use enabled appropriate audio provider for generated nonmusical sound."** Keep actual test scope and unavailable pieces explicit. |
| 14 MED | Kit now lists old recurring jobs and connector quotas Windsor/Zernio/Zapier despite owner explicitly stated native Chrome for uploading, no recurring production. Switch jobs need disable proof, no account mutation pre-SWITCH. 03 every-other-Sat and 01 daily limits are placement slots, not recurring job authorization. | **"Production is on-demand only; slot is an available publishing time, not an automation. First reconcile native Studio and private queue; never publish before literal SWITCH and agreed scoped authorization. Third-party upload services optional and not required."** Record native account IDs only privately if needed. |
| 15 MED | 06 Phone hero40–60% applies frame-by-frame; prior roll minimum20.35 on 14/240 without clipping, caption center x/y engine hardcoded, 100/480 states outside safe. Grade17 says move subject 110px, but horizontal caption overflow independent of hero placement; protected engine config lacks layout parameter. | **"Move the subject away from caption area AND separately verify every caption bbox; if the unmodified localized canonical engine cannot produce safe text, stop release, log failure and have engine owner add a supported layout field plus regression. No unauthorized protected-file edits."** Example use measured x-right≤950/1080 native or475/540. |
| 16 MED | 05 "no questions to viewer" vs 00 "opens a question" and 01 title; 05 bans “Not X. Y.” but approved joke uses exact phrase. 05 one joke machine vs grade17 one late button. | **"Allow an object-centered riddle in the first sentence; ban direct engagement-bait questions elsewhere. Satirical physical reversal such as the upside-down plug can use a two-sentence contrast when visually justified; do not use a stock rhetorical contrivance. One coherent joke mechanism, optional 2–4-word late button only if it pays same idea."** |
| 17 MED | Local setup Windows NOT tested; batch wrapper plain `py` may choose 3.14, `localize` uses exact3.13 3D but separate Chatterbox CPU environment dependencies. User native environment not present. | **"Windows readiness is UNKNOWN until tested on owner's actual machine. Check available disk/RAM, Python launcher exact 3.13 for bpy and validated voice venv separately, ffmpeg/ffprobe versions, doctor, one decoded still and strict voice. Do not install into kit or overwrite owner files."** No internet/installation without actual tool access. |
 
## Proof outputs of isolated executable adversarial tests
```
ATTACK 1 synthetic artifacts and NO consent: rc 0
[x] facts 1 claims
[x] script 20 words, 3 sentences
[x] voice voice.wav
[x] still sheet stills.jpg
[x] stills approved yes
[x] video final.mp4
[x] measured all measured gates PASS
[x] owner's yes NO: synthetic denial, do not post
[x] posted yes
FINISHED. Is the lesson in '4 State/LESSONS.md' and the row in RESULTS.csv?
ATTACK 2 negated override accepted: [x] measured FAIL all (owner accepts: no, do not publish); [x] owner's yes NO
ATTACK 3 initial save rc0; lost detection rc1; save despite lost rc0
ATTACK 4 failure return code 0 ['NEXT: script. all sentences are the same length']
ATTACK 5 changed rules check rc0 ['1 changed since the last save:', 'KIT OK']
ATTACK 6 stale localizer rerun rc0 copied 0 files, rewrote paths in 0; stale retained True
ATTACK 7 deliberately wrong technical metadata / gate(): all eight PASS
ATTACK 8 dummy ledger not real evidence rc0 FORM PASS: 50 decisions, 8 sources, 0 problems
ATTACK 9 SYNTHETIC forced ZIP failure; LOG advanced True manifest advanced True original valid backups1
```
No actual fake approvals created outside disposable test fixture. Tests are negative proof of checker trust flaw, not examples to use in production. Recommend fix ranks 1–6 before owner depends on kit for release, and independently rerun all negative/positive tests.
 
## Full plug script validated separately (real local job command)
After reading exact 3 independent facts sources (CPSC government illustrations and evaluation, Electrical Safety Authority Ontario and manufacturer Interpower), copied updated script/facts/notes into isolated job. The former 8s shot approval is explicitly NOT APPROVED for new full work. 64 words, 11 sentences, 29.67% compression from actual 91-word expansion exercise; target21.5–22.0s with first 7 physical proof and explicit lamp explanation after. No sound or movie made by audit task. 
```
[x] facts            3 claims
[x] script           64 words, 11 sentences
[x] joke named       He's not sad. He's upside down.
[ ] voice            save the finished voice as 'voice.wav'
[ ] still sheet      save the sheet as 'stills.jpg', 6 or more moments, no captions
[ ] stills approved  ...
NEXT: voice. save the finished voice as 'voice.wav'
```
Grade17 says proceed after script check; voice work has begun privately with actual original Chatterbox. Continue strict ASR and visual gates, not trust broken kit checker alone.
 
## Owner-computer status
Only Chrome user-browser session and managed cloud execution environment visible. Cannot run Documents path check on Windows. No owner data deletion, no new account, no public posting. Prepared no-PC fallback: owner-only private Drive kit job artifacts and exact public text reports, no private link in public GitHub. Need native file environment if/when it appears; no pretense.
