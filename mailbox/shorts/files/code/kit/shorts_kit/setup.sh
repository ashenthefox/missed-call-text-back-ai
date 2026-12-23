#!/bin/bash
# setup.sh [--warm] [--check]
# One-shot, idempotent installer for ANY Linux box: GitHub Actions runner, Google Colab, Codespaces, a VM, your laptop's WSL.
# Creates venv/ (Blender bpy, Python 3.13) and venv_tts/ (Chatterbox + Whisper, CPU torch, Python 3.12) with `uv`, which downloads the exact Pythons itself,
# so it does not matter which Python the machine has. Installs ffmpeg + the few system libraries bpy needs.
#   --warm   also pre-download the voice + Whisper models (about 3 GB) so the first run is not slow
#   --check  only verify an existing install, change nothing
set -euo pipefail; cd "$(dirname "$0")"
check() {
  venv/bin/python -c "import bpy, numpy, PIL, soundfile; print('render env OK: bpy', bpy.app.version_string)"
  venv_tts/bin/python -c "import torch, chatterbox, faster_whisper; print('voice env OK: torch', torch.__version__, '(CPU only needed)')"
  ffmpeg -version | head -1; echo "SETUP OK"
}
[ "${1:-}" = "--check" ] && { check; exit 0; }
SUDO=""; [ "$(id -u)" != 0 ] && command -v sudo >/dev/null && SUDO="sudo"
if ! command -v ffmpeg >/dev/null || ! ldconfig -p 2>/dev/null | grep -q libXi; then
  $SUDO apt-get update -y -qq && $SUDO apt-get install -y -qq ffmpeg libgl1 libegl1 libxi6 libxrender1 libxxf86vm1 libxfixes3 libxkbcommon0 libsm6 libice6 libgomp1
fi
command -v uv >/dev/null || python3 -m pip install -q uv 2>/dev/null || python3 -m pip install -q --break-system-packages uv 2>/dev/null || { curl -LsSf https://astral.sh/uv/install.sh | sh; export PATH="$HOME/.local/bin:$PATH"; }
[ -x venv/bin/python ]     || uv venv --python 3.13 venv
uv pip install -q --python venv/bin/python -r requirements-render.txt
[ -x venv_tts/bin/python ] || uv venv --python 3.12 venv_tts
uv pip install -q --python venv_tts/bin/python torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu      # CPU wheels: no 3 GB of CUDA
uv pip install -q --python venv_tts/bin/python -r requirements-tts.txt
if [ "${1:-}" = "--warm" ]; then
  venv_tts/bin/python - <<'PY'
from chatterbox.tts import ChatterboxTTS; ChatterboxTTS.from_pretrained(device="cpu")
from faster_whisper import WhisperModel; WhisperModel("base.en", device="cpu", compute_type="int8"); print("models cached")
PY
fi
check
