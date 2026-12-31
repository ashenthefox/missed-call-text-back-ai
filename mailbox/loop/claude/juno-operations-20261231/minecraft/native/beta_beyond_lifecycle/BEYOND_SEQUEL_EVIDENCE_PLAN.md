# Beyond the Minecraft Farlands — original sequel evidence lane (private preparation)

## Original question and disclosure

The first film distinguishes coordinate lookup/collision limits from terrain input and rendering. The sequel can ask a different, mechanistic question: are far-apart requests actually the same terrain, or can the historical cache return the wrong chunk? Do not call the Farlands themselves periodic, do not claim that practical travel reaches the tested coordinate, and do not claim actual native visuals. This is directly invoked official Beta1.7.3 code in isolated Java8 in-memory worlds, not a logged-in native client. The explicit private diagnostic unload queue is not ordinary gameplay scheduling. Storage is an instrumented record-only bf implementation that returns null; actual native provider invokes callbacks, but this is not disk persistence.

Suggested accurate, serious narrative beat (not final script): “I asked the old game code for a chunk more than thirty-three million blocks away. It handed me the one it already had. That could have been the terrain repeating. So I tested the generator separately.” State it was the cache API, not an in-game teleport. Let the independent raw comparison disprove terrain repetition and the native lifecycle test explain why.

## Controlled diagnostic sequence, no fabricated imagery

1. Define A chunk (1,-3), origin (16,-48), and B chunk (2097153,-3), origin (33554448,-48), exact separation 33,554,432 along X. Seed42, same stock Beta1.7.3 Overworld. Also native negative-Z mirror, mixed/diagonal signs, seed1337 repeat. Direct independent raw arrays A/B differ at 19,972 block IDs for seed42 positive-X case; B has 24,336 nonair and 14,290 nonair/nonfluid. Show human-readable block count, origin, independent native bytes/hashes. Use data overlay explicitly labeled “actual native code diagnostic,” not a screenshot or game view.
2. Load A in a fresh native default ok provider. Ask same provider for B while A resident. It returns the same object with A origin, not B. Show origin field, equality and storage load callback count. The exact native yy.a key preserves each axis' sign + low15 bits; same-sign separation divisible by32768 chunks (524288 blocks) aliases. This is a specific co-cached key collision, not a universal period of terrain generation.
3. Explicitly stage resident key in the private unload set of this disposable in-memory diagnostic. Native direct loader ok.c(B) cancels the queue and returns old object. Re-stage key; cached ok.b(B) leaves queue. Native ok.a() drain removes actual cache entry and records real-origin save callbacks through the no-persistence adapter. Do not imply unmodified gameplay naturally enqueues these coordinates: exact stock class contains no Set.add/public enqueue method.
4. Reload B: correct B origin and byte-identical independent raw B. Ask A while B is resident: now A aliases B. Second explicit native drain and A reload return original A bytes. This reversibility discriminates cache mechanism from terrain periodicity. Native drain budget verified separately: 101 explicitly queued keys, first call evicts100, second1; 64 empty-queue drain calls retained alias. Not a timer or traversal guarantee.
5. Controls: cross X sign seam and cross Z sign seam with equal low15 bits but different sign → distinct keys, correct origins; same-sign diagonal with one-chunk offset → key differs; A eviction leaves independent B resident. Repetition in raw generator is refuted for all18 tested A/B pairs (not theorem for every coordinate). Multiple larger same-sign diagonal aliases work across four quadrants; do not claim swapping axes alone aliases.
6. Boundary connection: B at ±33,554,448 outside the prior direct accessor's ±32M domain. The native raw generator and direct provider after diagnostic reload still contain block IDs. Prior first-film receipt independently verified world accessor/renderer-input/collision distinction; do not claim B rendered or traversable. If future genuine native footage available, use exact stock build, seed, isolated save and actual authorized filming controls; otherwise explanatory data overlays only, no fake gameplay.

## Evidence and safe delivery

- NATIVE_BETA_BEYOND_CACHE_LIFECYCLE_RECEIPT.json: 12 alias lifecycle cases,6 distinct controls,114 exact 32,768-byte arrays, 3,735,552 raw bytes; prior historical cache receipt bound by SHA. Every direct raw A/B pair is different. Native 2× drain budgets and empty-queue retention verified.
- Each source row preserves seed, exact requested chunk/block origins, keys, A/B actual-state differences/counts, callback actual origin + SHA, file roles and exact hashes. Direct generator raw vs cached provider must be separate labels. A raw array orders (localX*16+localZ)*128+y, one-byte native block ID.
- Do not claim actual FPS, fog, renderer visibility, player position or native client; prior read-only status found no authorized native launch session and no DISPLAY. No game binary/classes or official bytecode dumps included in packages.

## Restore

Source and raw archives extract into same fresh folder under prior native technical path. Existing authorized official client jar and exact portable Java25/Java8 must be present (same official SHA); no game launch or auth. Re-run verifier from fresh extraction:

    J=../jdk25_local/jdk-25.0.5.1+2/bin; CP=../client_prereqs/b1.7.3/client.jar
    "$J/javap" -p -c -cp "$CP" ok yy > stock_provider_key_disassembly.local.txt
    python verify_beyond_lifecycle.py

Compile source only with javac --release 8 and verified native classpath. Optional repeat probes use existing verified portable Java8 binary and independent fresh output folders (never alter published evidence); run only in disposable memory world. There is no real session authentication or client launch path in this package.
