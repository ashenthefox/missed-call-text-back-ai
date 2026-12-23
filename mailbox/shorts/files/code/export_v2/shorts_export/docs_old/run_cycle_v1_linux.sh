#!/usr/bin/env bash
# Deterministic stages of one short. The AI authors two files per short:
#   mc/<slug>_script.py      (SCRIPT = [(id,[phrases]),...]; copy mc/nye_script.py)
#   scripts/short_<slug>.py  (scene; copy scripts/short_nye.py; writes out/s<slug>_meta.json in `plan` mode)
# usage: bash run_cycle.sh <slug> <stage> [args]
# stages: gate | lines | voice | words | plan | stills <frames..> | render | status | finish | all-pre (gate,lines,voice,words,plan)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; cd "$ROOT"
SLUG="${1:?slug}"; STAGE="${2:?stage}"; shift 2 || true
VO="${SLUG}_vo"; FR="${SLUG}_frames"; ST="${SLUG}_st"; META="out/s${SLUG}_meta.json"; FINAL="${SLUG}_final.mp4"
PY_BPY="${PY_BPY:-$ROOT/venv/bin/python}"; PY_TTS="${PY_TTS:-$ROOT/venv_tts/bin/python}"
export VO_DIR="$VO" ZS_CACHE="${ZS_CACHE:-$ROOT/assets}"
case "$STAGE" in
 gate)  (cd mc && python3 script_gate.py "${SLUG}_script") ;;
 lines) python3 "mc/${SLUG}_script.py" "$VO" ;;
 voice) [ -f "$VO/lines.json" ] || python3 "mc/${SLUG}_script.py" "$VO"
        CB_WPS=3.0 CB_MAXSTRETCH=1.4 CB_TRIES=3 CB_WORDS=0 "$PY_TTS" scripts/cb_vo.py "$VO" 0.35 0.5 0.7 7 && cp "$VO/vo.wav" "$VO/v48.wav" ;;
 words) "$PY_TTS" scripts/align_words.py "$VO"; python3 mc/build_words.py "$VO" "${SLUG}_script" || true
        python3 mc/nye_words.py "$VO"   # numeral-aware rebuild from raw_words.json (fixes 1907 / thirty-three / o'clock misses)
        python3 - <<PY
import json;w=json.load(open("$VO/words.json"));print(len(w),"words aligned")
PY
        ;;
 plan)  "$PY_BPY" -I "scripts/short_${SLUG}.py" plan ;;
 stills) [ $# -gt 0 ] || { echo "give frame numbers"; exit 1; }; rm -rf "$ST"; "$PY_BPY" -I "scripts/short_${SLUG}.py" stills "$ST" 360 640 6 "$@"
        python3 mc/sheet.py "$ST" "${SLUG}_sheet.jpg" 6 2>/dev/null || echo "make a contact sheet of $ST/*.png yourself and LOOK at it" ;;
 render) [ -f "$META" ] || "$PY_BPY" -I "scripts/short_${SLUG}.py" plan
        mkdir -p "$FR"; rm -f STOPCONV
        nohup "$PY_BPY" -I "scripts/short_${SLUG}.py" anim "$FR" 540 960 4 > "${SLUG}_render.log" 2>&1 & echo $! > "${SLUG}_render.pid"
        nohup python3 mc/conv_frames.py "$FR" > "${SLUG}_conv.log" 2>&1 & echo $! > "${SLUG}_conv.pid"
        echo "render started pid $(cat ${SLUG}_render.pid); poll with: bash run_cycle.sh $SLUG status" ;;
 status) N=$(python3 -c "import json;print(json.load(open('$META'))['shots'] and max(v[1] for v in json.load(open('$META'))['shots'].values()))" 2>/dev/null); D=$(ls "$FR" 2>/dev/null | wc -l)
        if [ -f "${SLUG}_render.pid" ] && kill -0 "$(cat ${SLUG}_render.pid)" 2>/dev/null; then echo "RENDERING $D / $N frames"; else echo "NOT RUNNING: $D / $N frames"; fi; df -h . | tail -1 ;;
 finish) touch STOPCONV; sleep 15; kill "$(cat ${SLUG}_conv.pid)" 2>/dev/null; rm -f STOPCONV
        python3 - <<PY
import cv2,glob,os
for f in glob.glob("$FR/f_*.png"):
    cv2.imwrite(f[:-4]+".jpg",cv2.imread(f),[cv2.IMWRITE_JPEG_QUALITY,96]); os.remove(f)
print(len(glob.glob("$FR/*.jpg")),"jpg frames")
PY
        python3 scripts/assemble60b_jpg.py "$FR" "$VO" "$FINAL" 540 960 "$META" || exit 1
        read DS DL < <(python3 -c "import json;d=json.load(open('$META')).get('demo',[12.5,2.5]);print(d[0],d[1])")
        GATE_V9=1 python3 scripts/gate60.py "$FINAL" "$META" "${DEMO_START:-$DS}" "${DEMO_LEN:-$DL}" ;;
 all-pre) for s in gate lines voice words plan; do bash "$0" "$SLUG" $s || exit 1; done ;;
 *) echo "unknown stage"; exit 1 ;;
esac
