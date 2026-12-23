# CONNECTIONS. The owner does the sign-ins. Keys are typed into ChatGPT's own settings, never into chat or GitHub.

1. **GitHub write**: connect GitHub in ChatGPT/Codex and give it the repo `pbisjoint/missed-call-text-back-ai`. Plain ChatGPT chat may be read-only; use the Codex cloud environment if so. No write access is needed for the handoff: a fork + pull request into `mailbox` is enough (LOOP.md). Writing `state/` after SWITCH does need write access or a PR the owner merges. Prove with R1 item 5.
2. **Internet for the cloud computer**: turn agent internet access ON. If it uses an allow list add: github.com, raw.githubusercontent.com, pypi.org, files.pythonhosted.org, download.pytorch.org, huggingface.co, mint.gg, api.polyhaven.com, dl.polyhaven.org, zernio.com, mcp.zernio.com.
3. **Zernio** (most important): add custom MCP server `https://mcp.zernio.com/v2/mcp`, sign in with the Zernio login. Tool names may differ from the old job files; search tools first.
4. **Windsor.ai**: add it from ChatGPT apps/plugins (docs at mcp.windsor.ai), sign in.
5. **Zapier**: create a Zapier MCP server for ChatGPT at mcp.zapier.com, add the YouTube upload action on the existing YouTube connection, paste its URL only into ChatGPT's connector settings.

## Fallbacks (use in this order; say which one you use)
- Custom MCP cannot write on this plan: call Zernio's REST API from the cloud computer with a key the owner puts in the environment's SECRETS as ZERNIO_API_KEY. Media: POST /v1/media/presign, PUT the file, then POST /v1/posts with an Idempotency-Key. Read docs.zernio.com first.
- No Zapier: Zernio can also post to Ashen only if Ashen is connected there (owner's choice, may cost money: ask).
- Nothing works: hand the owner the mp4, title, description and exact publish time.

## Traps I hit testing this from a fresh clone (fix before R3)
- **Old absolute paths.** The fox kit expects `/home/claude/fox_kit`, `/home/claude/export_v2/shorts_export` and `/home/claude/work/venv/bin/python`. Easiest: create those paths as real folders or symlinks (`sudo mkdir -p /home/claude`). Otherwise replace them in every .py with sed.
- `example/run_all.py` also hardcodes the script name `shoefox.py`. Change it to your story file, or it renders the old film.
- `VO = ".../SLUG_vo"` in the examples is a placeholder. Put your story's voice folder name there (the one tools/cycle.py makes, with words.json).
- `tools/selftest.py` shows exactly one FAIL, `example video present`: the sample videos are not in the repo. Expected. Any other FAIL is real.
- `log_short.py` lives at `export_v2/shorts_export/tools/log_short.py`.

## Measured on a 2-core Linux box (your reference for R3)
setup.py under 10 min. Selftest: all pass except the one above. Voice model load 20 s, one 3.9 s line 43 s (CPU).
`example/test_ready.py` (paths fixed) renders the cast still correctly: see `loop/claude/ref_fox_still.jpg`.
