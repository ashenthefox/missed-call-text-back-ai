# Something is Wrong With My World — ordinary tick mechanism and authored mystery boundary

Private original third-film research. This is a distinct story lane, NOT a repeat of the Farlands terrain/accessor/cache investigation. No actual native gameplay or licensed client session was available; all diagnostics are directly invoked official APIs in disposable in-memory worlds/containers. No user world, actual ServerLevel, auth, EULA, media or publication was changed. No fake gameplay.

## Genuine stock behavior demonstrated

Historical exact official Beta1.7.3: actual native lever (ID69/xr) interaction callback does not use its gs player argument, so diagnostic passes null deliberately, and actual native repeater (ID93 off/94 on, wo) neighbor callbacks create scheduled event. Native world logical clock set manually then stock fd.a(false) scheduled tick method processed (not real-time full game tick). Four delay settings 2/4/6/8 world ticks. Input ON at t0 then OFF t1 produces output that is still OFF until t=delay, then ON through t=2delay−1, then OFF at t=2delay; thus an output appears after its initiating input is gone. Held input and never-pressed controls across both seeds distinguish mundane delayed pulse. This is genuine normal mechanism, not a supernatural bug. Native repeaters are not random-tick blocks. Random tick source separately uses player-centered ±9 chunks and80 draw attempts per active chunk, dispatch only for flagged blocks; not tested as actual random tick world, do not infer modern values.

Historical scheduled queue requires all chunks in ±8-block horizontal rectangle when scheduling and when executing. Exact stock processor checks due time, removes scheduled entry, then checks loaded rectangle and current block ID; if missing at execution or replaced, the old event is skipped, not later resurrected in this tested diagnostic. We explicitly staged native provider unload queue for missing diagonal chunk in disposable world only, not natural travel/unload behavior. Missing-at-schedule test uses direct scheduler method without input. Recorded initial unsettled terrain-generation backlog failure (native processor pass limit1000; due entry not processed on due tick); settled already-due backlog before successful bench. Avoid implying exact in-game wall timing under different workload.

Modern exact official 26.3-pre2: native LevelTicks and LevelChunkTicks controlled eligibility/callback test shows ineligible resident due event remains pending, then executes upon eligibility. Native pack/unpack preserves remaining relative delay under explicit detached/recreated container. Budget1 test defers remaining due event. Actual stock ServerLevel code supplies predicate requiring loaded entities and ticking chunk and budget65,536 each for blocks/fluids; actual modern DiodeBlock/RepeaterBlock source shows unlocked off/powered transition and delayed release similar to historical short-pulse behavior, but modern block callback itself was NOT executed (no ServerLevel). Actual modern ServerLevel dispatch verifies current block type matches scheduled type. Never generalize historical missing-neighbor discard to modern Minecraft.

## Original serious film arc (prospective, no fabricated evidence)

Cold opening visual, once an authorized real client/camera exists: lever already OFF, a repeater suddenly lights. No jump scare, joke or book. Establish what actually happened and why it could be completely ordinary. Narrator does not call it scary.

Beat1 – mundane explanation: matched 8-tick repeater, lever ON t0 and OFF t1, output appears t8 and goes dark t16. Native ordinary diagnostic receipts support this exact logical behavior, not actual visual frames. If filming later in a modern world, verify actual unlocked state, version, power geometry, game ticks, loaded/ticking status, full source of new footage; modern direct block update not already filmed here.

Beat2 – eliminate confound: two matched repeater witnesses, one actually triggered, one never pressed and never powered; check same delay metadata/state, no redstone/side-lock connections, actual chunk ticking, no hidden update/scheduled event, then repeat. Ordinary witness stays OFF; real delayed pulse cannot alone establish anomaly. Include negative control where initiating target is replaced by stone; old scheduled event must not act as repeater. Explain possible queue backlog or loading/restore, not “Minecraft can never surprise me.”

Beat3 – authored contradiction only: choose one original fictional rule for the authored mystery: a witness that has never been powered and has no queued event changes state exactly eight ticks after an unrelated, disconnected input in the other matched circuit. The stock control remains off. If alternate stale-block narrative is used, a non-repeater replacement changing through a former repeater's action is likewise authored fiction, not supported by stock callback. Use intentionally created private story world/mod instrumentation only after separately verifying visuals and source authority; label fiction/unfiction honestly. Avoid presenting fabricated queue logs as native records. The technical premise grounds the mundane explanation and the authored story is clearly marked separate.

Beat4 – controlled escalation: repeat matched witness with one variable changed. Real queue evidence remains independent; fictional authored rules deliberately limited to one effect, no arbitrary technical magic or imported Farlands cache. Show original consequence (unsafe reliance on familiar signal, distrust of one's own timing), not generic jumpscare. Leave result and exact cause unresolved only if story payoffs still clear. No fake footage now.

## Evidence / restoration

Native receipt NATIVE_WRONG_WORLD_TICK_MECHANICS_RECEIPT.json: 30 historical native test cases/334 independently checked rows across seeds42,1337, native block identity, source class hashes, modern scheduler contrast and initial backlog failure record. BETA_REPEATER_TICK_TIMELINE.tsv is a machine-readable data timeline for original evidence graphic, not film. Source package contains no game binaries, official disassembly dumps, music or visuals. It references previously verified official Java8 historical client jar and exact modern Java25 server classpath.

Restore source archive into a new sibling directory under the existing native technical folder; generate exact official bytecode local, not distributed:

    J=../jdk25_local/jdk-25.0.5.1+2/bin
    B=../client_prereqs/b1.7.3/client.jar
    M=$(find ../official_server_cp -name '*.jar' | paste -sd:)
    "$J/javap" -p -c -cp "$B" fd > beta_fd.local.txt
    "$J/javap" -p -c -cp "$B" wo oi qy > blocks_schedule.local.txt
    "$J/javap" -p -c -cp "$B" xr > lever.local.txt
    "$J/javap" -p -c -cp "$M" net.minecraft.world.ticks.LevelTicks net.minecraft.world.ticks.LevelChunkTicks net.minecraft.world.ticks.SavedTick > modern_ticks_bytecode.local.txt
    "$J/javap" -p -c -cp "$M" net.minecraft.world.level.block.DiodeBlock net.minecraft.world.level.block.RepeaterBlock net.minecraft.server.level.ServerLevel > modern_diode_server.local.txt
    "$J/javap" -p -v -cp "$M" net.minecraft.server.level.ServerLevel > modern_server_bootstrap.local.txt
    python verify_wrong_world_ticks.py

Compile historical classes with Java25 javac --release8 and run only isolated native APIs with existing verified portable Java8. Modern test compiles/runs official code classpath Java25, no actual server startup. Existing client/session remains absent, no substitute images.
