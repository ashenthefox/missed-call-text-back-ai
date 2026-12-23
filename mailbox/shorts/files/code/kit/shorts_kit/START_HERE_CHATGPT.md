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
