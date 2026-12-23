#!/usr/bin/env bash
# One-time setup. Run from ROOT: bash setup.sh   (idempotent)
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"; cd "$ROOT"
echo "ROOT=$ROOT"
# 1. rewrite hard-coded paths of the old environment
grep -rIl "/home/claude/work\|/home/claude/host" scripts mc pipeline state 2>/dev/null | xargs -r sed -i "s#/home/claude/work#$ROOT#g; s#/home/claude/host#$ROOT#g"
# 2. Blender-in-Python env
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q -r requirements/venv_bpy.txt || venv/bin/pip install -q bpy==5.3.0 numpy pillow
# 3. voice env (Chatterbox + faster-whisper, CPU torch)
[ -d venv_tts ] || python3 -m venv venv_tts
venv_tts/bin/pip install -q -r requirements/venv_tts.txt || venv_tts/bin/pip install -q chatterbox-tts==0.1.7 faster-whisper==1.2.1 soundfile
# 4. system python deps for assembly/QA
python3 -m pip install -q --break-system-packages numpy pillow opencv-python-headless soundfile 2>/dev/null || python3 -m pip install -q numpy pillow opencv-python-headless soundfile
# 5. caption font
F="/usr/share/fonts/truetype/google-fonts/ofl/montserrat"
if [ ! -f "$F/Montserrat[wght].ttf" ]; then mkdir -p "$F" 2>/dev/null && cp "fonts/Montserrat[wght].ttf" "$F/" 2>/dev/null || echo "NOTE: could not install font system-wide; edit FONTS in scripts/captions60.py to point at fonts/Montserrat[wght].ttf"; fi
command -v ffmpeg >/dev/null || echo "MISSING: ffmpeg (apt install ffmpeg)"
mkdir -p out
echo "setup done. Test: bash run_cycle.sh nye plan"
