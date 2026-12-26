# Juno V9 for Windows x64

P0 candidate, 27 December 2026. The Windows runs are pending. This package contains the controller, launcher, offline self-test textures, sanitized test results, test code and a changelog. It contains no owner archive, voice models, account data, production media or scheduled tasks.

## Run on the Acer

Keep V8 and the old launcher in place. Close the old controller after its jobs finish. Extract the ZIP into a **new** folder named JUNO_V9_P0 directly inside Downloads\Juno. The two startup files must be siblings in that folder. Open ordinary CMD and run

```cmd
"%USERPROFILE%\Downloads\Juno\JUNO_V9_P0\START_JUNO.cmd" --p0
```

Use the normal Windows review process. No administrator rights, system install, PowerShell, registry change or security exception is needed by this code. A working x64 Python 3.11+ launcher is required. The CMD file looks for the existing portable Juno interpreter first, followed by managed interpreters and user Python. This is a clean **runtime** test on the same PC. A machine with no usable Python bootstrap is unsupported.

The controller uses the original MASTER READY\MASTER_25DEC_UPDATE12_COMPLETE.zip and existing 03_WORK\JUNO_NATIVE_RUNTIME_26DEC. Setup checks the archive, restores missing verified entries, synchronizes dedicated virtual environments with the included locks and initializes local model and tool caches. The launcher can download pinned dependencies on first use. V9 retains the original controller files. It can update the shared working runtime and saves changed working scripts under timestamped names. Run one controller at a time.

The command launches CMD separately for each case. It tests the installed runtime before a new install can consume its space. Both first runs force the slow checks. Both repeat runs must validate and reuse the previous evidence. The clean runtime stays under 03_WORK\J9_clean. If it already exists, keep it under another name before starting another clean test. A full P0 run expects the existing install to be present as well.

The clean test reserves room for the 20 GiB Shorts requirement and a second retained runtime. The estimate is the larger of 10 GiB and the size of the measured installed directories. This is a conservative staging estimate, separate from the owner's gate. If space is insufficient the clean runs are explicitly blocked. The tool never frees space by deleting an earlier installation. Setup uses the work volume for its checks. Low available RAM can also stop a run. Temperature was not measurable in the Linux lab.

## Find the result

The console prints a private proof folder under 03_WORK\P0_RUN_*. Inspect summary.json first. Exit 0 requires all four cases with matching receipts. Exit 2 means one or more checks were blocked. Exit 1 indicates a launch or setup error. Missing prerequisites can stop a run before a receipt exists. Logs can include local paths. Keep them private.

Double-click START_JUNO.cmd in the new folder for the normal local dashboard. Recheck all lanes repeats setup. A green lane means its own preflight passed. Production still requires the reading, source review, media, rendering, audio and quality checks. No schedule or public publishing action is included.

## Space evidence

P0_USAGE.jsonl records operation duration, job ID, available RAM and a sample of free volume space every half second. Each supported production command also samples the relevant output paths at the beginning, every five seconds and at completion. Shorts include voice, frames, metadata and both final output locations. Edits use only that job directory. Minecraft measures its working directory. These file lengths may include preexisting files, skip junctions and do not measure physical allocation. Other processes can change the volume measurements. Short-lived peaks can be missed.

Keep the 20 GiB threshold until native jobs establish actual peak use. No master change is included or proposed from the synthetic fixture. The Linux encoder test and technical gates do not qualify as channel deliveries.

## Evidence

Read PROOF.md first. The proof folder includes engine comparison, logs, a pair of real self-test renders, fault reproduction and test results. The tests folder includes Linux developer fixtures. Do not run them inside the production runtime. Some deliberately inject failures and terminate their own workers. They are not required for the Windows command.
