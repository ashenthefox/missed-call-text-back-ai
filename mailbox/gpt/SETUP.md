# CONNECTIONS. The owner does the sign-ins. Keys are typed into ChatGPT's own settings, never into chat or GitHub.

1. **GitHub write**: connect GitHub in ChatGPT/Codex and give it the repo `pbisjoint/missed-call-text-back-ai`. Plain ChatGPT chat may be read-only; use the Codex cloud environment if so. Prove with R1 item 5.
2. **Internet for the cloud computer**: turn agent internet access ON. If it uses an allow list add: github.com, raw.githubusercontent.com, pypi.org, files.pythonhosted.org, download.pytorch.org, huggingface.co, mint.gg, api.polyhaven.com, dl.polyhaven.org, zernio.com, mcp.zernio.com.
3. **Zernio** (most important): add custom MCP server `https://mcp.zernio.com/v2/mcp`, sign in with the Zernio login. Tool names may differ from the old job files; search tools first.
4. **Windsor.ai**: add it from ChatGPT apps/plugins (docs at mcp.windsor.ai), sign in.
5. **Zapier**: create a Zapier MCP server for ChatGPT at mcp.zapier.com, add the YouTube upload action on the existing YouTube connection, paste its URL only into ChatGPT's connector settings.

## Fallbacks (use in this order; say which one you use)
- Custom MCP cannot write on this plan: call Zernio's REST API from the cloud computer with a key the owner puts in the environment's SECRETS as ZERNIO_API_KEY. Media: POST /v1/media/presign, PUT the file, then POST /v1/posts with an Idempotency-Key. Read docs.zernio.com first.
- No Zapier: Zernio can also post to Ashen only if Ashen is connected there (owner's choice, may cost money: ask).
- Nothing works: hand the owner the mp4, title, description and exact publish time.
