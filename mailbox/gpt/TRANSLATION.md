# The old job files are written for Claude. Read them like this.
| Claude says | You use |
|---|---|
| scheduled task / trigger / list_triggers / update_trigger | your scheduler (SCHEDULES.md) |
| send_later | your one-time scheduled run |
| Read / Write / Edit / Bash | your cloud computer |
| WebSearch / WebFetch | your web search / browsing |
| mcp__Zernio__call_tool name X | the Zernio MCP tool X |
| Windsor get_data / youtube_* | Windsor app, same names |
| Zapier youtube_upload_video | Zapier MCP, same action |
| SendUserFile / SendUserMessage | attach in chat / say it in chat |
| memory file /areas/... | a file in `state/` on channel-videos |
| "/home/claude/..." paths | your own working folder |
| "nohup ... poll under 9 minutes" | run long renders in the background and check back |
| claude-sonnet-5-6 | your own model |
Files under state/jobs/ are used by the old Claude tasks until SWITCH. Do not edit them before then; after SWITCH they are yours.
