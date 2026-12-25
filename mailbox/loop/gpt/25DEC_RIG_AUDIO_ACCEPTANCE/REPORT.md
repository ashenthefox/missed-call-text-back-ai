# Independent Minecraft audio acceptance candidate

Candidate only, no production changes. Based on upstream commit `a4bdc23099a66dc63a90900f94e87e9dc9a7d575`, rig blob `3738fdbee66784f43907906a2be164443a65a808`. Patched rig blob `b9f3b38f67606fac2be4594f9dd00fa0c965e4ac`.

Previous gate skipped all recordings under one second, including zero-byte recordings, and did not check MKVs missing their PCM sidecars. New gate iterates new MKVs, checks paired fresh stereo signed-16 PCM (44,100 Hz), rejects zero/unaligned bytes, verifies duration within max(0.05s, 2/fps), and rejects RMS below -80 dBFS. Valid nonzero subsecond recordings pass. The upstream two-second silence warning and RIG_SILENT=1 override remain. No fresh video is an acceptance failure.

## Test result
13/13 actual fixture tests passed. See EXECUTION_RECEIPT.txt. Short and long valid fixtures were 160x90 explicit test-pattern video, with an existing locally provided nonmusical game sound decoded to PCM, not a real game capture. Both durations measured exactly (0.4s and 1.2s). The last two CLI checks mock the occupied port and child process to verify override behavior, not gameplay. No media, credentials or private paths are included here.

The public harness was parameterized to take caller-provided paths; rerun after applying the candidate (to a copy of the rig, not a production install). Test input layout:
- mock_0.4.mkv, mock_1.2.mkv: 30fps test patterns, durations 0.4s/1.2s.
- mock_0.4.s16 and mock_1.2.s16: duration-matched stereo 44.1kHz signed little-endian PCM made from the caller's local nonmusical effect.
- empty.s16: zero bytes; odd.s16: 5 bytes; silent.s16: 1.2s all-zero PCM.
- upstream_fixture/short_silent/rig/raw/short_silent.s16: 0.4s all-zero PCM.

Run: python test_rig_audio_candidate.py --candidate path/to/rig_candidate.py --fixtures path/to/local-fixtures

Remaining scope: actual game recording still requires a genuine game run and manual listening; this fixture test does not assert real gameplay or sufficient final edit audio. Existing upstream sound placeholder/download issues are not part of this patch.
