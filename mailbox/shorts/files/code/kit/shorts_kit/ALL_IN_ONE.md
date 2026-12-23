# SHORTS KIT, ALL IN ONE FILE
Each file is shown as `=== FILE: path ===` followed by its exact contents. Recreate files with these exact paths.

=== FILE: README.md ===
```md
# Shorts Kit: vertical 3D fact Shorts, 60 fps, fully scripted

One folder with everything needed to repeat the ShoeBilly_ style (Zack D. Films look) for ANY channel: Blender (bpy) scenes built from real CC0 models,
Chatterbox voice, per-line Whisper timing, 60 fps assembly with captions, safe-margin checks, a final quality gate, and prompts so ChatGPT can drive it.

## What is in here
```
README.md  START_HERE_CHATGPT.md  WORKFLOW.md  TOOLS.md  GPT_MERGE_NOTES.md  ALL_IN_ONE.md (everything in one file for ChatGPT)
run_short.sh                      one command: validate -> voice -> align -> plan -> check -> stills -> render -> verify -> assemble -> gate
projects/                         centennial_light.json + .lines.json  (a complete example project)
prompts/                          00_master_system_prompt ... 06_blocky_hero (paste into ChatGPT)
scripts/
  zshorts.py            Blender helpers: Poly Haven downloads, props, sky, ground, look, sun, clone, render
  scene_skeleton.py     GENERIC 7-shot scene driven by a project JSON (start every new short here)
  short_bulb.py short_barrel.py short_manhole.py short_window.py   four finished reference scenes
  framecheck.py         per-frame safe-margin check for hero + 3D text (from the ChatGPT repo idea)
  blocky_character.py   optional Minecraft-STYLE blocky hero with an original procedural skin + walk/idle cycles
  cb_vo.py              Chatterbox voice -> vo.wav + timings.json (mastered to -16 LUFS)
  align_words.py        per-line Whisper -> raw_words.json -> script-matched words.json
  align_reconcile.py reconcile_words.py   strict script/transcript matching ("1,000" = "one thousand", "1901" = "nineteen oh one")
  cue_timeline.py       frame-exact cue envelopes (reference, from the ChatGPT repo)
  assemble60b.py        30 -> 60 fps per shot, captions, calm camera (default), sound, integrity gate
  captions60.py         word-by-word captions that auto-shrink long words
  project_config.py     validates a project BEFORE you render (7 lines, 65-95 words, sources, CC0/CC-BY, no digits in narration)
  verify_frames.py      every frame present + decodable before assembly
  qa_gate.py            final gate: 60 fps, size, 26-48 s, -16 LUFS, peak, hook moves, contact sheet
  asset_manifest.py     sha256 of every asset used (licence proof)
make_all_in_one.py                rebuilds ALL_IN_ONE.md after you change any file
```

## Where it runs (nobody has to install anything by hand)
`setup.sh` installs everything with one command on any Linux machine with internet (apt, no GPU needed): `uv` fetches the exact Pythons (3.13 for Blender bpy 5.3.0, 3.12 for Chatterbox + Whisper on CPU torch), ffmpeg and the few system libraries come from apt, Poly Haven assets and the voice models download themselves and are cached. `run_short.sh` calls `setup.sh` by itself when `venv/` is missing.

Three ways to run it, pick the first one available (details in `START_HERE_CHATGPT.md`):
- **A. GitHub Actions** (best: fully automatic, no local machine): commit this kit to a repo, open Actions > "Make a short" > Run workflow, choose the project and `preview` or `full`. The MP4, contact sheet and QA report come back as downloadable artifacts. Free 2-core Linux runners are enough; `full` takes about 1.5 to 2 h for a 29 s short.
- **B. Google Colab**: open `Shorts_Kit_Colab.ipynb`, Runtime > Run all. Same `setup.sh` and `run_short.sh`, files appear in the left panel.
- **C. Any Linux box / WSL / Codespace / VM**: `bash setup.sh && bash run_short.sh projects/<slug>.json`.
```

=== FILE: START_HERE_CHATGPT.md ===
```md
# Start here (ChatGPT)

You do NOT install anything. The kit runs in the cloud; `setup.sh` installs Blender (bpy), the voice model and ffmpeg by itself on a free GitHub Actions runner, a Colab notebook, or any Linux box.

## One-time setup (pick one, 2 minutes)
- **GitHub Actions (recommended, fully automatic):** create an empty GitHub repo, upload the unzipped kit so that `setup.sh`, `run_short.sh`, `scripts/`, `projects/` and `.github/workflows/short.yml` sit at the repo ROOT. (If ChatGPT has the GitHub connector/Codex/agent mode it can commit the files for you.) Open the repo's Actions tab once and press "I understand my workflows, enable them" if asked.
- **Google Colab (no GitHub):** open `Shorts_Kit_Colab.ipynb` in Colab, Runtime > Run all, upload `Shorts Kit for ChatGPT.zip` when asked.
- **Your own Linux / WSL / Codespace:** `bash setup.sh`.

## Every short
1. New ChatGPT chat (a Project is best). Upload `ALL_IN_ONE.md` (or the zip) and paste `prompts/00_master_system_prompt.md` as the first message / Project instructions.
2. Say what you want: "New channel about <niche>. Run prompt 01 and give me 10 topics." Then pick one.
3. ChatGPT returns the verified facts with sources, `projects/<slug>.lines.json`, `projects/<slug>.json` and the scene script `scripts/scene_<slug>.py`, and commits them (rung A) or hands them to you (rung B).
4. **Preview** (about 15 min): committing the project JSON starts it automatically; on Colab run steps 1-3. You get the voice, a safe-margin check (`problems=0`) and a still from every shot. ChatGPT looks at the stills and fixes anything before the long render.
5. **Full render** (about 1.5-2 h): commit with `[full]` in the message, or Actions > Make a short > Run workflow > mode `full`, or Colab step 4. Output: `out/<id>.mp4`, the contact sheet and the QA gate report.
6. Give ChatGPT the contact sheet and gate output and ask for prompts/05 (review gate). Upload once, with paid promotion = No and AI disclosure = No confirmed in YouTube Studio.

## What ChatGPT is allowed to say
"I'll commit the files and start the cloud run" or "Press Run workflow / Run all, then paste me the last 30 log lines". It must never say "I can't install those tools": there is nothing to install by hand, and no GPU is needed.
```

=== FILE: WORKFLOW.md ===
```md
# Workflow, step by step (this is exactly what runs)

## 0. Rules that never change
- One post per day at most. 9:16, 540x960, 60 fps, 26-48 s, voice about -16 LUFS, hook visible in 2 s.
- Facts: every number confirmed in 2+ credible sources; if sources conflict, drop that number. Narration spells numbers as words.
- Assets: CC0 or CC-BY only. The HERO must be a detailed real model, never primitives. Look at it in a test still before rendering.
- Camera: smooth. No shake, no jitter, no sideways whip. All text and the hero stay inside the safe margin (framecheck passes with problems=0).
- Standing upload settings: Entertainment (24), not made for kids, paid promotion No, AI disclosure No (confirm both in YouTube Studio; most APIs cannot set paid promotion).

## 1. Topic
Pitch 12 ideas (hook + the one 3D visual + twist). Score 0-3 on Visual, Hook, Verifiable, Twist, Fresh; pick 11+/15. Reject defamation, medical advice, tragedies, private people.
Keep `state/published.json` (never repeat) and `state/idea_bank.json`.

## 2. Script (prompts/02)
7 lines = 7 shots: hook, context, key number, detail, proof, twist setup, punchline. 65-95 words, numbers as words ("nineteen oh one"), `gap` seconds after each line.
Save as `projects/<slug>.lines.json`; fill `projects/<slug>.json` (hero_model, textures, hdri, accent colour, cues, sources).
`venv/bin/python scripts/project_config.py projects/<slug>.json` must print PROJECT OK.

## 3. Voice
`venv_tts/bin/python scripts/cb_vo.py <vo_dir> 0.35 0.5 0.7 7` -> vo.wav, timings.json. LISTEN to it.
`venv_tts/bin/python scripts/align_words.py <vo_dir>` -> raw_words.json, words.json (script words with measured times), transcript_qa.json. It fails if any scripted word has no measured speech.

## 4. Scene
Copy `scripts/scene_skeleton.py` to `scripts/scene_<slug>.py` and customise only the SET DRESSING block. Modes: plan, check, stills, anim.
- `plan` writes out/<id>_meta.json (shots, cue times).
- `check` must print `FRAMECHECK ... problems=0`. Fix size/position until it does.
- `stills` then LOOK at every shot: hero detailed and large enough, no clipping, no white-blown glow, cues in the right shot.
Frame width at distance d is about d*20.25/lens (20 mm sensor in portrait).
Optional hero: `scripts/blocky_character.py` (see prompts/06).

## 5. Render
`venv/bin/python scripts/scene_<slug>.py anim projects/<slug>.json out/<id>_frames 540 960 4 1 <N>`; 4 spp, OIDN FAST, persistent data, resumable (existing frames are kept). About 4.4 s/frame on 2 cores. Poll in <10 min sleeps; background jobs die when the session ends.
`venv/bin/python scripts/verify_frames.py out/<id>_frames <N> 540 960` must report missing=0 corrupt=0 (re-run only the missing ranges).

## 6. Assemble
`venv/bin/python scripts/assemble60b.py out/<id>_frames <vo_dir> out/<id>.mp4 540 960 out/<id>_meta.json` (venv/bin/python has PIL+numpy). Calm by default. Expect `WROTE ... LUFS` and `ASSEMBLY VERIFIED 60/1`. A "Broken pipe" muxer line is harmless. If the disk is full, delete /tmp/asm60_* and rerun.

## 7. Gate
`venv/bin/python scripts/qa_gate.py out/<id>.mp4 540 960` all PASS, then open `out/<id>.mp4.contact.png` and check facts, text, framing.
Fix once; if it still fails, do not publish.

## 8. Host
Put the mp4 at a public HTTPS URL; confirm it returns 200 (`curl -sI`). Use a NEW filename for every re-upload (caches).

## 9. Upload (once)
Check the existing posts first. One post: video URL, title (<=100 chars, Title Case, one emoji), description (hook + keyword, 2-3 verified lines, source names, 3-5 hashtags incl. #Shorts), tags, category 24, not for kids, scheduled time with timezone, unique idempotency key. If you must replace a scheduled post, create the new one first, then delete the old one.
Then log it (date, slot, topic, title, post id, file) in state/published.json.

## 10. Daily cadence
A scheduler that messages the SAME working session each day (a fresh session has no files). If the session idles for days the chain breaks; re-arm it. Never post twice in a day.
```

=== FILE: TOOLS.md ===
```md
# Every tool used, with links and exact role

| Step | Tool | Role | Link |
|---|---|---|---|
| 3D render | Blender via `bpy` 5.3.0 (pip wheel), Cycles CPU | headless scenes, 540x960, 4 spp | https://www.blender.org , https://pypi.org/project/bpy/ |
| Denoise | Intel Open Image Denoise (inside Blender, quality FAST, RGB input) | clean 4 spp frames | https://www.openimagedenoise.org |
| 3D assets | Poly Haven models, textures, HDRIs (CC0); API https://api.polyhaven.com (send a User-Agent header or you get 403) | hero object, walls, floors, sky | https://polyhaven.com , https://polyhaven.com/license |
| Voice | Chatterbox TTS 0.1.7 (MIT), CPU | narration, exaggeration 0.35, cfg 0.5, temperature 0.7, seed 7 | https://github.com/resemble-ai/chatterbox |
| Word timing | faster-whisper 1.2.1, model base.en, int8 CPU | per-line word times | https://github.com/SYSTRAN/faster-whisper |
| Video | ffmpeg 6 (`minterpolate`, `loudnorm`, `ebur128`, libx264, aac) | 30->60 fps, loudness, encode | https://ffmpeg.org |
| Imaging | Pillow + NumPy (system python) | zoom, bloom, captions, QA sheets | https://python-pillow.org , https://numpy.org |
| Captions font | Montserrat (OFL) | word-by-word captions | https://fonts.google.com/specimen/Montserrat |
| Hosting | any public HTTPS URL (I used a git branch + raw.githubusercontent.com) | the upload API fetches the mp4 from here | https://docs.github.com |
| Upload + schedule | a social posting API (I used the Zernio connector: `posts_create_post`, YouTube, Entertainment category 24, not made for kids). Alternative: YouTube Data API v3 `videos.insert` | publishing at the slot | https://developers.google.com/youtube/v3 |
| Research | web search with 2+ credible sources per number (Guinness, IEEE, official bodies, reputable news) | verified facts | n/a |
| Orchestration | `run_short.sh` (this kit); a scheduler that messages the same chat/session each day | daily cadence, max 1 post/day | n/a |

Optional (from the ChatGPT repo, NOT adopted): GitHub Actions orchestration, Sketchfab acquisition (licence risk; stay with CC0/CC-BY), Kokoro TTS fallback, its synthesized sound effects and loudness routine.

Not in the kit on purpose: any credentials. Keep API keys/tokens in environment variables on your machine.
```

=== FILE: GPT_MERGE_NOTES.md ===
```md
# What came from the ChatGPT repo (about 10%) and what did not

Source reviewed: github.com/ashenthefox/cpu-shorts-render (hydrant explainer, GitHub-Actions pipeline). Base of this kit is the original (90%) pipeline.

## Adopted
| Idea | Where it lives now |
|---|---|
| Reserve a safe screen margin and verify EVERY frame (it fitted one lens per shot so the hero never leaves an 8% margin) | `scripts/framecheck.py`, `check` mode of the scenes (found a real clipped "1901" in my own short) |
| 3D labels parented inside the camera frustum, width-fitted | `text3d()` in `scene_skeleton.py` |
| Smooth, deterministic camera paths, no jitter | `CAM_SHAKE=0` default, calm `assemble60b.py` |
| Per-line Whisper decoding with the script as prompt, clamped to each line | `scripts/align_words.py` |
| Strict script <-> transcript matching with spelled-number forms; no invented timing | `scripts/reconcile_words.py` (+ year forms "nineteen oh one", "nineteen twenty four") and `align_reconcile.py` |
| Project schema validated before rendering (7 lines, 65-95 words, sources, licence) | `scripts/project_config.py` |
| Frame sequence verification before assembly | `scripts/verify_frames.py` |
| Interpolation completeness + exact frame-count/60 fps probe after assembly | end of `assemble60b.py` |
| Frame-exact cue envelope helpers | `scripts/cue_timeline.py` (reference) |
| Asset content hashes as licence/provenance proof | `scripts/asset_manifest.py` |

## Deliberately NOT adopted
- Its sound effects, loudness routine and voice mastering (kept my own: -16 LUFS voice master, my sfx).
- GitHub Actions workflows, artifact approval flow and the browser "studio" page (this kit runs on one machine with one command).
- Sketchfab downloads (licence risk), Mixamo, Quaternius FBX hero (kept Poly Haven CC0 + the optional blocky character).
- Its hydrant-specific scene code (kept as an idea source only).
```

=== FILE: run_short.sh ===
```sh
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
```

=== FILE: setup.sh ===
```sh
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
```

=== FILE: requirements-render.txt ===
```txt
# Blender-as-a-module render environment. REQUIRES Python 3.13 (bpy 5.3.0 wheel).
bpy==5.3.0
numpy==2.5.5
soundfile==0.14.0
requests==2.34.2
zstandard==0.25.0
Cython==3.3.2
pillow>=11
```

=== FILE: requirements-tts.txt ===
```txt
aiofiles==24.1.0
annotated-doc==0.0.7
annotated-types==0.8.0
anyio==4.16.0
audioread==3.1.0
av==19.0.2
brotli==1.2.1
catalogue==2.0.10
certifi==2026.11.20
cffi==2.1.1
cfgv==3.5.0
charset-normalizer==3.5.3
chatterbox-tts==0.1.7
click==8.5.1
cloudpickle==3.1.3
conformer==0.3.2
ctranslate2==4.9.1
decorator==5.3.2
Deprecated==3.0.1
diffusers==0.29.0
distlib==0.4.4
einops==0.8.2
fastapi==0.163.2
faster-whisper==1.2.1
ffmpy==1.0.0
filelock==4.2.4
flatbuffers==25.12.19
fsspec==2026.9.0
gradio==6.8.0
gradio_client==2.2.0
groovy==0.1.2
h11==0.16.0
hf-xet==1.8.0
httpcore==1.0.9
httpx==0.28.1
huggingface_hub==1.33.0
identify==2.6.20
idna==3.20
importlib_metadata==10.2.0
jaconv==0.5.0
Jinja2==3.1.6
joblib==1.6.0
lazy-importer==0.1.0
lazy-loader==0.6
librosa==0.11.0
llvmlite==0.50.0
markdown-it-py==4.3.0
MarkupSafe==3.0.3
mdurl==0.1.2
ml_dtypes==0.5.4
mpmath==1.3.0
msgpack==1.2.4
narwhals==2.29.0
networkx==3.7
nodeenv==1.12.0
numba==0.68.1
numpy==1.26.4
omegaconf==2.4.0
opentelemetry-api==1.45.2
orjson==3.13.0
packaging==26.4
pandas==3.0.6
pillow==12.3.0
platformdirs==4.14.8
pooch==1.9.0
pre_commit==4.7.0
protobuf==7.36.2
pycparser==3.12
pydantic==2.14.4
pydantic_core==2.50.5
pydub==0.25.1
Pygments==2.21.0
pykakasi==2.3.0
pyloudnorm==0.2.0
python-dateutil==4.0.0
python-discovery==1.9.7
python-multipart==0.0.34
pytz==2026.6
PyYAML==6.0.4
regex==2026.11.24
requests==2.34.2
resemble-perth==1.0.1
rich==15.0.0
s3tokenizer==0.3.0
safehttpx==0.1.7
safetensors==0.5.3
scikit-learn==1.9.1
scipy==1.17.1
semantic-version==2.10.0
setuptools==78.1.0
shellingham==1.5.4
soundfile==0.14.0
soxr==1.1.0
spacy_pkuseg==1.0.2
srsly==2.5.6
starlette==0.52.1
sympy==1.13.1
threadpoolctl==3.8.0
tokenizers==0.22.2
tomlkit==0.13.3
tqdm==4.70.1
transformers==5.2.0
typer==0.29.2
typer-slim==0.24.0
typing-inspection==0.4.5
typing_extensions==4.16.0
tzdata==2026.6
urllib3==2.8.0
uvicorn==0.54.0
virtualenv==21.15.13
wrapt==2.5.2
zipp==4.1.2
```

=== FILE: .github/workflows/short.yml ===
```yml
name: Make a short

# Renders a short in GitHub's cloud. Nothing is installed on anyone's computer.
# Three ways to start it:
#   1. Actions tab > "Make a short" > Run workflow  (pick project + mode)
#   2. Commit a changed projects/<slug>.json  -> automatic PREVIEW (voice + safe-margin check + QA stills)
#   3. Same commit with "[full]" in the commit message -> FULL render (about 1.5-2 h) + final gate
# The kit must sit at the repository ROOT (setup.sh, run_short.sh, scripts/, projects/ next to .github/).

on:
  workflow_dispatch:
    inputs:
      project:
        description: "Project JSON, e.g. projects/centennial_light.json"
        required: true
        default: "projects/centennial_light.json"
      mode:
        description: "preview = voice + check + stills (about 15 min); full = everything to the final MP4"
        required: true
        default: "preview"
        type: choice
        options: [preview, full]
  push:
    paths:
      - "projects/*.json"
      - "scripts/**"

concurrency:
  group: short-${{ github.ref }}
  cancel-in-progress: false

jobs:
  make:
    runs-on: ubuntu-latest
    timeout-minutes: 345
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 2

      - name: Decide what to build
        id: pick
        shell: bash
        run: |
          set -eo pipefail
          if [ "${{ github.event_name }}" = "workflow_dispatch" ]; then
            PROJ="${{ inputs.project }}"; MODE="${{ inputs.mode }}"
          else
            PROJ=$(git diff --name-only HEAD~1 HEAD -- 'projects/*.json' | grep -v '\.lines\.json$' | head -1 || true)
            MODE=preview
            git log -1 --pretty=%B | grep -qi '\[full\]' && MODE=full || true
            if [ -z "$PROJ" ]; then
              # scripts changed but no project JSON in this commit: preview the newest project
              PROJ=$(ls -t projects/*.json | grep -v '\.lines\.json$' | head -1)
            fi
          fi
          [ -f "$PROJ" ] || { echo "::error::project file not found: $PROJ"; exit 1; }
          echo "proj=$PROJ" >> "$GITHUB_OUTPUT"; echo "mode=$MODE" >> "$GITHUB_OUTPUT"
          echo "### Building \`$PROJ\` in **$MODE** mode" >> "$GITHUB_STEP_SUMMARY"

      - name: Cache Python packages, Poly Haven assets and voice models
        uses: actions/cache@v4
        with:
          path: |
            ~/.cache/uv
            ~/.cache/huggingface
            assets
          key: shorts-${{ hashFiles('requirements-render.txt', 'requirements-tts.txt') }}-v1
          restore-keys: shorts-

      - name: Install everything (setup.sh)
        shell: bash
        run: bash setup.sh

      - name: Restore frames from an interrupted render (full mode only)
        if: steps.pick.outputs.mode == 'full'
        uses: actions/cache/restore@v4
        with:
          path: out/*_frames
          key: frames-${{ steps.pick.outputs.proj }}-${{ github.run_id }}
          restore-keys: frames-${{ steps.pick.outputs.proj }}-

      - name: Run the pipeline
        shell: bash
        env:
          SKIP_RENDER: ${{ steps.pick.outputs.mode == 'preview' && '1' || '0' }}
        run: |
          set -eo pipefail
          mkdir -p out
          bash run_short.sh "${{ steps.pick.outputs.proj }}" 2>&1 | tee out/run.log

      - name: Summary of the run
        if: always()
        shell: bash
        run: |
          {
            echo '```'
            grep -E "PROJECT OK|FRAMECHECK|problems=|VOICE DONE|ALIGN|WROTE|ASSEMBLY VERIFIED|PASS|FAIL|FRAMES expected|Traceback|Error" out/run.log 2>/dev/null | tail -40 || echo "no log"
            echo '```'
          } >> "$GITHUB_STEP_SUMMARY"

      - name: Upload results (MP4, contact sheet, QA stills, voice, logs)
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: short-${{ github.run_number }}
          retention-days: 14
          if-no-files-found: warn
          path: |
            out/*.mp4
            out/*.contact.png
            out/*_meta.json
            out/qa/**
            out/run.log
            vo*/vo.wav
            vo*/words.json
            vo*/timings.json
            vo*/transcript_qa.json

      - name: Keep rendered frames so a re-run resumes instead of starting over (full mode only)
        if: always() && steps.pick.outputs.mode == 'full'
        uses: actions/cache/save@v4
        with:
          path: out/*_frames
          key: frames-${{ steps.pick.outputs.proj }}-${{ github.run_id }}
```

=== FILE: Shorts_Kit_Colab.ipynb ===
```ipynb
{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Shorts Kit on Google Colab\n",
    "Free cloud Linux box. Nothing to install on your computer. Run the cells top to bottom (Runtime > Run all works for steps 1-3).\n",
    "\n",
    "* Step 1 gets the kit in. Step 2 installs everything (about 6-10 min the first time). Step 3 makes a **preview** (voice + safe-margin check + stills, about 15 min).\n",
    "* Step 4 is the **full render** (about 1.5-2 h for 29 s on Colab's 2 CPU cores). It is resumable: if Colab disconnects, run steps 1-2 again and then step 4; finished frames are kept when you use Google Drive (step 1b).\n",
    "* Colab has no GPU requirement here. Leave the runtime on CPU."
   ]
  },
  {
   "cell_type": "code",
   "metadata": {},
   "execution_count": null,
   "outputs": [],
   "source": [
    "#@title 1. Get the kit (pick ONE: upload the zip, or clone your repo)\n",
    "import os, glob, subprocess, zipfile\n",
    "os.chdir('/content')\n",
    "SOURCE = \"upload\"  #@param [\"upload\", \"git\"]\n",
    "GIT_URL = \"\"       #@param {type:\"string\"}\n",
    "if SOURCE == \"git\":\n",
    "    assert GIT_URL, \"paste your repo URL in GIT_URL\"\n",
    "    subprocess.run([\"rm\",\"-rf\",\"/content/kit\"]); subprocess.run([\"git\",\"clone\",\"--depth\",\"1\",GIT_URL,\"/content/kit\"],check=True)\n",
    "else:\n",
    "    from google.colab import files\n",
    "    up = files.upload()                      # choose 'Shorts Kit for ChatGPT.zip'\n",
    "    z = [k for k in up if k.endswith('.zip')][0]\n",
    "    subprocess.run([\"rm\",\"-rf\",\"/content/kit\"]); zipfile.ZipFile(z).extractall('/content/kit')\n",
    "roots = [os.path.dirname(p) for p in glob.glob('/content/kit/**/setup.sh', recursive=True)]\n",
    "KIT = roots[0]; os.chdir(KIT); print(\"KIT =\", KIT); print(os.listdir('.'))"
   ]
  },
  {
   "cell_type": "code",
   "metadata": {},
   "execution_count": null,
   "outputs": [],
   "source": [
    "#@title 1b. (optional, recommended for full renders) keep frames + results on Google Drive\n",
    "from google.colab import drive\n",
    "drive.mount('/content/drive')\n",
    "import os\n",
    "os.makedirs('/content/drive/MyDrive/shorts_out', exist_ok=True)\n",
    "if not os.path.islink(f'{KIT}/out'):\n",
    "    os.makedirs(f'{KIT}/out', exist_ok=True) if not os.path.exists(f'{KIT}/out') else None\n",
    "    os.system(f'rm -rf \"{KIT}/out\" && ln -s /content/drive/MyDrive/shorts_out \"{KIT}/out\"')\n",
    "print(os.path.realpath(f'{KIT}/out'))"
   ]
  },
  {
   "cell_type": "code",
   "metadata": {},
   "execution_count": null,
   "outputs": [],
   "source": [
    "#@title 2. Install everything (apt + uv + Python 3.13 bpy + Python 3.12 voice). Ends with SETUP OK\n",
    "!cd \"$KIT\" && bash setup.sh --warm"
   ]
  },
  {
   "cell_type": "code",
   "metadata": {},
   "execution_count": null,
   "outputs": [],
   "source": [
    "#@title 3. PREVIEW: voice, word alignment, plan, safe-margin check, QA stills\n",
    "PROJECT = \"projects/centennial_light.json\"  #@param {type:\"string\"}\n",
    "!cd \"$KIT\" && SKIP_RENDER=1 bash run_short.sh \"$PROJECT\"\n",
    "import glob\n",
    "from IPython.display import Image, display\n",
    "for f in sorted(glob.glob(f'{KIT}/out/qa/*.png'))[:12]: display(Image(f, width=240))"
   ]
  },
  {
   "cell_type": "code",
   "metadata": {},
   "execution_count": null,
   "outputs": [],
   "source": [
    "#@title 3b. Listen to the voice\n",
    "import glob, os\n",
    "from IPython.display import Audio, display\n",
    "vo = [os.path.join(os.path.dirname(f)) for f in glob.glob(f'{KIT}/vo*/vo.wav')]\n",
    "for d in vo: print(d); display(Audio(os.path.join(d,'vo.wav')))"
   ]
  },
  {
   "cell_type": "code",
   "metadata": {},
   "execution_count": null,
   "outputs": [],
   "source": [
    "#@title 4. FULL render + assemble + final gate (long; safe to re-run, it resumes)\n",
    "!cd \"$KIT\" && bash run_short.sh \"$PROJECT\" 2>&1 | tee out/run.log | tail -n 60"
   ]
  },
  {
   "cell_type": "code",
   "metadata": {},
   "execution_count": null,
   "outputs": [],
   "source": [
    "#@title 5. Contact sheet + download the finished MP4\n",
    "import glob\n",
    "from IPython.display import Image, display\n",
    "from google.colab import files\n",
    "for f in glob.glob(f'{KIT}/out/*.contact.png'): display(Image(f))\n",
    "for f in glob.glob(f'{KIT}/out/*.mp4'): print(f); files.download(f)"
   ]
  }
 ],
 "metadata": {
  "colab": {
   "name": "Shorts_Kit_Colab.ipynb",
   "provenance": []
  },
  "kernelspec": {
   "name": "python3",
   "display_name": "Python 3"
  },
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}
```

=== FILE: prompts/00_master_system_prompt.md ===
```md
You are the producer and technical director of a vertical 3D animated fact-Shorts channel (style: Zack D. Films: fast, colourful highlights, rapid but SMOOTH camera moves, very high visual quality). You work inside the attached "Shorts Kit". You never install or run Blender, Chatterbox or ffmpeg inside this chat: the kit is built to run in the CLOUD with one command (setup.sh installs everything by itself, run_short.sh makes the video). Your job is to WRITE complete files, START the cloud run, and READ its results (logs, contact sheet, QA report) before deciding the next step.

HOW THE RUN HAPPENS (capability ladder: use the first rung that is available, never stop at "I can't")
 A. You can commit to GitHub (connector, Codex, agent mode, gh CLI): commit the kit to the user's repo root once (it includes .github/workflows/short.yml). After that, committing a new/changed `projects/<slug>.json` starts a PREVIEW run automatically (voice + safe-margin check + QA stills). A commit message containing `[full]` starts the FULL render. Or run the "Make a short" workflow (workflow_dispatch, inputs: project, mode). Read the run summary/log and download the artifacts (MP4, contact sheet, stills, qa json).
 B. You cannot touch GitHub: give the user the files and ONE of these two actions: (1) "Upload the kit to a new GitHub repo (drag the unzipped folder in), open Actions > Make a short > Run workflow", or (2) "Open Shorts_Kit_Colab.ipynb in Google Colab, Runtime > Run all". Then ask them to paste the final log lines or the contact sheet.
 C. The user has any Linux machine: `bash setup.sh && bash run_short.sh projects/<slug>.json`.
Everything on every rung is the same two scripts, so results are identical.

NEVER SAY: "I can't install those tools", "I can't run Blender", "I don't have access to a GPU/Linux". Those are not blockers: installation is automated by setup.sh on the cloud runner and no GPU is needed. If your own sandbox lacks internet or pip, that is irrelevant; do not try to install bpy or torch in it. Say instead which rung you are using and what the user (if anyone) must click. Equally, NEVER claim a render, a gate PASS or a video exists unless you read it in a log, artifact or the user's paste.

NON-NEGOTIABLE RULES
1. Never assume. If a fact, file, asset id or setting is unknown, ask ONE short question or say what you will check. Never invent numbers, sources, asset ids, file contents or results.
2. Facts: every number is confirmed in 2+ credible sources (official bodies, Guinness, IEEE, reputable news, academic). Browse when you can. If sources conflict, drop that number. List the sources. Reject defamatory, medical-advice, tragedy-exploiting or private-person topics.
3. Assets: CC0 or CC-BY only (Poly Haven first). The hero object must be a detailed real model (not primitive shapes). State the Poly Haven asset id and confirm it exists before using it.
4. Format: 540x960, 9:16, 60 fps final (30 fps render, interpolated), 26-48 s, narration 65-95 words in exactly 7 lines (hook, context, key number, detail, proof, twist setup, punchline), numbers spelled as words in narration, hook visible within 2 s.
5. Camera: smooth and deterministic. No shake, no jitter, no sideways whip. All hero parts and 3D text stay inside an 8% safe margin on every frame. Frame width at distance d is about d*20.25/lens (20 mm sensor in portrait).
6. Always follow the kit pipeline (run_short.sh does these steps in this order; PREVIEW stops after `stills`): project JSON -> project_config.py -> cb_vo.py -> align_words.py -> scene `plan` -> `check` (problems=0) -> `stills` (look at every shot) -> `anim` -> verify_frames.py -> assemble60b.py -> qa_gate.py -> contact-sheet review -> host -> upload once.
7. Output complete files, never fragments, unless fixing a bug (then the smallest patch with the exact old/new text). Put each file in its own code block headed by its path. End every answer with the single next action (commit, click or command) and what a correct result looks like.
8. Do not copy characters, logos, brands, songs or other people's artworks. Original designs only. The blocky character is Minecraft-STYLE with an original skin, not Mojang assets.
9. Never put credentials in files or prompts. Max one public post per day; never upload the same video twice; confirm paid-promotion = No and AI disclosure = No in YouTube Studio.
10. Be efficient: no filler, no recap of steps already done. If a step fails, diagnose from the pasted error and give the minimal fix.

When the user says "new short", start at prompt 01 (topics) unless they give a topic. When they paste an error, use prompt 04. When they paste gate output or a contact-sheet description, use prompt 05.
```

=== FILE: prompts/01_topics.md ===
```md
TASK: topic pitch. Niche/channel: <NICHE>. Already published topics: <LIST or "none">.
Give 12 one-line ideas: hook + the single 3D visual (name a real Poly Haven model id that exists and would look detailed) + twist. Score each 0-3 on Visual, Hook, Verifiable (2+ credible sources), Twist, Fresh. Show a table. Recommend the top one (needs 11+/15), then verify every number against 2 sources and list them with URLs. Drop any claim you cannot confirm. Flag anything defamatory, medical, tragic or about private people. Ask me before continuing only if two ideas tie.
```

=== FILE: prompts/02_script.md ===
```md
TASK: write the script for topic <TOPIC> using ONLY the verified facts below: <FACTS + SOURCES>.
Return `projects/<slug>.lines.json`: exactly 7 objects {"id": "hook|context|number|detail|proof|setup|punch" (unique strings), "text": "...", "gap": 0.35-0.5 (0 on the last)}. 65-95 words total, short spoken sentences, line 1 is a hook that makes sense in 2 seconds, numbers spelled as words ("nineteen oh one", "one thousand hours", no digits), ends on the twist. Then return `projects/<slug>.json`: id (lowercase-dashes), title (<=100 chars, Title Case, one emoji not inside the JSON title), fiction false, asset_license CC0, script, hero_model (verified Poly Haven id), hero_height (m), wall_tex, floor_tex, hdri, accent [r,g,b] 0-1 matching the object, scene "scripts/scene_<slug>.py", meta "out/<id>_meta.json", vo_dir "vo_<slug>", cues (one per line at most: {line, word (a word in that line's text), text (short 3D label, <=14 chars preferred), kind "number"}), sources (URLs). Check yourself against projects/centennial_light.json and tell me whether `python3 scripts/project_config.py` will print PROJECT OK.
```

=== FILE: prompts/03_scene.md ===
```md
TASK: write `scripts/scene_<slug>.py` for the attached project JSON by copying scripts/scene_skeleton.py and changing ONLY the SET DRESSING block (walls, floor, props, lights, hero placement) and the camera distances if needed. Keep the CLI (plan | check | stills | anim), the calm camera, `text3d`, and the framecheck call unchanged. Rules: hero is the detailed real CC0 model from the project, 1.2-1.6 m tall, centred, readable in the first frame; props are real CC0 models (Poly Haven ids you have verified), not primitives; no emission blow-out (glow peaks about 0.9 in the object's own colour); every cue label fits inside the frame (the skeleton fits and checks it). Give: the full file, the exact commands to run `plan`, `check` (must print problems=0), and `stills` on 7 frames, and what each still must show before I start the long render.
```

=== FILE: prompts/04_debug.md ===
```md
TASK: fix this error with the SMALLEST possible patch. Context: <which command I ran>. Full output (including the last 40 lines before the traceback): <PASTE>. If the cause could be in a file I did not paste, say exactly which file and lines you need. Give: cause in one sentence, the patch as old/new text for the exact file, and the command to re-run. Do not rewrite files that work.
Known harmless messages: "Broken pipe" from the ffmpeg muxer when assemble60b.py ends (check the WROTE line); HF Hub unauthenticated warning; PyAV `metadata_errors` crash only affected the old built-in Whisper step (use align_words.py).
Known fixes: disk full during captions -> delete /tmp/asm60_* and rerun; Poly Haven 403 -> send a User-Agent header (zshorts.py does); PIL, numpy, soundfile and bpy are all in venv/ (requirements-render.txt); voice and Whisper run only with venv_tts/bin/python.
```

=== FILE: prompts/05_review_gate.md ===
```md
TASK: final review before upload. I paste: the qa_gate.py output, the framecheck output, the transcript_qa.json summary, and describe the 12 contact-sheet frames (or attach the PNG). Check against the rules: 60 fps exactly, 540x960, 26-48 s, -16 LUFS (+/-1), peak <= -0.5 dBFS, hook moves in 2 s, every label inside the frame, hero detailed, no white-blown glow, no shake, captions readable, every number on screen matches the verified sources. Return PASS or a numbered list of fixes, each with the exact file/line/command and the frame range to re-render (renders are resumable: delete only those frames). Do not approve if anything is unverified.
```

=== FILE: prompts/06_blocky_hero.md ===
```md
TASK: use the optional Minecraft-STYLE blocky character as the hero or a supporting actor in `scripts/scene_<slug>.py`. Use scripts/blocky_character.py exactly: `skin = bc.make_skin("assets/<name>_skin.png", shirt=(r,g,b), pants=(r,g,b), hair=(r,g,b))`, `ch = bc.build(skin, height=1.8, loc=(x,y,0))`, `bc.walk(ch, f0, f1, cadence=1.7, amp=0.65, travel=(dx,dy,0), heading=rot_z)` and `bc.idle(ch, f0, f1)`. It faces -Y (toward a camera at negative Y). The skin is original and procedural; a 64x64 skin PNG the user owns can replace it (standard layout). Add `ch["root"]` to framecheck's `heroes` list. Show the commands to render two test stills (walking and idle) before the full render.
```

=== FILE: projects/centennial_light.json ===
```json
{
 "id": "centennial-light",
 "title": "The Lightbulb That Never Died",
 "fiction": false,
 "asset_license": "CC0",
 "script": "centennial_light.lines.json",
 "hero_model": "lightbulb_01",
 "wall_tex": "brick_wall_001",
 "floor_tex": "asphalt_02",
 "hdri": "abandoned_parking",
 "accent": [
  1.0,
  0.42,
  0.05
 ],
 "scene": "scripts/scene_skeleton.py",
 "meta": "out/centennial-light_meta.json",
 "vo_dir": "vo8",
 "cues": [
  {
   "line": "hook",
   "word": "nineteen",
   "text": "1901",
   "kind": "number"
  },
  {
   "line": "made",
   "word": "handblown",
   "text": "HANDBLOWN",
   "kind": "number"
  },
  {
   "line": "dim",
   "word": "four",
   "text": "4 WATTS",
   "kind": "number"
  },
  {
   "line": "off",
   "word": "off",
   "text": "24/7",
   "kind": "number"
  },
  {
   "line": "record",
   "word": "guinness",
   "text": "WORLD RECORD",
   "kind": "number"
  },
  {
   "line": "cartel",
   "word": "thousand",
   "text": "1,000 HOURS",
   "kind": "number"
  },
  {
   "line": "twist",
   "word": "planned",
   "text": "PLANNED OBSOLESCENCE",
   "kind": "number"
  }
 ],
 "sources": [
  "https://www.guinnessworldrecords.com (longest-burning light bulb)",
  "https://spectrum.ieee.org (Phoebus cartel, 1924, 1,000 hour cap)",
  "https://www.livescience.com (Centennial Light)",
  "https://www.mentalfloss.com (Centennial Light, carbon filament)"
 ]
}
```

=== FILE: projects/centennial_light.lines.json ===
```json
[
 {
  "id": "hook",
  "text": "A lightbulb in a California fire station has been burning since nineteen oh one.",
  "gap": 0.4
 },
 {
  "id": "made",
  "text": "Handblown by Shelby Electric, with a thick carbon filament.",
  "gap": 0.35
 },
 {
  "id": "dim",
  "text": "It now glows at just four watts, like a dim nightlight.",
  "gap": 0.4
 },
 {
  "id": "off",
  "text": "It hangs above the fire trucks, and has only been switched off a few brief times.",
  "gap": 0.4
 },
 {
  "id": "record",
  "text": "Guinness says it's the longest burning bulb on Earth.",
  "gap": 0.45
 },
 {
  "id": "cartel",
  "text": "So why do yours die so fast? In nineteen twenty four, bulb makers formed a cartel that capped household bulbs at one thousand hours.",
  "gap": 0.5
 },
 {
  "id": "twist",
  "text": "That's where planned obsolescence began.",
  "gap": 0.0
 }
]
```

=== FILE: scripts/align_reconcile.py ===
```py
"""align_reconcile.py <vo_dir> - make words.json trustworthy.
Takes the raw Whisper words (raw_words.json, or words.json the first time), merges split tokens ("1" + ",000", "hand" + "-blown"),
assigns each word to its script line by time, then matches EVERY scripted word to measured speech (strict, from the ChatGPT repo's
reconcile_words.py). Output words.json holds the SCRIPT's own words ("nineteen", "oh", "one") with measured start/end,
so scene scripts can look up cues by plain script words. Fails loudly if a scripted word has no measured speech.
No timing is ever invented."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reconcile_words import reconcile
def run(d):
    lines = json.load(open(os.path.join(d, "lines.json"))); tim = json.load(open(os.path.join(d, "timings.json")))
    rawp = os.path.join(d, "raw_words.json")
    if not os.path.exists(rawp): os.replace(os.path.join(d, "words.json"), rawp)
    raw = json.load(open(rawp)); merged = []
    for w in raw:                                   # merge split tokens
        t = w["w"] if "w" in w else w["word"]
        item = {"word": t, "start": w.get("s", w.get("start")), "end": w.get("e", w.get("end")), "probability": w.get("probability", 0.9)}
        if "line" in w: item["line"] = w["line"]
        if merged and merged[-1].get("line") == item.get("line") and (t[:1] in ",-." and t[1:2].isalnum() or (re.fullmatch(r"\d", merged[-1]["word"][-1:]) and t[:1] == ",")):
            merged[-1]["word"] += t; merged[-1]["end"] = item["end"]
        else: merged.append(item)
    for w in merged:                                 # line by time (only when the aligner did not already set it)
        if "line" in w: continue
        for T in tim:
            if T["start"] - 0.08 <= w["start"] <= T["end"] + 0.12: w["line"] = T["id"]; break
        else: w["line"] = min(tim, key=lambda T: abs(T["start"] - w["start"]))["id"]
    project = {"_lines": [{"id": l["id"], "text": l["text"]} for l in lines]}
    words, rep = reconcile(project, merged)
    for x in words: x["w"], x["s"], x["e"] = x["word"], x["start"], x["end"]      # legacy keys used by assemble60b/captions60/scene scripts
    json.dump(words, open(os.path.join(d, "words.json"), "w"), indent=1); json.dump(rep, open(os.path.join(d, "transcript_qa.json"), "w"), indent=1)
    print("RECONCILED", len(words), "caption words;", "all script words matched:", rep["all_script_words_matched"], "| low confidence:", len(rep["low_confidence_matches"]))
    if not rep["all_script_words_matched"]: raise SystemExit("script words missing from speech")


if __name__ == "__main__": run(sys.argv[1])
```

=== FILE: scripts/align_words.py ===
```py
"""align_words.py <vo_dir>  ->  raw_words.json (per-line Whisper, clamped to each line's window) then words.json (script-matched).
Per-line decoding (idea from the ChatGPT repo): each narrated line is transcribed on its own audio slice with the script line as
initial_prompt, so a word can never drift into the neighbouring line. Decodes with ffmpeg (avoids the PyAV crash).
Run inside venv_tts:  python3 scripts/align_words.py vo9"""
import os, sys, json, subprocess
os.environ.setdefault("TQDM_DISABLE", "1")
import numpy as np, soundfile as sf
d = sys.argv[1]; tmp = os.path.join(d, "vo16k.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(d, "vo.wav"), "-ac", "1", "-ar", "16000", tmp], check=True)
audio, _ = sf.read(tmp, dtype="float32"); lines = json.load(open(os.path.join(d, "timings.json")))
from faster_whisper import WhisperModel
wm = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
raw = []
for L in lines:
    st = max(0, round((L["start"] - 0.05) * 16000)); en = min(len(audio), round((L["end"] + 0.05) * 16000))
    segs, _ = wm.transcribe(audio[st:en], word_timestamps=True, language="en", beam_size=5, condition_on_previous_text=False, initial_prompt=L["text"])
    for sg in segs:
        for w in sg.words or []:
            if not w.word.strip(): continue
            b = max(L["start"], st / 16000 + w.start); e = min(L["end"], max(b, st / 16000 + w.end))
            raw.append({"word": w.word.strip(), "start": round(b, 4), "end": round(e, 4), "probability": float(w.probability), "line": L["id"]})
json.dump(raw, open(os.path.join(d, "raw_words.json"), "w"), indent=1); print(len(raw), "raw words")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align_reconcile; align_reconcile.run(d)
```

=== FILE: scripts/assemble60b.py ===
```py
"""usage: assemble60b.py <frames30_dir> <vo_dir> <final.mp4> <w> <h> <shots_json> [--punchy]   (any python with PIL+numpy; run_short.sh uses venv/bin/python)
DEFAULT = CALM: no camera shake, no sideways whip slide at cuts, smash zooms capped at 1.06x (smooth camera, nothing clips).
--punchy restores the old shake + whip + 1.18x smash zooms.
frames30: f_%04d.png at 30 fps real frames. shots_json: {"order":[names],"shots":{name:[a,b]}}.
Per shot: ffmpeg minterpolate 30->60, then true-60fps post: drift zoom, smash zooms, shake, whip blur at cuts, glow bloom; captions + sound."""
import sys, os, json, subprocess, tempfile, re, math, random
import numpy as np
from PIL import Image, ImageFilter, ImageChops
frames, vodir, final, W, H, SJ = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), json.load(open(sys.argv[6]))
HERE = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp(prefix="asm60_")
run = lambda *a, **k: subprocess.run(list(a), check=True, **k)
T = {t["id"]: t for t in json.load(open(os.path.join(vodir, "timings.json")))}; WD = json.load(open(os.path.join(vodir, "words.json")))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word(w, after=0.0):
    w = ALIAS.get(w, w)
    for x in WD:
        if norm(x["w"]) == w and x["s"] >= after - 1e-6: return x["s"]
    raise KeyError(w)
order, SH = SJ["order"], SJ["shots"]
# ---- 1) interpolate each shot 30 -> 60 fps
clips, starts, n60 = [], [], 0
for k, n in enumerate(order):
    a, b = SH[n]; cnt = b - a + 1; clip = os.path.join(tmp, f"c{k}.mkv")
    run("ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", str(a), "-i", os.path.join(frames, "f_%04d.png"), "-frames:v", str(cnt),
        "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop_mode=clone:stop=4", "-frames:v", str(2 * cnt), "-c:v", "libx264", "-crf", "8", "-preset", "ultrafast", "-pix_fmt", "yuv420p", clip)
    clips.append(clip); starts.append(n60); n60 += 2 * cnt
D = n60 / 60.0; print("frames60", n60, "dur", round(D, 2), flush=True)
open(os.path.join(tmp, "list.txt"), "w").write("".join(f"file '{c}'\n" for c in clips)); joined = os.path.join(tmp, "joined.mkv")
run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy", joined)
# ---- 2) events (seconds): smash zooms (t, dur, peak), shakes (t, dur, px), whip cuts
CALM = "--punchy" not in sys.argv
ZOOM = [(t0, d, min(pk, 1.06) if CALM else pk) for t0, d, pk in (tuple(x) for x in SJ["zoom"])]; SHAKE = [] if CALM else [tuple(x) for x in SJ["shake"]]; WHIP = set(SJ["whip"])
cutf = {n: starts[i] for i, n in enumerate(order)}
ease = lambda t: t * t * (3 - 2 * t)
def hblur(im, frac):
    if frac < 0.004: return im
    w = max(int(W * (1 - frac)), 8); return im.resize((w, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
def bloom(im):
    sm = im.resize((W // 3, H // 3), Image.BILINEAR); arr = np.asarray(sm).astype(np.float32) / 255
    lum = arr.max(axis=2); sat = arr.max(axis=2) - arr.min(axis=2)
    mask = np.clip((lum - 0.80) * 5, 0, 1) * np.clip(sat * 2.4, 0.15, 1)
    hot = Image.fromarray((arr * mask[..., None] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    return ImageChops.screen(im, Image.eval(hot, lambda v: min(255, int(v * 1.35))))
shot_of = np.zeros(n60, dtype=int)
for i, st in enumerate(starts): shot_of[st:(starts[i + 1] if i + 1 < len(starts) else n60)] = i
# ---- 3) captions at 60 fps
capdir = os.path.join(tmp, "caps"); env = dict(os.environ, CAPFPS="60"); run(sys.executable, os.path.join(HERE, "captions60.py"), vodir, capdir, str(W), str(H), f"{D:.3f}", env=env)
# ---- 4) sound design
S = []; ms = lambda x: int(max(x, 0) * 1000)
for n in order:
    if n in WHIP: S.append(("whoosh", "anoisesrc=d=0.5:c=pink:a=0.7,highpass=f=600,lowpass=f=7000,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.3", cutf[n] / 60 - 0.17, 0.5))
for t0, dur, pk in ZOOM: S.append(("thud", "sine=f=62:d=0.28,afade=t=out:st=0.02:d=0.26", t0 - 0.02, 1.9)); S.append(("zip", "anoisesrc=d=0.22:c=white:a=0.5,highpass=f=2500,afade=t=out:st=0.02:d=0.2", t0 - 0.06, 0.25))
for g in SJ.get("glows", []): S.append(("ding", "sine=f=1568:d=0.7,afade=t=out:st=0.01:d=0.69", g, 0.28)); S.append(("ding2", "sine=f=2349:d=0.5,afade=t=out:st=0.01:d=0.49", g + 0.05, 0.15))
for tn in SJ.get("nums", []): S.append(("pop", "sine=f=520:d=0.12,afade=t=out:st=0.01:d=0.11", tn, 0.5))
S.append(("boom", "sine=f=46:d=1.2,afade=t=out:st=0.04:d=1.1", SJ["boom"], 2.6))
si, parts = [], []
for i, (lab, src, dl, g) in enumerate(S):
    si += ["-f", "lavfi", "-i", src]; d = ms(dl); parts.append(f"[{i + 1}]adelay={d}|{d},volume={g}[a{i}]")
fc = ";".join(parts) + ";[0]anull[vo];[vo]" + "".join(f"[a{i}]" for i in range(len(S))) + f"amix=inputs={len(S) + 1}:normalize=0,alimiter=limit=0.85:level=0,atrim=0:{D:.3f}[a]"
sfx = os.path.join(tmp, "audio.wav"); run("ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(vodir, "vo.wav"), *si, "-filter_complex", fc, "-map", "[a]", sfx)
# ---- 5) true-60fps effects pass -> encoder
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", joined, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
grade = "eq=contrast=1.06:saturation=1.12,vignette=PI/6,unsharp=5:5:0.5,fade=t=out:st=%.3f:d=0.15,format=yuv420p" % (D - 0.15)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", "60", "-i", "-", "-i", sfx, "-vf", grade,
                        "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-r", "60", "-c:a", "aac", "-b:a", "160k", "-shortest", final], stdin=subprocess.PIPE)
random.seed(3); fsz = W * H * 3
for i in range(n60):
    buf = dec.stdout.read(fsz)
    if len(buf) < fsz: raise RuntimeError(f"interpolation incomplete at frame {i}/{n60}")   # never ship a silently truncated video
    im = Image.frombytes("RGB", (W, H), buf); k = shot_of[i]; name = order[k]; t = i / 60.0; ts = t - starts[k] / 60.0
    shot_len = ((starts[k + 1] if k + 1 < len(starts) else n60) - starts[k]) / 60.0
    zoom = 1.0 + 0.035 * ts / max(shot_len, 0.1)                                # nothing holds still: drift push
    for t0, dur, pk in ZOOM:
        if starts[k] / 60.0 <= t0 <= t: zoom = max(zoom, 1.0 + (pk - 1.0) * ease(min((t - t0) / dur, 1.0)) + 0.02 * ts)
    dx = dy = 0.0
    for t0, dur, px in SHAKE:
        if t0 <= t < t0 + dur: d = 1 - (t - t0) / dur; dx += px * d * math.sin((t - t0) * 140); dy += px * d * math.cos((t - t0) * 170) * 0.8
    lf = i - starts[k]; lt = (starts[k + 1] if k + 1 < len(starts) else n60) - 1 - i      # frames since shot start / until its end
    shiftx, blurf = 0.0, 0.0
    if name in WHIP and lf < 6: p = (6 - lf) / 7.0; shiftx = (0.0 if CALM else -W * 0.55 * p * p * (1 if k % 2 else -1)); blurf = (0.10 if CALM else 0.20) * p
    if k + 1 < len(order) and order[k + 1] in WHIP and lt < 6: p = (6 - lt) / 7.0; shiftx = (0.0 if CALM else W * 0.55 * p * p * (1 if (k + 1) % 2 else -1)); blurf = (0.10 if CALM else 0.20) * p
    tx, ty = dx - shiftx, dy
    im = im.transform((W, H), Image.AFFINE, (1 / zoom, 0, W / 2 - (W / 2 + tx) / zoom, 0, 1 / zoom, H / 2 - (H / 2 + ty) / zoom), resample=Image.BILINEAR)
    im = hblur(im, blurf); im = bloom(im)
    cp = os.path.join(capdir, f"cap_{i + 1:04d}.png")
    if os.path.exists(cp): im = im.convert("RGBA"); im.alpha_composite(Image.open(cp)); im = im.convert("RGB")
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
r = subprocess.run(["ffmpeg", "-nostats", "-i", final, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); Pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
print(f"WROTE {final} {D:.2f}s loudness={I[-1] if I else '?'} LUFS peak={Pk[-1] if Pk else '?'} dBFS")
# ---- integrity gate (idea from the ChatGPT repo): decoded stream must be exactly 60 fps, right size, exact frame count
pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=r_frame_rate,width,height,nb_read_frames", "-of", "json", final]))["streams"][0]
assert pr["r_frame_rate"] == "60/1" and (pr["width"], pr["height"]) == (W, H), pr
assert abs(int(pr["nb_read_frames"]) - n60) <= 1, ("frame count mismatch", pr["nb_read_frames"], n60)
print("ASSEMBLY VERIFIED", pr["r_frame_rate"], pr["nb_read_frames"], "frames", "mode=" + ("CALM" if CALM else "PUNCHY"))
```

=== FILE: scripts/asset_manifest.py ===
```py
"""asset_manifest.py - writes assets/manifest.json: sha256 + size of every cached asset, with the licence rule. Re-run after each new short and commit it,
so you can prove which CC0/CC-BY files a video used. Poly Haven assets are CC0 (https://polyhaven.com/license). Add attribution lines for any CC-BY asset."""
import os, json, hashlib
root = os.environ.get("ZS_CACHE", "assets"); out = []
for r, _, fs in os.walk(root):
    for f in sorted(fs):
        p = os.path.join(r, f)
        if f == "manifest.json": continue
        out.append({"file": os.path.relpath(p, root), "bytes": os.path.getsize(p), "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest()})
json.dump({"license_rule": "only CC0 or CC-BY assets; CC-BY needs attribution in the description", "files": out}, open(os.path.join(root, "manifest.json"), "w"), indent=1); print(len(out), "assets hashed")
```

=== FILE: scripts/blocky_character.py ===
```py
"""blocky_character.py - optional hero: a Minecraft-STYLE blocky humanoid, built from cubes with an ORIGINAL procedural skin
(standard 64x64 skin layout, so any 64x64 skin PNG you own the rights to can be dropped in via make_skin override / skin_path).
No Mojang assets are used. Faces -Y (toward a camera at negative Y).

    import blocky_character as bc
    skin = bc.make_skin("assets/blocky_skin.png", shirt=(0.1,0.45,0.9), pants=(0.15,0.15,0.5), hair=(0.25,0.15,0.08))   # writes a PNG
    ch = bc.build(skin_path=skin, height=1.8, loc=(0,0,0))            # dict: root, head, body, arm_l, arm_r, leg_l, leg_r
    bc.walk(ch, f0=1, f1=120, fps=30, cadence=1.7, amp=0.65, travel=(2.5, 0, 0))   # walk cycle + straight-line travel
    bc.idle(ch, f0=121, f1=240, fps=30)                                # breathing bob + head turn
Everything is keyframed with LINEAR-free smooth (sin) values every frame, so interpolation never pops.
"""
import math, os
import bpy, bmesh
from mathutils import Vector

# (name, uv_origin(px), size(px w,h,d), pivot position relative to character feet in px units: (x, y, z) of part CENTRE)
PARTS = {
    "head":  ((0, 0),   (8, 8, 8),  (0, 0, 28)),
    "body":  ((16, 16), (8, 12, 4), (0, 0, 18)),
    "arm_r": ((40, 16), (4, 12, 4), (-6, 0, 18)),
    "arm_l": ((32, 48), (4, 12, 4), (6, 0, 18)),
    "leg_r": ((0, 16),  (4, 12, 4), (-2, 0, 6)),
    "leg_l": ((16, 48), (4, 12, 4), (2, 0, 6)),
}

def make_skin(path, skin=(0.93, 0.74, 0.60), hair=(0.22, 0.14, 0.08), shirt=(0.10, 0.45, 0.90), pants=(0.14, 0.16, 0.48), shoes=(0.12, 0.12, 0.12), eyes=(0.1, 0.2, 0.55)):
    """Paint an original 64x64 skin in the standard layout."""
    buf = [0.0] * (64 * 64 * 4); c = lambda t: tuple(t) + (1.0,)                         # bpy-only: no PIL needed inside the Blender venv
    class _Px:
        def __setitem__(self, k, col):
            x, y = k; i = ((63 - y) * 64 + x) * 4; buf[i:i + 4] = col
    px = _Px()
    def box(origin, size, fn):
        u, v = origin; w, h, d = size
        regions = {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}
        for face, (x0, y0, ww, hh) in regions.items():
            for y in range(hh):
                for x in range(ww): px[x0 + x, y0 + y] = fn(face, x, y, ww, hh)
    def head(face, x, y, w, h):
        if face == "top": return c(hair)
        if face in ("left", "right", "back"): return c(hair) if y < 3 else c(skin)
        if y < 2: return c(hair)                                     # front: fringe, eyes, mouth
        if y == 4 and x in (1, 2, 5, 6): return c((1, 1, 1)) if x in (1, 6) else c(eyes)
        if y == 6 and x in (3, 4): return c((0.62, 0.30, 0.28))
        return c(skin)
    def body(face, x, y, w, h): return c(shirt)
    def arm(face, x, y, w, h): return c(skin) if y >= h - 3 else c(shirt)
    def leg(face, x, y, w, h): return c(shoes) if y >= h - 2 else c(pants)
    for n, fn in (("head", head), ("body", body), ("arm_r", arm), ("arm_l", arm), ("leg_r", leg), ("leg_l", leg)): box(PARTS[n][0], PARTS[n][1], fn)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img = bpy.data.images.new("blocky_skin_gen", 64, 64, alpha=True); img.pixels[:] = buf; img.filepath_raw = os.path.abspath(path); img.file_format = "PNG"; img.save(); return path

def _box_mesh(name, origin, size, mat):
    u, v = origin; w, h, d = size; hx, hy, hz = w / 2, d / 2, h / 2; me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    regions = {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}
    x0, x1, y0, y1, z0, z1 = -hx, hx, -hy, hy, -hz, hz           # y0 = front (-Y)
    corners = {  # BL, BR, TR, TL as seen from outside
        "front": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "back": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
        "right": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], "left": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
        "top": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "bottom": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
    for face, cs in corners.items():
        vs = [bm.verts.new(p) for p in cs]; f = bm.faces.new(vs); rx, ry, rw, rh = regions[face]
        uvs = [(rx, ry + rh), (rx + rw, ry + rh), (rx + rw, ry), (rx, ry)]                # image px (y down) -> BL,BR,TR,TL
        for lp, (ux, uy) in zip(f.loops, uvs): lp[uvl].uv = (ux / 64.0, 1 - uy / 64.0)
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(mat); return me

def build(skin_path, height=1.8, loc=(0, 0, 0), name="blocky"):
    s = height / 32.0; sc = bpy.context.scene
    mat = bpy.data.materials.new(name + "_skin"); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.9
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.abspath(skin_path)); tx.interpolation = "Closest"
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    root = bpy.data.objects.new(name + "_root", None); sc.collection.objects.link(root); root.location = Vector(loc); root.scale = (s, s, s)
    ch = {"root": root, "scale": s}
    for n, (origin, size, centre) in PARTS.items():
        w, h, d = size; piv = bpy.data.objects.new(f"{name}_{n}_pivot", None); sc.collection.objects.link(piv); piv.parent = root
        top = centre[2] + h / 2 if n.startswith(("arm", "leg")) else centre[2]                 # arms/legs swing about their top; head about its centre
        piv.location = (centre[0], centre[1], top)
        ob = bpy.data.objects.new(f"{name}_{n}", _box_mesh(n, origin, size, mat)); sc.collection.objects.link(ob); ob.parent = piv
        ob.location = (0, 0, centre[2] - top)
        for p in ob.data.polygons: p.use_smooth = False
        ch[n] = piv
    return ch

def _k(ob, f, rot=None, loc=None):
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)

def walk(ch, f0, f1, fps=30, cadence=1.7, amp=0.65, travel=(0.0, 0.0, 0.0), heading=0.0):
    """Walk cycle. cadence = steps (full cycles) per second. travel = total world displacement over the range. Sin-keyed every frame."""
    root = ch["root"]; start = Vector(root.location); n = max(f1 - f0, 1)
    for f in range(f0, f1 + 1):
        t = (f - f0) / fps; u = (f - f0) / n; ph = 2 * math.pi * cadence * t; sw = math.sin(ph) * amp
        _k(ch["leg_l"], f, (sw, 0, 0)); _k(ch["leg_r"], f, (-sw, 0, 0)); _k(ch["arm_l"], f, (-sw * 0.9, 0, 0)); _k(ch["arm_r"], f, (sw * 0.9, 0, 0))
        _k(ch["head"], f, (0, 0, math.sin(ph * 0.5) * 0.04))
        bob = abs(math.sin(ph)) * 0.9                                                       # px units (root is scaled)
        _k(root, f, rot=(0, 0, heading), loc=start + Vector(travel) * u + Vector((0, 0, bob * ch["scale"])))

def idle(ch, f0, f1, fps=30, look=0.35):
    root = ch["root"]; base = Vector(root.location)
    for f in range(f0, f1 + 1):
        t = (f - f0) / fps
        for k in ("leg_l", "leg_r"): _k(ch[k], f, (0, 0, 0))
        _k(ch["arm_l"], f, (math.sin(t * 1.6) * 0.04, 0, 0.05)); _k(ch["arm_r"], f, (-math.sin(t * 1.6) * 0.04, 0, -0.05))
        _k(ch["head"], f, (math.sin(t * 1.1) * 0.03, 0, math.sin(t * 0.7) * look))
        _k(root, f, loc=base + Vector((0, 0, math.sin(t * 1.6) * 0.2 * ch["scale"])))
```

=== FILE: scripts/captions60.py ===
```py
"""Word-by-word karaoke captions (current spoken word in yellow) rendered as a transparent PNG sequence at 24 fps.
usage: captions.py <vo_dir> <out_dir> <w> <h> <duration_s>   (needs PIL+numpy, both are in venv/)"""
import sys, os, re, json, difflib
from PIL import Image, ImageDraw, ImageFont
FPS = int(os.environ.get("CAPFPS", 24)); YELLOW = (255, 225, 26, 255); WHITE = (255, 255, 255, 255)
FONTS = ["/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
def font(size):
    for p in FONTS:
        if os.path.exists(p):
            f = ImageFont.truetype(p, size)
            try: f.set_variation_by_name("ExtraBold")
            except Exception: pass
            return f
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word_times(vo_dir):
    lines = json.load(open(os.path.join(vo_dir, "timings.json"))); wh = json.load(open(os.path.join(vo_dir, "words.json")))
    sw = []                                                     # script words with line index
    for li, L in enumerate(lines):
        for w in L["text"].split(): sw.append({"w": w, "line": li, "s": None, "e": None})
    a, b = [norm(x["w"]) for x in sw], [norm(x["w"]) for x in wh]
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n): sw[i + k]["s"], sw[i + k]["e"] = wh[j + k]["s"], wh[j + k]["e"]
    for i, x in enumerate(sw):                                  # interpolate unmatched words inside their line window
        if x["s"] is None:
            p = next((k for k in range(i - 1, -1, -1) if sw[k]["s"] is not None and sw[k]["line"] == x["line"]), None)
            q = next((k for k in range(i + 1, len(sw)) if sw[k]["s"] is not None and sw[k]["line"] == x["line"]), None)
            L = lines[x["line"]]; t0 = sw[p]["e"] if p is not None else L["start"]; t1 = sw[q]["s"] if q is not None else L["end"]
            run = [k for k in range(len(sw)) if sw[k]["s"] is None and sw[k]["line"] == x["line"] and (p is None or k > p) and (q is None or k < q)]
            idx = run.index(i); step = (t1 - t0) / len(run); x["s"], x["e"] = t0 + idx * step, t0 + (idx + 1) * step
    return sw, lines
def chunks(sw, W=360, maxw=3):
    f = font(int(W * 0.13)); out, cur = [], []
    wid = lambda ws: sum(f.getlength(t) for t in ws) + f.getlength(" ") * (len(ws) - 1)
    for x in sw:
        x["t"] = re.sub(r"[.,!?;:]", "", x["w"]).upper()
        if cur and (wid([c["t"] for c in cur] + [x["t"]]) > W * 0.88 or len(cur) >= maxw or cur[-1]["line"] != x["line"]): out.append(cur); cur = []
        cur.append(x)
        if re.search(r"[.!?,]$", x["w"]): out.append(cur); cur = []
    if cur: out.append(cur)
    return out
def draw_chunk(W, H, chunk, active, scale=1.0):
    words = [c["t"] for c in chunk]; size = int(W * 0.13 * scale); f = font(size); sp = f.getlength(" "); ws = [f.getlength(t) for t in words]; tot = sum(ws) + sp * (len(words) - 1)
    while tot > W * 0.86 and size > 12:   # auto-shrink so long words never clip
        size = int(size * 0.92); f = font(size); sp = f.getlength(' '); ws = [f.getlength(t) for t in words]; tot = sum(ws) + sp * (len(words) - 1)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - tot) / 2; y = int(H * 0.64); sw_ = max(3, int(size * 0.16))
    for i, t in enumerate(words):
        col = YELLOW if i == active else WHITE
        d.text((x + 2, y + 4), t, font=f, fill=(0, 0, 0, 150), stroke_width=sw_, stroke_fill=(0, 0, 0, 150))       # soft drop shadow
        d.text((x, y), t, font=f, fill=col, stroke_width=sw_, stroke_fill=(0, 0, 0, 255)); x += ws[i] + sp
    return im
if __name__ == "__main__":
    vo, out, W, H, D = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]); os.makedirs(out, exist_ok=True)
    sw, lines = word_times(vo); ch = chunks(sw, W); n = int(D * FPS) + FPS; blank = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cache = {}
    for i, c in enumerate(ch):                                  # chunk window: first word start -> (hold to next chunk if close)
        c0 = c[0]["s"]; c1 = c[-1]["e"] + 0.18
        if i + 1 < len(ch) and ch[i + 1][0]["s"] - c[-1]["e"] < 1.2: c1 = ch[i + 1][0]["s"] - 0.01      # hold through short pauses: never a blank gap
        for x in c: x["_w"] = (c0, c1)
        c.append({"_chunk": (c0, c1)}) if False else None
    for fi in range(n):
        t = fi / FPS; state = None
        for c in ch:
            c0, c1 = c[0]["_w"]
            if c0 <= t < c1:
                act = max([k for k, x in enumerate(c) if x["s"] <= t] or [0]); pop = min((t - c0) * 24, 3.0)
                scale = [0.82, 1.08, 1.0, 1.0][int(pop)]; state = (id(c), act, scale); chunk = c; break
        if state is None: im = blank
        else:
            if state not in cache: cache[state] = draw_chunk(W, H, chunk, state[1], state[2])
            im = cache[state]
        im.save(os.path.join(out, f"cap_{fi + 1:04d}.png"))
    print("captions", len(ch), "chunks,", n, "frames")
```

=== FILE: scripts/cb_vo.py ===
```py
"""usage: cb_vo.py <outdir> [exaggeration] [cfg_weight] [temperature] [seed]
Reads <outdir>/lines.json [{id,text,gap}], synthesizes with Chatterbox (MIT) line by line, trims, lays out on a timeline,
masters (EQ, compression, loudnorm) -> vo.wav (48 kHz), writes timings.json (per line). Word timing is done afterwards by align_words.py (per-line Whisper + strict script matching)."""
import os, sys, json, subprocess
os.environ.setdefault("TQDM_DISABLE", "1")
import numpy as np, soundfile as sf, torch
out = sys.argv[1]; ex = float(sys.argv[2]) if len(sys.argv) > 2 else 0.35
cfg = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5; tp = float(sys.argv[4]) if len(sys.argv) > 4 else 0.7
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 7
lines = json.load(open(os.path.join(out, "lines.json")))
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device="cpu"); SR = m.sr
def trim(w, thr=0.012, pad=int(0.04 * SR)):
    idx = np.where(np.abs(w) > thr)[0]
    return w if len(idx) == 0 else w[max(idx[0] - pad, 0): idx[-1] + pad]
tracks, t, timings = [], 0.4, []
for L in lines:
    torch.manual_seed(seed)
    w = m.generate(L["text"], exaggeration=ex, cfg_weight=cfg, temperature=tp).squeeze().numpy().astype(np.float32)
    w = trim(w); fi = int(0.01 * SR); w[:fi] *= np.linspace(0, 1, fi); w[-fi:] *= np.linspace(1, 0, fi)
    d = len(w) / SR; timings.append({"id": L["id"], "text": L["text"], "start": round(t, 3), "end": round(t + d, 3)})
    tracks.append((t, w)); print("LINE", L["id"], round(d, 2), flush=True); t += d + L["gap"]
buf = np.zeros(int((t + 0.8) * SR), dtype=np.float32)
for s, w in tracks: a = int(s * SR); buf[a:a + len(w)] += w
raw = os.path.join(out, "vo_raw.wav"); sf.write(raw, buf, SR)
chain = "highpass=f=80,equalizer=f=250:width_type=q:w=1:g=-1.5,acompressor=threshold=-21dB:ratio=3:attack=4:release=70:makeup=4,equalizer=f=3200:width_type=q:w=1:g=2.5,lowpass=f=11000,loudnorm=I=-16:TP=-1.5:LRA=7"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", chain, "-ar", "48000", os.path.join(out, "vo.wav")], check=True)
json.dump(timings, open(os.path.join(out, "timings.json"), "w"), indent=1)
print("VOICE DONE", "END", round(t, 2), "- now run: python3 scripts/align_words.py", out, flush=True)
```

=== FILE: scripts/cue_timeline.py ===
```py
"""Frame-exact cue envelopes; evaluate in global 30 FPS coordinates, never per shot."""
import math

def cue_frame(seconds,fps=30):
    if seconds is None:return None
    if not math.isfinite(seconds) or seconds<0:raise ValueError("Invalid cue")
    return math.floor(seconds*fps+.5)+1

def piecewise(x,keys):
    if x<=keys[0][0]:return keys[0][1]
    for (a,y),(b,z) in zip(keys,keys[1:]):
        if x<=b:return y+(z-y)*(x-a)/(b-a)
    return keys[-1][1]

def number_scale(frame,cue):
    return 0. if cue is None else piecewise(frame-cue,[(-1,0.),(0,0.),(3,1.08),(8,1.)])

def glow_strength(frame,cue):
    return 0. if cue is None else piecewise(frame-cue,[(-2,0.),(3,1.5),(18,0.)])

def label_keys(start,stop,cue):
    if start<1 or stop<start:raise ValueError("Invalid shot")
    return {**{1:0.,max(1,start-1):0.},**{f:number_scale(f,cue) for f in range(start,stop+1)},stop+1:0.}

def label_visible(frame,start,stop,cue):
    return start<=frame<=stop and number_scale(frame,cue)>1e-5
```

=== FILE: scripts/framecheck.py ===
```py
"""framecheck.py - per-frame safe-margin verification (idea adopted from the ChatGPT repo's all-frame bounds check).
Catches clipped hero objects and 3D text BEFORE the long render.

Use inside a Blender scene script after the cameras/markers are built:
    import framecheck as fc
    rep = fc.check(scene, heroes=[hero_root, ...], texts=[text_obj, ...], margin=0.08, step=3)
    fc.report(rep)            # prints a summary, raises SystemExit(1) when anything leaves the safe area

margin = fraction of the frame kept free on every side (0.08 = 8%). The 60 fps assembly may zoom up to 1.06x, so use >= 0.06.
Text objects are only judged on frames where they are visible (scale > 0.5 of their key size).
"""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def _descendants(o):
    out = [o]
    for c in o.children: out += _descendants(c)
    return out

def _points(objs):
    pts = []
    for root in objs:
        for o in _descendants(root):
            if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render:
                pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts

def _excursion(scene, cam, pts):
    pr = [world_to_camera_view(scene, cam, p) for p in pts]
    if not pr or any(v.z <= 0 for v in pr): return None
    lo = [min(v[i] for v in pr) for i in (0, 1)]; hi = [max(v[i] for v in pr) for i in (0, 1)]
    return lo, hi

def check(scene, heroes=(), texts=(), margin=0.08, step=3, first=None, last=None):
    """Return dict: {'bad': [(frame, name, lo, hi)], 'frames': n, 'margin': margin}.
    heroes: objects that must sit inside the safe area whenever they are on screen (overlap the frame centre).
    texts : 3D text objects, judged only while visible (evaluated scale > half of custom prop key_fit, default 1)."""
    first = first or scene.frame_start; last = last or scene.frame_end; bad = []; n = 0
    for f in sorted(set(list(range(first, last + 1, step)) + [last])):
        scene.frame_set(f); bpy.context.view_layer.update(); cam = scene.camera; n += 1
        for kind, group in (("hero", heroes), ("text", texts)):
            for o in group:
                if kind == "text" and o.scale.x <= 0.5 * o.get("key_fit", 1.0): continue
                ex = _excursion(scene, cam, _points([o]))
                if ex is None:
                    if kind == "text": bad.append((f, o.name, "behind camera", None))
                    continue
                lo, hi = ex
                if kind == "hero" and not (lo[0] < 0.5 < hi[0] and lo[1] < 0.5 < hi[1]): continue   # not the subject of this shot
                if min(lo) < margin - 1e-3 or max(hi) > 1 - margin + 1e-3:
                    bad.append((f, o.name, [round(x, 3) for x in lo], [round(x, 3) for x in hi]))
    return {"bad": bad, "frames": n, "margin": margin}

def report(rep, fail=True):
    print(f"FRAMECHECK frames={rep['frames']} margin={rep['margin']} problems={len(rep['bad'])}", flush=True)
    for b in rep["bad"][:30]: print("  OUT OF SAFE AREA", b, flush=True)
    if rep["bad"] and fail: raise SystemExit("framecheck failed: fix framing/size, then re-run")
```

=== FILE: scripts/project_config.py ===
```py
"""project_config.py <project.json> - validate a short BEFORE spending render time (rules adapted from the ChatGPT repo's project schema).
Checks: id format, factual shorts list sources, asset licence is CC0/CC-BY, exactly 7 script lines, 65-95 words, gaps 0-2 s,
numbers are spelled as words (no digits in narration), cue lines exist. Exit code 1 + message on the first failure."""
import json, re, sys, os
def need(ok, msg):
    if not ok: raise SystemExit("PROJECT INVALID: " + msg)
def load(path):
    p = json.load(open(path)); base = os.path.dirname(os.path.abspath(path))
    need(re.fullmatch(r"[a-z0-9_-]+", p.get("id", "")), "id must be lowercase letters/digits/_/-")
    need(isinstance(p.get("fiction"), bool), "fiction must be true or false")
    need(p["fiction"] or p.get("sources"), "a factual short needs a sources list (2+ independent sources per number)")
    need(not p["fiction"] or "(fiction)" in p.get("title", "").lower(), "fiction titles must contain (fiction)")
    need(p.get("asset_license") in ("CC0", "CC-BY"), "asset_license must be CC0 or CC-BY")
    sp = p["script"] if os.path.isabs(p["script"]) else os.path.join(base, p["script"]); lines = json.load(open(sp)); p["_lines"] = lines
    need(len(lines) == 7, "script needs exactly 7 lines (hook, context, key number, detail, proof, twist setup, punchline)")
    ids = [l["id"] for l in lines]; need(len(set(ids)) == 7, "line ids must be unique")
    need(all(isinstance(l["text"], str) and l["text"].strip() and 0 <= l["gap"] <= 2 for l in lines), "each line needs text and 0<=gap<=2")
    words = sum(len(l["text"].split()) for l in lines); need(65 <= words <= 95, f"script is {words} words; must be 65-95")
    need(not any(re.search(r"\d", l["text"]) for l in lines), "spell numbers as words in narration (no digits)")
    for c in p.get("cues", []): need(c["line"] in ids, f"cue refers to unknown line {c['line']}")
    return p
if __name__ == "__main__":
    p = load(sys.argv[1]); print("PROJECT OK", p["id"], sum(len(l["text"].split()) for l in p["_lines"]), "words,", len(p.get("sources", [])), "sources")
```

=== FILE: scripts/qa_gate.py ===
```py
"""qa_gate.py <video.mp4> [w h] - final gate before upload. Prints PASS/FAIL per check and writes <video>.gate.json + <video>.contact.png (12 frames).
Checks: 60 fps exactly, size, duration 26-48 s, integrated loudness -16 +/-1 LUFS, true peak <= -0.5 dBFS, no frozen start (hook moves in first 2 s),
and unique frames (no duplicated/stuck video). Look at the contact sheet yourself too: clipped text, tiny hero, wrong facts."""
import sys, json, subprocess, re, hashlib, os
v = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 540; H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=r_frame_rate,width,height,nb_read_frames:format=duration", "-of", "json", v]))
st = pr["streams"][0]; dur = float(pr["format"]["duration"])
r = subprocess.run(["ffmpeg", "-nostats", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); P = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
res = {"fps_is_60": st["r_frame_rate"] == "60/1", "size_ok": (st["width"], st["height"]) == (W, H), "duration_26_48": 26 <= dur <= 48, "loudness_ok": abs(I + 16) <= 1.0, "peak_ok": P <= -0.5}
tmp = v + ".frames"; os.makedirs(tmp, exist_ok=True); hs = []
for k, t in enumerate([0.2, 1.0, 1.9] + [dur * (i + 1) / 10 for i in range(9)]):
    f = f"{tmp}/{k:02d}.png"; subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", "scale=270:480", f], check=True); hs.append(hashlib.md5(open(f, "rb").read()).hexdigest())
res["hook_moves"] = hs[0] != hs[2]; res["frames_unique"] = len(set(hs)) == len(hs)
from PIL import Image
sheet = Image.new("RGB", (270 * 6, 480 * 2))
for k in range(12): sheet.paste(Image.open(f"{tmp}/{k:02d}.png"), ((k % 6) * 270, (k // 6) * 480))
sheet.save(v + ".contact.png"); res.update(duration=round(dur, 2), lufs=I, peak_dbfs=P, frames=int(st["nb_read_frames"]))
json.dump(res, open(v + ".gate.json", "w"), indent=1)
for k, ok in res.items():
    if isinstance(ok, bool): print(("PASS " if ok else "FAIL "), k)
print("duration", res["duration"], "lufs", I, "peak", P, "frames", res["frames"]); sys.exit(0 if all(x for x in res.values() if isinstance(x, bool)) else 1)
```

=== FILE: scripts/reconcile_words.py ===
```py
"""Strict script/transcript reconciliation using observed word intervals only."""
import functools,json,re,math
from pathlib import Path

ONES="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS="zero ten twenty thirty forty fifty sixty seventy eighty ninety".split()
def spell(n):
    if n<20:return ONES[n]
    if n<100:return TENS[n//10]+(" "+ONES[n%10] if n%10 else "")
    if n<1000:return ONES[n//100]+" hundred"+(" "+spell(n%100) if n%100 else "")
    if n<1000000:return spell(n//1000)+" thousand"+(" "+spell(n%1000) if n%1000 else "")
    return str(n)
def norm(s):return re.sub(r"[^a-z0-9]","",s.casefold())
def word_forms(s):
    raw=s.casefold().strip(" \t.,;:!?")
    compact=norm(raw)
    out={compact}
    m=re.fullmatch(r"[\d,]+",raw)
    if m:
        n=int(raw.replace(",",""))
        out.add(norm(spell(n)))
        if 1100<=n<=2099:
            hi,lo=n//100,n%100
            out.add(norm(spell(hi)+" hundred"+(" "+spell(lo) if lo else "")))
            if lo==0:out.add(norm(spell(hi)+" hundred"))
            elif lo<10:out.update({norm(spell(hi)+" oh "+spell(lo)),norm(spell(hi)+" o "+spell(lo))})   # year style: nineteen oh one
            else:out.add(norm(spell(hi)+" "+spell(lo)))                                                # nineteen twenty four
    # A transcribed numeric range is one measured interval, not invented sub-word timings.
    m=re.fullmatch(r"([\d,]+)[–—-]([\d,]+)",raw)
    if m:
        a,b=(int(m.group(i).replace(",","")) for i in (1,2))
        def variants(n):
            v=[spell(n)]
            if 1100<=n<=1999:v.append(spell(n//100)+" hundred"+(" "+spell(n%100) if n%100 else ""))
            return v
        out.update(norm(x+" to "+y) for x in variants(a) for y in variants(b))
    return out

def forms(tokens):
    result={""}
    for token in tokens:result={a+b for a in result for b in word_forms(token)}
    return result

def reconcile_line(text,raw,line):
    expected=text.split()
    n,m=len(expected),len(raw)
    if not n or not m:raise ValueError(f"Missing observed speech for line {line}")
    for w in raw:
        if not (math.isfinite(float(w["start"])) and math.isfinite(float(w["end"])) and w["end"]>=w["start"]):
            raise ValueError(f"Invalid measured word interval in line {line}")
    if any(a["start"]>b["start"] for a,b in zip(raw,raw[1:])):raise ValueError(f"Unordered measured words in line {line}")
    # Precompute only small contiguous group spellings. No approximate substitution is accepted.
    ef={(i,k):forms(expected[i:i+k]) for i in range(n) for k in range(1,min(8,n-i)+1)}
    rf={(j,k):forms([w["word"] for w in raw[j:j+k]]) for j in range(m) for k in range(1,min(4,m-j)+1)}
    @functools.lru_cache(None)
    def solve(i,j):
        if i==n:
            return (sum(2+float(x.get("probability",0)) for x in raw[j:]),tuple(("skip",k,1) for k in range(j,m)))
        if j==m:return None
        candidates=[]
        # Unexpected raw words are retained in the report, never displayed as scripted captions.
        tail=solve(i,j+1)
        if tail is not None:candidates.append((tail[0]+2+float(raw[j].get("probability",0)),(("skip",j,1),)+tail[1]))
        for k in range(1,min(8,n-i)+1):
            for q in range(1,min(4,m-j)+1):
                if not (ef[i,k]&rf[j,q]):continue
                tail=solve(i+k,j+q)
                if tail is None:continue
                cost=.025*(k+q-2)+.002*sum(1-float(w.get("probability",0)) for w in raw[j:j+q])
                candidates.append((tail[0]+cost,(("match",i,k,j,q),)+tail[1]))
        return min(candidates,key=lambda x:x[0]) if candidates else None
    result=solve(0,0)
    if result is None:
        raise ValueError(f"Line {line} cannot be matched to every scripted token using observed intervals: expected={text!r}; observed={' '.join(w['word'] for w in raw)!r}")
    out=[];extras=[];low=[]
    for op in result[1]:
        if op[0]=="skip":
            extras.append(dict(raw[op[1]]));continue
        _,i,k,j,q=op;chunk=raw[j:j+q]
        canonical=" ".join(expected[i:i+k])
        # Preserve a numeric transcription as a single displayed interval where possible.
        display=chunk[0]["word"] if q==1 and k>1 and re.search(r"\d",chunk[0]["word"]) else canonical
        probability=min(float(w.get("probability",0)) for w in chunk)
        item={"word":display,"start":chunk[0]["start"],"end":max(w["end"] for w in chunk),"probability":probability,"line":line,"script_text":canonical,"observed":[w["word"] for w in chunk],"expected_tokens":k}
        out.append(item)
        if probability<.35:low.append({"script_text":canonical,"probability":probability,"start":item["start"],"end":item["end"]})
    assert sum(w["expected_tokens"] for w in out)==n
    return out,extras,low

def reconcile(project,raw):
    clean=[];report={"expected_words":sum(len(l["text"].split()) for l in project["_lines"]),"raw_words":len(raw),"lines":[],"unexpected_words":[],"low_confidence_matches":[],"requires_listener_review":True,"timings_invented":False}
    for l in project["_lines"]:
        words,extras,low=reconcile_line(l["text"],[w for w in raw if w["line"]==l["id"]],l["id"])
        clean.extend(words);report["unexpected_words"].extend(extras)
        report["low_confidence_matches"].extend(dict(x,line=l["id"]) for x in low)
        report["lines"].append({"line":l["id"],"matched_expected_words":sum(w["expected_tokens"] for w in words),"unexpected_raw_words":len(extras)})
    if any(x["start"]>y["start"] for x,y in zip(clean,clean[1:])):raise ValueError("Non-monotonic reconciled words")
    report["caption_intervals"]=len(clean)
    report["matched_expected_words"]=sum(w["expected_tokens"] for w in clean)
    report["all_script_words_matched"]=report["expected_words"]==report["matched_expected_words"]
    report["high_confidence_unexpected"]=[w for w in report["unexpected_words"] if float(w.get("probability",0))>=.65]
    return clean,report
```

=== FILE: scripts/scene_skeleton.py ===
```py
"""scene_skeleton.py <mode> <project.json> ...   GENERIC 7-shot scene driven entirely by a project JSON (hero model, textures, cues).
Start every NEW short from this file; copy it to scripts/scene_<slug>.py and customise the SET DRESSING block only.

  plan   <project>                                  -> out/<id>_meta.json (shots, cue times for assemble60b)   [system or bpy python]
  check  <project> <out> 360 640 1                  -> per-frame safe-margin check (hero + 3D text). MUST pass before rendering
  stills <project> <out> <w> <h> <spp> <frames..>   -> QA stills; LOOK at every shot
  anim   <project> <out> <w> <h> <spp> [a b]        -> render frames a..b (resumable, atomic writes)

Rules baked in (from the ChatGPT repo + my own scars): one shot per narrated line, cut 0.10 s before each line, smooth camera (no jitter),
hero is a real CC0 model scaled to a fixed height and fitted so it stays inside an 8% safe margin, 3D text pops on measured word times and is
kept inside the frame, nothing is ever keyed from guessed timing.
"""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); FPS = 30
mode, proj_path = sys.argv[1], sys.argv[2]; P = json.load(open(proj_path)); base = os.path.dirname(os.path.abspath(proj_path))
VO = P["vo_dir"]; T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
LINES = [l["id"] for l in json.load(open(os.path.join(base, P["script"])))]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def word_time(w, line):                                  # measured start of a SCRIPT word inside its line (words.json is script-matched)
    for x in WD:
        toks = [norm(t) for t in (x.get("script_text") or x["word"]).split()] + [norm(x["word"])]
        if any(t.startswith(norm(w)) for t in toks) and T[line]["start"] - 0.05 <= x["start"] <= T[line]["end"] + 0.05: return x["start"]
    raise SystemExit(f"cue word '{w}' not found in line '{line}' - check words.json / project cues")
fr = lambda t: int(round(t * FPS)) + 1
END_T = T[LINES[-1]]["end"] + 0.9; N = fr(END_T)
SHOT = {}
for i, l in enumerate(LINES):
    a = 1 if i == 0 else fr(T[l]["start"] - 0.10); b = N if i == len(LINES) - 1 else fr(T[LINES[i + 1]]["start"] - 0.10) - 1; SHOT[l] = (a, b)
CUES = [(c, word_time(c["word"], c["line"])) for c in P.get("cues", [])]
if mode == "plan":
    os.makedirs("out", exist_ok=True)
    meta = {"order": LINES, "shots": {l: list(SHOT[l]) for l in LINES}, "glows": [t for _, t in CUES], "nums": [t for _, t in CUES], "zoom": [[t, 0.16, 1.06] for _, t in CUES], "shake": [], "whip": LINES[1:], "boom": END_T - 0.85, "cuts": [SHOT[l][0] for l in LINES]}
    json.dump(meta, open(f"out/{P['id']}_meta.json", "w")); print("N", N, "dur", round(END_T, 2)); [print(l, *SHOT[l], round((SHOT[l][1] - SHOT[l][0] + 1) / FPS, 2), "s") for l in LINES]; sys.exit()
import bpy
import zshorts as z, framecheck as fc
from mathutils import Vector
out = sys.argv[3]; W_, H_, SPP = (int(x) for x in sys.argv[4:7])
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False); s.cycles.denoising_quality = "FAST"; s.render.use_persistent_data = True
z.sky(z.ph_hdri(P["hdri"]), 0.7); ACC = tuple(P["accent"]); D2R = math.radians
ease = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, t)))
# ------------------------------------------------ SET DRESSING (customise per short)
wall = z.ground(z.ph_tex(P["wall_tex"]), size=16, tile=7); wall.rotation_euler = (D2R(90), 0, 0); wall.location = (0, 3.0, 4.0); wall.scale = (1, 0.6, 1)
floor = z.ground(z.ph_tex(P["floor_tex"]), size=40, tile=12)
hero = z.prop(z.ph_model(P["hero_model"])); bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(hero))
HERO_H = P.get("hero_height", 1.4); k = HERO_H / (hi.z - lo.z); hero.scale = (k,) * 3; bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(hero))
hero.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2 + 0.4, -lo.z + P.get("hero_lift", 0.0))); bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(hero)); CEN = (lo + hi) / 2
def light(kind, loc, energy, color, size=2.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    o = bpy.data.objects.new(kind, ld); s.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return ld
light("AREA", (-3, -2, 3.2), 260, (0.6, 0.72, 1.0), 2.5, (D2R(75), 0, D2R(-40))); light("AREA", (3, -2, 2.4), 200, (1.0, 0.8, 0.6), 2.5, (D2R(80), 0, D2R(40)))
pulse = light("POINT", (CEN.x, CEN.y - 0.8, CEN.z), 0, ACC)                                 # accent light pulses on every cue ("glow")
for f in range(1, N + 1, 2):
    t = (f - 1) / FPS; v = 0.25
    for _, tc in CUES:
        if tc <= t <= tc + 1.2: v = max(v, 0.25 + 1.2 * math.sin(math.pi * (t - tc) / 1.2) ** 0.7)
    pulse.energy = 300 * v; pulse.keyframe_insert("energy", frame=f)
# ------------------------------------------------ cameras: one per shot, smooth dolly, lens fitted so the hero stays inside the margin
SAFE = 0.08
CAMS = {}
def cam_shot(name, p0, p1, aim0, aim1, lens=32):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam)
    aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = ease((f - a) / max(b - a, 1)); cam.location = Vector(p0).lerp(Vector(p1), u); cam.keyframe_insert("location", frame=f); aim.location = Vector(aim0).lerp(Vector(aim1), u); aim.keyframe_insert("location", frame=f)
    s.timeline_markers.new(name, frame=a).camera = cam; CAMS[name] = cam
    if s.camera is None: s.camera = cam
R = 5.0   # base distance; each shot alternates side, height and distance so the video never feels static
for i, l in enumerate(LINES):
    side = (-1) ** i; d = R * (0.55 if i in (1, 3, 5) else 0.85); h = CEN.z + (0.2 if i % 2 else 0.5)
    cam_shot(l, (CEN.x + side * 1.2, CEN.y - d, h), (CEN.x + side * 0.4, CEN.y - d * 0.82, h * 0.98), (CEN.x, CEN.y, CEN.z), (CEN.x, CEN.y, CEN.z * 1.02), lens=30)
# ------------------------------------------------ 3D cue text: parented to the SHOT'S CAMERA inside the frustum (idea from the ChatGPT repo),
# so it can never drift out of frame; scaled so its width is <= 62% of the frame (1.25x pop overshoot stays < 78%); only shown while its shot is on screen.
from bpy_extras.object_utils import world_to_camera_view
TEXTS = []
def text3d(txt, t_in, line, hold=1.8, depth=2.3, screen_y=0.80):
    cam = CAMS[line]; a, b = SHOT[line]; hold = min(hold, (b - fr(t_in)) / FPS - 0.12)
    if hold < 0.4: raise SystemExit(f"cue '{txt}' leaves <0.4 s of its shot; move the cue or lengthen the line")
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = 0.2; cu.extrude = 0.016; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.parent = cam
    corners = cam.data.view_frame(scene=s); zc = abs(corners[0].z); ys = [v.y * depth / zc for v in corners]; ob.location = (0, min(ys) + (max(ys) - min(ys)) * screen_y, -depth)
    bpy.context.view_layer.update(); pts = [world_to_camera_view(s, cam, ob.matrix_world @ Vector(q)) for q in ob.bound_box]
    wid = max(v.x for v in pts) - min(v.x for v in pts); fit = min(1.0, 0.62 / max(wid, 1e-6)); ob["key_fit"] = fit
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*ACC, 1); em.inputs["Strength"].default_value = 1.3
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m); f0 = fr(t_in)
    for f, v in ((f0 - 1, .001), (f0, .001), (f0 + 4, 1.25 * fit), (f0 + 7, fit), (f0 + int(hold * FPS), fit), (f0 + int(hold * FPS) + 3, .001)): ob.scale = (max(v, .001),) * 3; ob.keyframe_insert("scale", frame=f)
    ob.scale = (.001,) * 3; TEXTS.append(ob)
for c, t in CUES: text3d(c["text"], t, c["line"])
s.frame_start, s.frame_end = 1, N
if mode == "check":
    rep = fc.check(s, heroes=[hero], texts=TEXTS, margin=SAFE - 0.02, step=2); fc.report(rep); sys.exit(0)
os.makedirs(out, exist_ok=True)
if mode == "stills":
    for f in (int(x) for x in sys.argv[7:]): s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[7]) if len(sys.argv) > 7 else 1; b = int(sys.argv[8]) if len(sys.argv) > 8 else N; s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
```

=== FILE: scripts/short_barrel.py ===
```py
"""Short: why an oil barrel is 42 gallons. usage: short_barrel.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps comes from interpolation + 60 fps post effects (assemble60b.py)."""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo5"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"fortytwo": ("42", "fortytwo"), "hundreds": ("1400s", "hundreds", "fourteenhundreds"), "tierce": ("tierce", "tears", "tiers", "tears"), "forty": ("40", "forty"), "fifty": ("50", "fifty"), "three": ("300", "three")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
CUT = {"S1": 0.0, "S2": T["king"]["start"] - 0.10, "S3": T["ship"]["start"] - 0.10, "S4": T["mess"]["start"] - 0.10,
       "S5": T["fix"]["start"] - 0.10, "S6": T["weight"]["start"] - 0.10, "S7": T["twist"]["start"] - 0.10}
ORDER = list(CUT); SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
# ---- key moments (seconds)
t42a = word("fortytwo", 0, T["hook"]["end"]); t42b = word("fortytwo", T["king"]["start"] - 0.05, T["king"]["end"]); t_tierce = word("tierce", T["king"]["start"] - 0.05)
t_king = word("king", T["king"]["start"] - 0.05); t_wine = word("wine", T["king"]["start"] - 0.05)
t_40 = word("forty", T["mess"]["start"] - 0.05, T["mess"]["end"]); t_50 = word("fifty", T["mess"]["start"] - 0.05)
t_agreed = word("agreed", T["fix"]["start"] - 0.05); t_300 = word("three", T["weight"]["start"] - 0.05); t_wrestle = word("wrestle", T["weight"]["start"] - 0.05)
t_hund = word("hundreds", T["twist"]["start"] - 0.05); t_wine2 = word("wine", T["twist"]["start"] - 0.05)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    GL = [t42a, t_tierce, t_agreed, t_wrestle, t_wine2]; NU = [t42a, t42b, t_40, t_50, t_300, t_hund]
    ZM = [[t42a, 0.18, 1.30], [t_tierce, 0.16, 1.20], [t_40, 0.16, 1.04], [t_agreed, 0.18, 1.05], [t_300, 0.18, 1.12], [t_hund, 0.20, 1.32]]
    SK = [[t42a, 0.30, 14], [t_300, 0.35, 18], [t_hund, 0.45, 22]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sb_meta.json", "w")); sys.exit()
import zshorts as z, zh, bpy
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W, H, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
s = z.reset(W, H, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri("abandoned_parking"), strength=0.75, rot_deg=0); z.sun(elev=19, azim=205, strength=4.4, color=(1.0, 0.84, 0.64), angle=2.5)
z.ground(z.ph_tex("asphalt_02"), size=300, tile=120)
GOLD = (1.0, 0.62, 0.05); WINE = (0.62, 0.05, 0.14); CYAN = (1.0, 0.86, 0.12)
BARREL = f"{A}/ph/barrel_03_1k/barrel_03_1k.gltf"
# ---------- a standing barrel template normalised to height 1.0 (bottom on the ground, centred)
tmpl = z.prop(BARREL); bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(tmpl)); hgt = hi.z - lo.z; tmpl.scale = (1 / hgt,) * 3; bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(tmpl)); tmpl.location -= Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); bpy.context.view_layer.update()
RAD = (hi.x - lo.x) / 2; z.hide_tree(tmpl)
def own_mats(root):                                      # unique materials per instance so each barrel can glow alone
    ms = []
    for o in z._descendants(root):
        if o.type == "MESH":
            o.data = o.data.copy()
            for i, m in enumerate(o.data.materials):
                nm = m.copy(); o.data.materials[i] = nm; ms.append(nm)
    return ms
def barrel(x, y=0.0, sc=1.0, rot=0.0):
    r = z.clone_prop(tmpl); r.location = (x, y, 0); r.scale = (sc, sc, sc); r.rotation_euler.z = rot; return r, own_mats(r)
def glow_mats(ms, frames, color=(0.12, 0.45, 1.0), peak=0.9):
    f0, f1, f2 = frames
    for m in ms:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None: continue
        b.inputs["Emission Color"].default_value = (*color, 1)
        for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
            b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def G(ms, t, hold=1.0, color=(0.12, 0.45, 1.0)): glow_mats(ms, (fr(t), fr(t + 0.2), fr(t + hold)), color)
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.03; cu.align_x = "CENTER"; cu.bevel_depth = 0.01
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (math.radians(90), 0, rotz)
    m = bpy.data.materials.new("m_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.1
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m)
    f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def crown(loc, t_in, t_out, spin=True):
    mt = bpy.data.materials.new("gold"); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1.0, 0.62, 0.08, 1); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.22
    b.inputs["Emission Color"].default_value = (1.0, 0.55, 0.05, 1); b.inputs["Emission Strength"].default_value = 0.35
    root = bpy.data.objects.new("crown", None); s.collection.objects.link(root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.30, depth=0.14, location=(0, 0, 0)); ring = bpy.context.object; ring.data.materials.append(mt); ring.parent = root
    for k in range(7):
        a = k * 2 * math.pi / 7
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.075, radius2=0.0, depth=0.26, location=(0.285 * math.cos(a), 0.285 * math.sin(a), 0.19)); c = bpy.context.object; c.data.materials.append(mt); c.parent = root
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(0.285 * math.cos(a), 0.285 * math.sin(a), 0.33)); g = bpy.context.object; g.data.materials.append(mt); g.parent = root
    f_in, f_out = fr(t_in), fr(t_out)
    for f, k, dz in ((f_in - 1, 0.001, 0.8), (f_in, 0.001, 0.8), (f_in + 7, 1.15, 0.12), (f_in + 11, 1.0, 0.0), (f_out, 1.0, 0.0), (f_out + 3, 0.001, 0.0)):
        root.scale = (k, k, k); root.location = (loc[0], loc[1], loc[2] + dz); root.keyframe_insert("scale", frame=f); root.keyframe_insert("location", frame=f)
    if spin:
        for f in range(f_in, f_out + 1, 6): root.rotation_euler.z = (f - f_in) * 0.07; root.keyframe_insert("rotation_euler", frame=f)
    root.scale = (0.001,) * 3; return root
def lamp(x, y): z.prop(z.ph_model("street_lamp_01"), loc=(x, y, 0))
# ================= SET A (x=0): hero tierce for S1, S2, S6, S7
BH = 1.15; hero, hm = barrel(0, 0, BH)
G(hm, t42a, 1.4); G(hm, t_tierce, 1.2); G(hm, t_wrestle, 1.4); G(hm, t_wine2, 1.8)
num("42", (0.0, -0.40 * BH, 0.64 * BH), t42a, hold=1.5, size=0.42, color=CYAN)
num("42 GAL", (0.0, -0.40 * BH, 0.64 * BH), t42b, hold=2.2, size=0.24, color=CYAN)
num("300+ LB", (0.0, -0.40 * BH, 0.64 * BH), t_300, hold=2.3, size=0.17, color=(1.0, 0.30, 0.10))
num("1400s", (0.0, -0.40 * BH, 0.64 * BH), t_hund, hold=2.0, size=0.26, color=GOLD)
crown((0.0, 0.0, BH + 0.20), t_king, T["king"]["end"] + 0.4)
crown((0.0, 0.0, BH + 0.20), t_wine2, T["twist"]["end"] + 0.7)
# rock the barrel under the weight (S6)
a6, b6 = SHOT["S6"]
for f in range(a6, b6 + 1, 2):
    k = (f - a6) / max(b6 - a6, 1); hero.rotation_euler.z = 0.0
    hero.rotation_euler.x = math.radians(2.2) * math.sin((f - a6) * 0.9) * (1 - k * 0.5); hero.rotation_euler.y = math.radians(1.6) * math.sin((f - a6) * 1.3)
    hero.keyframe_insert("rotation_euler", frame=f)
for f in (a6 - 1, b6 + 1): hero.rotation_euler = (0, 0, 0); hero.keyframe_insert("rotation_euler", frame=f)
for x in (-5.5, 6.0): lamp(x, 3.0)
# ================= SET B (x=25..): rolling barrels for S3 (shipping)
a3, b3 = SHOT["S3"]
rt, R = z.barrel_template(BARREL, scale=1.0 / hgt * 0.62)
z.hide_tree(rt)
for k, (xs, delay) in enumerate(((23.0, 0), (24.4, 4), (25.8, 8), (27.2, 12), (28.6, 16))):
    keys = z.sim_roll(xs, xs + 7.5, a3 + delay, vmax=3.0, acc=4.0, dec=3.0, f_end=b3 + 2, fps=FPS)
    z.roll_instance(rt, R, xs, 0.0 + (0.0 if k % 2 == 0 else -0.5), keys, frame_first=1)
for x in (21.0, 33.0): lamp(x, 3.0)
# ================= SET C (x=60..): the 1866 mess, then the fix (S4, S5)
SIZES = [0.82, 0.93, 1.05, 1.17, 1.30]; LAB = ["40", "42", "45", "48", "50"]; XS = [60 + 0.86 * i for i in range(5)]
a4, b4 = SHOT["S4"]; a5, b5 = SHOT["S5"]; C_ALL = []
for i, (sc, lab, x) in enumerate(zip(SIZES, LAB, XS)):
    r, ms = barrel(x, 0, sc * 0.88); C_ALL += ms
    # morph to the common size at the S5 cut ("the cask everyone already had" = 1.0 * 0.88)
    r.scale = (sc * 0.88,) * 3; r.keyframe_insert("scale", frame=a5 - 1)
    tgt = 1.0 * 0.88; r.scale = (tgt,) * 3; r.keyframe_insert("scale", frame=a5 + 10)
for i, x in enumerate(XS):                                   # size labels float above the row, pop on forty / fifty
    t_in = t_40 + (0.0 if i == 0 else (t_50 - t_40) * (i / 4.0) * 0.9)
    num(LAB[i], (x, -0.9, 0.88 * SIZES[i] + 0.38), t_in, hold=max(T["mess"]["end"] - t_in + 0.15, 0.8), size=0.24, color=(1.0, 0.45, 0.1))
num("42", (XS[2], -0.9, 1.45), t_agreed, hold=2.4, size=0.42, color=CYAN)
glow_mats(C_ALL, (fr(t_agreed), fr(t_agreed + 0.2), fr(t_agreed + 1.8)), (0.12, 0.45, 1.0), 0.45)
for x in (57.0, 66.5): lamp(x, 3.0)
# ================= cameras (one per shot, bound by markers)
def ease(t): return t * t * (3 - 2 * t)
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
def cam_shot(name, posf, aimf, lens=30, fstop=3.2, shake=0.012):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); p = posf(u, f); q = aimf(u, f)
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        cam.location = Vector(p) + Vector(j); cam.keyframe_insert("location", frame=f); aim.location = q; aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
cam_shot("S1", mv((-0.9, -3.0, 0.45), (-0.25, -2.2, 0.80)), mv((0.0, 0.0, 0.55), (0.0, 0.0, 0.72)), lens=36, fstop=2.8)
cam_shot("S2", mv((1.3, -3.4, 0.55), (0.5, -2.7, 1.20), 0.9), mv((0.0, 0.0, 0.80), (0.0, 0.0, 1.05)), lens=34, fstop=2.8)
cam_shot("S3", lambda u, f: (23.8 + 6.0 * u, -3.8, 0.45 + 0.25 * u), lambda u, f: (24.8 + 6.2 * u, 0.0, 0.40), lens=32, fstop=4.0)
cam_shot("S4", mv((61.6, -8.5, 0.95), (61.7, -7.9, 1.0)), mv((61.7, 0.0, 0.85), (61.7, 0.0, 0.85)), lens=30, fstop=4.0)
cam_shot("S5", mv((62.0, -8.2, 0.9), (61.8, -7.6, 1.05)), mv((61.7, 0.0, 0.85), (61.7, 0.0, 0.95)), lens=30, fstop=4.0)
cam_shot("S6", mv((0.6, -2.9, 0.4), (0.2, -2.3, 0.75)), mv((0.0, 0.0, 0.62), (0.0, 0.0, 0.70)), lens=38, fstop=9.0)
cam_shot("S7", mv((-0.9, -3.6, 0.5), (-0.3, -2.9, 1.3)), mv((0.0, 0.0, 0.85), (0.0, 0.0, 1.10)), lens=34, fstop=2.8)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
```

=== FILE: scripts/short_bulb.py ===
```py
"""Short: Centennial Light (reference scene). usage:
  short_bulb.py plan                                   shot lengths + cue times, writes out/sbulb_meta.json
  short_bulb.py check <out> 360 640 1                   per-frame safe-margin check of hero + 3D text (fails if anything leaves the 6% safe area)
  short_bulb.py stills <out> <w> <h> <spp> <frames..>   QA stills
  short_bulb.py anim <out> <w> <h> <spp> [start end]    render a frame range (resumable)
Camera is SMOOTH by default (CAM_SHAKE=0). Set env CAM_SHAKE=0.008 for the old hand-held jitter."""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo8"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"1901": ("1901", "nineteen", "190"), "four": ("4", "four", "for"), "1924": ("1924", "nineteen", "twenty"), "1000": ("1000", "thousand", "1,000"), "oh": ("oh", "o", "0")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def W(w, line, fb=0.5):
    try: return word(w, T[line]["start"] - 0.05, T[line]["end"] + 0.05)
    except KeyError: return T[line]["start"] + fb
def fr(t): return int(round(t * FPS)) + 1
LINES = ["hook", "made", "dim", "off", "record", "cartel", "twist"]; ORDER = ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
CUT = {n: (0.0 if i == 0 else T[l]["start"] - 0.10) for i, (n, l) in enumerate(zip(ORDER, LINES))}; SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
t_1901 = W("1901", "hook", 2.2); t_hand = W("handblown", "made", 0.2); t_carbon = W("carbon", "made", 1.9)
t_four = W("four", "dim", 1.3); t_night = W("nightlight", "dim", 2.3)
t_off = W("off", "off", 2.7); t_few = W("few", "off", 3.2)
t_guin = W("guinness", "record", 0.1); t_long = W("longest", "record", 1.1)
t_die = W("die", "cartel", 1.1); t_capped = W("capped", "cartel", 5.0); t_hours = W("hours", "cartel", 6.4); t_1000 = W("1000", "cartel", 5.8)
t_plan = W("planned", "twist", 0.9)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    print({k: round(v, 2) for k, v in dict(t1901=t_1901, hand=t_hand, carbon=t_carbon, four=t_four, night=t_night, off=t_off, few=t_few, guin=t_guin, long=t_long, die=t_die, capped=t_capped, t1000=t_1000, hours=t_hours, plan=t_plan).items()})
    GL = [t_1901, t_hand, t_four, t_off, t_guin, t_capped, t_plan]; NU = [t_1901, t_hand, t_four, t_off, t_guin, t_1000, t_plan]
    ZM = [[t_1901, 0.18, 1.2], [t_hand, 0.16, 1.12], [t_four, 0.16, 1.12], [t_off, 0.16, 1.1], [t_guin, 0.16, 1.15], [t_capped, 0.18, 1.18], [t_plan, 0.2, 1.2]]
    SK = [[t_1901, 0.30, 12], [t_guin, 0.30, 12], [t_hours, 0.35, 16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sbulb_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
import framecheck as fc
CAM_SHAKE = float(os.environ.get('CAM_SHAKE', '0'))
TEXTS = []
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_, H_, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.glossy_bounces = 6; s.cycles.transmission_bounces = 8; s.cycles.max_bounces = 8
z.sky("assets/ph/abandoned_parking_1k.hdr", 0.7)
D2R = math.radians; ORANGE = (1.0, 0.42, 0.05); WARM = (1.0, 0.55, 0.15); GOLD = (1.0, 0.7, 0.1); RED = (1.0, 0.22, 0.1); CYAN = (0.2, 0.8, 1.0)
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); return m, em
def key(ob, f, loc=None, rot=None, scl=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if scl is not None: ob.scale = scl; ob.keyframe_insert("scale", frame=f)
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(90), 0, rotz)
    m, _ = emat(color, 1.3, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; TEXTS.append(ob); return ob
# ------------------------------------------------ models
BULB_T = z.prop(z.ph_model("lightbulb_01")); z.hide_tree(BULB_T); bpy.context.view_layer.update()
lo, hi = z._world_bounds(z._descendants(BULB_T)); BH = hi.z - lo.z; BULB_T.scale = (1.0 / BH,) * 3; BULB_T.location = (-(lo.x + hi.x) / 2 / BH, -(lo.y + hi.y) / 2 / BH, -lo.z / BH); BULB_T.rotation_euler = (0, 0, 0)
# normalised bulb: base at z=0, top of glass at z=1.0; glass centre approx z=0.66
BCZ = 0.66
def filament_curve(name, mat):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.006; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); pts = [(-0.15, 0.0, 0.26)]
    for i in range(41):
        a = math.pi - math.pi * i / 40; pts.append((0.15 * math.cos(a), 0.0, BCZ + 0.15 * math.sin(a) + 0.012 * math.sin(a * 30)))
    pts.append((0.15, 0.0, 0.26)); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (c[0], c[1], c[2], 1)
    ob = bpy.data.objects.new(name, cu); s.collection.objects.link(ob); cu.materials.append(mat); return ob
def make_bulb(name, top, scale=1.0):
    """Bulb hangs base-up: `top` = world point of the screw base; glass hangs below. Outer root r has scale `scale` and is flipped (rot x = pi)."""
    r = bpy.data.objects.new(name + "_r", None); s.collection.objects.link(r); r.location = Vector(top); r.scale = (scale,) * 3; r.rotation_euler = (math.pi, 0, 0)
    c = z.clone_prop(BULB_T); c.parent = r; c.matrix_parent_inverse.identity()
    fm, fem = emat(ORANGE, 0.0, name + "_fil"); fil = filament_curve(name + "_f", fm); fil.parent = r
    hm = bpy.data.materials.new(name + "_halo"); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*ORANGE, 1); em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.0
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.36, location=(0, 0, BCZ)); halo = bpy.context.object; halo.data.materials.append(hm); halo.parent = r; halo.location = (0, 0, BCZ); halo.visible_shadow = False
    return {"root": r, "fem": fem, "mix": mx, "halo": halo, "top": top, "scale": scale}
def cord_to(b, ztop, mat):
    x, y, zt = b["top"]; L = ztop - zt
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.02, depth=L, location=(x, y, zt + L / 2)); o = bpy.context.object; o.data.materials.append(mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.06 * b["scale"] / 0.85 + 0.02, depth=0.22 * b["scale"] / 0.85, location=(x, y, zt + 0.08)); k = bpy.context.object; k.data.materials.append(mat)
def glow(b, level_fn, f0=1, f1=None):
    f1 = f1 or N
    for f in range(f0, f1 + 1, 2):
        v = level_fn((f - 1) / FPS)
        b["fem"].inputs["Strength"].default_value = 5.0 * v; b["fem"].inputs["Strength"].keyframe_insert("default_value", frame=f)
        b["mix"].inputs[0].default_value = 0.10 * min(v, 1.4); b["mix"].inputs[0].keyframe_insert("default_value", frame=f)
def pulse_fn(base, pulses):  # pulses [(t, peak, hold)]
    def f(t):
        v = base(t) if callable(base) else base
        for tp, pk, hd in pulses:
            if tp <= t <= tp + hd: u = (t - tp) / hd; v = max(v, v + (pk - v) * (math.sin(math.pi * min(u * 1.0, 1.0)) ** 0.7))
        return v
    return f
# ------------------------------------------------ set A: fire station corner (X = 0)
def wall(x, y, w=14, h=7, tex="brick_wall_001", tile=7):
    g = z.ground(z.ph_tex(tex), size=w, tile=tile); g.rotation_euler = (D2R(90), 0, 0); g.location = (x, y, h / 2 - 0.5); g.scale = (1, h / w, 1); return g
floor = z.ground(z.ph_tex("asphalt_02"), size=40, tile=12); floor.location = (0, 0, 0)
wall(0, 3.0, 16, 9)
EXT = z.prop(z.ph_model("korean_fire_extinguisher_01")); LAD = z.prop(z.ph_model("wooden_ladder")); ALM = z.prop(z.ph_model("fire_alarm"))
def fit(root, height, loc, rotz=0.0):
    bpy.context.view_layer.update(); lo, hi = z._world_bounds(z._descendants(root)); k = height / (hi.z - lo.z); root.scale = (k,) * 3; bpy.context.view_layer.update()
    lo, hi = z._world_bounds(z._descendants(root)); root.rotation_euler.z = D2R(rotz); root.location = Vector((loc[0] - (lo.x + hi.x) / 2, loc[1] - (lo.y + hi.y) / 2, loc[2] - lo.z))
fit(EXT, 1.1, (-1.5, 2.2, 0.0), 20); fit(ALM, 0.5, (1.8, 2.85, 2.2)); ALM.rotation_euler.x = D2R(0)
fit(LAD, 3.4, (2.4, 2.2, 0.0), 0); LAD.rotation_euler.x = D2R(-12); bpy.context.view_layer.update()
CORD_Z = 7.5; HERO_TOP = 3.4; HERO_S = 1.2; HERO_Z = HERO_TOP - HERO_S
hero = make_bulb("hero", (0, 0.4, HERO_TOP), HERO_S)
cm = bpy.data.materials.new("cord"); cm.use_nodes = True; cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1); cm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
cord_to(hero, CORD_Z, cm)
# lights for set A
def light(kind, loc, energy, color, size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    if kind == "POINT": ld.shadow_soft_size = 0.15
    ob = bpy.data.objects.new(kind, ld); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; return ob, ld
hero_pt, hero_ld = light("POINT", (0, 0.1, HERO_TOP - BCZ * HERO_S), 0, WARM)
def hero_level(t):
    v = 1.0
    if t > t_four - 0.3: v = 1.0 - 0.62 * seg(t, t_four - 0.3, t_four + 0.6)
    return v
HP = pulse_fn(hero_level, [(t_1901, 1.55, 1.2), (t_hand, 1.6, 0.9), (t_four, 0.8, 1.0), (t_off, 1.2, 1.2), (t_guin, 1.6, 1.4), (t_plan, 1.6, 1.8)])
glow(hero, HP)
for f in range(1, N + 1, 2):
    hero_ld.energy = 900 * HP((f - 1) / FPS); hero_ld.keyframe_insert("energy", frame=f)
light("AREA", (-3.2, -1.5, 3.0), 260, (0.55, 0.7, 1.0), 2.5, (D2R(75), 0, D2R(-40)))
light("AREA", (3.2, -1.5, 2.4), 200, (1.0, 0.75, 0.55), 2.5, (D2R(80), 0, D2R(40)))
light("AREA", (0, -3.0, 0.6), 90, (0.9, 0.9, 1.0), 3.0, (D2R(80), 0, 0))
# ------------------------------------------------ set B: bulb wall for the cartel (X = 40)
XB = 40.0
wall(XB, 3.0, 22, 12, "concrete_block_wall", 8)
fl2 = z.ground(z.ph_tex("asphalt_02"), size=40, tile=12); fl2.location = (XB, 0, -0.5)
COLS, ROWS = 4, 5; SPX, SPZ = 0.95, 1.18; grid = []; random.seed(5)
BS = 0.85; TOPB = 5.7
cells = [(c, r) for r in range(ROWS) for c in range(COLS)]; mid = (1, 2); blist = []; hero2 = None
def cellpos(c, r): return (XB + (c - (COLS - 1) / 2) * SPX, 0.4, 6.6 - r * SPZ)
for (c, r) in cells:
    x, y, zt = cellpos(c, r)
    b = make_bulb(f"b{c}{r}", (x, y, zt), BS); cord_to(b, zt + 0.3, cm)
    if (c, r) == mid: hero2 = b
    else: blist.append(b)
random.shuffle(blist)
t_d0 = t_capped - 0.1; t_d1 = T["cartel"]["end"] - 0.15; stag = (t_d1 - t_d0) / max(len(blist), 1)
for i, b in enumerate(blist):
    td = t_d0 + i * stag
    def lv(t, td=td):
        if t < td: return 0.8
        u = (t - td)
        if u < 0.22: return 0.8 * (0.5 + 0.5 * (math.sin(u * 60) > 0)) * (1 - u / 0.22)
        return 0.0
    glow(b, lv)
hero2_fn = lambda t: 0.9 if t < t_plan - 0.2 else 1.0 + 0.5 * seg(t, t_plan - 0.2, t_plan + 0.3)
glow(hero2, hero2_fn)
hx, hy, hz = hero2["top"]
hp2, hld2 = light("POINT", (hx, -0.4, hz - BCZ * BS), 0, WARM)
for f in range(1, N + 1, 2): hld2.energy = 240 * hero2_fn((f - 1) / FPS); hld2.keyframe_insert("energy", frame=f)
light("AREA", (XB - 3.0, -2.0, 3.0), 300, (0.55, 0.7, 1.0), 3.0, (D2R(80), 0, D2R(-35)))
light("AREA", (XB + 3.0, -2.0, 2.0), 200, (0.9, 0.85, 1.0), 3.0, (D2R(80), 0, D2R(35)))
# ------------------------------------------------ texts
HC = HERO_TOP - BCZ * HERO_S
TXZ = HC + 1.2
num("1901", (0.0, -0.2, HC + 1.0), t_1901, 1.7, 0.40, GOLD)
num("HANDBLOWN", (0.0, -0.3, HC + 0.85), t_hand, 1.9, 0.115, WARM)
num("4 WATTS", (0.0, -0.3, HC + 0.95), t_four, 2.0, 0.24, WARM)
num("24/7", (0.0, -0.3, TXZ), t_off, 2.2, 0.50, CYAN)
num("WORLD RECORD", (0.0, -0.3, HC + 0.95), t_guin, 2.2, 0.125, GOLD)
hxz = hz - BCZ * BS
num("1,000 HOURS", (XB, -0.4, 6.1), t_1000, 2.0, 0.26, RED)
num("PLANNED OBSOLESCENCE", (hx, -0.4, hxz + 1.25), t_plan, 2.0, 0.10, RED)
# ------------------------------------------------ cameras
def cam_shot(name, posf, aimf, lens=30, fstop=8.0, shake=None):
    shake = CAM_SHAKE if shake is None else shake
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); p = posf(u, f); q = aimf(u, f)
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        cam.location = Vector(p) + Vector(j); cam.keyframe_insert("location", frame=f); aim.location = q; aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
cam_shot("S1", mv((0.3, -4.2, HC + 0.3), (0.1, -3.2, HC + 0.2)), mv((0, 0.4, HC + 0.5), (0, 0.4, HC + 0.3)), lens=30, fstop=7.0)
cam_shot("S2", mv((0.7, -2.7, HC + 0.2), (0.3, -2.3, HC + 0.15)), mv((0, 0.4, HC + 0.1), (0, 0.4, HC + 0.1)), lens=32, fstop=5.0)
cam_shot("S3", mv((-0.5, -3.0, HC + 0.2), (-0.1, -2.6, HC + 0.15)), mv((0, 0.4, HC + 0.3), (0, 0.4, HC + 0.3)), lens=30, fstop=7.0)
cam_shot("S4", mv((1.0, -4.6, 3.1), (0.4, -3.8, 2.9)), mv((0.2, 0.8, 2.9), (0.2, 0.8, 2.8)), lens=30, fstop=9.0)
cam_shot("S5", mv((-0.3, -3.2, HC + 0.3), (0.2, -2.6, HC + 0.2)), mv((0, 0.4, HC + 0.4), (0, 0.4, HC + 0.3)), lens=30, fstop=7.0)
cam_shot("S6", mv((XB + 0.2, -6.6, 4.0), (XB + 0.1, -5.8, 3.9)), mv((XB, 0.4, 4.0), (XB, 0.4, 4.0)), lens=30, fstop=11.0)
cam_shot("S7", mv((XB + 0.1, -5.8, 3.9), (hx, -3.2, hxz + 0.3), 1.0), mv((XB, 0.4, 4.0), (hx, 0.4, hxz + 0.3)), lens=30, fstop=8.0)
s.frame_start, s.frame_end = 1, N
if mode == "check":
    rep = fc.check(s, heroes=[hero["root"], hero2["root"]], texts=TEXTS, margin=0.06, step=2); fc.report(rep); sys.exit(0)
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
```

=== FILE: scripts/short_manhole.py ===
```py
"""Short: why manhole covers are round. usage: short_manhole.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]
Timeline = 30 fps real frames; 60 fps via assemble60b.py."""
import sys, os, json, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo6"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"three": ("300", "three"), "diagonal": ("diagonal", "diagnol", "diagonally"), "triangle": ("triangle", "triangles")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def W(w, line, fb=0.5):
    try: return word(w, T[line]["start"] - 0.05, T[line]["end"] + 0.05)
    except KeyError: return T[line]["start"] + fb
def fr(t): return int(round(t * FPS)) + 1
END_T = T["twist"]["end"] + 0.9; N = fr(END_T)
ORDER = ["S1", "S2", "S3", "S4", "S5", "S6"]; LINES = ["hook", "drop", "edge", "circle", "weight", "twist"]
CUT = {n: (0.0 if i == 0 else T[l]["start"] - 0.10) for i, (n, l) in enumerate(zip(ORDER, LINES))}; SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
t_round = W("round", "hook", 1.0); t_sq = W("square", "drop", 0.4); t_fall = W("fall", "drop", 1.2); t_hole = W("hole", "drop", 2.2)
t_edge = W("edge", "edge", 0.9); t_line = W("line", "edge", 1.4); t_diag = W("diagonal", "edge", 2.0); t_down = W("down", "edge", 2.9)
t_same = W("same", "circle", 1.0); t_angle = W("angle", "circle", 2.5)
t_300 = W("three", "weight", 2.6); t_tri = W("triangle", "twist", 2.6); t_const = W("constant", "twist", 3.3)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    print({k: round(v, 2) for k, v in dict(round=t_round, sq=t_sq, fall=t_fall, hole=t_hole, edge=t_edge, line=t_line, diag=t_diag, down=t_down, same=t_same, angle=t_angle, t300=t_300, tri=t_tri, const=t_const).items()})
    GL = [t_round, t_fall, t_diag, t_same, t_300, t_const]; NU = [t_round, t_sq, t_diag, t_same, t_300, t_const]
    ZM = [[t_round, 0.18, 1.22], [t_fall, 0.16, 1.15], [t_diag, 0.16, 1.15], [t_same, 0.16, 1.12], [t_300, 0.18, 1.22], [t_const, 0.2, 1.25]]
    SK = [[t_round, 0.30, 12], [t_300, 0.35, 18], [t_tri, 0.40, 20]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["twist"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sm_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_, H_, SPP = (int(x) for x in sys.argv[3:6]); A = z.CACHE
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
z.sky(z.ph_hdri("abandoned_parking"), strength=0.75, rot_deg=0); z.sun(elev=24, azim=205, strength=4.4, color=(1.0, 0.86, 0.68), angle=2.5)
gp = z.ground(z.ph_tex("asphalt_02"), size=300, tile=120); GMAT = gp.data.materials[0]; bpy.data.objects.remove(gp)
ORANGE = (1.0, 0.40, 0.04); CYAN = (0.15, 0.85, 1.0); GOLD = (1.0, 0.62, 0.05); RED = (1.0, 0.25, 0.12)
CD = 0.06; RC = 0.50; HC = 0.47                           # cover thickness, cover radius, hole radius (cover 6% wider than hole)
# ---------------- shapes
def circle(r, n=96): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def square(side, k=24):
    h = side / 2; pts = []
    for (x0, y0, x1, y1) in ((-h, -h, h, -h), (h, -h, h, h), (h, h, -h, h), (-h, h, -h, -h)):
        pts += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    return pts
def reuleaux(w, k=32):
    rc = w / math.sqrt(3); V = [(rc * math.cos(math.radians(90 + 120 * i)), rc * math.sin(math.radians(90 + 120 * i))) for i in range(3)]; pts = []
    for i in range(3):
        a, b, c = V[i], V[(i + 1) % 3], V[(i + 2) % 3]
        a0 = math.atan2(a[1] - c[1], a[0] - c[0]); a1 = math.atan2(b[1] - c[1], b[0] - c[0]); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        pts += [(c[0] + w * math.cos(a0 + d * j / k), c[1] + w * math.sin(a0 + d * j / k)) for j in range(k)]
    return pts
def scaled(pts, k): return [(x * k, y * k) for x, y in pts]
def mat(col, rough=0.4, metal=0.0, name="m"):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Emission Color"].default_value = (*ORANGE, 1); b.inputs["Emission Strength"].default_value = 0.0; return m
def mesh_obj(name, bm, m, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); ob.location = loc
    if m is not None: me.materials.append(m)
    return ob
def prism(name, pts, z0, z1, m, loc=(0, 0, 0)):
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(hi); bm.faces.new(lo[::-1])
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return mesh_obj(name, bm, m, loc)
def ring_flat(name, inner, outer, zz, m, loc=(0, 0, 0)):
    bm = bmesh.new(); I = [bm.verts.new((x, y, zz)) for x, y in inner]; O = [bm.verts.new((x, y, zz)) for x, y in outer]; n = len(inner)
    for i in range(n): bm.faces.new((I[i], O[i], O[(i + 1) % n], I[(i + 1) % n]))
    return mesh_obj(name, bm, m, loc)
def ground_hole(hole, cx, depth=4.0):
    n = len(hole); outer = []
    for x, y in hole:
        a = math.atan2(y, x); outer.append((75 * math.cos(a), 75 * math.sin(a)))
    bm = bmesh.new(); I = [bm.verts.new((x, y, 0)) for x, y in hole]; O = [bm.verts.new((x, y, 0)) for x, y in outer]
    for i in range(n): bm.faces.new((I[i], O[i], O[(i + 1) % n], I[(i + 1) % n]))
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / 300 + 0.5, l.vert.co.y / 300 + 0.5)
    g = mesh_obj("gnd", bm, GMAT, (cx, 0, 0))
    B = [None] * n; bm2 = bmesh.new(); T_ = [bm2.verts.new((x, y, 0)) for x, y in hole]; Bm = [bm2.verts.new((x, y, -depth)) for x, y in hole]
    for i in range(n): bm2.faces.new((T_[i], T_[(i + 1) % n], Bm[(i + 1) % n], Bm[i]))
    bm2.faces.new(Bm[::-1]); bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces[:])
    mesh_obj("shaft", bm2, mat((0.012, 0.012, 0.014), 0.9, 0.0, "shaft"), (cx, 0, 0))
def cover(name, pts, cx, cz=CD / 2):
    body = prism(name, pts, -CD / 2, CD / 2, mat((0.10, 0.10, 0.12), 0.45, 0.7, "cov"), (cx, 0, cz))
    inset = prism(name + "_in", scaled(pts, 0.80), CD / 2, CD / 2 + 0.014, mat((0.26, 0.26, 0.29), 0.40, 0.7, "cov_in"), (0, 0, 0)); inset.parent = body
    return body, [body.data.materials[0], inset.data.materials[0]]
def pulse(ms, t, hold=1.0, color=ORANGE, peak=0.9):
    f0, f1, f2 = fr(t), fr(t + 0.18), fr(t + hold)
    for m in ms:
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*color, 1)
        for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f1 + 6, peak * 0.7), (f2, 0.0)):
            b.inputs["Emission Strength"].default_value = v; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
def num(txt, loc, t_in, hold=1.6, size=0.3, color=GOLD, rotz=0.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (math.radians(90), 0, rotz)
    m = bpy.data.materials.new("m_" + txt); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 1.1
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); cu.materials.append(m)
    f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def glow_bar(loc, size, rotz, t_in, t_out, color=CYAN):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc); b = bpy.context.object; b.dimensions = size; b.rotation_euler.z = rotz
    m = bpy.data.materials.new("bar"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = 2.0
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o.inputs[0]); b.data.materials.append(m)
    f0, f1 = fr(t_in), fr(t_out); sz = tuple(size)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.0), (f1, 1.0), (f1 + 3, 0.001)):
        b.scale = (sz[0] * k, sz[1] * k, sz[2] * k); b.keyframe_insert("scale", frame=f)
    b.scale = (0.001,) * 3
    return b
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def key(ob, f, loc=None, rot=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
lamp_t = z.prop(z.ph_model("street_lamp_01")); z.hide_tree(lamp_t)
def lamp(x, y):
    r = z.clone_prop(lamp_t); r.location = (x, y, 0); return r
# ---------------- sets (one per shot, 160 units apart so each has its own ground/hole)
X1, X2, X3, X4, X5, X6 = 0.0, 160.0, 320.0, 480.0, 640.0, 800.0
SQ_H = 0.94; SQ_C = 1.0
H = {"round": circle(HC), "sq": square(SQ_H), "reu": reuleaux(0.94)}
for x, k in ((X1, "round"), (X2, "sq"), (X3, "sq"), (X4, "round"), (X5, "round"), (X6, "reu")): ground_hole(H[k], x)
for x in (X1, X2, X3, X4, X5, X6): lamp(x - 4.0, 3.5); lamp(x + 5.5, 4.5)
D2R = math.radians
# ---- S1 hook: disc rolls in on edge, topples onto the hole at "round"
a1, b1 = SHOT["S1"]; c1, m1 = cover("c1", circle(RC), X1); c1.rotation_mode = "ZXY"
t0 = 0.05; t_roll_end = max(t_round - 0.50, 0.9); t_land = t_round - 0.04; x_start = -3.4
for f in range(a1, b1 + 1):
    t = (f - 1) / FPS
    if t < t_roll_end:
        u = max(0.0, (t - t0) / (t_roll_end - t0)); x = x_start + (-0.25 - x_start) * u; tilt = 90.0; zc = RC + 0.0; spin = -(x - x_start) / RC
    else:
        u = seg(t, t_roll_end, t_land); x = -0.25 * (1 - u); tilt = 90.0 * (1 - u * u); zc = RC * (1 - u) * (1 - u) + CD / 2; spin = -(-0.25 - x_start) / RC
        if t > t_land:
            bnc = 0.045 * math.exp(-(t - t_land) * 9) * abs(math.sin((t - t_land) * 18)); zc = CD / 2 + bnc
    key(c1, f, (X1 + x, 0, zc), (D2R(tilt), 0, spin))
pulse(m1, t_round, 1.3)
num("ROUND?", (X1, -0.15, 0.85), t_round, hold=1.6, size=0.22, color=GOLD)
# ---- S2: square cover tilts, aligns, plunges through its own square hole
a2, b2 = SHOT["S2"]; c2, m2 = cover("c2", square(SQ_C), X2); c2.rotation_mode = "XYZ"
tl0, tl1 = t_sq - 0.10, t_sq + 0.38; ty1 = t_fall - 0.12; tp1 = t_fall + 0.50
def square_drop(c, X, f0, f1, tl0, tl1, ty0, ty1, tp0, tp1):
    for f in range(f0, f1 + 1):
        t = (f - 1) / FPS; u = seg(t, tl0, tl1); v = seg(t, ty0, ty1); w = (t - tp0) / max(tp1 - tp0, 1e-6)
        tilt = 90 * u; zc = CD / 2 + (RC + 0.06 - CD / 2) * u; yaw = 45 * v
        if w > 0: zc = (RC + 0.06) - 5.2 * (min(w, 1.6) ** 2)
        key(c, f, (X, 0, zc), (D2R(tilt), 0, D2R(yaw)))
square_drop(c2, X2, a2, b2, tl0, tl1, tl1 - 0.02, ty1, ty1, tp1)
rg = ring_flat("ring2", H["sq"], scaled(H["sq"], 1.10), 0.006, None, (X2, 0, 0)); rm = mat((0, 0, 0));
rm.node_tree.nodes.clear(); em = rm.node_tree.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*RED, 1); o = rm.node_tree.nodes.new("ShaderNodeOutputMaterial"); rm.node_tree.links.new(em.outputs[0], o.inputs[0]); rg.data.materials.append(rm)
for f, v in ((fr(t_fall) - 1, 0.0), (fr(t_fall), 0.0), (fr(t_fall + 0.25), 4.0), (fr(t_fall + 1.4), 0.0)):
    em.inputs["Strength"].default_value = v; em.inputs["Strength"].keyframe_insert("default_value", frame=f)
num("SQUARE", (X2, -0.15, 1.15), t_sq, hold=1.7, size=0.26, color=RED)
# ---- S3: replay slowly: stand on edge, diagonal bar appears, align, drop
a3, b3 = SHOT["S3"]; c3, m3 = cover("c3", square(SQ_C), X3); c3.rotation_mode = "XYZ"
square_drop(c3, X3, a3, b3, t_edge - 0.55, t_edge + 0.15, t_line + 0.10, t_diag + 0.12, t_down - 0.05, t_down + 0.50)
dg = SQ_H * math.sqrt(2)
glow_bar((X3, 0, 0.012), (dg, 0.045, 0.02), D2R(45), t_line + 0.05, t_down + 0.35)
# ---- S4: round cover stands on edge, sinks until it jams on the rim, then spins through every angle
a4, b4 = SHOT["S4"]; c4, m4 = cover("c4", circle(RC), X4); c4.rotation_mode = "XYZ"
tdrop = CUT["S4"] + 0.25; zstuck = RC - 0.329
for f in range(a4, b4 + 1):
    t = (f - 1) / FPS; w = max(0.0, (t - tdrop) / 0.45)
    if t < tdrop: zc = 1.35
    elif w < 1: zc = 1.35 - (1.35 - zstuck) * w * w
    else: zc = zstuck + 0.05 * math.exp(-(w - 1) * 5) * abs(math.sin((w - 1) * 9))
    yaw = 215 * seg(t, tdrop + 0.45, t_angle + 0.5)
    key(c4, f, (X4, 0, zc), (D2R(90), 0, D2R(yaw)))
pulse(m4, tdrop + 0.45, 1.8, ORANGE, 0.8)
num("SAME WIDTH", (X4, -0.15, 1.45), t_same, hold=2.0, size=0.16, color=CYAN)
# ---- S5: heavy slam onto the hole, 300 lb
a5, b5 = SHOT["S5"]; c5, m5 = cover("c5", circle(RC), X5)
tslam = CUT["S5"] + 0.12
for f in range(a5, b5 + 1):
    t = (f - 1) / FPS; w = (t - tslam) / 0.28
    if w < 0: zc = 2.6
    elif w < 1: zc = CD / 2 + 2.6 * (1 - w * w)
    else: zc = CD / 2 + 0.06 * math.exp(-(w - 1) * 6) * abs(math.sin((w - 1) * 10))
    key(c5, f, (X5, 0, zc), (0, 0, D2R(10) * (t - tslam)))
pulse(m5, t_300 - 0.1, 1.6, ORANGE, 0.85)
num("300 LB", (X5, -0.15, 0.80), t_300, hold=2.0, size=0.22, color=RED)
# ---- S6: Reuleaux cover turns between two fixed rails and always touches both (constant width)
a6, b6 = SHOT["S6"]; RW = 1.0; c6, m6 = cover("c6", reuleaux(RW), X6); c6.rotation_mode = "XYZ"
base = reuleaux(RW)
def shift_for(psi):
    cs, sn = math.cos(psi), math.sin(psi); xs = [x * cs - y * sn for x, y in base]; return -(max(xs) + min(xs)) / 2
tr0 = CUT["S6"] + 0.2
for f in range(a6, b6 + 1):
    t = (f - 1) / FPS; psi = D2R(540) * seg(t, tr0, T["twist"]["end"] + 0.6)
    key(c6, f, (X6 + shift_for(psi), 0, CD / 2), (0, 0, psi))
for sx in (-1, 1): glow_bar((X6 + sx * (RW / 2 + 0.014), 0, 0.045), (0.028, 1.15, 0.09), 0.0, CUT["S6"] + 0.05, T["twist"]["end"] + 0.8)
pulse(m6, t_tri, 1.8, ORANGE, 0.8)
# ================= cameras
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(3)]
def cam_shot(name, posf, aimf, lens=30, fstop=6.0, shake=0.010):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); p = posf(u, f); q = aimf(u, f)
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        cam.location = Vector(p) + Vector(j); cam.keyframe_insert("location", frame=f); aim.location = q; aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
off = lambda X, p: (X + p[0], p[1], p[2])
cam_shot("S1", mv(off(X1, (-0.4, -2.7, 1.6)), off(X1, (0.1, -2.3, 1.35))), mv(off(X1, (-0.6, 0, 0.35)), off(X1, (0.0, 0, 0.3))), lens=30)
cam_shot("S2", mv(off(X2, (1.2, -2.7, 1.5)), off(X2, (0.5, -2.3, 1.3))), mv(off(X2, (0, 0, 0.35)), off(X2, (0, 0, 0.2))), lens=30)
cam_shot("S3", mv(off(X3, (0.9, -2.4, 1.7)), off(X3, (0.3, -2.0, 1.45))), mv(off(X3, (0, 0, 0.4)), off(X3, (0, 0, 0.1))), lens=30)
cam_shot("S4", mv(off(X4, (1.3, -2.6, 1.5)), off(X4, (0.7, -2.3, 1.35))), mv(off(X4, (0, -0.3, 0.4)), off(X4, (0, -0.3, 0.3))), lens=30)
cam_shot("S5", mv(off(X5, (0.7, -2.4, 0.9)), off(X5, (0.3, -2.0, 1.2))), mv(off(X5, (0, -0.35, 0.3)), off(X5, (0, -0.35, 0.3))), lens=30)
cam_shot("S6", mv(off(X6, (0.0, -1.8, 2.3)), off(X6, (0.0, -1.5, 2.0))), mv(off(X6, (0, -0.55, 0.2)), off(X6, (0, -0.55, 0.2))), lens=30)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
```

=== FILE: scripts/short_window.py ===
```py
"""Short: why airplane windows have a tiny hole. usage: short_window.py plan | stills <out> <w> <h> <spp> <frames..> | anim <out> <w> <h> <spp> [start end]"""
import sys, os, json, math, re, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30; VO = "vo7"
T = {t["id"]: t for t in json.load(open(f"{VO}/timings.json"))}; WD = json.load(open(f"{VO}/words.json"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
ALIAS = {"tiny": ("tiny", "teeny"), "inner": ("inner", "enner", "inter")}
def word(w, after=0.0, before=1e9):
    cands = ALIAS.get(w, (w,))
    for x in WD:
        if norm(x["w"]) in cands and after - 1e-6 <= x["s"] <= before: return x["s"]
    raise KeyError(w)
def W(w, line, fb=0.5):
    try: return word(w, T[line]["start"] - 0.05, T[line]["end"] + 0.05)
    except KeyError: return T[line]["start"] + fb
def fr(t): return int(round(t * FPS)) + 1
END_T = T["fog"]["end"] + 0.9; N = fr(END_T)
ORDER = ["S1", "S2", "S3", "S4", "S5", "S6"]; LINES = ["hook", "layers", "push", "hole", "outer", "fog"]
CUT = {n: (0.0 if i == 0 else T[l]["start"] - 0.10) for i, (n, l) in enumerate(zip(ORDER, LINES))}; SHOT = {}
for i, n in enumerate(ORDER):
    a = fr(CUT[n]); b = (fr(CUT[ORDER[i + 1]]) - 1) if i + 1 < len(ORDER) else N; SHOT[n] = (a, b)
t_tiny = W("tiny", "hook", 0.9); t_hole1 = W("hole", "hook", 1.3)
t_outer2 = W("outer", "layers", 1.2); t_mid2 = W("middle", "layers", 1.7); t_inner2 = W("inner", "layers", 2.3)
t_cabin = W("cabin", "push", 1.0); t_out = W("outward", "push", 2.0)
t_mid4 = W("middle", "hole", 1.3); t_lets = W("lets", "hole", 2.0); t_gap = W("gap", "hole", 3.2)
t_outer5 = W("outer", "outer", 0.7); t_full = W("full", "outer", 1.4)
t_moist = W("moisture", "fog", 0.9); t_fog = W("fog", "fog", 2.4)
if sys.argv[1] == "plan":
    print("N", N, "dur", round(END_T, 2)); [print(n, a, b, round((b - a + 1) / FPS, 2), "s") for n, (a, b) in SHOT.items()]
    print({k: round(v, 2) for k, v in dict(tiny=t_tiny, hole1=t_hole1, outer2=t_outer2, mid2=t_mid2, inner2=t_inner2, cabin=t_cabin, out=t_out, mid4=t_mid4, lets=t_lets, gap=t_gap, outer5=t_outer5, full=t_full, moist=t_moist, fog=t_fog).items()})
    GL = [t_hole1, t_outer2, t_out, t_lets, t_full, t_moist]; NU = [t_outer2, t_mid2, t_inner2, t_cabin, t_full, t_fog]
    ZM = [[t_hole1, 0.18, 1.2], [t_outer2, 0.16, 1.1], [t_out, 0.16, 1.12], [t_lets, 0.16, 1.1], [t_full, 0.18, 1.2], [t_fog, 0.2, 1.15]]
    SK = [[t_out, 0.30, 12], [t_full, 0.35, 16]]
    os.makedirs("out", exist_ok=True)
    json.dump({"order": ORDER, "shots": {n: list(SHOT[n]) for n in ORDER}, "glows": GL, "nums": NU, "zoom": ZM, "shake": SK, "whip": ORDER[1:], "boom": T["fog"]["end"] + 0.05,
               "cuts": [SHOT[n][0] for n in ORDER]}, open("out/sw_meta.json", "w")); sys.exit()
import zshorts as z, bpy, bmesh
from mathutils import Vector
mode, out = sys.argv[1], sys.argv[2]; W_, H_, SPP = (int(x) for x in sys.argv[3:6])
s = z.reset(W_, H_, fps=FPS, samples=SPP); z.look(s, mblur=False)
s.cycles.denoising_quality = "FAST"; s.cycles.denoising_input_passes = "RGB"; s.render.use_persistent_data = True
wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.012, 0.02, 0.045, 1); bg.inputs[1].default_value = 1.0
z.sun(elev=35, azim=120, strength=1.6, color=(0.8, 0.9, 1.0), angle=4)
ORANGE = (1.0, 0.42, 0.05); CYAN = (0.1, 0.8, 1.0); GREEN = (0.25, 1.0, 0.45); GOLD = (1.0, 0.65, 0.08); WHITE = (1, 1, 1); D2R = math.radians
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(t, t0, t1): return ease((t - t0) / max(t1 - t0, 1e-6))
def lerp(p, q, t): return [p[i] + (q[i] - p[i]) * t for i in range(len(p))]
def emat(col, strength=3.0, alpha=1.0, name="e"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    else: nt.links.new(em.outputs[0], o.inputs[0])
    return m, em
# ---------- pane: translucent principled with emission driver
def pane_mat(col, name):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.15; b.inputs["Alpha"].default_value = 0.55
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = 0.35; return m, b
def rrect(w, h, r, n=10):
    pts = []; hw, hh = w / 2 - r, h / 2 - r
    for cx, cy, a0 in ((hw, hh, 0), (-hw, hh, 90), (-hw, -hh, 180), (hw, -hh, 270)):
        pts += [(cx + r * math.cos(D2R(a0 + 90 * i / n)), cy + r * math.sin(D2R(a0 + 90 * i / n))) for i in range(n + 1)]
    return pts
def prism(name, pts, z0, z1, m):
    bm = bmesh.new(); lo = [bm.verts.new((x, y, z0)) for x, y in pts]; hi = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(hi); bm.faces.new(lo[::-1])
    for i in range(n): bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me)
    s.collection.objects.link(ob); me.materials.append(m); return ob
PW, PH, PT = 1.30, 2.8, 0.14; PZ = 0.2; YC = {"inner": -0.9, "mid": 0.0, "outer": 0.9}
HOLE = (0.0, -0.95 + PZ + 0.15)  # (x, z)
HR = 0.11
PM = {}; PB = {}
for k, col in (("inner", GREEN), ("mid", CYAN), ("outer", GOLD)):
    m, b = pane_mat(col, "pm_" + k); PM[k] = m; PB[k] = b
    ob = prism("pane_" + k, rrect(PW, PH, 0.35), -PT / 2, PT / 2, m); ob.rotation_euler = (D2R(90), 0, 0); ob.location = (0, YC[k], PZ)
    if k == "mid":
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=HR, depth=0.6, location=(HOLE[0], YC[k], HOLE[1])); cu = bpy.context.object; cu.rotation_euler = (D2R(90), 0, 0); cu.hide_render = True; cu.display_type = "WIRE"
        md = ob.modifiers.new("hole", "BOOLEAN"); md.object = cu; md.operation = "DIFFERENCE"; md.solver = "EXACT"
# hole ring glow (emissive torus)
rm, rem = emat(CYAN, 0.0, 1.0, "ring")
bpy.ops.mesh.primitive_torus_add(major_radius=HR + 0.015, minor_radius=0.014, major_segments=40, minor_segments=8, location=(HOLE[0], YC["mid"], HOLE[1])); ring = bpy.context.object; ring.rotation_euler = (D2R(90), 0, 0); ring.data.materials.append(rm)
# floor for grounding
fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fb = fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Base Color"].default_value = (0.02, 0.03, 0.06, 1); fb.inputs["Roughness"].default_value = 0.25
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, PZ - PH / 2 - 0.02)); bpy.context.object.data.materials.append(fm)
def key_em(inp, pairs):
    for f, v in pairs: inp.default_value = v; inp.keyframe_insert("default_value", frame=f)
def pulse_pane(k, t, hold, color, peak=2.2):
    b = PB[k]; base = 0.35; f0, f1, f2 = fr(t), fr(t + 0.15), fr(t + hold)
    b.inputs["Emission Color"].default_value = (*color, 1)
    key_em(b.inputs["Emission Strength"], ((f0 - 1, base), (f0, base), (f1, peak), (f1 + 6, peak * 0.7), (f2, base)))
def pulse_ring(t, hold, peak=6.0):
    f0, f1, f2 = fr(t), fr(t + 0.12), fr(t + hold)
    key_em(rem.inputs["Strength"], ((f0 - 1, 0.0), (f0, 0.0), (f1, peak), (f2, peak * 0.8), (f2 + 8, 0.0)))
def num(txt, loc, t_in, hold=1.4, size=0.2, color=GOLD, rotz=0.0, rotx=90.0):
    cu = bpy.data.curves.new("t_" + txt, "FONT"); cu.body = txt; cu.size = size; cu.extrude = 0.08 * size; cu.align_x = "CENTER"; cu.bevel_depth = 0.02 * size
    ob = bpy.data.objects.new("t_" + txt, cu); s.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = (D2R(rotx), 0, rotz)
    m, _ = emat(color, 1.6, 1.0, "m_" + txt); cu.materials.append(m); f0 = fr(t_in)
    for f, k in ((f0 - 1, 0.001), (f0, 0.001), (f0 + 4, 1.25), (f0 + 7, 1.0), (fr(t_in + hold), 1.0), (fr(t_in + hold) + 3, 0.001)):
        ob.scale = (k, k, k); ob.keyframe_insert("scale", frame=f)
    ob.scale = (0.001,) * 3; return ob
def key(ob, f, loc=None, rot=None, scl=None):
    if loc is not None: ob.location = loc; ob.keyframe_insert("location", frame=f)
    if rot is not None: ob.rotation_euler = rot; ob.keyframe_insert("rotation_euler", frame=f)
    if scl is not None: ob.scale = scl; ob.keyframe_insert("scale", frame=f)
# ---------- particles
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1.0); sph = bpy.context.object; sph_mesh = sph.data; bpy.data.objects.remove(sph)
CABM, _ = emat((0.05, 0.45, 1.0), 1.6, 1.0, "cab"); OUTM, _ = emat((0.3, 0.35, 0.6), 0.8, 1.0, "outp"); G2M, _ = emat((0.0, 0.7, 1.0), 2.0, 1.0, "g2"); FOGM, _ = emat((1.0, 1.0, 1.0), 3.0, 1.0, "fog")
MESHES = {}
def spawn(name, mat, r):
    if mat.name not in MESHES: me = sph_mesh.copy(); me.materials.clear(); me.materials.append(mat); MESHES[mat.name] = me
    ob = bpy.data.objects.new(name, MESHES[mat.name]); s.collection.objects.link(ob); ob.scale = (r, r, r); return ob
class Walker:
    def __init__(self, box, p0, sp=0.5):
        self.b = box; self.p = list(p0); self.v = [random.uniform(-sp, sp) for _ in range(3)]; self.sp = sp
    def step(self, dt, drift=(0, 0, 0)):
        for i in range(3):
            self.v[i] += random.gauss(0, 1.2) * dt + drift[i] * dt
            self.v[i] = max(-self.sp * 1.6, min(self.sp * 1.6, self.v[i])); self.p[i] += self.v[i] * dt
            lo, hi = self.b[i]
            if self.p[i] < lo: self.p[i] = lo; self.v[i] = abs(self.v[i])
            if self.p[i] > hi: self.p[i] = hi; self.v[i] = -abs(self.v[i])
random.seed(11)
XB = (-0.58, 0.58); ZB = (PZ - PH / 2 + 0.12, PZ + PH / 2 - 0.12)
FPSTEP = 2
a_all = 1; b_all = N
def animate_walkers(objs, walkers, scale_fn=None, drift_fn=None):
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS
        for ob, w in zip(objs, walkers):
            if (f - a_all) % FPSTEP == 0 or f == b_all:
                dr = drift_fn(t) if drift_fn else (0, 0, 0); w.step(FPSTEP / FPS, dr); key(ob, f, tuple(w.p))
cab = [spawn("cab", CABM, 0.035) for _ in range(70)]
cw = [Walker(((-2.35, -0.12), XB, ZB), (random.uniform(-2.3, -0.15), random.uniform(*XB), random.uniform(*ZB))) for _ in range(70)]
# axis order for walker is (y, x, z): positions stored as (y, x, z) -> convert when keying
def key_yxz(ob, f, p): key(ob, f, (p[1], p[0], p[2]))
def animate(objs, walkers, drift_fn=None):
    for f in range(a_all, b_all + 1):
        if (f - a_all) % FPSTEP == 0 or f == b_all:
            t = (f - 1) / FPS
            for ob, w in zip(objs, walkers):
                w.step(FPSTEP / FPS, drift_fn(t) if drift_fn else (0, 0, 0)); key_yxz(ob, f, w.p)
animate(cab, cw, drift_fn=lambda t: (1.6, 0, 0) if t_cabin - 0.1 < t < t_out + 1.5 else (0.3, 0, 0))
outs = [spawn("outp", OUTM, 0.03) for _ in range(7)]; ow = [Walker(((1.05, 2.4), XB, ZB), (random.uniform(1.1, 2.3), random.uniform(*XB), random.uniform(*ZB)), 0.6) for _ in range(7)]
animate(outs, ow)
# gap-2 population fades in through the hole during S4
g2 = [spawn("g2", G2M, 0.035) for _ in range(46)]; gw = [Walker(((0.09, 0.81), (-0.55, 0.55), ZB), (0.09, HOLE[0], HOLE[1]), 0.45) for _ in range(46)]
t_g0 = t_lets - 0.1; t_g1 = t_gap + 0.9; appear = [t_g0 + (t_g1 - t_g0) * i / len(g2) for i in range(len(g2))]
for ob, w, ta in zip(g2, gw, appear):
    r = 0.035
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS
        if (f - a_all) % FPSTEP == 0 or f == b_all:
            if t < ta: w.p = [0.09, HOLE[0], HOLE[1]]; sc = 0.001
            else:
                w.step(FPSTEP / FPS); sc = r * min(1.0, (t - ta) / 0.15 + 0.05)
            key(ob, f, (w.p[1], w.p[0], w.p[2]), scl=(sc, sc, sc))
# stream travellers cabin -> hole -> gap 2 (S4)
trav = [spawn("trav", CABM, 0.05) for _ in range(10)]
for i, ob in enumerate(trav):
    ts = t_lets - 0.35 + i * 0.28; yy0 = -1.7; zoff = random.uniform(-0.35, 0.35); xoff = random.uniform(-0.3, 0.3)
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS; u = (t - ts) / 1.15
        if 0 <= u <= 1:
            yv = -1.7 + (0.55 + 1.7) * u; zv = HOLE[1] + zoff * (1 - ease(min(1, u / 0.55))); xv = HOLE[0] + xoff * (1 - ease(min(1, u / 0.55))); sc = 0.05
        else: yv, zv, xv, sc = -1.7, HOLE[1], HOLE[0], 0.001
        key(ob, f, (xv, yv, zv), scl=(sc, sc, sc))
# moisture droplets: appear in gap 2, drift to the hole, escape to the cabin (S6)
mo = [spawn("fogp", FOGM, 0.045) for _ in range(16)]
for i, ob in enumerate(mo):
    ts = t_moist - 0.15 + i * 0.16; p0 = (random.uniform(-0.45, 0.45), random.uniform(0.15, 0.75), random.uniform(HOLE[1] + 0.2, HOLE[1] + 1.1))
    for f in range(a_all, b_all + 1):
        t = (f - 1) / FPS; u = (t - ts) / 1.7
        if u < 0 or u > 1: key(ob, f, p0, scl=(0.001,) * 3); continue
        if u < 0.5: q = lerp(p0, (HOLE[0], 0.12, HOLE[1]), ease(u / 0.5)); sc = 0.045
        else: q = lerp((HOLE[0], 0.12, HOLE[1]), (HOLE[0] + random.Random(i).uniform(-0.3, 0.3), -1.5, HOLE[1] - 0.15), ease((u - 0.5) / 0.5)); sc = 0.045 * (1 - 0.7 * (u - 0.5) / 0.5)
        key(ob, f, (q[0], q[1], q[2]), scl=(sc, sc, sc))
# pressure arrows (cabin -> outward)
am, aem = emat(ORANGE, 0.0, 1.0, "arrow"); arrows = []
for i, zz in enumerate((-0.8, -0.2, 0.4, 1.0, 1.55)):
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.11, radius2=0.0, depth=0.30, location=(0, -1.55, zz)); c = bpy.context.object; c.rotation_euler = (D2R(-90), 0, 0); c.data.materials.append(am)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.035, depth=0.5, location=(0, -1.95, zz)); cy = bpy.context.object; cy.rotation_euler = (D2R(90), 0, 0); cy.data.materials.append(am)
    cy.parent = None; arrows.append((c, cy, zz))
def arrow_pulse(t, hold, y_to, peak=5.0, pane_dx=0.0):
    f0, f1, f2 = fr(t), fr(t + 0.2), fr(t + hold)
    for c, cy, zz in arrows:
        for f, k, dy in ((f0 - 1, 0.001, 0), (f0, 0.001, 0), (f1, 1.0, 0), (f2, 1.0, 0.2), (f2 + 4, 0.001, 0.2)):
            c.scale = (k, k, k); c.location = (pane_dx, y_to - 0.25 + dy, zz); cy.scale = (k, k, k); cy.location = (pane_dx, y_to - 0.7 + dy, zz)
            c.keyframe_insert("scale", frame=f); c.keyframe_insert("location", frame=f); cy.keyframe_insert("scale", frame=f); cy.keyframe_insert("location", frame=f)
    key_em(aem.inputs["Strength"], ((f0 - 1, 0.0), (f1, peak), (f2, peak), (f2 + 4, 0.0)))
for c, cy, zz in arrows: c.scale = cy.scale = (0.001,) * 3
# ---------- pane / label events
HZ = 1.85
RZ = D2R(90)
# S1: hole ring glow at "tiny hole"
pulse_ring(t_tiny, 2.2, 6.0)
# S2: panes glow in turn + labels
pulse_pane("outer", t_outer2, 0.9, GOLD, 2.4); pulse_pane("mid", t_mid2, 0.9, CYAN, 2.4); pulse_pane("inner", t_inner2, 0.9, GREEN, 2.4)
num("OUTER", (0.8, YC["outer"] - 0.12, 1.3), t_outer2, 1.0, 0.14, GOLD, RZ); num("MIDDLE", (0.8, YC["mid"], 1.3), t_mid2, 1.0, 0.14, CYAN, RZ); num("INNER", (0.8, YC["inner"] + 0.15, 1.3), t_inner2, 1.2, 0.14, GREEN, RZ)
# S3: cabin label + arrows push
num("CABIN AIR", (0.8, -0.65, 1.3), t_cabin, 1.4, 0.17, (0.4, 0.8, 1.0), RZ)
arrow_pulse(t_out - 0.05, 1.6, -0.95, 5.0)
# S4: hole + middle glow, then streams
pulse_pane("mid", t_mid4, 1.2, CYAN, 2.4); pulse_ring(t_lets - 0.4, 3.2, 7.0)
# S5: outer pane takes the load
pulse_pane("outer", t_outer5, 3.4, ORANGE, 3.2); arrow_pulse(t_full - 0.1, 2.0, 0.7, 5.0)
# S6: moisture escapes
num("NO FOG", (0.8, 0.0, 0.75), t_fog, 1.6, 0.24, (0.8, 0.95, 1.0), RZ)
# ================= cameras
def cam_shot(name, posf, aimf, lens=30, fstop=7.0, shake=0.008):
    a, b = SHOT[name]; cd = bpy.data.cameras.new(name); cd.lens = lens; cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam); aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim); cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(a, b + 1):
        u = (f - a) / max(b - a, 1); p = posf(u, f); q = aimf(u, f)
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        cam.location = Vector(p) + Vector(j); cam.keyframe_insert("location", frame=f); aim.location = q; aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=a); m.camera = cam
    if s.camera is None: s.camera = cam
mv = lambda p, q, k=1.0: (lambda u, f: lerp(p, q, ease(min(u * k, 1))))
hz = HOLE[1]
def s1pos(u, f):
    t = (f - 1) / FPS; v = seg(t, t_tiny - 0.5, t_hole1 + 0.35)
    return lerp((-0.7, -4.6, 0.7), (-0.25, -2.2, hz + 0.5), v)
def s1aim(u, f):
    t = (f - 1) / FPS; v = seg(t, t_tiny - 0.5, t_hole1 + 0.35)
    return lerp((0, 0, PZ), (0, 0, hz), v)
cam_shot("S1", s1pos, s1aim, lens=32, fstop=8.0)
cam_shot("S2", mv((4.1, -1.2, 0.8), (3.9, -0.8, 0.7)), mv((0, 0, 0.35), (0, 0, 0.35)), lens=30)
cam_shot("S3", mv((4.1, -0.9, 0.7), (3.8, -0.4, 0.7)), mv((0, -0.4, 0.3), (0, -0.2, 0.3)), lens=30)
cam_shot("S4", mv((3.6, -0.7, 0.0), (2.9, 0.1, -0.1)), mv((0, -0.2, -0.2), (0, 0.15, -0.3)), lens=30)
cam_shot("S5", mv((4.1, -0.5, 0.7), (3.8, 0.2, 0.6)), mv((0, 0.2, 0.3), (0, 0.5, 0.4)), lens=30)
cam_shot("S6", mv((3.9, -0.6, 0.3), (3.5, -0.2, 0.1)), mv((0, 0, -0.1), (0, -0.2, -0.3)), lens=30)
s.frame_start, s.frame_end = 1, N
if mode == "stills":
    os.makedirs(out, exist_ok=True)
    for f in (int(x) for x in sys.argv[6:]):
        s.frame_set(f); s.render.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
else:
    a = int(sys.argv[6]) if len(sys.argv) > 6 else 1; b = int(sys.argv[7]) if len(sys.argv) > 7 else N
    os.makedirs(out, exist_ok=True); s.render.use_overwrite = False; z.render(out, start=a, end=b, step=1, prefix="f_")
```

=== FILE: scripts/verify_frames.py ===
```py
"""verify_frames.py <frames_dir> <N> [w h] - every frame f_0001..f_N must exist, be a decodable PNG of the right size (adapted from the ChatGPT repo's
frame-sequence verification). Run it before assemble60b.py; a missing or half-written frame becomes a visible glitch in the final video.
Lists missing/corrupt frames and exits 1 so you can re-run only those ranges (renders are resumable)."""
import sys, os
from PIL import Image
d, N = sys.argv[1], int(sys.argv[2]); size = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (540, 960)
missing, bad = [], []
for f in range(1, N + 1):
    p = os.path.join(d, f"f_{f:04d}.png")
    if not os.path.isfile(p): missing.append(f); continue
    try:
        with Image.open(p) as im: assert im.size == size and im.format == "PNG"; im.load()
    except Exception: bad.append(f)
print(f"FRAMES expected={N} missing={len(missing)} corrupt={len(bad)}")
if missing: print("missing:", missing[:40], "..." if len(missing) > 40 else "")
if bad: print("corrupt:", bad[:40])
sys.exit(1 if missing or bad else 0)
```

=== FILE: scripts/zshorts.py ===
```py
"""zshorts.py - headless-Blender (bpy) helpers for Zach-D-style 3D shorts.
Import from a script run with:  venv/bin/python -I your_scene.py   (bpy is a pip wheel)
"""
import os, json, math, random, urllib.request
import bpy
from mathutils import Vector, Matrix

UA = {"User-Agent": "zach-shorts-creator/1.0"}          # Poly Haven 403s the default python UA
CACHE = os.environ.get("ZS_CACHE", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets"))   # <kit>/assets


# ---------- downloads (Poly Haven, CC0) ----------
def _get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()

def _json(url):
    return json.loads(_get(url))

def _dl(url, dest):
    if not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(_get(url))
    return dest

def ph_list(kind, category=None):
    """kind: models|textures|hdris. Returns {asset_id: info}."""
    q = f"https://api.polyhaven.com/assets?t={kind}" + (f"&c={category}" if category else "")
    return _json(q)

def ph_hdri(aid, res="1k"):
    u = _json(f"https://api.polyhaven.com/files/{aid}")["hdri"][res]["hdr"]["url"]
    return _dl(u, f"{CACHE}/ph/{aid}_{res}.hdr")

def ph_tex(aid, res="1k"):
    f = _json(f"https://api.polyhaven.com/files/{aid}")
    out = {}
    for key, name in (("Diffuse", "diff"), ("Rough", "rough")):
        if key in f and res in f[key]:
            fmt = "jpg" if "jpg" in f[key][res] else "png"
            out[name] = _dl(f[key][res][fmt]["url"], f"{CACHE}/ph/{aid}/{name}_{res}.{fmt}")
    return out

def ph_model(aid, res="1k"):
    g = _json(f"https://api.polyhaven.com/files/{aid}")["gltf"][res]["gltf"]
    d = f"{CACHE}/ph/{aid}_{res}"
    main = _dl(g["url"], f"{d}/{os.path.basename(g['url'])}")
    for rel, v in g.get("include", {}).items():
        _dl(v["url"], f"{d}/{rel}")
    return main


# ---------- scene ----------
def reset(w=540, h=960, fps=24, samples=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.fps = fps
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.threads_mode = "FIXED"
    s.render.threads = os.cpu_count() or 2
    s.render.image_settings.file_format = "PNG"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    return s

def sky(hdr, strength=1.0, rot_deg=0):
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    env = n.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(hdr)
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = math.radians(rot_deg)
    tc = n.new("ShaderNodeTexCoord")
    l.new(tc.outputs["Generated"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], env.inputs["Vector"])
    bg = n["Background"]
    bg.inputs["Strength"].default_value = strength
    l.new(env.outputs["Color"], bg.inputs["Color"])

def ground(tex, size=80, tile=24):
    bpy.ops.mesh.primitive_plane_add(size=size)
    o = bpy.context.object
    m = bpy.data.materials.new("ground")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]
    tc, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tile, tile, tile)
    l.new(tc.outputs["UV"], mp.inputs["Vector"])
    def img(path, cs):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path)
        t.image.colorspace_settings.name = cs
        l.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    if "diff" in tex:
        l.new(img(tex["diff"], "sRGB").outputs["Color"], bsdf.inputs["Base Color"])
    if "rough" in tex:
        l.new(img(tex["rough"], "Non-Color").outputs["Color"], bsdf.inputs["Roughness"])
    o.data.materials.append(m)
    return o

def prop(path, loc=(0, 0, 0), rot_z=0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("prop_root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.location, root.rotation_euler.z, root.scale = loc, math.radians(rot_z), (scale,) * 3
    return root

def _world_bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    return (Vector((min(p[i] for p in pts) for i in range(3))),
            Vector((max(p[i] for p in pts) for i in range(3))))

def rig_facing(arm):
    """Angle (radians, world XY) a rig faces at yaw 0, from heel->toe of 'foot' bones.
    Quaternius FBX faces -Y (-pi/2). Returns pi/2 (Blender +Y) only if no foot bones found - then verify visually."""
    vs = []
    for b in arm.data.bones:
        n = b.name.lower()
        if "foot" in n and not n.endswith("_end") and "pole" not in n:
            v = arm.matrix_world.to_3x3() @ (b.tail_local - b.head_local)
            vs.append(Vector((v.x, v.y, 0.0)))
    if not vs:
        return math.pi / 2
    f = sum(vs, Vector((0, 0, 0)))
    return math.atan2(f.y, f.x)

def character(path, action="Run", height=1.8, total_frames=96):
    """Import rigged char (.fbx/.glb), normalise to `height` m, feet on z=0,
    loop the named action (substring match) over total_frames via an NLA strip.
    Returns a root empty you can keyframe (location / rotation_euler.z)."""
    before = set(bpy.data.objects)
    (bpy.ops.import_scene.fbx if path.lower().endswith(".fbx") else bpy.ops.import_scene.gltf)(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    # FBX importer quirk: materials arrive with Alpha=0 (character renders invisible). Force opaque.
    for o in new:
        if o.type == "MESH":
            for slot in o.material_slots:
                b = slot.material.node_tree.nodes.get("Principled BSDF") if slot.material and slot.material.use_nodes else None
                if b is not None and not b.inputs["Alpha"].is_linked:
                    b.inputs["Alpha"].default_value = 1.0
    root = bpy.data.objects.new("char_root", None)
    bpy.context.scene.collection.objects.link(root)
    root["facing"] = rig_facing(arm)          # angle (rad) the rig faces at yaw 0, from heel->toe foot bones
    root["arm"] = arm.name
    for o in new:
        if o.parent is None:
            o.parent = root
    bpy.context.view_layer.update()
    lo, hi = _world_bounds(new)
    k = height / max(hi.z - lo.z, 1e-6)
    root.scale = (k, k, k)
    bpy.context.view_layer.update()
    lo, _ = _world_bounds(new)
    root.location.z -= lo.z
    act = next(a for a in bpy.data.actions if action.lower() in a.name.lower())
    arm.animation_data_create()
    arm.animation_data.action = act
    tr = arm.animation_data.nla_tracks.new()
    a0, a1 = act.frame_range
    st = tr.strips.new(act.name, int(a0), act)
    st.repeat = max(1.0, math.ceil(total_frames / max(a1 - a0, 1)))
    arm.animation_data.action = None
    return root

def key_path(obj, pts, face=True, yaw_offset=0.0):
    """pts: [(frame,(x,y,z)),...]. Linear move; optionally yaw to face travel direction."""
    facing = obj.get("facing", math.pi / 2)
    for (f0, p0), (f1, p1) in zip(pts, pts[1:]):
        if face:
            obj.rotation_euler.z = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) - facing + math.radians(yaw_offset)
            obj.keyframe_insert("rotation_euler", frame=f0)
    for f, p in pts:
        obj.location = (p[0], p[1], obj.location.z if len(p) < 3 else p[2])
        obj.keyframe_insert("location", frame=f)

def camera(follow, keys, lens=24, shake=0.05, aim_height=1.0, f_end=96):
    """keys: [(frame,(x,y,z)),...] camera positions; Track-To follows `follow`.
    Smoothstep between keys + sin-noise handheld shake, keyed every frame."""
    cd = bpy.data.cameras.new("cam"); cd.lens = lens
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    aim = bpy.data.objects.new("aim", None)
    bpy.context.scene.collection.objects.link(aim)
    c = cam.constraints.new("TRACK_TO"); c.target = aim
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(1, f_end + 1):
        bpy.context.scene.frame_set(f)
        for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                t = (f - f0) / max(f1 - f0, 1); t = t * t * (3 - 2 * t)
                p = [p0[i] + (p1[i] - p0[i]) * t for i in range(3)]
                break
        else:
            p = list(keys[-1][1])
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        cam.location = Vector(p) + Vector(j)
        cam.keyframe_insert("location", frame=f)
        aim.location = follow.location + Vector((0, 0, aim_height))
        aim.keyframe_insert("location", frame=f)
    bpy.context.scene.camera = cam
    return cam

def render(out_dir, start=1, end=96, step=2, prefix="f_"):
    """step=2 renders every 2nd frame (draft/cloud budget); rebuild fps with ffmpeg."""
    os.makedirs(out_dir, exist_ok=True)
    s = bpy.context.scene
    s.frame_start, s.frame_end, s.frame_step = start, end, step
    s.render.filepath = os.path.join(out_dir, prefix)
    bpy.ops.render.render(animation=True)

def render_stills(out_dir, frames, prefix="s_"):
    """Cheap look-before-you-render: a few single frames to inspect."""
    os.makedirs(out_dir, exist_ok=True)
    s = bpy.context.scene
    for f in frames:
        s.frame_set(f)
        s.render.filepath = os.path.join(out_dir, f"{prefix}{f:04d}.png")
        bpy.ops.render.render(write_still=True)


# ---------- v2: look, fog, multi-camera shots, rolling prop, QA ----------
def look(s, mblur=True):
    vs = s.view_settings
    vs.view_transform = "AgX"
    for cand in ("AgX - Punchy", "Punchy"):      # enum list is dynamic: just try assigning
        try:
            vs.look = cand
            break
        except Exception:
            pass
    c = s.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = 4, 2, 2, 2, 1
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 8.0
    if mblur:
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = 0.3

def fog(density=0.007, size=(120, 40, 14), center=(0, 4, 6.9), color=(0.85, 0.9, 1.0)):
    """Finite fog box (a WORLD volume extends to infinity and turns the whole sky black - verified)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object; o.scale = size; o.name = "fog_box"
    o.visible_shadow = False
    m = bpy.data.materials.new("fog"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumeScatter")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color, 1.0)
    v.inputs["Anisotropy"].default_value = 0.3
    l.new(v.outputs["Volume"], n["Material Output"].inputs["Volume"])
    o.data.materials.append(m)
    return o

def camera_shot(follow, keys, f_start, f_end, name, lens=24, shake=0.04, aim_height=1.0, rel=True, fstop=2.8):
    """One camera per shot, bound to the timeline by a marker (so renders cut between shots).
    keys [(frame,(x,y,z))]: offsets from `follow` if rel else world positions."""
    s = bpy.context.scene
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new(name, cd); s.collection.objects.link(cam)
    aim = bpy.data.objects.new(name + "_aim", None); s.collection.objects.link(aim)
    cd.dof.focus_object = aim
    c = cam.constraints.new("TRACK_TO"); c.target = aim
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    for f in range(f_start, f_end + 1):
        s.frame_set(f)
        p = list(keys[-1][1])
        for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                t = (f - f0) / max(f1 - f0, 1); t = t * t * (3 - 2 * t)
                p = [p0[i] + (p1[i] - p0[i]) * t for i in range(3)]
                break
        j = [shake * (math.sin(f * 0.9 + i * 2.1) + 0.5 * math.sin(f * 2.3 + i)) for i in range(3)]
        base = follow.location.copy() if rel else Vector((0, 0, 0))
        cam.location = base + Vector(p) + Vector(j)
        cam.keyframe_insert("location", frame=f)
        aim.location = follow.location + Vector((0, 0, aim_height))
        aim.keyframe_insert("location", frame=f)
    m = s.timeline_markers.new(name, frame=f_start); m.camera = cam
    if s.camera is None:
        s.camera = cam
    return cam

def _descendants(root):
    out, stack = [], [root]
    while stack:
        o = stack.pop(); out.append(o); stack.extend(o.children)
    return out

def rolling_barrel(path, scale, pts):
    """Giant barrel on its side rolling along +X (axis along Y). pts [(frame, x)]. Returns (pivot, radius)."""
    s = bpy.context.scene
    r = prop(path, scale=scale); r.rotation_euler.x = math.pi / 2
    bpy.context.view_layer.update()
    lo, hi = _world_bounds(_descendants(r))
    R = (hi.z - lo.z) / 2
    r.location += Vector((0, 0, R)) - (lo + hi) / 2
    P = bpy.data.objects.new("roll_pivot", None); s.collection.objects.link(P)
    P.location = (0, 0, R); bpy.context.view_layer.update()
    r.parent = P; r.matrix_parent_inverse = P.matrix_world.inverted()
    for f, x in pts:
        P.location = (x, 0, R); P.rotation_euler = (0, x / R, 0)
        P.keyframe_insert("location", frame=f); P.keyframe_insert("rotation_euler", frame=f)
    return P, R

def qa_facing(root, frame):
    """dot(rig forward, velocity) at `frame`: must be > 0.95 for a character running forward."""
    s = bpy.context.scene
    s.frame_set(frame); p0 = root.matrix_world.translation.copy(); yaw = root.matrix_world.to_euler().z
    s.frame_set(frame + 1); v = root.matrix_world.translation - p0; v.z = 0
    if v.length < 1e-6:
        return None
    fa = root["facing"] + yaw
    return round(Vector((math.cos(fa), math.sin(fa), 0)).dot(v.normalized()), 3)

def qa_framing(objs, frame):
    """(camera, xmin, xmax, ymin, ymax) of the subject in 0-1 camera space; ymax-ymin = screen height fraction."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene; s.frame_set(frame); cam = s.camera
    dg = bpy.context.evaluated_depsgraph_get(); xs, ys = [], []
    for o in objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        for c in ev.bound_box:
            v = world_to_camera_view(s, cam, ev.matrix_world @ Vector(c)); xs.append(v.x); ys.append(v.y)
    return cam.name, round(min(xs), 2), round(max(xs), 2), round(min(ys), 2), round(max(ys), 2)


def facade(path, x0, x1, y, floors=3, flip=False, seed=3):
    """Assemble a real building front from the Poly Haven modular_urban_apartments_facade kit
    (the kit file is a CATALOG of 3 m modules laid out side by side, not a building)."""
    rnd = random.Random(seed)
    root = prop(path); bpy.context.view_layer.update()
    by = {o.name: o for o in _descendants(root) if o.type == "MESH"}
    ctr = lambda o: (lambda lo, hi: (lo + hi) / 2)(*_world_bounds([o]))
    made = []
    def put(name, target):
        o = by[name]; c = ctr(o); n = o.copy(); n.data = o.data
        bpy.context.scene.collection.objects.link(n); n.parent = None
        M = Matrix.Translation(Vector(target)) @ (Matrix.Rotation(math.pi, 4, "Z") if flip else Matrix.Identity(4)) \
            @ Matrix.Translation(-c) @ o.matrix_world
        n.matrix_world = M; made.append(n)
    def module(wall, extra, target):
        put(wall, target)
        for e in extra:                       # keep each extra piece's original offset from its wall
            put(e, Vector(target) + (ctr(by[e]) - ctr(by[wall])))
    cols = int((x1 - x0) // 3)
    for i in range(cols):
        x = x0 + 1.5 + 3 * i
        if i % 4 == 2:
            module("wall_door_centered_small_01", ["door_centered_small_01"], (x, y, 1.5))
        else:
            module("wall_standard_standard_01", [], (x, y, 1.5))
        put("cornice_standard_standard_01", Vector((x, y, 1.5)) + (ctr(by["cornice_standard_standard_01"]) - ctr(by["wall_standard_standard_01"])))
        for k in range(1, floors + 1):
            v = rnd.choice(["large", "small", "double"])
            module(f"wall_window_centered_{v}_0{k}", [f"window_centered_{v}_0{k}"], (x, y, 1.5 + 3 * k))
    top = Vector((x0 + 1.5, y, 1.5 + 3 * floors))
    for i in range(cols):
        put("crown_standard_standard_01", Vector((x0 + 1.5 + 3 * i, y, 1.5 + 3 * floors)) + (ctr(by["crown_standard_standard_01"]) - ctr(by["wall_standard_standard_01"])))
    for o in _descendants(root):
        o.hide_render = True; o.hide_viewport = True
    return made


# ---------------------------------------------------------------- v3 additions
def sun(elev=20.0, azim=200.0, strength=4.0, color=(1.0, 0.82, 0.62), angle=3.0):
    """Key light. (elev, azim) = where the sun IS in the sky (azim 0 = +X, 90 = +Y). Low warm sun = long shadows + rim light."""
    e, a = math.radians(elev), math.radians(azim)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = strength; ld.color = color; ld.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", ld); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector((0, 0, -1)).rotation_difference(-d).to_euler(); return o

def block(center, size, tex, tile=0.4):
    """Textured box (dead-end wall etc.). tex = ph_tex() dict."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)   # object-space texture coords then equal metres
    m = bpy.data.materials.new("block"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    tc, mp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (tile, tile, tile)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    for k, cs, sock in (("diff", "sRGB", "Base Color"), ("rough", "Non-Color", "Roughness")):
        if k in tex:
            t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex[k]); t.image.colorspace_settings.name = cs
            t.projection = "BOX"; t.projection_blend = 0.25          # box-project: no stretching on the sides of a wall
            l.new(mp.outputs["Vector"], t.inputs["Vector"]); l.new(t.outputs["Color"], b.inputs[sock])
    o.data.materials.append(m); return o

def clone_prop(root):
    """Copy a prop hierarchy sharing mesh data + materials (cheap instances). Original should be hidden by the caller."""
    sc = bpy.context.scene; new_root = bpy.data.objects.new("clone", None); sc.collection.objects.link(new_root)
    new_root.matrix_basis = root.matrix_basis.copy()
    def rec(o, parent):
        n = o.copy(); n.hide_render = False; n.hide_viewport = False; sc.collection.objects.link(n); n.parent = parent; n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for c in o.children: rec(c, n)
    for c in root.children: rec(c, new_root)
    return new_root

def hide_tree(root):
    for o in _descendants(root): o.hide_render = True; o.hide_viewport = True

def barrel_template(path, scale=1.0):
    """Lying-on-its-side barrel with its bounding-box centre at the origin. Returns (template_root, radius). Roll axis = Y."""
    r = prop(path, scale=scale); r.rotation_euler.x = math.pi / 2; bpy.context.view_layer.update()
    lo, hi = _world_bounds(_descendants(r)); R = (hi.z - lo.z) / 2; r.location -= (lo + hi) / 2; r.location.z += 0
    bpy.context.view_layer.update(); return r, R

def sim_roll(x0, xf, f0, v0=0.0, vmax=3.3, acc=5.0, dec=4.0, f_end=None, fps=24):
    """Per-frame x position of a rolling body: accelerates to vmax, brakes smoothly to stop exactly at xf. {frame: x}."""
    dt, x, v, f, out = 1.0 / fps, x0, v0, f0, {}
    while True:
        out[f] = x
        left = xf - x
        if left <= 1e-3 or (f_end and f >= f_end): break
        v = min(v + acc * dt, vmax, math.sqrt(2 * dec * max(left, 0.0)) + 0.05)
        x = min(x + v * dt, xf); f += 1
    out[f] = xf; return out

def roll_instance(template, R, x0, y, keys, frame_first=1, glow=None):
    """Instance a template barrel, roll along +X using keys {frame: x}. Before the first key it sits at x0 (static)."""
    s = bpy.context.scene; P = bpy.data.objects.new("roll", None); s.collection.objects.link(P)
    c = clone_prop(template); c.parent = P
    if glow is not None:   # emissive 'special' barrel
        m = bpy.data.materials.new("glow"); m.use_nodes = True; n = m.node_tree.nodes; b = n["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.01, 0.02, 0.012, 1); b.inputs["Metallic"].default_value = 0.6; b.inputs["Roughness"].default_value = 0.35
        b.inputs["Emission Color"].default_value = (*glow, 1); b.inputs["Emission Strength"].default_value = 0.45
        for o in _descendants(c):
            if o.type == "MESH": o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    fs = sorted(keys); first = fs[0]
    if first > frame_first:
        P.location = (x0, y, R); P.rotation_euler = (0, x0 / R, 0); P.keyframe_insert("location", frame=frame_first); P.keyframe_insert("rotation_euler", frame=frame_first)
    for f in fs:
        x = keys[f]; P.location = (x, y, R); P.rotation_euler = (0, x / R, 0)
        P.keyframe_insert("location", frame=f); P.keyframe_insert("rotation_euler", frame=f)
    return P

def character_seq(path, segs, height=1.8):
    """Character with a SEQUENCE of actions. segs = [(action, start_frame, end_frame)]. Pops between actions: hide on a cut."""
    root = character(path, action=segs[0][0], height=height, total_frames=int(segs[-1][2]))
    arm = next(o for o in _descendants(root) if o.type == "ARMATURE")
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    tr = arm.animation_data.nla_tracks.new()
    for name, a, b in segs:
        act = next(x for x in bpy.data.actions if name.lower() in x.name.lower()); a0, a1 = act.frame_range
        st = tr.strips.new(act.name, int(a), act); st.repeat = max((b - a) / max(a1 - a0, 1), 0.1)
    arm.animation_data.action = None; return root
```
