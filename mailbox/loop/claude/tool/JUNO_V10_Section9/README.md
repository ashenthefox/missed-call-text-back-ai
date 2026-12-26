# Juno V10 | Section 9 | Local test build

No videos cleared for delivery. No upload or speed work. Public code and tests only. See PROOF.md for the test scope.

Extract the ZIP into a new folder named JUNO_V10_Section9 under %USERPROFILE%\Downloads\Juno. Keep V9 and its runtime. The archive includes the controller, launcher, tests and a proof summary. The owner's original full master archive, local Python runtime, model caches and production media are separate prerequisites. Use this one CMD command for P0.

    "%USERPROFILE%\Downloads\Juno\JUNO_V10_Section9\START_JUNO.cmd" --p0

This runs existing and separate clean installations twice when space permits. Results go under 03_WORK/P0_RUN_*/summary.json. It preserves any prior J9_clean. Check the report before starting any production. The controller retains V9 runtime paths and log name for compatibility. Launch without arguments for the local dashboard.

## Changelog from V9

1. Both Shorts receive NOFADE=1, GATE_V9=1, GATE_LEN=24 and a 20–25 second duration check with both minimum names. ShoeBilly's script gate uses a 5–8 word hook. Inherited gate overrides are cleared.
2. The dashboard full command requires stills and a matching visual review. Changes to scripts, plan, voice, word timing, the sheet or individual stills invalidate the review. Voice preparation checkpoints are saved locally.
3. Ashen uses the fox kit's runner at 720×1280 and checks each native frame. Its finish target is 1080×1920 at 60 fps. The copied gate runs with only the size comparison adapted. The gate's historic duration label still reads duration_26_48.
4. Jobs live under Juno/Jobs. New film and cut scripts are pinned together by digest. The verified Minecraft working copy reads one loudness JSON object even if FFmpeg prints a trailing summary. Master files remain unchanged.
5. A successful Short or cut and a newly changed edit export generate FINAL_QA/<lane>/<job>/<sha256>/final-sheet.jpg and frames.json under the runtime. Frame numbers start at zero. The first seven seconds and last 60 frames are both included even if they overlap. Inspect every cut separately.
6. The Windows matrix remains mandatory. The platform refusal on Linux and synthetic coordinator tests do not establish a Windows pass.

## Dashboard workflow for the builder

Run doctor and readiness, inspect the live queue, read and mark the required documents, and open the champion before starting a real job. Use new shoebilly NAME, new ashen NAME, new minecraft NAME or new edit NAME. Each needs a unique slug. Fill the job research and decisions before production. The examples below use NAME and DIGEST as placeholders.

For ShoeBilly author mc/NAME_script.py and scripts/short_NAME.py under the localized shorts_export and register both in the dashboard. For Ashen run ashen template NAME, then rewrite the example script, scene and finisher including paths, timings, captions, jokes, sounds and HUD. The example is a previous story. For Minecraft write source/film.py and source/cut.py inside the new job. These are trusted executable programs with the user's local permissions. Review all code and imports before registration. A hash only pins content.

For Ashen or Minecraft run these in the launcher directory, replacing LANE with ashen or minecraft. Registration is unavailable through the web interface.

    START_JUNO.cmd --inspect LANE NAME
    START_JUNO.cmd --register-local LANE NAME DIGEST

For either Short, use the dashboard commands below, replacing LANE with the channel. Inspect every full-size still with captions hidden before recording a review. The review digest appears in the log. Reuse full after interruption.

    LANE stills NAME
    LANE approve NAME DIGEST "Record the actual visual findings here"
    LANE full NAME

For Minecraft use minecraft setup and minecraft enter with the isolated licensed installation, then minecraft film-job NAME and minecraft cut-job NAME. For edits put selected media in Footage and Music under the job and use edit setup NAME, edit go NAME or edit fix NAME according to VIDEO_GUIDE.md. Inspect the red letter ending, sound, all cuts and 1080×1920 at 60 fps. No production acceptance is automatic.

