#!/bin/bash
# run_short.sh <project.json>    one command, whole short (resumable: every step skips work that already exists).
# Self-installing: if venv/ or venv_tts/ is missing it runs ./setup.sh first (works on a GitHub Actions runner, Colab, Codespaces, any Linux box).
# SKIP_RENDER=1 ./run_short.sh ...  stops after the safe-margin check and QA stills (cheap review of a new scene; this is the workflow's "preview" mode).
# The scene script named in the project JSON must follow the skeleton's CLI:  <mode> <project.json> ...  with modes  plan | check | stills | anim   (copy scripts/scene_skeleton.py to start a new one;
# the older scene_*.py files (short_bulb, barrel, manhole, window) are reference designs with their own CLI, see their docstrings).
set -euo pipefail; cd "$(dirname "$0")"
[ -x venv/bin/python ] && [ -x venv_tts/bin/python ] || bash setup.sh
R=venv/bin/python        # Blender bpy + numpy + pillow + soundfile (Python 3.13). Runs everything except voice + Whisper.
T=venv_tts/bin/python    # Chatterbox + faster-whisper (Python 3.12, CPU torch)
PROJ="${1:?usage: run_short.sh projects/<slug>.json}"; get() { $R -c "import json;print(json.load(open('$PROJ')).get('$1',''))"; }
ID=$(get id); VO=$(get vo_dir); SCENE=$(get scene); META=$(get meta); SCENE=${SCENE:-scripts/scene_skeleton.py}; META=${META:-out/${ID}_meta.json}
mkdir -p out "$VO"
echo "== 1 validate project";  $R scripts/project_config.py "$PROJ"
echo "== 2 voice";             [ -f "$VO/timings.json" ] || { cp "$($R -c "import json,os;p=json.load(open('$PROJ'));print(os.path.join(os.path.dirname('$PROJ'),p['script']))")" "$VO/lines.json"; $T scripts/cb_vo.py "$VO" 0.35 0.5 0.7 7; }
echo "== 3 word alignment";    [ -f "$VO/transcript_qa.json" ] || $T scripts/align_words.py "$VO"
echo "== 4 plan";              $R "$SCENE" plan "$PROJ"
N=$($R -c "import json;m=json.load(open('$META'));print(m['shots'][m['order'][-1]][1])")
echo "== 5 safe-margin check (must report problems=0)"; $R "$SCENE" check "$PROJ" out/qa 360 640 1
echo "== 6 QA stills - open out/qa and LOOK before rendering"; $R "$SCENE" stills "$PROJ" out/qa 360 640 12 $($R -c "import json;m=json.load(open('$META'));print(' '.join(str((a+b)//2) for a,b in m['shots'].values()))")
[ "${SKIP_RENDER:-0}" = 1 ] && { echo "SKIP_RENDER=1: stopping after stills"; exit 0; }
echo "== 7 render $N frames (about 4.4 s each on 2 cores)"; $R "$SCENE" anim "$PROJ" out/${ID}_frames 540 960 4 1 "$N"
echo "== 8 verify frames";     $R scripts/verify_frames.py out/${ID}_frames "$N" 540 960
echo "== 9 assemble 60 fps (calm camera, captions, -16 LUFS)"; $R scripts/assemble60b.py out/${ID}_frames "$VO" out/${ID}.mp4 540 960 "$META"
echo "== 10 final gate";       $R scripts/qa_gate.py out/${ID}.mp4 540 960
echo "DONE: out/${ID}.mp4  (+ .contact.png). Look at the contact sheet, then host + upload."
